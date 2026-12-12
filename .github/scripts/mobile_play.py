#!/usr/bin/env python3
"""On a phone, put the games before the weekly board and the top-rated row."""
import os, pathlib, subprocess, sys

ROOT = pathlib.Path(os.environ.get("REPO_ROOT") or pathlib.Path(__file__).resolve().parents[2])
p = ROOT / "tools/index_template.py"
s = open(p, encoding="utf-8", newline="").read()
E = "\r\n" if "\r\n" in s else "\n"

anchor = " .count{{display:none}}" + E + "}}"
assert s.count(anchor) == 1, "media block end"
add = E.join([
    " .wrap{{display:flex;flex-direction:column}}",
    " .top{{order:1}} .hero{{order:2}} .tools{{order:3}} #games{{order:4}} .week{{order:5}} .spot-row{{order:6}} .note{{order:7}} footer{{order:8}}",
    " .hero{{padding:20px 16px 18px;border-radius:18px}}",
    " h1{{font-size:32px!important}}",
    " .hero .lead{{font-size:14px;margin-top:4px}}",
    " .hero .xp{{display:none}}",
    " .hero .cta{{margin-top:14px}} .hero .cta a{{padding:10px 16px;font-size:13px}}",
])
s = s.replace(anchor, " .count{{display:none}}" + E + add + E + "}}")
open(p, "w", encoding="utf-8", newline="").write(s)
print("patched tools/index_template.py")
subprocess.run([sys.executable, "build_catalog.py"], cwd=str(ROOT / "tools"), check=True)
