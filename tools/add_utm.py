#!/usr/bin/env python3
"""Stamp every Gumroad link in the site with UTM parameters.

Gumroad's own dashboard tells you a sale happened; it cannot tell you which page,
which product row or which campaign produced it. The query string is the only thing
that joins the two, and this is the script that writes it.

    python3 tools/add_utm.py            # rewrite every .html file in place
    python3 tools/add_utm.py --check    # exit 1 if any link is still bare

Rules:
  utm_source   = mdnexa (or the visitor's own source, preserved)
  utm_medium   = store | product | arcade | article | services | site   (from the page path)
  utm_campaign = the Gumroad product slug (game-kit, landing-kit, ...) or "storefront"
  utm_content  = the page slug that carried the click

The path is never touched, so /l/game-kit/LAUNCH20 keeps applying the 20% code.
Running it twice changes nothing: existing utm_source is left alone.
"""
from __future__ import annotations

import argparse
import pathlib
import re
import sys
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from _fileio import read_text, write_text

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "node_modules", "worker"}
ANCHOR = re.compile(r'href="(https://nexa1\.gumroad\.com[^"]*)"')


def medium_for(path: pathlib.Path) -> str:
    parts = path.parts
    if parts[0] in {"store"} or (len(parts) > 1 and parts[0] == "ar" and parts[1] == "store"):
        return "store"
    if "products" in parts:
        return "product"
    if "play" in parts:
        return "arcade"
    if "articles" in parts:
        return "article"
    if "services" in parts or (len(parts) > 1 and parts[0] == "en" and parts[1] == "services"):
        return "services"
    return "site"


def content_for(path: pathlib.Path) -> str:
    parts = [p for p in path.parts[:-1]]  # drop index.html
    return parts[-1] if parts else "home"


def stamp(href: str, medium: str, content: str) -> str:
    split = urlsplit(href)
    query = dict(parse_qsl(split.query, keep_blank_values=True))
    if query.get("utm_source"):
        return href
    slug = re.match(r"^/l/([^/?#]+)", split.path)
    query.setdefault("utm_source", "mdnexa")
    query.setdefault("utm_medium", medium)
    query.setdefault("utm_campaign", slug.group(1) if slug else "storefront")
    query.setdefault("utm_content", content)
    return urlunsplit((split.scheme, split.netloc, split.path, urlencode(query), split.fragment))


def rewrite(path: pathlib.Path, dry: bool) -> int:
    text, crlf = read_text(path)
    medium = medium_for(path.relative_to(ROOT))
    content = content_for(path.relative_to(ROOT))
    changed = 0

    def repl(match: re.Match[str]) -> str:
        nonlocal changed
        new = stamp(match.group(1), medium, content)
        if new != match.group(1):
            changed += 1
        return f'href="{new}"'

    updated = ANCHOR.sub(repl, text)
    if changed and not dry:
        write_text(path, updated, crlf)
    return changed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if a Gumroad link is still bare")
    parser.add_argument("--dry-run", action="store_true", help="count changes without writing")
    args = parser.parse_args()

    total = 0
    files = 0
    for path in sorted(ROOT.rglob("*.html")):
        rel = path.relative_to(ROOT)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        changed = rewrite(path, dry=args.check or args.dry_run)
        if changed:
            files += 1
            total += changed

    if args.check:
        if total:
            print(f"{total} bare Gumroad links in {files} files: run python3 tools/add_utm.py", file=sys.stderr)
            return 1
        print("every Gumroad link carries utm_* parameters")
        return 0

    verb = "would stamp" if args.dry_run else "stamped"
    print(f"{verb} {total} links in {files} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
