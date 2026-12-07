#!/usr/bin/env python3
"""Wire batch 24 into the builders, the catalog and the game list.

Idempotent: running it twice changes nothing. It adds the import and apply()
call to build_all.py, adds the five new genres to the catalog, and registers
all seven games in play/games.json.
"""
import json
import pathlib

ROOT = pathlib.Path('.')

NEW_CATS = [
    ('trivia', 'Trivia & quiz', '#f0c26a'),
    ('tower', 'Tower defence', '#8ef0c0'),
    ('territory', 'Territory', '#4ef0c0'),
    ('merge', 'Merge', '#ffdd7a'),
    ('runner', 'Runners', '#ffb35e'),
    ('tycoon', 'Tycoons', '#ff9ad0'),
]


def patch_build_all():
    p = ROOT / 'arcade_games' / 'build_all.py'
    s = p.read_text(encoding='utf-8')
    if 'import batch24  # noqa: E402' not in s:
        s = s.replace('import batch21  # noqa: E402',
                      'import batch21  # noqa: E402\nimport batch24  # noqa: E402')
    if 'batch24.apply(build)' not in s:
        s = s.replace('batch21.apply(build)', 'batch21.apply(build)\nbatch24.apply(build)')
    p.write_text(s, encoding='utf-8')
    print('build_all.py wired')


def patch_catalog():
    p = ROOT / 'tools' / 'build_catalog.py'
    s = p.read_text(encoding='utf-8')
    if '"trivia"' not in s:
        cats = ''.join('        ("%s", "%s"),\n' % (k, label) for k, label, _ in NEW_CATS)
        s = s.replace('        ("sports", "Sports"),', cats + '        ("sports", "Sports"),')
    if '"tycoon": "#ff9ad0"' not in s:
        colors = ''.join('          "%s": "%s",\n' % (k, c) for k, _, c in NEW_CATS)
        s = s.replace('          "sports": "#ffd166",', colors + '          "sports": "#ffd166",')
    p.write_text(s, encoding='utf-8')
    print('catalog genres added')


ROWS = [
    {
        'title': 'Trivault', 'slug': 'trivault', 'url': '/play/trivault/',
        'license': 'MD Nexa', 'license_full': 'Our own code', 'repo': '',
        'author': 'MD Nexa', 'category': 'trivia', 'score': 4.9,
        'blurb': ('A daily trivia run: five questions, the same five for everyone, twenty seconds '
                  'each and a result you can paste into a group chat.'),
        'own': True,
    },
    {
        'title': 'Foundry', 'slug': 'foundry', 'url': '/play/foundry/',
        'license': 'MD Nexa', 'license_full': 'Our own code', 'repo': '',
        'author': 'MD Nexa', 'category': 'idle', 'score': 4.7,
        'blurb': ('An idle game with eight machines, a tap upgrade and ore that keeps arriving '
                  'while the page is closed.'),
        'own': True,
    },
    {
        'title': 'Rampart', 'slug': 'rampart', 'url': '/play/rampart/',
        'license': 'MD Nexa', 'license_full': 'Our own code', 'repo': '',
        'author': 'MD Nexa', 'category': 'tower', 'score': 4.8,
        'blurb': ('Tower defence on one fixed road: twelve waves, three towers, two upgrades each '
                  'and a boss with four thousand hit points.'),
        'own': True,
    },
    {
        'title': 'Inklands', 'slug': 'inklands', 'url': '/play/inklands/',
        'license': 'MD Nexa', 'license_full': 'Our own code', 'repo': '',
        'author': 'MD Nexa', 'category': 'territory', 'score': 4.8,
        'blurb': ('Claim the map against three bots: close a loop of ink and the ground inside it '
                  'is yours, but any line you touch bursts you.'),
        'own': True,
    },
    {
        'title': 'Doubloon', 'slug': 'doubloon', 'url': '/play/doubloon/',
        'license': 'MD Nexa', 'license_full': 'Our own code', 'repo': '',
        'author': 'MD Nexa', 'category': 'merge', 'score': 4.7,
        'blurb': ('A merge puzzle with twelve ranks of coin, a board that fills as you climb and a '
                  'multiplier for merging fast.'),
        'own': True,
    },
    {
        'title': 'Riftjump', 'slug': 'riftjump', 'url': '/play/riftjump/',
        'license': 'MD Nexa', 'license_full': 'Our own code', 'repo': '',
        'author': 'MD Nexa', 'category': 'runner', 'score': 4.7,
        'blurb': ('A one-button runner: hold for a higher jump, tap again in the air, and clear '
                  'broken islands while the speed climbs.'),
        'own': True,
    },
    {
        'title': 'Kiosk', 'slug': 'kiosk', 'url': '/play/kiosk/',
        'license': 'MD Nexa', 'license_full': 'Our own code', 'repo': '',
        'author': 'MD Nexa', 'category': 'tycoon', 'score': 4.7,
        'blurb': ('A three-minute shop tycoon: serve the queue before it loses patience, then spend '
                  'the tips on tills, a menu, a barista and a sign.'),
        'own': True,
    },
]


def patch_catalog_rows():
    p = ROOT / 'play' / 'games.json'
    rows = json.loads(p.read_text(encoding='utf-8'))
    for row in ROWS:
        for i, g in enumerate(rows):
            if g.get('slug') == row['slug']:
                rows[i] = row
                break
        else:
            rows.append(row)
    p.write_text(json.dumps(rows, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print('catalog rows:', len(rows))


if __name__ == '__main__':
    patch_build_all()
    patch_catalog()
    patch_catalog_rows()
