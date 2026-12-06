#!/usr/bin/env python3
"""Add batch 8 to the arcade catalog: ten own rows, ten retired imports.

Editing a Python list from a shell heredoc inside a workflow broke the YAML last
time, so the edit lives in its own file that the workflow calls. It is
idempotent: running it twice changes nothing.

Run from the repository root:

    python3 .github/catalog-batch8.py
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CATALOG = ROOT / 'tools' / 'build_catalog.py'

ROWS = [
    ("Voxel Musou", "voxel-musou", "action", 4.6,
     "An open-source 3D voxel crowd battle we host here: one spear hero against "
     "three hundred soldiers, combos that build while you keep hitting, and a "
     "battlefield that keeps feeding you enemies."),
    ("Cube Range", "cube-range", "shooter", 4.5,
     "An open-source 3D first-person range we host here: capsule physics, a "
     "collision world you can climb and cubes you can pick up and throw."),
    ("Orb Island", "orb-island", "action", 4.4,
     "An open-source 3D island we host here: roll a ball over a hilly terrain, "
     "jump the ridges and collect the orbs, with real shadows, fog and a forest "
     "in one page."),
    ("Gem Shift", "gem-shift", "puzzle", 4.4,
     "An open-source match-3 we host here: swap neighbouring gems, line up three, "
     "and let the cascade carry the board into a chain you did not plan."),
    ("Paddle Duel", "paddle-duel", "sports", 4.4,
     "An open-source two-paddle arcade game we host here: one ball, a computer "
     "opponent with a real AI, two players on one keyboard and a demo you can watch."),
    ("Classic Pool", "classic-pool", "sports", 4.5,
     "An open-source eight-ball table we host here: real cue physics, spin you "
     "can put on the ball, and a computer opponent that clears a table if you "
     "leave it one."),
    ("Asteroid Field", "asteroid-field", "shooter", 4.4,
     "An open-source vector arcade game we host here: turn, thrust and fire at "
     "rocks that split into faster ones, with momentum that does not forgive a "
     "panic."),
    ("Crate Climber", "crate-climber", "platformer", 4.3,
     "A destructible-terrain platformer we host here: a generated level of crates "
     "and dirt you can smash, ladders to climb, and a route you make yourself."),
    ("Brick Storm", "brick-storm", "action", 4.4,
     "An open-source brick breaker we host here: a paddle that follows the mouse "
     "or a finger, a wall arranged to reward a plan, and particles on every hit."),
    ("Tap Tap Tap", "tap-tap-tap", "action", 4.3,
     "A one-finger reflex game we host here, built for a phone: hit the shapes as "
     "they appear, keep the pace, and do not chase a target you already missed."),
]

RETIRED = [
    ("cube-composer", "jewels-back", "15-puzzle", "pixel", "block-drop",
     "linjat", "metronomicon", "pelican-ride", "typer", "trivia"),
]


def row_code(title, slug, cat, score, blurb):
    return ('    ("%s", "%s", "%s", %s,\n     "%s"),\n'
            % (title, slug, cat, score, blurb))


def main():
    text = CATALOG.read_text(encoding='utf-8')
    if '"voxel-musou"' in text:
        print('catalog already has batch 8')
        return

    rows = ''.join(row_code(*r) for r in ROWS)
    marker = '\n]\n\n# Imported games an own build has replaced.'
    if marker not in text:
        raise SystemExit('could not find the end of the OWN table')
    text = text.replace(marker, '\n' + rows + ']\n\n# Imported games an own build has replaced.', 1)

    retired = RETIRED[0]
    tail = '    "space-huggers", "clumsy-bird", "hypersomnia", "emoji-minesweeper", "fifteen-puzzle",\n]'
    if tail not in text:
        raise SystemExit('could not find the end of the REPLACED list')
    block = ('    "space-huggers", "clumsy-bird", "hypersomnia", "emoji-minesweeper", "fifteen-puzzle",\n'
             '    # retired in batch 8: one imported card for every game we now host\n'
             '    ' + ', '.join('"%s"' % s for s in retired) + ',\n]')
    text = text.replace(tail, block, 1)

    CATALOG.write_text(text, encoding='utf-8')
    print('catalog: added %d games, retired %d cards' % (len(ROWS), len(retired)))


if __name__ == '__main__':
    main()
