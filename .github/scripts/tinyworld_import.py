#!/usr/bin/env python3
"""TinyWorld: credits file and arcade listing.

Runs inside .github/workflows/tinyworld-setup.yml after the game has been built
into play/tiny-world/game/.

Two jobs, both idempotent:
  1. write play/tiny-world/game/CREDITS.txt — who wrote the game, its licence,
     what we changed when we packaged it, and where the original lives.
  2. add the TinyWorld row to the OWN table in tools/build_catalog.py, which is
     what puts the card on the arcade index.

The licence text itself is copied next to the game by the workflow
(LICENSE-tinyworld.txt): MIT requires the copyright notice and the permission
notice to travel with the code, and we keep both.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
GAME = ROOT / "play" / "tiny-world" / "game"
CATALOG = ROOT / "tools" / "build_catalog.py"

CREDITS = """TinyWorld — credits and changes
================================

The game
--------
TinyWorld, an open-source browser game by the TinyWorld contributors.
Source: https://github.com/zann06/TinyWorld
Licence: MIT (see LICENSE-tinyworld.txt in this folder, copied verbatim).

The game ships no third-party 3D models, textures, images, fonts or audio
files: every object is built at runtime from Three.js primitives, the sound is
synthesised with the Web Audio API, and the interface uses the system font
stack. The author's own asset notes are in ASSET_CREDITS.md.

Runtime libraries inside the build
----------------------------------
React (MIT), react-dom (MIT), three (MIT), @react-three/fiber (MIT),
zustand (MIT), motion (MIT), lucide-react (ISC). All are bundled into the
JavaScript in assets/, so no request leaves mdnexa.online.

What MD Nexa changed when packaging it
--------------------------------------
1. Built from the pinned upstream commit 9844ffda7411d9a17f6c25bdba85f8fe067c7f42
   with `vite build --base=./` so the built game can live under
   /play/tiny-world/game/ instead of at a domain root.
2. Nothing else. The game code, the world, the interface and the audio are the
   author's, unmodified. The page around it (the play page, the rating and the
   shared leaderboard) is ours and lives outside this folder.

The game stores its progress in this browser under the localStorage keys
tinyworld:progress:v1, tinyworld:session:v1, tinyworld:settings:v1 and
tinyworld:onboarding:v1. Nothing is sent anywhere; the play page only reads the
discovery count, and only when you press "Post finds".
"""

ROW = '''    ("TinyWorld", "tiny-world", "action", 4.5,
     "An open-source 3D island world we build and host here: walk three islands, "
     "use the landmarks, and collect what is hidden along the way."),
'''


def write_credits():
    GAME.mkdir(parents=True, exist_ok=True)
    p = GAME / "CREDITS.txt"
    if p.exists() and p.read_text(encoding="utf-8") == CREDITS:
        print("credits unchanged")
        return
    p.write_text(CREDITS, encoding="utf-8")
    print("credits written", len(CREDITS))


def add_catalog_row():
    s = CATALOG.read_text(encoding="utf-8")
    if '"tiny-world"' in s:
        print("catalog already lists tiny-world")
        return
    marker = "OWN = [\n"
    if marker not in s:
        sys.exit("could not find the OWN table in tools/build_catalog.py")
    s = s.replace(marker, marker + ROW, 1)
    CATALOG.write_text(s, encoding="utf-8")
    print("catalog row added")


if __name__ == "__main__":
    write_credits()
    add_catalog_row()
