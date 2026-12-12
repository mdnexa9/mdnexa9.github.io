#!/usr/bin/env python3
"""The genre chip row cost 270px above the first game on a phone."""
import os, pathlib, subprocess, sys

ROOT = pathlib.Path(os.environ.get("REPO_ROOT") or pathlib.Path(__file__).resolve().parents[2])
p = ROOT / "tools/build_arabic.py"
s = open(p, encoding="utf-8", newline="").read()
E = "\r\n" if "\r\n" in s else "\n"
old = "@media(max-width:620px){" + E
assert s.count(old) == 1, "mobile block"
s = s.replace(old, "/* the genre row is a second menu: hide it on a phone */" + E
              + "@media(max-width:900px){.gl{display:none}}" + E + old)
open(p, "w", encoding="utf-8", newline="").write(s)
print("patched tools/build_arabic.py")
subprocess.run([sys.executable, "build_arabic.py"], cwd=str(ROOT / "tools"), check=True)
