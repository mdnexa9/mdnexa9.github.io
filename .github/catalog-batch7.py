#!/usr/bin/env python3
"""Record batch 7 in tools/build_catalog.py: ten owned games in, ten imported out.

Idempotent: if the rows are already in the file it changes nothing, so a re-run of
the workflow after a failed push does not duplicate them.
"""
import pathlib

PATH = pathlib.Path('tools/build_catalog.py')

OWN_ANCHOR = (
    '    ("Neon Bowling", "neon-bowling", "sports", 4.2,\n'
    '     "Drag up to set the angle and power, roll the ball into the pocket, and let the pins do the rest."),\n'
    ']'
)

REPLACED_ANCHOR = '    "atom-clicker", "blorb-clicker", "othello", "erugo", "555-gomoku",\n]'

ROWS = '''    ("Outrun Racer", "outrun-racer", "racing", 4.5,
     "An open-source 3D road racer we host here: hills, curves and traffic, with the fastest lap"
     " turned into points so the only thing worth beating is yourself."),
    ("Astray", "astray", "action", 4.5,
     "An open-source first-person hedge maze we host here: push a ball to the exit through corners"
     " that all look the same, with no map and no mercy."),
    ("Block Out", "block-out", "puzzle", 4.4,
     "An open-source 3D tetris we host here: polycubes into a 7x7x12 well, three axes of rotation,"
     " and layers that clear when you build them whole."),
    ("Voxelcraft", "voxelcraft", "strategy", 4.6,
     "An open-source voxel sandbox we host here: a world that generates as you walk, mining,"
     " crafting and a night that sends mobs after you."),
    ("Dino Run", "dino-run", "action", 4.5,
     "The Chrome offline dinosaur, hosted here as a full game: jump the cacti, duck the"
     " pterodactyls, and run until the desert wins."),
    ("Delta Strike", "delta-strike", "shooter", 4.4,
     "An open-source C64-style shoot-em-up we host here: alien formations that move as one body,"
     " three lives and a soundtrack doing the heavy lifting."),
    ("Gauntlet", "gauntlet", "rpg", 4.4,
     "An open-source dungeon crawler we host here: four classes, generators that spawn until you"
     " break them, keys, potions and food that runs out."),
    ("Tower Climb", "tower-climb", "platformer", 4.3,
     "An open-source platformer we host here where the tower turns as you climb, so the floor is"
     " never quite where you left it."),
    ("Snakes", "snakes", "action", 4.3,
     "An open-source arcade snake we host here: eat, grow, turn, and keep the tail off the walls"
     " and off itself."),
    ("Blockrain", "blockrain", "puzzle", 4.4,
     "An open-source Tetris we host here with a clean score panel and a speed curve: seven shapes,"
     " ten columns, and four rows at once worth the wait."),
'''

NEW_REPLACED = (
    '    # retired in batch 7: the GPL and AGPL cards the licence rule does not allow,\n'
    '    # plus one duplicate fifteen-puzzle card\n'
    '    "tessel", "abalassembly", "blastar", "kessler-cascade", "achtung-die-kurve",\n'
    '    "space-huggers", "clumsy-bird", "hypersomnia", "emoji-minesweeper", "fifteen-puzzle",\n'
    ']'
)


def main():
    text = PATH.read_text(encoding='utf-8')
    before = text
    if '"Outrun Racer"' not in text:
        if OWN_ANCHOR not in text:
            raise SystemExit('catalogue OWN anchor moved - update catalog-batch7.py')
        text = text.replace(OWN_ANCHOR, OWN_ANCHOR[:-1] + ROWS + ']')
    if '"tessel"' not in text:
        if REPLACED_ANCHOR not in text:
            raise SystemExit('catalogue REPLACED anchor moved - update catalog-batch7.py')
        text = text.replace(REPLACED_ANCHOR, NEW_REPLACED)
    if text != before:
        PATH.write_text(text, encoding='utf-8')
        print('catalogue updated')
    else:
        print('catalogue already up to date')


if __name__ == '__main__':
    main()
