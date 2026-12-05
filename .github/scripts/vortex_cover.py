#!/usr/bin/env python3
"""Capture a real in-game cover for Neon Vortex.

Starts a run inside the stage frame, waits for the tunnel, hides the HUD for one
frame and crops a square out of the middle of the stage, so the arcade card and
the hero image show the game itself.

Run in GitHub Actions (see .github/workflows/vortex-cover.yml).
"""
import io
import pathlib

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "play" / "covers" / "neon-vortex.jpg"
URL = "https://mdnexa.online/play/neon-vortex/play/?cover=1"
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
        page = browser.new_page(viewport={"width": 1280, "height": 800}, device_scale_factor=2)
        page.goto(URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(2500)
        frame = page.frame_locator(".pstage iframe")
        frame.locator("#btn-start").click()
        page.wait_for_timeout(5000)
        inner = page.query_selector(".pstage iframe").content_frame()
        # A cover is the tunnel, not the score cards.
        inner.evaluate(
            "() => { const s = document.createElement('style');"
            " s.textContent = '#hud{display:none!important}';"
            " document.head.appendChild(s); }"
        )
        page.wait_for_timeout(700)
        shot = page.locator(".pstage").screenshot()
        browser.close()

    im = Image.open(io.BytesIO(shot)).convert("RGB")
    side = min(im.size)
    left = int((im.width - side) * 0.5)
    top = int((im.height - side) * 0.5)
    im = im.crop((left, top, left + side, top + side)).resize((480, 480), Image.LANCZOS)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT, "JPEG", quality=88, optimize=True, progressive=True)
    print("wrote", OUT, OUT.stat().st_size, "bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
