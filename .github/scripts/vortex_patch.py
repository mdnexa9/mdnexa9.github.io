#!/usr/bin/env python3
"""Tuning pass for play/neon-vortex/game/game.js, applied in place.

Kept as a script so the shipped game file can be adjusted from a workflow
without re-sending twenty kilobytes of source. Every replacement is idempotent:
an already-patched file is left alone.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
PATH = ROOT / "play" / "neon-vortex" / "game" / "game.js"

REPLACEMENTS = [
    (
        "const R = 6;                      // tunnel radius\n"
        "const SHIP_R = 5.3;               // how far from the axis the ship rides",
        "const R = 6;                      // tunnel radius\n"
        "const SHIP_R = 5.15;              // how far from the axis the ship rides\n"
        "const CAM_Z = 5.4;                // camera distance down the tube",
    ),
    ("scene.fog = new THREE.Fog(COL.bg, 34, 150);", "scene.fog = new THREE.Fog(COL.bg, 24, 128);"),
    ("camera.position.set(0, 0, 7.6);", "camera.position.set(0, 0, CAM_Z);"),
    ("const RING_COUNT = 46;", "const RING_COUNT = 60;"),
    ("  m.position.z = 6 - i * 6;", "  m.position.z = 9 - i * 5;"),
    (
        "  for (let i = 0; i < RING_COUNT; i++) rings[i].position.z = 6 - i * 6;",
        "  for (let i = 0; i < RING_COUNT; i++) rings[i].position.z = 9 - i * 5;",
    ),
    ("    if (r.position.z > 10) r.position.z -= RING_COUNT * 6;",
     "    if (r.position.z > 10) r.position.z -= RING_COUNT * 5;"),
    (
        "// Twelve rails running down the tube",
        "// The tube body: a dark shell you are flying through. Without it the rings\n"
        "// read as circles in empty space; with it the gaps in the walls read as holes.\n"
        "{\n"
        "  const g = new THREE.CylinderGeometry(R * 1.002, R * 1.002, 320, LANES, 1, true);\n"
        "  g.rotateX(-Math.PI / 2);\n"
        "  const shell = new THREE.Mesh(g, new THREE.MeshBasicMaterial({\n"
        "    color: 0x081127, side: THREE.BackSide, transparent: true, opacity: 0.82, depthWrite: false,\n"
        "  }));\n"
        "  shell.position.z = -150;\n"
        "  shell.renderOrder = -1;\n"
        "  scene.add(shell);\n"
        "}\n\n"
        "// Twelve rails running down the tube",
    ),
    ("color: COL.rail, transparent: true, opacity: 0.65,",
     "color: 0x1d4f92, transparent: true, opacity: 0.9,"),
    ("    pts.push(new THREE.Vector3(x, y, 10), new THREE.Vector3(x, y, -190));",
     "    pts.push(new THREE.Vector3(x, y, 10), new THREE.Vector3(x, y, -230));"),
    ("const GATE_H = 1.6;", "const GATE_H = 2.4;"),
    (
        "  scene.add(g);\n"
        "  gates.push({ obj: g, sectors, blocked: new Uint8Array(LANES), z: 0, live: false });",
        "  // A thin rim across the whole ring marks the plane of the wall early on.\n"
        "  const rim = new THREE.Mesh(new THREE.TorusGeometry(R, 0.018, 3, LANES), new THREE.MeshBasicMaterial({\n"
        "    color: 0xff6fb5, transparent: true, opacity: 0.5, blending: THREE.AdditiveBlending, depthWrite: false,\n"
        "  }));\n"
        "  g.add(rim);\n"
        "  // A soft glow in the open gap: it tells the eye where to aim from far away.\n"
        "  const aim = new THREE.Sprite(new THREE.SpriteMaterial({\n"
        "    map: glowTex, color: 0x46f2c0, transparent: true, opacity: 0.75,\n"
        "    blending: THREE.AdditiveBlending, depthWrite: false,\n"
        "  }));\n"
        "  aim.scale.set(1.5, 1.5, 1);\n"
        "  g.add(aim);\n"
        "  scene.add(g);\n"
        "  gates.push({ obj: g, sectors, rim, aim, blocked: new Uint8Array(LANES), z: 0, live: false });",
    ),
    (
        "  for (let l = 0; l < LANES; l++) gate.sectors[l].visible = gate.blocked[l] === 1;\n"
        "  return gate;",
        "  for (let l = 0; l < LANES; l++) gate.sectors[l].visible = gate.blocked[l] === 1;\n"
        "  const open = freeLanes(gate.blocked);\n"
        "  if (open.length) {\n"
        "    // centre of the free run, so the aim glow sits in the hole and not at one edge\n"
        "    let first = open[0];\n"
        "    for (let i = 1; i < open.length; i++) {\n"
        "      if (open[i] !== (open[i - 1] + 1) % LANES) { first = open[i]; break; }\n"
        "    }\n"
        "    const mid = (first + (open.length - 1) / 2) * STEP;\n"
        "    gate.aim.position.set(Math.sin(mid) * SHIP_R, Math.cos(mid) * SHIP_R, 0);\n"
        "    gate.aim.visible = true;\n"
        "    gate.aim.scale.setScalar(1.2 + open.length * 0.18);\n"
        "  } else {\n"
        "    gate.aim.visible = false;\n"
        "  }\n"
        "  return gate;",
    ),
    ("  const sway = state === 'playing' ? 0.9 : 0.2;", "  const sway = state === 'playing' ? 0.7 : 0.15;"),
    ("  camera.position.z = 7.6;", "  camera.position.z = CAM_Z;"),
    ("  camera.lookAt(0, 0, -16);", "  camera.lookAt(0, 0, -14);"),
    ("  camera.fov = w / h < 1 ? 92 : 76;", "  camera.fov = w / h < 1 ? 98 : 82;"),
    ("const camera = new THREE.PerspectiveCamera(76, 1, 0.1, 260);",
     "const camera = new THREE.PerspectiveCamera(82, 1, 0.1, 300);"),
    ("  ship.scale.setScalar(state === 'playing' ? 1.25 : 1.4);",
     "  ship.scale.setScalar(state === 'playing' ? 1.35 : 1.5);"),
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
