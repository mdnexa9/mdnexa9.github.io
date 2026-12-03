#!/usr/bin/env python3
"""Capture one real screenshot per arcade game and store it in play/covers/.

Runs inside GitHub Actions (see .github/workflows/arcade-covers.yml): it reads
play/games.json, opens each author's page in headless Chromium, waits for the
game to draw, and saves a square 480x480 JPEG under play/covers/<slug>.jpg so
the arcade never has to hotlink an image from another site.

Idempotent: an existing cover bigger than 4 kB is skipped, so a re-run only
fills in what is missing or failed last time. Slow or blocked pages get a
second attempt with a longer budget before they are written off.
"""
import json, pathlib, sys, time

from PIL import Image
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


def crop_square(src: pathlib.Path, dst: pathlib.Path, size: int = 480) -> None:
    with Image.open(src) as im:
        im = im.convert("RGB")
        w, h = im.size
        side = min(w, h)
        im = im.crop(((w - side) // 2, (h - side) // 2, (w + side) // 2, (h + side) // 2))
        im = im.resize((size, size), Image.LANCZOS)
        im.save(dst, "JPEG", quality=78, optimize=True, progressive=True)


def attempt(ctx, url: str, dst: pathlib.Path, patient: bool) -> bool:
    page = ctx.new_page()
    page.set_default_timeout(30000)
    tmp = dst.with_suffix(".raw.png")
    try:
        page.goto(url, wait_until="load" if patient else "domcontentloaded", timeout=60000 if patient else 35000)
        page.wait_for_timeout(6000 if patient else 4000)
        try:
            page.mouse.click(640, 380)
            page.wait_for_timeout(900)
            page.keyboard.press("Space")
        except Exception:
            pass
        page.wait_for_timeout(4500 if patient else 3000)
        page.screenshot(path=str(tmp))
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
