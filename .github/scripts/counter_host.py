#!/usr/bin/env python3
"""Point every page's visit beacon at the counter we own.

The old endpoint accepted hits and answered 204 without ever recording them,
so every page was reported as "/". This rewrites the beacon URL in place and
fails loudly if any page still points at the dead host.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
OLD = "https://md-nexa-media-1i6jj1-preview.freebuff.site/api/hit"
NEW = "https://md-nexa-ndryar-preview.freebuff.site/api/hit"

changed = []
for page in sorted(ROOT.rglob("*.html")):
    if ".git" in page.parts or "node_modules" in page.parts:
        continue
    text = page.read_text(encoding="utf-8", errors="surrogateescape")
    if OLD not in text:
        continue
    page.write_text(text.replace(OLD, NEW), encoding="utf-8", errors="surrogateescape")
    changed.append(str(page.relative_to(ROOT)))

print(f"rewrote the beacon in {len(changed)} pages")
for name in changed:
    print("  -", name)

left = []
for page in sorted(ROOT.rglob("*.html")):
    if ".git" in page.parts or "node_modules" in page.parts:
        continue
    if OLD in page.read_text(encoding="utf-8", errors="surrogateescape"):
        left.append(str(page.relative_to(ROOT)))

if left:
    print("still pointing at the dead endpoint:", left, file=sys.stderr)
    sys.exit(1)
print("no page points at the dead endpoint any more")
