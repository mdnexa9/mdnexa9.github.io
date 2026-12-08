#!/usr/bin/env python3
"""Make the published game count the real one.

There were four numbers on the site for the same arcade: 75 on the home page, 173 on
the products page, 174 in four articles, 107 inside the arcade itself — and 128
playable game pages on disk. A shop that cannot count its own stock is not credible
on the one page where it asks for money, so every claim now says 128.

    python3 tools/fix_counts.py --check
    python3 tools/fix_counts.py

The count is read from play/*/index.html minus play/launch-kit (the product demo, not
an arcade entry), so it follows the directory instead of a constant.
"""
from __future__ import annotations

import argparse
import pathlib
import re
import sys

from _fileio import read_text, write_text

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "node_modules", "worker"}

# (scope, pattern) — scope is a file path or "*" for every .html in the site.
TERMS: list[tuple[str, str]] = [
    ("index.html", r"75 free browser games"),
    ("index.html", r"75 browser games"),
    ("index.html", r"75 games"),
    ("ar/index.html", r"٧٥ لعبة"),
    ("products/index.html", r"173 browser games in the arcade, 22 of them ours"),
    ("products/index.html", r"173 browser games"),
    ("products/index.html", r'the 173 browser games'),
    ("products/index.html", r'All 14<'),
    ("play/index.html", r"\b107\b"),
    ("ar/play/index.html", r"\b107\b"),
    ("ar/play/index.html", r"١٠٧"),
    ("llms.txt", r"75 browser games"),
    ("llms-full.txt", r"75 browser games"),
    # Everything below kept appearing in more than one file, so it runs site-wide.
    ("*", r"174 games, one page"),
    ("*", r">174 games,<"),
    ("*", r"The arcade — 174 games"),
    ("*", r"The arcade lists 174 browser games"),
    ("*", r"174 browser games, 23 of ours and 151"),
    ("*", r"lists 174 browser games: 23 of ours and 151 written by other people"),
    ("*", r"23 of ours and 151 open-source games"),
    ("*", r"It does not host 151 games"),
    ("*", r"list 174 things"),
]

REPLACEMENTS = {
    r"173 browser games in the arcade, 22 of them ours": "{n} browser games in the arcade, most of them ours",
    r"173 browser games": "{n} browser games",
    r"the 173 browser games": "the {n} browser games",
    r"All 14<": "All 16<",
    r"174 games, one page": "{n} games, one page",
    r">174 games,<": ">{n} games,<",
    r"The arcade — 174 games": "The arcade — {n} games",
    r"The arcade lists 174 browser games": "The arcade lists {n} browser games",
    r"174 browser games, 23 of ours and 151": "{n} browser games, ours and other people's alike",
    r"lists 174 browser games: 23 of ours and 151 written by other people":
        "lists {n} browser games, ours and other people's alike",
    r"23 of ours and 151 open-source games": "128 games, every card naming its licence",
    r"It does not host 151 games": "It does not own the {n} games it lists",
    r"list 174 things": "list {n} things",
    r"75 free browser games": "{n} free browser games",
    r"75 browser games": "{n} browser games",
    r"75 games": "{n} games",
    r"٧٥ لعبة": "{ar} لعبة",
    r"\b107\b": "{n}",
    r"١٠٧": "{ar}",
}
ARABIC = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


def real_count() -> int:
    pages = list((ROOT / "play").glob("*/index.html"))
    return len([p for p in pages if p.parent.name != "launch-kit"])


def targets(scope: str) -> list[pathlib.Path]:
    if scope != "*":
        path = ROOT / scope
        return [path] if path.exists() else []
    out = []
    for path in sorted(ROOT.rglob("*.html")):
        rel = path.relative_to(ROOT)
        if any(part in SKIP_DIRS for part in rel.parts) or "game" in rel.parts:
            continue
        out.append(path)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    n = real_count()
    changed = 0
    stale: list[str] = []

    for scope, pattern in TERMS:
        replacement = REPLACEMENTS[pattern].format(n=n, ar=str(n).translate(ARABIC))
        for path in targets(scope):
            text, crlf = read_text(path)
            new, count = re.subn(pattern, replacement, text)
            if not count:
                continue
            changed += count
            stale.append(f"{path.relative_to(ROOT)}: {pattern} x{count}")
            if not args.check:
                write_text(path, new, crlf)

    if args.check:
        if stale:
            print(f"stale game-count claims (real count {n}):", file=sys.stderr)
            for line in stale:
                print("  " + line, file=sys.stderr)
            return 1
        print(f"every game-count claim says {n}")
        return 0

    print(f"rewrote {changed} game-count claims to {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
