#!/usr/bin/env python3
"""Capture one real screenshot per arcade game and store it in play/covers/.

Runs inside GitHub Actions (see .github/workflows/arcade-covers.yml): it reads
play/games.json, opens each page in headless Chromium, waits for the game to
draw, and saves a square 480x480 JPEG under play/covers/<slug>.jpg so the
arcade never has to hotlink an image from another site.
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


def capture(page, url: str, dst: pathlib.Path, own: bool = False) -> None:
    tmp = dst.with_suffix(".raw.png")
    page.goto(url, wait_until="domcontentloaded", timeout=45000)
    if own and page.locator(".pstage, canvas, #board").count() == 0:
        # Pages deploys take a minute; give a fresh page a second chance.
        page.wait_for_timeout(20000)
        page.reload(wait_until="domcontentloaded", timeout=45000)
    page.wait_for_timeout(4000)
    # many games need one interaction before they animate
    try:
        page.mouse.click(640, 400)
        page.wait_for_timeout(900)
        page.keyboard.press("Space")
    except Exception:
        pass
    page.wait_for_timeout(2600)
    shot = False
    if own:
        # our play page: shoot the stage itself, so the cover is the game
        try:
            stage = page.locator(".pstage")
            stage.wait_for(state="visible", timeout=4000)
            page.wait_for_timeout(800)
            stage.screenshot(path=str(tmp))
            shot = True
        except Exception:
            shot = False
    if not shot:
        page.screenshot(path=str(tmp))
    crop_square(tmp, dst)
    tmp.unlink(missing_ok=True)


def main() -> int:
    todo = []
    for g in GAMES:
        dst = OUT / (g["slug"] + ".jpg")
        # Our own covers are retaken every run: the pages and the games change.
        if dst.exists() and dst.stat().st_size > 4000 and not g["own"]:
            continue
        url = g["url"]
        own = url.startswith("/")
        if own:
            # play/<slug>/ is the game page now; the game itself is one level down
            url = SITE + url.rstrip("/") + "/play/"
        todo.append((g["slug"], url, dst, own))
    todo.sort(key=lambda t: 0 if t[3] else 1)
    print("to capture:", len(todo))
    if not todo:
        return 0

    ok, failed = [], []
    with sync_playwright() as p:
        browser = p.chromium.launch(args=LAUNCH_ARGS)
        ctx = browser.new_context(viewport={"width": 1280, "height": 800}, device_scale_factor=1,
                                  user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                                             "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
        for i, (slug, url, dst, _own) in enumerate(todo, 1):
            page = ctx.new_page()
            page.set_default_timeout(12000)
            t0 = time.time()
            try:
                try:
                    capture(page, url, dst, _own)
                except Exception:
                    capture(page, url, dst, _own)
                if dst.exists() and dst.stat().st_size > 4000:
                    ok.append(slug)
                    print("%3d/%d ok   %-34s %5.1fs %6dB" % (i, len(todo), slug, time.time() - t0, dst.stat().st_size))
                else:
                    failed.append(slug)
                    print("%3d/%d small %s" % (i, len(todo), slug))
            except Exception as e:
                failed.append(slug)
                print("%3d/%d FAIL %-34s %s" % (i, len(todo), slug, str(e).splitlines()[0][:120]))
            finally:
                page.close()
        browser.close()

    (OUT / "manifest.json").write_text(json.dumps(
        {"captured": ok, "failed": failed, "total": len(GAMES)}, indent=1), encoding="utf-8")
    print("captured %d, failed %d" % (len(ok), len(failed)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
