#!/usr/bin/env python3
"""Make a 512x512 cover for a game: the game screen only, no text, no chrome.

SLUGS=all            every game in play/games.json
SLUGS=a,b,c          just those
SKIP=s1,s2           never touch these (their art is better than a capture)
LIMIT=15             stop after 15 covers, for short batches

A game can live at /play/<slug>/game/index.html, or the play page can hold it in
an iframe or in a plain box. All are tried: the game iframe is followed when
nothing renders in the page itself, and the clip is the biggest canvas, else the
game stage or the iframe. Page chrome (titles, badges, HUD, phone frames, our
player bar) is hidden first, so no printed title lands in the image. A capture
that stays flat, dark or empty is thrown away and the old cover is kept. One line
per slug says what happened: ok / flat / no-page / error.
"""
import json
import os
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(os.environ.get("REPO_ROOT") or pathlib.Path(__file__).resolve().parents[2])
SIDE = 512
MIN_STD = 8.0
GAMES = json.loads((ROOT / "play" / "games.json").read_text(encoding="utf-8"))
want = [s for s in os.environ.get("SLUGS", "").split(",") if s]
if want == ["all"]:
    want = [g["slug"] for g in GAMES]
skip = {s for s in os.environ.get("SKIP", "").split(",") if s}
want = [s for s in want if s not in skip]
limit = int(os.environ.get("LIMIT", "0") or 0)
if limit:
    want = want[:limit]

URLS = ("/play/%s/game/index.html", "/play/%s/play/index.html")

# Page chrome only. Never the board itself.
HIDE = """
h1,h2,h3,h4,.title,.page-title,.badge,.chip,.pill,.eyebrow,.k,.nm,
.hud,#hud,#ovScore,#topbar,#bar,.top,.bar,.frame,.device,.phone,.bezel,
.pbar,.pbrand,.ptitle,.pshell .top,
header,footer,nav{display:none!important;visibility:hidden!important}
"""

IFRAME_SRC = """
() => {
  const frames = [...document.querySelectorAll('iframe')];
  const game = frames.find(f => f.classList.contains('bx-frame'))
    || frames.find(f => (f.getAttribute('src') || '').includes('/game/'));
  return game ? (game.getAttribute('src') || null) : null;
}
"""

BIGGEST_CANVAS = """
() => {
  const rect = (el) => {
    const r = el.getBoundingClientRect();
    if (r.width > 200 && r.height > 150 && r.bottom > 0 && r.top < innerHeight) {
      return {x: r.x, y: r.y, w: r.width, h: r.height, area: r.width * r.height};
    }
    return null;
  };
  let best = null;
  for (const c of document.querySelectorAll('canvas')) {
    const b = rect(c);
    if (b && (!best || b.area > best.area)) best = b;
  }
  if (best) return best;
  for (const sel of ['#game', '#stage', '.pstage', 'iframe.bx-frame', 'iframe']) {
    const el = document.querySelector(sel);
    if (el) { const b = rect(el); if (b) return b; }
  }
  return null;
}
"""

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
            shot = raw / (slug + ".png")
            opened = None
            for tpl in URLS:
                url = "http://127.0.0.1:8099" + tpl % slug
                try:
                    r = page.goto(url, wait_until="load", timeout=45000)
                    if r and r.status < 400:
                        opened = url
                        break
                except Exception:
                    continue
            if not opened:
                kept.append(slug)
                print("no-page, kept old cover:", slug)
                continue
            try:
                page.add_style_tag(content=HIDE)
                for _ in range(6):
                    page.wait_for_timeout(1500)
                    if page.evaluate(BIGGEST_CANVAS):
                        break
                box = page.evaluate(BIGGEST_CANVAS)
                if not box:
                    src = page.evaluate(IFRAME_SRC)
                    if src:
                        try:
                            page.goto(("http://127.0.0.1:8099" + src) if src.startswith("/") else src,
                                      wait_until="load", timeout=45000)
                            page.add_style_tag(content=HIDE)
                            for _ in range(6):
                                page.wait_for_timeout(1500)
                                if page.evaluate(BIGGEST_CANVAS):
                                    break
                            box = page.evaluate(BIGGEST_CANVAS)
                        except Exception:
                            pass
                cx = min(max((box["x"] + box["w"] / 2) if box else 480, 40), 920)
                cy = min(max((box["y"] + box["h"] / 2) if box else 350, 40), 660)
                for _ in range(2):
                    try:
                        page.mouse.click(cx, cy)
                    except Exception:
                        pass
                    for key in ("ArrowRight", "Space", "Enter", "ArrowUp"):
                        try:
                            page.keyboard.press(key)
                        except Exception:
                            pass
                    page.wait_for_timeout(1800)
                im = None
                for attempt in (1, 2):
                    if box:
                        clip = {"x": max(box["x"], 0), "y": max(box["y"], 0),
                                "width": min(box["w"], 960 - max(box["x"], 0)),
                                "height": min(box["h"], 700 - max(box["y"], 0))}
                        page.screenshot(path=str(shot), clip=clip)
                    else:
                        page.screenshot(path=str(shot))
                    cand = Image.open(shot).convert("RGB")
                    sd = max(ImageStat.Stat(cand).stddev)
                    if sd >= MIN_STD:
                        im = cand
                        break
                    if attempt == 1:
                        page.wait_for_timeout(2500)
                if im is None:
                    kept.append(slug)
                    print("flat (stddev %.1f, canvas %s), kept old cover:"
                          % (sd, "yes" if box else "no"), slug)
                    continue
                w, h = im.size
                side = min(w, h)
                im = im.crop(((w - side) // 2, (h - side) // 2,
                              (w + side) // 2, (h + side) // 2))
                out = ROOT / "play" / "covers" / (slug + ".jpg")
                im.resize((SIDE, SIDE), Image.LANCZOS).save(
                    out, "JPEG", quality=88, optimize=True, progressive=True)
                ok.append(slug)
                print("ok:", slug, "%dx%d" % (w, h), "canvas" if box else "page",
                      out.stat().st_size, "bytes")
            except Exception as e:
                kept.append(slug)
                print("error, kept old cover:", slug, type(e).__name__, str(e)[:60])
        b.close()
finally:
    srv.terminate()
print("written:", len(ok), "kept:", len(kept))
if kept:
    print("kept:", ",".join(kept))
