#!/usr/bin/env python3
"""List Neon Vortex in the arcade index table, once.

The catalog keeps our own games in a table inside tools/build_catalog.py. This
script inserts the row for the new game and does nothing on a second run, so the
file can be patched from a workflow without shipping the whole catalog script.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
PATH = ROOT / "tools" / "build_catalog.py"
ROW = '''    ("Neon Vortex", "neon-vortex", "action", 4.8,
     "Our 3D tunnel runner: spin around the inside of a neon tube, thread the "
     "gaps, catch orbs and keep the speed climbing."),
'''


def main() -> int:
    src = PATH.read_text()
    if '"neon-vortex"' in src:
        print("already listed")
        return 0
    if "OWN = [\n" not in src:
        raise SystemExit("OWN table not found in tools/build_catalog.py")
    PATH.write_text(src.replace("OWN = [\n", "OWN = [\n" + ROW, 1))
    print("added the Neon Vortex row")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
