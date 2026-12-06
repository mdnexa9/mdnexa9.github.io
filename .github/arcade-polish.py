#!/usr/bin/env python3
"""One-shot polish pass for the arcade, run by .github/workflows/arcade-polish.yml.

- retires the covers of the imported games that are no longer listed
- points the related-games strips that still named Pipeworks 3D / Cross Road at
  the pages that exist (hexapipes, neon-runner)
- stops Voxelcraft asking for a resourcepack.zip that was never vendored
- drops the three s.gif watermarks Snakes shipped without
- keeps a retired game's slug off the weekly board

Every step is idempotent: running it twice changes nothing the second time.
"""
import json
import pathlib

ROOT = pathlib.Path('.').resolve()
PLAY = ROOT / 'play'


def swap(path, pairs):
    p = ROOT / path
    if not p.exists():
        print('missing', path)
        return
    s = p.read_text(encoding='utf-8')
    out = s
    for a, b in pairs:
        out = out.replace(a, b)
    if out != s:
        p.write_text(out, encoding='utf-8')
        print('patched', path)


def main():
    swap('play/dino-run/index.html', [
        ('/play/covers/cross-road.jpg', '/play/covers/neon-runner.jpg'),
        ('href="/play/cross-road/"', 'href="/play/neon-runner/"'),
        ('<span>Cross Road</span>', '<span>Neon Runner</span>'),
        ('/play/covers/pipeworks.jpg', '/play/covers/hexapipes.jpg'),
        ('href="/play/pipeworks/"', 'href="/play/hexapipes/"'),
    ])
    for page in ('play/kilnheart/index.html', 'play/sky-isles/index.html',
                 'play/tiny-world/index.html'):
        swap(page, [
            ('/play/covers/pipeworks.jpg', '/play/covers/hexapipes.jpg'),
            ('href="/play/pipeworks/"', 'href="/play/hexapipes/"'),
        ])
    for mod in ('arcade_games/kilnheart.py', 'arcade_games/skyisles.py',
                'arcade_games/tinyworld.py'):
        swap(mod, [("('/play/pipeworks/', 'Pipeworks 3D')",
                    "('/play/hexapipes/', 'Pipeworks 3D')")])
    swap('arcade_games/batch7.py', [
        ("('/play/cross-road/', 'Cross Road')", "('/play/neon-runner/', 'Neon Runner')"),
    ])

    swap('play/voxelcraft/game/index.html', [
        ("    if (location.protocol.startsWith('http')) {\n"
         "      const packUrl = new URLSearchParams(location.search).get('pack') || 'resourcepack.zip';",
         "    const packParam = new URLSearchParams(location.search).get('pack');\n"
         "    if (location.protocol.startsWith('http') && packParam) {\n"
         "      const packUrl = packParam;"),
    ])
    swap('play/snakes/game/index.html', [
        ("    <img src='s.gif' class='watermark top'>\n", ''),
        ("    <img src='s.gif' class='watermark left'>\n", ''),
        ("    <img src='s.gif' class='watermark right'>\n", ''),
    ])

    # The weekly board may name a game that has since been retired; show the
    # game count without a stray slug rather than a raw id.
    swap('play/leaderboard/index.html', [
        ("var best=titles[p.bestSlug]||p.bestSlug||'';", "var best=titles[p.bestSlug]||'';"),
    ])

    # Retire every cover that no listed game uses.
    games = json.loads((PLAY / 'games.json').read_text(encoding='utf-8'))
    keep = {g['slug'] for g in games}
    removed = 0
    for f in sorted((PLAY / 'covers').glob('*.jpg')):
        if f.stem not in keep:
            f.unlink()
            removed += 1
    print('covers kept:', len(keep), 'removed:', removed)


if __name__ == '__main__':
    main()
