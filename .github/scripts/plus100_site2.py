#!/usr/bin/env python3
"""Every game count on the site says +100.

Two passes: the narrow phrases fix_counts.py already owns, then a broad rule
for any remaining "<number> games", with the licence section left alone.
"""
import os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(os.environ.get("REPO_ROOT") or pathlib.Path(__file__).resolve().parents[2])
SNIP = pathlib.Path(".github/scripts/plus100_site.py").resolve()


def run():
    r = subprocess.run([sys.executable, "fix_counts.py"], cwd=str(ROOT / "tools"),
                       capture_output=True, text=True)
    print("fix_counts:", r.returncode, (r.stdout or r.stderr).strip()[-200:])


run()

# Broad sweep over the pages that still name a count in another phrase.
from sys import path as _p
_p.insert(0, str(ROOT / "tools"))
import fix_counts as fc  # noqa: E402

fc.TERMS.append(("*", r"(?<!\+)\b\d{2,3}(?= games\b)", "{n}"))
fc.TERMS.append(("*", r"[٠-٩]{2,3}(?= لعبة)", "{n}"))
fc.main()

# fix_counts imports argparse; run it as a module-level main with no flags.
for path in list(ROOT.rglob("index.html")):
    if ".git" in path.parts or "game" in path.parts:
        continue
    t = path.read_text(encoding="utf-8", errors="ignore")
    if "++100" in t:
        path.write_text(t.replace("++100", "+100"), encoding="utf-8")
print("broad sweep done")
