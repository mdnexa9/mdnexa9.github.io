#!/usr/bin/env python3
"""Make a 512x512 cover for the new games: the game screen, no text, no chrome."""
import os, pathlib, subprocess, sys, time

ROOT = pathlib.Path(os.environ.get("REPO_ROOT") or pathlib.Path(__file__).resolve().parents[2])
SLUGS = [s for s in os.environ.get("SLUGS", "").split(",") if s]
SIDE = 512

srv = subprocess.Popen([sys.executable, "-m", "http.server", "8099", "--bind", "127.0.0.1"],
                       cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(2)
try:
    from playwright.sync_api import sync_playwright
    from PIL import Image
    raw = pathlib.Path("/tmp/raw")
    raw.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox", "--enable-unsafe-swiftshader",
                                    "--use-gl=swiftshader", "--autoplay-policy=no-user-gesture-required"])
        ctx = b.new_context(viewport={"width": 960, "height": 960}, device_scale_factor=1)
        page = ctx.new_page()
        for slug in SLUGS:
            page.goto("http://127.0.0.1:8099/play/%s/game/index.html" % slug, wait_until="load", timeout=45000)
            page.wait_for_timeout(5000)
            for key in ("ArrowUp", "Space", "Enter", "ArrowRight"):
                try:
                    page.keyboard.press(key)
                except Exception:
                    pass
            page.wait_for_timeout(4000)
            shot = raw / (slug + ".png")
            box = None
            for sel in ("#racer", "#game", "canvas", "body"):
                try:
                    el = page.locator(sel).first
                    if el.count() and el.is_visible():
                        box = el.bounding_box()
                        if box and box["width"] > 200 and box["height"] > 200:
                            page.screenshot(path=str(shot), clip=box)
                            break
                except Exception:
                    box = None
            if not box:
                page.screenshot(path=str(shot))
            im = Image.open(shot).convert("RGB")
            w, h = im.size
            side = min(w, h)
            im = im.crop(((w - side) // 2, (h - side) // 2, (w + side) // 2, (h + side) // 2))
            out = ROOT / "play" / "covers" / (slug + ".jpg")
            im.resize((SIDE, SIDE), Image.LANCZOS).save(out, "JPEG", quality=88, optimize=True, progressive=True)
            print("cover:", slug, im.size, out.stat().st_size, "bytes")
        b.close()
finally:
    srv.terminate()
