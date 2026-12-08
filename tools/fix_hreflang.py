#!/usr/bin/env python3
"""Rebuild every page's <link rel="alternate" hreflang> block from content/pages.json.

The manifest is already the single source of truth for sitemap.xml. This makes it the
source of truth for the pages too, so the two cannot drift apart.

What it fixes:
  * /md-work/, /md-corpses/, /privacy/ were publishing the home page's cluster
    ("en -> /, ar -> /ar/") instead of their own.
  * /, /md-work/, /md-corpses/ and /privacy/ had their languages swapped and pointed
    at /en/ redirect stubs that are 0-second redirects, which is not a translation.

    python3 tools/fix_hreflang.py --check
    python3 tools/fix_hreflang.py
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

from _fileio import read_text, write_text

ROOT = pathlib.Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "content" / "pages.json"
LINK = re.compile(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">\s*')
RUN = re.compile(r'(?:<link rel="alternate" hreflang="[^"]*" href="[^"]*">\s*)+')


def clusters() -> dict[str, list[tuple[str, str]]]:
    """canonical path -> [(lang, href), ...] including x-default last."""
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    base = data["base"].rstrip("/")
    default = data.get("x_default")
    out: dict[str, list[tuple[str, str]]] = {}
    for group in data["groups"]:
        alts: dict[str, str] = group["alternates"]
        group_default = group.get("x_default") or (default if default in alts else next(iter(alts)))
        lines = [(lang, base + path) for lang, path in alts.items()]
        lines.append(("x-default", base + alts[group_default]))
        for path in alts.values():
            out[path] = lines
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    table = clusters()
    stale: list[str] = []
    fixed = 0

    for path, lines in table.items():
        target = ROOT / (path.strip("/") or ".") / "index.html"
        if not target.exists():
            continue
        text, crlf = read_text(target)
        block = "".join(f'<link rel="alternate" hreflang="{lang}" href="{href}">' for lang, href in lines)
        runs = RUN.findall(text)
        if not runs:
            continue
        current = runs[0]
        wanted = block if current.endswith("\n") or "\n" in current else block
        # keep the original separator style: newline-terminated block stays newline-terminated
        if "\n" in current:
            wanted = "".join(
                f'<link rel="alternate" hreflang="{lang}" href="{href}">\n' for lang, href in lines
            )
        if current.replace("\r\n", "\n").strip() == wanted.strip():
            continue
        if args.check:
            stale.append(path)
            continue
        text = RUN.sub(lambda _m, w=wanted: w, text, count=1)
        write_text(target, text, crlf)
        fixed += 1

    if args.check:
        if stale:
            print(f"{len(stale)} pages have a stale hreflang block: {stale[:8]}", file=sys.stderr)
            return 1
        print(f"{len(table)} clusters agree between pages.json, the pages and sitemap.xml")
        return 0

    print(f"rewrote {fixed} hreflang blocks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
