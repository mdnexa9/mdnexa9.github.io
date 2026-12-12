#!/usr/bin/env python3
"""Make a 512x512 cover for a game: the game screen only, no text, no chrome.

SLUGS=all            every game in play/games.json
SLUGS=a,b,c          just those
SKIP=s1,s2           never touch these (their art is better than a capture)

A capture that comes out flat, dark or empty is thrown away, so a bad frame
never replaces a good cover.
"""
import json
import os
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(os.environ.get("REPO_ROOT") or pathlib.Path(__file__).resolve().parents[2])
SIDE = 512
GAMES = json.loads((ROOT / "play" / "games.json").read_text(encoding="utf-8"))
want = [s for s in os.environ.get("SLUGS", "").split(",") if s]
if want == ["all"]:
    want = [g["slug"] for g in GAMES]
skip = {s for s in os.environ.get("SKIP", "").split(",") if s}
want = [s for s in want if s not in skip]

srv = subprocess.Popen([sys.executable, "-m", "http.server", "8099", "--bind", "127.0.0.1"],
                       cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(2)
ok, kept = [], []
try:
    from playwright.sync_api import sync_playwright
    from PIL import Image, ImageStat
    raw = pathlib.Path("/tmp/raw")
    raw.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox", "--enable-unsafe-swiftshader",
                                    "--use-gl=swiftshader", "--autoplay-policy=no-user-gesture-required"])
        ctx = b.new_context(viewport={"width": 960, "height": 700}, device_scale_factor=1)
        page = ctx.new_page()
        for slug in want:
            try:
                page.goto("http://127.0.0.1:8099/play/%s/game/index.html" % slug,
                          wait_until="load", timeout=45000)
                page.wait_for_timeout(4500)
                for key in ("ArrowRight", "Space", "Enter", "ArrowUp"):
                    try:
                        page.keyboard.press(key)
                    except Exception:
                        pass
                page.wait_for_timeout(3500)
                shot = raw / (slug + ".png")
                box = None
                for sel in ("#racer", "#game", "#tower", "#td-board", "canvas", "body"):
                    try:
                        el = page.locator(sel).first
                        if el.count() and el.is_visible():
                            box = el.bounding_box()
                            if box and box["width"] > 200 and box["height"] > 150:
                                page.screenshot(path=str(shot), clip=box)
                                break
                    except Exception:
                        box = None
                if not box:
                    page.screenshot(path=str(shot))
                im = Image.open(shot).convert("RGB")
                if max(ImageStat.Stat(im).stddev) < 12:
                    kept.append(slug)
                    print("flat frame, kept old cover:", slug)
                    continue
                w, h = im.size
                side = min(w, h)
                im = im.crop(((w - side) // 2, (h - side) // 2,
                              (w + side) // 2, (h + side) // 2))
                out = ROOT / "play" / "covers" / (slug + ".jpg")
                im.resize((SIDE, SIDE), Image.LANCZOS).save(
                    out, "JPEG", quality=88, optimize=True, progressive=True)
                ok.append(slug)
                print("cover:", slug, im.size, out.stat().st_size, "bytes")
            except Exception as e:
                kept.append(slug)
                print("failed, kept old cover:", slug, type(e).__name__)
        b.close()
finally:
    srv.terminate()
print("written:", len(ok), "kept:", len(kept))
