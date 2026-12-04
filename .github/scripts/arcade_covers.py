#!/usr/bin/env python3
"""Capture one real screenshot per arcade game and store it in play/covers/.

Runs inside GitHub Actions (see .github/workflows/arcade-covers.yml): it reads
play/games.json, opens each author's page in headless Chromium, waits for the
game to draw, and saves a square 480x480 JPEG under play/covers/<slug>.jpg so
the arcade never has to hotlink an image from another site.

Idempotent: an existing cover bigger than 4 kB is skipped, so a re-run only
fills in what is missing or failed last time.

Why some pages used to fail silently: a WebGL game or a start screen shows a
flat frame for the first seconds, so the old single screenshot was either
blank or a menu. Now every page is nudged (start button, click, Space/Enter)
and sampled four times; the frame with the most visual detail wins, and a
flat frame is treated as a failure instead of being saved.
"""
import json, pathlib, sys, time

from PIL import Image, ImageStat
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[2]
GAMES = json.loads((ROOT / "play" / "games.json").read_text())
OUT = ROOT / "play" / "covers"
OUT.mkdir(parents=True, exist_ok=True)
SITE = "https://mdnexa.online"

LAUNCH_ARGS = [
    "--use-gl=angle",
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
    "--autoplay-policy=no-user-gesture-required",
    "--disable-dev-shm-usage",
    "--mute-audio",
]

START_HINTS = ("start", "play", "tap to", "click to", "begin", "launch")


def crop_square(src: pathlib.Path, dst: pathlib.Path, size: int = 480) -> None:
    with Image.open(src) as im:
        im = im.convert("RGB")
        w, h = im.size
        side = min(w, h)
        im = im.crop(((w - side) // 2, (h - side) // 2, (w + side) // 2, (h + side) // 2))
        im = im.resize((size, size), Image.LANCZOS)
        im.save(dst, "JPEG", quality=78, optimize=True, progressive=True)


def interest(path: pathlib.Path) -> float:
    """How much is actually drawn: a blank or flat frame scores near zero."""
    with Image.open(path) as im:
        grey = im.convert("L").resize((192, 192))
        return float(ImageStat.Stat(grey).stddev[0])


def nudge(page) -> None:
    """Get past a start screen: try a labelled button, then click, then keys."""
    for label in START_HINTS:
        try:
            el = page.get_by_text(label, exact=False).first
            if el.is_visible(timeout=700):
                el.click(timeout=1500)
                page.wait_for_timeout(1200)
                return
        except Exception:
            continue
    try:
        page.mouse.click(640, 400)
        page.wait_for_timeout(800)
    except Exception:
        pass
    for key in ("Space", "Enter"):
        try:
            page.keyboard.press(key)
            page.wait_for_timeout(500)
        except Exception:
            pass


def attempt(ctx, url: str, dst: pathlib.Path, patient: bool) -> bool:
    page = ctx.new_page()
    page.set_default_timeout(25000)
    tmp = dst.with_suffix(".raw.png")
    best, best_score = None, 0.0
    try:
        page.goto(url, wait_until="load" if patient else "domcontentloaded",
                  timeout=60000 if patient else 40000)
        page.wait_for_timeout(3000)
        nudge(page)
        for wait in (3000, 5000, 7000, 9000):
            page.wait_for_timeout(wait)
            page.screenshot(path=str(tmp))
            score = interest(tmp)
            if score > best_score + 0.5:
                best_score, best = score, tmp.read_bytes()
            if best_score >= 18:
                break
        if not best or best_score < 6.0:
            return False
        tmp.write_bytes(best)
        crop_square(tmp, dst)
        return dst.exists() and dst.stat().st_size > 4000
    except Exception:
        return False
    finally:
        try:
            page.close()
        except Exception:
            pass
        tmp.unlink(missing_ok=True)


def main() -> int:
    todo = []
    for g in GAMES:
        dst = OUT / (g["slug"] + ".jpg")
        if dst.exists() and dst.stat().st_size > 4000:
            continue
        url = g["url"]
        if url.startswith("/"):
            url = SITE + url
        todo.append((g["slug"], url, dst))
    print("to capture:", len(todo))
    if not todo:
        return 0

    ok, failed = [], []
    with sync_playwright() as p:
        browser = p.chromium.launch(args=LAUNCH_ARGS)
        ctx = browser.new_context(viewport={"width": 1280, "height": 800}, device_scale_factor=1,
                                  user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                                             "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
        for i, (slug, url, dst) in enumerate(todo, 1):
            t0 = time.time()
            if attempt(ctx, url, dst, patient=False) or attempt(ctx, url, dst, patient=True):
                ok.append(slug)
                print("%3d/%d ok   %-34s %5.1fs %6dB" % (i, len(todo), slug, time.time() - t0, dst.stat().st_size))
            else:
                failed.append(slug)
                print("%3d/%d FAIL %s" % (i, len(todo), slug))
        browser.close()

    (OUT / "manifest.json").write_text(json.dumps(
        {"captured": ok, "failed": failed, "total": len(GAMES)}, indent=1), encoding="utf-8")
    print("captured %d, failed %d" % (len(ok), len(failed)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
