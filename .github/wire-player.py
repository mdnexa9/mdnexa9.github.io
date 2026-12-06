#!/usr/bin/env python3
"""Load /play/player.js on every page that already loads /play/ratings.js.

That is the one-line wiring the new player client needs: the remembered name,
the "playing as" strip and the weekly helper all live in player.js, so the game
pages only need the extra deferred script. Idempotent.
"""
import pathlib

ROOT = pathlib.Path('.').resolve()
PLAY = ROOT / 'play'
TAG = '<script src="/play/player.js" defer></script>'


def main():
    changed = 0
    for page in sorted(PLAY.glob('**/index.html')):
        try:
            s = page.read_text(encoding='utf-8')
        except (UnicodeDecodeError, OSError):
            continue
        if 'ratings.js' not in s or 'player.js' in s:
            continue
        if '</body>' in s:
            s = s.replace('</body>', TAG + '\n</body>', 1)
        else:
            s = s + TAG + '\n'
        page.write_text(s, encoding='utf-8')
        changed += 1
    print('pages wired for player.js:', changed)


if __name__ == '__main__':
    main()
