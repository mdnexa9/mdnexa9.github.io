#!/usr/bin/env python3
"""Covers for batch 7: one 480x480 crop of each game actually being played.

The games are served from the repository itself, opened in headless Chromium at
the size they were written for, clicked once so the document has focus, started
with the keys that get them past their title screen, given a few seconds to
draw, and photographed. The middle square of the shot becomes the cover in
play/covers/<slug>.jpg. A frame that came out nearly flat or nearly black is
skipped or lifted, because a blank card in the index tells nobody anything.

Run after .github/import-batch7.py, from the repository root.
"""
import pathlib
import subprocess
import sys
import time

PLAY = pathlib.Path('.').resolve() / 'play'
SHOTS = pathlib.Path('/tmp/batch7/shots')
PORT = 8099

GAMES = ['outrun-racer', 'astray', 'block-out', 'voxelcraft', 'dino-run',
         'delta-strike', 'gauntlet', 'tower-climb', 'snakes', 'blockrain']

# the key that starts each game, held down for a moment: without this most of
# them photograph a title screen
START = {
    'outrun-racer': 'ArrowUp',
    'astray': 'w',
    'dino-run': 'Space',
    'delta-strike': 'Space',
    'gauntlet': '1',
    'snakes': 'Enter',
}

# games drawn for a wider canvas than the rest
WIDE = {'outrun-racer'}


def main():
    from playwright.sync_api import sync_playwright

    SHOTS.mkdir(parents=True, exist_ok=True)
    server = subprocess.Popen(
        [sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
        cwd=str(PLAY), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(2)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(args=[
                '--use-gl=angle', '--use-angle=swiftshader',
                '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
            for slug in GAMES:
                size = ({'width': 1024, 'height': 768} if slug in WIDE
                        else {'width': 900, 'height': 700})
                page = browser.new_page(viewport=size)
                try:
                    page.goto('http://127.0.0.1:%d/%s/game/index.html' % (PORT, slug),
                              wait_until='load', timeout=45000)
                    page.wait_for_timeout(2500)
                    # the click gives the document focus and, in Astray, the
                    # pointer lock the game wants before it will turn
                    page.mouse.click(size['width'] // 2, size['height'] // 2)
                    page.wait_for_timeout(600)
                    key = START.get(slug)
                    if key:
                        page.keyboard.down(key)
                        page.wait_for_timeout(2200)
                        page.keyboard.up(key)
                    page.wait_for_timeout(3200)
                    page.screenshot(path=str(SHOTS / (slug + '.png')))
                    print('shot:', slug, flush=True)
                except Exception as exc:  # a shot is nice to have, not a reason to fail
                    print('shot failed for %s: %s' % (slug, exc), flush=True)
                finally:
                    page.close()
            browser.close()
    finally:
        server.terminate()

    from PIL import Image, ImageEnhance, ImageStat
    for slug in GAMES:
        src = SHOTS / (slug + '.png')
        if not src.exists():
            continue
        im = Image.open(src).convert('RGB')
        w, h = im.size
        side = min(w, h)
        left = (w - side) // 2
        top = max(0, (h - side) // 3)
        crop = im.crop((left, top, left + side, top + side))
        stats = ImageStat.Stat(crop)
        # a nearly single-colour frame means the game had not started drawing:
        # keep whatever cover is already on the site instead of replacing it
        if max(stats.stddev) < 6:
            print('cover kept (flat frame):', slug, flush=True)
            continue
        if ImageStat.Stat(crop.convert('L')).mean[0] < 50:
            # a night-time or unlit frame: lift it so the card is not a black square
            crop = ImageEnhance.Brightness(crop).enhance(2.8)
            crop = ImageEnhance.Contrast(crop).enhance(1.15)
        crop.resize((480, 480), Image.LANCZOS).save(
            PLAY / 'covers' / (slug + '.jpg'), quality=86, optimize=True)
        print('cover:', slug, flush=True)


if __name__ == '__main__':
    main()
