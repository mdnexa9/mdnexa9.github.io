#tuning pass three for play/neon-vortex/game/game.js
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
PATH = ROOT / "play" / "neon-vortex" / "game" / "game.js"

VANISH = (
    "// The vanishing point gets a faint glow so the far end of the tube is not a\n"
    "// hard little hole in the middle of the screen.\n"
    "{\n"
    "  const far = new THREE.Sprite(new THREE.SpriteMaterial({\n"
    "    map: glowTex, color: 0x2bb7ff, transparent: true, opacity: 0.32,\n"
    "    blending: THREE.AdditiveBlending, depthWrite: false,\n"
    "  }));\n"
    "  far.scale.set(46, 46, 1);\n"
    "  far.position.z = -150;\n"
    "  scene.add(far);\n"
    "}\n\n"
    "/* ----------------------------------------------------------------- streaks */"
)

REPLACEMENTS = [
    ("let shipAngle = 0, targetAngle = 0;", "let shipAngle = Math.PI, targetAngle = Math.PI;"),
    ("  shipAngle = 0; targetAngle = 0;", "  shipAngle = Math.PI; targetAngle = Math.PI;"),
    ("  glow.scale.set(3.2, 3.2, 1);", "  glow.scale.set(2.1, 2.1, 1);"),
    ("    new THREE.MeshBasicMaterial({ color: COL.ship })", "    new THREE.MeshBasicMaterial({ color: 0xe8ffff })"),
    ("      new THREE.MeshBasicMaterial({ color: 0x2bb7ff, transparent: true, opacity: 0.85 })",
     "      new THREE.MeshBasicMaterial({ color: 0x8ff6ff, transparent: true, opacity: 0.95 })"),
    ("/* ----------------------------------------------------------------- streaks */", VANISH),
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
