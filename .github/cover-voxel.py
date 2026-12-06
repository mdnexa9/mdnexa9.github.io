#!/usr/bin/env python3
"""Cover for Voxel Musou, on its own: the batch run did not get a shot.

The game opens on a title screen that wants a key press, and it keeps loading
assets after the document is up, so waiting for the "load" event never returns
under a software renderer. This waits for DOMContentLoaded instead, gives the
game its own time, presses through the title screen, and then takes the shot.

Run from the repository root.
"""
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path('.').resolve()
PLAY = ROOT / 'play'
SHOT = pathlib.Path('/tmp/voxel-cover.png')
PORT = 8099


def main():
    from playwright.sync_api import sync_playwright

    server = subprocess.Popen(
        [sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
        cwd=str(PLAY), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(2)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(args=[
                '--use-gl=angle', '--use-angle=swiftshader',
                '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
            page = browser.new_page(viewport={'width': 900, 'height': 700})
            try:
                page.goto('http://127.0.0.1:%d/voxel-musou/game/index.html' % PORT,
                          wait_until='domcontentloaded', timeout=60000)
            except Exception as exc:
                print('goto:', exc, flush=True)
            page.wait_for_timeout(20000)
            page.screenshot(path='/tmp/voxel-title.png')
            for _ in range(3):
                page.keyboard.press('Enter')
                page.wait_for_timeout(1200)
                page.keyboard.press('Space')
                page.wait_for_timeout(1200)
            page.mouse.click(450, 380)
            page.wait_for_timeout(20000)
            page.screenshot(path=str(SHOT))
            browser.close()
    finally:
        server.terminate()

    from PIL import Image
    im = Image.open(SHOT).convert('RGB')
    w, h = im.size
    side = min(w, h)
    left = (w - side) // 2
    top = max(0, (h - side) // 3)
    im.crop((left, top, left + side, top + side)).resize(
        (480, 480), Image.LANCZOS).save(
        PLAY / 'covers' / 'voxel-musou.jpg', quality=86, optimize=True)
    print('cover written', flush=True)


if __name__ == '__main__':
    main()
