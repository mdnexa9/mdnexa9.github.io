#ring count fix: the copy says forty-six rings, so keep the scene at forty-six
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
GAME = ROOT / "play" / "neon-vortex" / "game" / "game.js"

src = GAME.read_text()
out = src.replace("const RING_COUNT = 60;", "const RING_COUNT = 46;", 1)
if out == src:
    print("nothing to patch")
else:
    GAME.write_text(out)
    print("patched the game file")
