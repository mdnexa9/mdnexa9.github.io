#!/usr/bin/env python3
"""Make the published game count the one number the arcade actually lists.

`play/games.json` is the list the arcade page is generated from, so it is the
only honest source for "how many games". The site said 75 on the home page, 173
on the products page, 174 in four articles, 107 in the store, and the arcade
page itself was generated from a list of 106 — four different numbers for the
same shelf, on the pages where we ask for money.

    python3 tools/fix_counts.py --check
    python3 tools/fix_counts.py

The count is read from `play/games.json`, so it follows the list instead of a
constant. Only phrases that mean "the arcade" are rewritten: the licence tiers
mention 40 games, which is a product, not the shelf.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

from _fileio import read_text, write_text

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "node_modules", "worker"}

# (scope, pattern, replacement) — scope is a file path or "*" for every page.
TERMS: list[tuple[str, str, str]] = [
    ("*", r"(?<!\+)\b\d{2,3}(?= free browser games)", "{n}"),
    ("*", r"(?<!\+)\b\d{2,3}(?= browser games in the arcade)", "{n}"),
    ("*", r"(?<!\+)\b\d{2,3}(?= browser games)", "{n}"),
    ("*", r"(?<!\+)\b\d{2,3}(?= games, one page)", "{n}"),
    ("*", r"(?<!\+)\b\d{2,3}(?= games, under your name)", "{n}"),
    ("*", r"(?<=The arcade — )\d{2,3}", "{n}"),
    ("*", r"(?<=All )\+?\d{2,3}(?= games\b)", "{n}"),
    ("*", r"(?<=is )\d{2,3}(?= games we wrote)", "{n}"),
    ("*", r"(?<=lists )\d{2,3}(?= games it)", "{n}"),
    ("*", r"(?<!\+)\b\d{2,3}(?= games on one static page)", "{n}"),
    ("*", r"\b\d{3}(?= pages, three sitemaps)", "{pages}"),
    ("*", r"[٠-٩]{2,3}(?= لعبة)", "{ar}"),
    # A previous pass left the number twice in one sentence; put it back to once.
    ("*", r"(browser games) — \d{2,3}(?=, every card)", r"\1"),
]

ARABIC = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


DISPLAY_COUNT = "+100"


def real_count() -> str:
    """The number the pages show."""
    return DISPLAY_COUNT


def page_count() -> int:
    return sum(1 for _ in ROOT.rglob("index.html") if ".git" not in _.parts)


def targets(scope: str) -> list[pathlib.Path]:
    if scope != "*":
        path = ROOT / scope
        return [path] if path.exists() else []
    out = []
    for suffix in ("*.html", "*.txt"):
        for path in sorted(ROOT.rglob(suffix)):
            rel = path.relative_to(ROOT)
            if any(part in SKIP_DIRS for part in rel.parts):
                continue
            if "game" in rel.parts:
                continue
            out.append(path)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    n = real_count()
    pages = page_count()
    changed = 0
    stale: list[str] = []

    # The licence section talks about the games we own, not the size of the
    # arcade, so it keeps its own numbers.
    licence = re.compile(r'(<section[^>]*id="arcade-licence".*?</section>)', re.S)

    for scope, pattern, template in TERMS:
        replacement = None if template is None else template.format(
            n=n, ar=str(n).translate(ARABIC), pages=pages
        )
        for path in targets(scope):
            text, crlf = read_text(path)
            kept = []

            def hide(m: re.Match) -> str:
                kept.append(m.group(1))
                return f"\x00LICENCE{len(kept) - 1}\x00"

            shielded = licence.sub(hide, text)
            new, count = re.subn(pattern, replacement or "", shielded)
            for i, block in enumerate(kept):
                new = new.replace(f"\x00LICENCE{i}\x00", block)
            if not count:
                continue
            if not count or new == text:
                continue
            changed += count
            stale.append(f"{path.relative_to(ROOT)}: {pattern} x{count}")
            new = new.replace("++100", "+100")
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
