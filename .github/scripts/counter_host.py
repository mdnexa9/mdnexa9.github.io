#!/usr/bin/env python3
"""Guard: no page may carry a visit beacon of its own.

The pages used to paste a `sendBeacon` block that pointed at two different
preview hosts, so the same visit was counted twice and half of it went to a host
nobody read. `tools/swap_tracker.py` replaced every copy with
`<script src="/assets/track.js" defer></script>`; this fails if a copy comes back.

    python3 .github/scripts/counter_host.py   # exit 1 on a pasted beacon
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
MARK = "/api/hit"
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".product-source", ".toolchain", "build"}

copies = []
for page in sorted(ROOT.rglob("*.html")):
    if SKIP_DIRS & set(page.relative_to(ROOT).parts):
        continue
    if MARK in page.read_text(encoding="utf-8", errors="surrogateescape"):
        copies.append(str(page.relative_to(ROOT)))

if copies:
    print("these pages carry their own beacon instead of assets/track.js:", file=sys.stderr)
    for name in copies:
        print("  -", name, file=sys.stderr)
    sys.exit(1)

print("no page carries its own beacon; assets/track.js is the only tracker")
