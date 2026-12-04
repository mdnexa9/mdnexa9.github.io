#!/usr/bin/env python3
"""Make the arcade star score read as ours, not as a player average.

Edition of the CSS in arcade_build.py: the card's star row gets a tiny
"ours score" prefix, so a visitor cannot mistake a hand-written number
for hundreds of player ratings. Idempotent: exits when already applied.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
TARGET = ROOT / ".github" / "scripts" / "arcade_build.py"

OLD = ".stars{{color:#ffd166;font-size:12px;letter-spacing:1.5px;white-space:nowrap}}"
PREFIX = (
    '.stars::before{{content:"our score";color:#8b97b5;font:700 9px/1 ui-monospace,SFMono-Regular,Menlo,monospace;'
    "letter-spacing:1.3px;text-transform:uppercase;margin-inline-end:6px;vertical-align:1px}}\n"
)
NEW = PREFIX + ".stars{{color:#ffd166;font-size:11px;letter-spacing:1.2px;white-space:nowrap}}"

if not TARGET.exists():
    print("arcade_build.py not found")
    sys.exit(0)

src = TARGET.read_text(encoding="utf-8")
if "our score" in src:
    print("already labelled")
    sys.exit(0)
if OLD not in src:
    print("css marker not found, nothing changed")
    sys.exit(0)

TARGET.write_text(src.replace(OLD, NEW, 1), encoding="utf-8")
print("labelled the arcade score")
