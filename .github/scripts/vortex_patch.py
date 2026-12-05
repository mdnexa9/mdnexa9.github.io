#copy fixes for the Neon Vortex module
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
MODULE = ROOT / "arcade_games" / "vortex3d.py"
GAME = ROOT / "play" / "neon-vortex" / "game" / "game.js"

MODULE_FIXES = [
    ("'The whole tunnel is drawn live: forty-six rings of light rush past, twelve rails run to the horizon '",
     "'The whole tunnel is drawn live: rings of light rush past, twelve rails run to the horizon '"),
    ("'and the walls are cut from the same tube you are riding, so a gap is always a real hole you can see '",
     "'and the walls are cut from the same tube you are riding, so a gap is always a hole in a wall you can '"),
    ("'before you commit to it. The ship rides the wall, not the floor — drag left or right to spin around '",
     "'see before you commit to it. The ship rides the wall, not the floor — drag left or right to spin '"),
    ("'the inside of the pipe, or tap a side of the screen to hop one lane and be precise about it. Every '",
     "'around the inside of the pipe, or tap a side of the screen to hop one lane and be precise about it. '"),
]


def patch(path: pathlib.Path, fixes) -> bool:
    src = path.read_text()
    out = src
    for old, new in fixes:
        if old in out:
            out = out.replace(old, new, 1)
    if out != src:
        path.write_text(out)
        return True
    return False


changed = [patch(MODULE, MODULE_FIXES) if MODULE.exists() else False]
print("patched", sum(1 for c in changed if c), "file(s)")
