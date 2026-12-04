#!/usr/bin/env python3
"""Load the catalogue stylesheet and fix the counts the chips were born with."""
import pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
LINK = '<link rel="stylesheet" href="/assets/products.css">'
BASE = '<link rel="stylesheet" href="/assets/site.css">'
changed = []

for rel in ("products/index.html", "ar/products/index.html"):
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    if "products.css" not in s:
        if BASE not in s:
            print(f"{rel}: base stylesheet line not found", file=sys.stderr)
            continue
        s = s.replace(BASE, BASE + "\n" + LINK, 1)
    s = s.replace("All 11", "All 12").replace("الكل ١١", "الكل ١٢")
    p.write_text(s, encoding="utf-8")
    changed.append(rel)

print("changed:", changed)
