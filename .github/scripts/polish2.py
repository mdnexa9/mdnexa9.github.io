#!/usr/bin/env python3
"""Quieter genre links, and the counters at the end of the games."""
import os, pathlib, subprocess, sys

ROOT = pathlib.Path(os.environ.get("REPO_ROOT") or pathlib.Path(__file__).resolve().parents[2])

CSS = """
.gl{font-size:11.5px;padding-top:6px;gap:10px;opacity:.72}
.gl a{border:0;background:none;padding:0;color:#9fb0ff}
.gl b{color:#6f7a96}
.stats{margin:26px 0 0;justify-content:center}
"""

p = ROOT / "tools/index_template.py"
s = open(p, encoding="utf-8", newline="").read()
E = "\r\n" if "\r\n" in s else "\n"
esc = CSS.replace("{", "{{").replace("}", "}}").replace("\n", E)
s = s.replace("</style>", esc + "</style>", 1)
open(p, "w", encoding="utf-8", newline="").write(s)

p = ROOT / "tools/build_catalog.py"
s = open(p, encoding="utf-8", newline="").read()
old = '    body_sections = sections[0] + "\\n\\n" + stats + "\\n\\n" + "\\n\\n".join(sections[1:])'
if s.count(old) == 1:
    s = s.replace(old, '    body_sections = "\\n\\n".join(sections) + "\\n\\n" + stats')
    open(p, "w", encoding="utf-8", newline="").write(s)

p = ROOT / "tools/build_arabic.py"
s = open(p, encoding="utf-8", newline="").read()
E = "\r\n" if "\r\n" in s else "\n"
anchor = "/* game page */"
s = s.replace(anchor, CSS.replace("\n", E) + E + anchor, 1)
old = 'body = sections[0] + stats + "".join(sections[1:])'
if s.count(old) == 1:
    s = s.replace(old, 'body = "".join(sections) + stats')
open(p, "w", encoding="utf-8", newline="").write(s)

subprocess.run([sys.executable, "build_catalog.py"], cwd=str(ROOT / "tools"), check=True)
subprocess.run([sys.executable, "build_arabic.py"], cwd=str(ROOT / "tools"), check=True)
print("rebuilt both")
