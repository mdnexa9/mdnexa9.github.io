#!/usr/bin/env python3
"""Wire batches 22 and 23 into the builders, the catalog and the game list.

Idempotent: running it twice changes nothing. It adds the two imports and
apply() calls to build_all.py, adds the match-3 genre to the catalog (cards
already exists), and registers both games in play/games.json.
"""
import json
import pathlib

ROOT = pathlib.Path('.')


def patch_build_all():
    p = ROOT / 'arcade_games' / 'build_all.py'
    s = p.read_text(encoding='utf-8')
    for name in ('batch22', 'batch23'):
        if ('import %s  # noqa: E402' % name) not in s:
            s = s.replace('import batch21  # noqa: E402',
                          'import batch21  # noqa: E402\nimport %s  # noqa: E402' % name)
        if ('%s.apply(build)' % name) not in s:
            s = s.replace('batch21.apply(build)',
                          'batch21.apply(build)\n%s.apply(build)' % name)
    p.write_text(s, encoding='utf-8')
    print('build_all.py wired')


def patch_catalog():
    p = ROOT / 'tools' / 'build_catalog.py'
    s = p.read_text(encoding='utf-8')
    if '"match3"' not in s:
        s = s.replace('("strategy", "Strategy & simulation"),',
                      '("strategy", "Strategy & simulation"),\n        ("match3", "Match-3"),')
        s = s.replace('"sports": "#ffd166"', '"match3": "#c2f56b",\n          "sports": "#ffd166"')
    p.write_text(s, encoding='utf-8')
    print('catalog genre added')


ROWS = [
    {
        'title': 'Vellum', 'slug': 'vellum', 'url': '/play/vellum/',
        'license': 'MD Nexa', 'license_full': 'Our own code', 'repo': '',
        'author': 'MD Nexa', 'category': 'cards', 'score': 4.8,
        'blurb': ('A deckbuilding card duel: nine fights against ink, three energy a turn, and '
                  'one new card after every win.'),
        'own': True,
    },
    {
        'title': 'Prismfall', 'slug': 'prismfall', 'url': '/play/prismfall/',
        'license': 'MD Nexa', 'license_full': 'Our own code', 'repo': '',
        'author': 'MD Nexa', 'category': 'match3', 'score': 4.8,
        'blurb': ('A match-3 game with real cascades: six levels, burst gems, prisms that clear a '
                  'colour, and a move limit that bites.'),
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
