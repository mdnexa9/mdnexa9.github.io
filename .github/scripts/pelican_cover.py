#!/usr/bin/env python3
"""Capture a real in-game cover for Pelican Coast Ride.

The generic cover job screenshots the play page before the game starts, so for
a game with a menu the card ended up showing a clipped menu panel. This one
starts a run inside the stage frame, hides the game's own HUD for one frame,
and crops a square out of the scene — so the cover on the arcade card and the
hero image on the game page are the world itself.

Run in GitHub Actions (see .github/workflows/pelican-cover.yml).
"""
import io
import pathlib

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "play" / "covers" / "pelican-ride.jpg"
URL = "https://mdnexa.online/play/pelican-ride/play/?cover=1"
ARGS = [
    "--use-gl=angle",
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
    "--autoplay-policy=no-user-gesture-required",
    "--disable-dev-shm-usage",
    "--mute-audio",
]


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.launch(args=ARGS)
        page = browser.new_page(viewport={"width": 1280, "height": 760}, device_scale_factor=2)
        page.goto(URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(3000)
        frame = page.frame_locator(".pstage iframe")
        frame.locator("#btn-start").click()
        page.wait_for_timeout(4500)
        # A cover is the world, not the HUD: hide the game's sticker overlays for
        # this one frame so the card shows the coast and the pelican cleanly.
        inner = page.query_selector(".pstage iframe").content_frame()
        inner.evaluate(
            "() => { const s = document.createElement('style');"
            " s.textContent = '#hud,#touch,#rotate-hint{display:none!important}';"
            " document.head.appendChild(s); }"
        )
        page.wait_for_timeout(900)
        shot = page.locator(".pstage").screenshot()
        browser.close()

    im = Image.open(io.BytesIO(shot)).convert("RGB")
    side = min(im.size)
    # Keep the pelican and the road in frame: the rider sits left of centre.
    left = int((im.width - side) * 0.28)
    top = int((im.height - side) * 0.5)
    im = im.crop((left, top, left + side, top + side)).resize((480, 480), Image.LANCZOS)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=88, optimize=True, progressive=True)
    print("wrote", OUT, OUT.stat().st_size, "bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
