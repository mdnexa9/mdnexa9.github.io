#!/usr/bin/env python3
"""mode=all must recapture every game, not only the ones without a cover."""
import os, pathlib

ROOT = pathlib.Path(os.environ.get("REPO_ROOT") or pathlib.Path(__file__).resolve().parents[2])
p = ROOT / ".github/scripts/arcade_covers.py"
s = open(p, encoding="utf-8", newline="").read()
old = '        if not new_style and not weak and dst.exists() and dst.stat().st_size > 4000 and not looks_blank(dst):'
new = '        if MODE != "all" and dst.exists() and dst.stat().st_size > 4000 and not looks_blank(dst):'
assert s.count(old) == 1, "skip line"
open(p, "w", encoding="utf-8", newline="").write(s.replace(old, new))
print("patched arcade_covers.py")
