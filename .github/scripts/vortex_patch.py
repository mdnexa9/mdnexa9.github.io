#!/usr/bin/env python3
"""Second tuning pass for play/neon-vortex/game/game.js, applied in place.

Each replacement is idempotent: an already-patched file is left alone, so this
can be run more than once from the workflow safely.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
PATH = ROOT / "play" / "neon-vortex" / "game" / "game.js"

OLD_SHELL = (
    "  const shell = new THREE.Mesh(g, new THREE.MeshBasicMaterial({\n"
    "    color: 0x081127, side: THREE.BackSide, transparent: true, opacity: 0.82, depthWrite: false,\n"
    "  }));\n"
    "  shell.position.z = -150;\n"
    "  shell.renderOrder = -1;\n"
    "  scene.add(shell);\n"
    "}"
)

PANELS = (
    "  // Twelve long panels with a seam between them: the tube has a body now, and\n"
    "  // the seams are the lines your eye follows down the tunnel.\n"
    "  for (let l = 0; l < LANES; l++) {\n"
    "    const pg = new THREE.CylinderGeometry(R * 0.996, R * 0.996, 320, 2, 1, true, l * STEP, STEP * 0.9);\n"
    "    pg.rotateX(-Math.PI / 2);\n"
    "    const panel = new THREE.Mesh(pg, new THREE.MeshBasicMaterial({\n"
    "      color: l % 2 ? 0x0a1730 : 0x102a52, side: THREE.BackSide, transparent: true,\n"
    "      opacity: l % 2 ? 0.5 : 0.78, depthWrite: false,\n"
    "    }));\n"
    "    panel.position.z = -150;\n"
    "    panel.renderOrder = -1;\n"
    "    scene.add(panel);\n"
    "  }\n"
    "}"
)

STREAKS_DECL = (
    "/* ----------------------------------------------------------------- streaks */\n"
    "// Short dashes racing towards the camera: they are what actually sells speed.\n"
    "const STREAKS = 90;\n"
    "const streaks = [];\n"
    "let streakGeo = null;\n"
    "{\n"
    "  const g = new THREE.BufferGeometry();\n"
    "  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(STREAKS * 6), 3));\n"
    "  const lines = new THREE.LineSegments(g, new THREE.LineBasicMaterial({\n"
    "    color: 0x9fe9ff, transparent: true, opacity: 0.55,\n"
    "    blending: THREE.AdditiveBlending, depthWrite: false,\n"
    "  }));\n"
    "  lines.frustumCulled = false;\n"
    "  scene.add(lines);\n"
    "  streakGeo = g;\n"
    "  for (let i = 0; i < STREAKS; i++) {\n"
    "    streaks.push({ i, a: Math.random() * TAU, z: -Math.random() * 220, len: 2 + Math.random() * 6 });\n"
    "  }\n"
    "}\n\n"
    "/* -------------------------------------------------------------------- ship */"
)

STREAKS_LOOP = (
    "  // speed streaks\n"
    "  {\n"
    "    const arr = streakGeo.attributes.position.array;\n"
    "    const rate = (state === 'playing' ? speed : 24) * dt * 1.5;\n"
    "    for (const st of streaks) {\n"
    "      st.z += rate;\n"
    "      if (st.z > 9) { st.z -= 230; st.a = Math.random() * TAU; st.len = 2 + Math.random() * 6; }\n"
    "      const x = Math.sin(st.a) * (R - 1.1), y = Math.cos(st.a) * (R - 1.1);\n"
    "      const k = st.i * 6;\n"
    "      arr[k] = x; arr[k + 1] = y; arr[k + 2] = st.z;\n"
    "      arr[k + 3] = x; arr[k + 4] = y; arr[k + 5] = st.z - st.len;\n"
    "    }\n"
    "    streakGeo.attributes.position.needsUpdate = true;\n"
    "  }\n\n"
    "  for (const b of bursts) {"
)

REPLACEMENTS = [
    ("const CAM_Z = 5.4;", "const CAM_Z = 8.6;"),
    ("scene.fog = new THREE.Fog(COL.bg, 24, 128);", "scene.fog = new THREE.Fog(COL.bg, 30, 155);"),
    ("  ship.scale.setScalar(state === 'playing' ? 1.35 : 1.5);",
     "  ship.scale.setScalar(state === 'playing' ? 1.7 : 1.9);"),
    ("    r.material.opacity = 0.22 + d * 0.7;", "    r.material.opacity = 0.16 + d * 0.55;"),
    (OLD_SHELL, PANELS),
    ("/* -------------------------------------------------------------------- ship */", STREAKS_DECL),
    ("  for (const b of bursts) {", STREAKS_LOOP),
]


def main() -> int:
    src = PATH.read_text()
    out = src
    for old, new in REPLACEMENTS:
        if old in out:
            out = out.replace(old, new, 1)
    if out == src:
        print("nothing to patch")
        return 0
    PATH.write_text(out)
    print("patched the game file")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
