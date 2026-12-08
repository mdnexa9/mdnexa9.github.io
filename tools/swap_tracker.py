#!/usr/bin/env python3
"""Load assets/track.js everywhere the site is measured, and drop the inline copy.

The pages carried a copy-pasted `sendBeacon` block that pointed at two different
preview hosts — so a visit to a game page was counted twice, and half of the
copies reported to a host nobody read. This replaces any inline beacon with one
`<script src="/assets/track.js" defer>` and adds that same line to any page that
loads the GTM container without it. Vendored game pages are included: the page
around them is ours, and track.js itself skips the hit inside a frame.

    python3 tools/swap_tracker.py --check   # exit 1 if a page is out of step
    python3 tools/swap_tracker.py
"""
from __future__ import annotations

import argparse
import pathlib
import re
import sys

from _fileio import read_text, write_text

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "node_modules", "worker"}
TAG = '<script src="/assets/track.js" defer></script>'
GTM = "GTM-T6RJDZLR"
INLINE = re.compile(
    r"<script>\s*"
    r"(?:if \(location\.protocol !== 'file:'\) \{\s*)?"  # the launch-kit page guards its copy
    r"\(function\(\)\{try\{var u=\"https?://[^\"]*/api/hit\".*?\}\)\(\);\s*"
    r"(?:\}\s*)?</script>",
    re.S,
)


def pages() -> list[pathlib.Path]:
    out = []
    for path in sorted(ROOT.rglob("*.html")):
        rel = path.relative_to(ROOT)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        out.append(path)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    need, done = [], 0
    for path in pages():
        text, crlf = read_text(path)
        has_tag = TAG in text
        has_inline = bool(INLINE.search(text))
        has_gtm = GTM in text
        if not (has_gtm or has_inline or has_tag):
            continue
        if has_tag and not has_inline:
            done += 1
            continue
        if args.check:
            need.append(path.relative_to(ROOT))
            continue
        if has_inline:
            text = INLINE.sub(TAG, text, count=1)
            if INLINE.search(text):  # a second copy on the same page
                text = INLINE.sub("", text)
            if TAG not in text:  # block replaced but tag lost — append it
                text = text.replace("</head>", TAG + "</head>", 1)
        else:
            text = text.replace("</head>", TAG + "</head>", 1)
        write_text(path, text, crlf)
        done += 1

    if args.check:
        if need:
            print(f"{len(need)} pages still run an inline tracker: {need[:5]}", file=sys.stderr)
            return 1
        print(f"{done} measured pages all use assets/track.js")
        return 0

    print(f"{done} pages now load assets/track.js")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
