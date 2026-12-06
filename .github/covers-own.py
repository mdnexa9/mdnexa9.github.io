#!/usr/bin/env python3
"""Fill in the covers the arcade was missing for ten of our own games.

Each game is opened from the repository under headless Chromium, given a moment
to draw, nudged once (a key press and a click, which between them start every
menu these games have), photographed, and the middle square of the shot is saved
as play/covers/<slug>.jpg at 480x480.
"""
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path('.').resolve()
PLAY = ROOT / 'play'
SHOTS = pathlib.Path('/tmp/owncovers')
PORT = 8101

# slug -> (viewport, seconds to wait after the nudge)
GAMES = {
    'luminous-lake': ({'width': 1000, 'height': 750}, 7),
    'outrun-racer': ({'width': 1000, 'height': 750}, 6),
    'block-out': ({'width': 900, 'height': 750}, 5),
    'voxelcraft': ({'width': 1000, 'height': 750}, 8),
    'dino-run': ({'width': 1000, 'height': 700}, 6),
    'delta-strike': ({'width': 1000, 'height': 750}, 7),
    'gauntlet': ({'width': 1000, 'height': 750}, 7),
    'tower-climb': ({'width': 900, 'height': 750}, 6),
    'snakes': ({'width': 900, 'height': 750}, 5),
    'blockrain': ({'width': 900, 'height': 750}, 5),
}


def nudge(page, vp):
    cx, cy = vp['width'] // 2, vp['height'] // 2
    for key in ('Enter', 'Space'):
        try:
            page.keyboard.press(key)
            page.wait_for_timeout(500)
        except Exception:
            pass
    for _ in range(2):
        try:
            page.mouse.click(cx, cy)
            page.wait_for_timeout(600)
        except Exception:
            pass


def main():
    from playwright.sync_api import sync_playwright
    from PIL import Image

    SHOTS.mkdir(parents=True, exist_ok=True)
    (PLAY / 'covers').mkdir(parents=True, exist_ok=True)
    server = subprocess.Popen(
        [sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'],
        cwd=str(PLAY), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(2)
    made, failed = [], []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(args=[
                '--use-gl=angle', '--use-angle=swiftshader',
                '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'])
            for slug, (vp, wait) in GAMES.items():
                page = browser.new_page(viewport=vp)
                shot = SHOTS / (slug + '.png')
                try:
                    try:
                        page.goto('http://127.0.0.1:%d/%s/game/index.html' % (PORT, slug),
                                  wait_until='domcontentloaded', timeout=45000)
                    except Exception as exc:
                        print('goto %s: %s' % (slug, exc), flush=True)
                    page.wait_for_timeout(5000)
                    nudge(page, vp)
                    page.wait_for_timeout(wait * 1000)
                    page.screenshot(path=str(shot))
                    print('shot:', slug, flush=True)
                except Exception as exc:
                    print('failed %s: %s' % (slug, exc), flush=True)
                    failed.append(slug)
                    continue
                finally:
                    try:
                        page.close()
                    except Exception:
                        pass
                try:
                    im = Image.open(shot).convert('RGB')
                    side = min(im.size)
                    left = (im.width - side) // 2
                    top = (im.height - side) // 3
                    im = im.crop((left, top, left + side, top + side)).resize((480, 480), Image.LANCZOS)
                    im.save(PLAY / 'covers' / (slug + '.jpg'), 'JPEG', quality=82, optimize=True)
                    made.append(slug)
                except Exception as exc:
                    print('crop %s: %s' % (slug, exc), flush=True)
                    failed.append(slug)
            browser.close()
    finally:
        server.terminate()
    print('made:', len(made), 'failed:', len(failed), failed, flush=True)
    if not made:
        sys.exit(1)


if __name__ == '__main__':
    main()
