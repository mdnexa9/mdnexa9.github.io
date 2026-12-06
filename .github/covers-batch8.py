#!/usr/bin/env python3
"""Covers for batch 8: one 480x480 crop of each game's own opening screen.

The games are served from the repository itself, opened in headless Chromium,
given a few seconds to draw, and photographed. The middle square of the shot
becomes the cover in play/covers/<slug>.jpg, so every card in the arcade index
shows the game rather than a letter tile.

Four of these ten open on a menu or a title screen and only start drawing the
game once somebody presses a key or clicks, so each game can be given a small
nudge before the shot. Tap Tap Tap is a portrait game and is shot at phone size.

Run after .github/import-batch8.py, from the repository root.
"""
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path('.').resolve()
PLAY = ROOT / 'play'
SHOTS = pathlib.Path('/tmp/batch8/shots')
PORT = 8099

# slug -> (nudge before the shot, viewport, seconds to wait)
GAMES = {
    'voxel-musou': ('key', {'width': 900, 'height': 700}, 9),
    'cube-range': ('click', {'width': 900, 'height': 700}, 8),
    'orb-island': (None, {'width': 900, 'height': 700}, 6),
    'gem-shift': ('click', {'width': 900, 'height': 700}, 4),
    'paddle-duel': ('key', {'width': 900, 'height': 700}, 4),
    'classic-pool': ('click', {'width': 900, 'height': 700}, 5),
    'asteroid-field': ('key', {'width': 900, 'height': 700}, 4),
    'crate-climber': ('click', {'width': 900, 'height': 700}, 5),
    'brick-storm': ('click', {'width': 900, 'height': 700}, 4),
    'tap-tap-tap': ('click', {'width': 420, 'height': 860}, 5),
}


def nudge(page, how):
    if how == 'key':
        page.keyboard.press('Enter')
        page.wait_for_timeout(600)
        page.keyboard.press('Space')
    elif how == 'click':
        page.mouse.click(450, 380)
        page.wait_for_timeout(500)
        page.mouse.click(450, 380)


def main():
    from playwright.sync_api import sync_playwright

    SHOTS.mkdir(parents=True, exist_ok=True)
    (PLAY / 'covers').mkdir(parents=True, exist_ok=True)
    server = subprocess.Popen(
        [sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
        cwd=str(PLAY), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(2)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(args=[
                '--use-gl=angle', '--use-angle=swiftshader',
                '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
            for slug, (how, viewport, wait) in GAMES.items():
                page = browser.new_page(viewport=viewport)
                try:
                    # DOMContentLoaded, not load: a few of these games keep fetching
                    # assets after the page is up, and "load" can take forever under
                    # a software renderer.
                    try:
                        page.goto('http://127.0.0.1:%d/%s/game/index.html' % (PORT, slug),
                                  wait_until='domcontentloaded', timeout=60000)
                    except Exception as exc:
                        print('goto %s: %s' % (slug, exc), flush=True)
                    page.wait_for_timeout(6000)
                    nudge(page, how)
                    page.wait_for_timeout(wait * 1000)
                    page.screenshot(path=str(SHOTS / (slug + '.png')))
                    print('shot:', slug, flush=True)
                except Exception as exc:  # a shot is nice to have, not a reason to fail
                    print('shot failed for %s: %s' % (slug, exc), flush=True)
                finally:
                    page.close()
            browser.close()
    finally:
        server.terminate()

    from PIL import Image
    for slug in GAMES:
        src = SHOTS / (slug + '.png')
        if not src.exists():
            continue
        im = Image.open(src).convert('RGB')
        w, h = im.size
        side = min(w, h)
        left = (w - side) // 2
        top = max(0, (h - side) // 3)
        im.crop((left, top, left + side, top + side)).resize(
            (480, 480), Image.LANCZOS).save(
            PLAY / 'covers' / (slug + '.jpg'), quality=86, optimize=True)
        print('cover:', slug, flush=True)


if __name__ == '__main__':
    main()
