#!/usr/bin/env python3
"""Neon Vortex: stop the game freezing on the first wall or orb.

The speed-streak update block had ended up inside burst(), which is called when
a wall is hit or an orb is caught. burst() has no `dt` in scope, so the first
collision threw a ReferenceError inside the animation frame, the loop stopped
and the game froze — steering, gates and the canvas all stopped with it.

This moves that block back into update(), where dt and the frame rate live, and
caps the pixel ratio at 1.5 so a high-density phone screen does not pay for
four times the pixels of the same canvas.

Idempotent: it checks for the stray block and for the cap before touching
anything, so re-running it is a no-op.
"""
import pathlib
import re
import sys

P = pathlib.Path(__file__).resolve().parent.parent.parent / "play" / "neon-vortex" / "game" / "game.js"

STREAK = """  // speed streaks: short dashes racing towards the camera
  {
    const arr = streakGeo.attributes.position.array;
    const rate = (state === 'playing' ? speed : 24) * dt * 1.5;
    for (const st of streaks) {
      st.z += rate;
      if (st.z > 9) { st.z -= 230; st.a = Math.random() * TAU; st.len = 2 + Math.random() * 6; }
      const sx = Math.sin(st.a) * (R - 1.1), sy = Math.cos(st.a) * (R - 1.1);
      const k = st.i * 6;
      arr[k] = sx; arr[k + 1] = sy; arr[k + 2] = st.z;
      arr[k + 3] = sx; arr[k + 4] = sy; arr[k + 5] = st.z - st.len;
    }
    streakGeo.attributes.position.needsUpdate = true;
  }

"""


def main():
    s = P.read_text(encoding="utf-8")
    before = s

    # 1. take the stray block out of burst()
    s = re.sub(
        r"(function burst\(x, y, z, color, size = 1\.6, count = 4\) \{\n  let used = 0;\n)"
        r"  // speed streaks\n.*?\n  \}\n\n(  for \(const b of bursts\) \{)",
        r"\1\2",
        s,
        count=1,
        flags=re.S,
    )

    # 2. put it back in update(), just before the ring drift
    anchor = "  // rings always drift, so the menu has life too\n"
    if anchor in s and "speed streaks: short dashes" not in s:
        s = s.replace(anchor, STREAK + anchor, 1)

    # 3. keep the frame budget on high-density screens
    s = s.replace(
        "renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));",
        "// A big phone screen at 2x is four times the pixels of the same canvas at 1x,\n"
        "// and this scene is mostly overdraw; 1.5 keeps it sharp and keeps the frame\n"
        "// budget free for the game itself.\n"
        "renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));",
        1,
    )

    if s == before:
        print("nothing to change")
        return

    if s.count("streakGeo.attributes.position.array") != 1:
        sys.exit("streak block count is wrong after the patch")
    burst = s[s.index("function burst("):s.index("/* ------------------------------------------------------------------- audio */")]
    if "dt" in burst:
        sys.exit("burst() still references dt")

    P.write_text(s, encoding="utf-8")
    print("patched", P, len(before), "->", len(s))


if __name__ == "__main__":
    main()
