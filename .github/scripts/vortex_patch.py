#tuning pass four: expose the steering target to the checks
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
PATH = ROOT / "play" / "neon-vortex" / "game" / "game.js"

REPLACEMENTS = [
    ("  state, score: Math.round(dist), shields, combo, speed: Math.round(speed),\n"
     "  angle: +shipAngle.toFixed(3), gates: gates.filter((g) => g.live).length,",
     "  state, score: Math.round(dist), shields, combo, speed: Math.round(speed),\n"
     "  angle: +shipAngle.toFixed(3), target: +targetAngle.toFixed(3),\n"
     "  gates: gates.filter((g) => g.live).length,"),
]

src = PATH.read_text()
out = src
for old, new in REPLACEMENTS:
    if old in out:
        out = out.replace(old, new, 1)
if out == src:
    print("nothing to patch")
else:
    PATH.write_text(out)
    print("patched the game file")
