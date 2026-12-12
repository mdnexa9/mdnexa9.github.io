#!/usr/bin/env python3
"""Rows of big tiles, a slim header: the arcade reads like Poki or Y8."""
import os, pathlib, subprocess, sys

ROOT = pathlib.Path(os.environ.get("REPO_ROOT") or pathlib.Path(__file__).resolve().parents[2])

CSS = """
/* Arcade look: rows of big tiles, one after the other. */
.wrap{display:flex;flex-direction:column}
.top{order:1}.hero{order:2}.tools{order:3}#games{order:4}#list{order:4}
.week{order:5}.spot-row{order:6}.note{order:7}#empty{order:4}footer{order:8}
.hero{padding:16px 18px;border-radius:18px}
.hero .eyebrow{margin:0 0 6px}
h1{font-size:clamp(22px,3.2vw,32px)!important;margin:0!important}
.hero .lead,.hero .stats,.hero .xp,.hero-art{display:none!important}
.hero .cta{margin:12px 0 0}
.hero .cta a{padding:9px 16px;font-size:13px}
.tools{margin-top:14px}
.group{margin:20px 0 0}
.group-head{padding-bottom:7px;margin:0 0 10px}
.group-head h2{font-size:12.5px;letter-spacing:.12em}
.grid{display:flex;flex-wrap:nowrap;overflow-x:auto;gap:11px;padding:0 0 8px;scroll-snap-type:x proximity;scrollbar-width:none}
.grid::-webkit-scrollbar{display:none}
.card{flex:0 0 190px;scroll-snap-align:start;border-radius:15px}
.card .d{display:none!important}
.card h3{font-size:14px;line-height:1.35}
.card .meta{font-size:9px}
.card .body{padding:9px 11px 10px;gap:3px}
.cover{aspect-ratio:1/1}
.cover .playbtn{opacity:1;transform:none;font-size:11px;padding:5px 11px;bottom:8px}
.spot-row .spot{width:200px}
@media(max-width:620px){
 .card{flex:0 0 150px}
 .card h3{font-size:12.5px}
 .group-head h2{font-size:11.5px}
 .hero{padding:14px 14px}
 h1{font-size:20px!important}
}
"""

p = ROOT / "tools/index_template.py"
s = open(p, encoding="utf-8", newline="").read()
E = "\r\n" if "\r\n" in s else "\n"
assert "</style>" in s
esc = CSS.replace("{", "{{").replace("}", "}}").replace("\n", E)
s = s.replace("</style>", esc + "</style>", 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("patched tools/index_template.py")

p = ROOT / "tools/build_arabic.py"
s = open(p, encoding="utf-8", newline="").read()
anchor = "/* game page */"
assert s.count(anchor) == 1
s = s.replace(anchor, CSS.replace("\n", E) + E + anchor, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("patched tools/build_arabic.py")

subprocess.run([sys.executable, "build_catalog.py"], cwd=str(ROOT / "tools"), check=True)
subprocess.run([sys.executable, "build_arabic.py"], cwd=str(ROOT / "tools"), check=True)
