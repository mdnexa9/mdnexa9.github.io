#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Keep each sitemap <lastmod> equal to the date the page last changed.

Before this, 55 pages carried the launch date (2026-11-29) although most of them
had been rebuilt since, so crawlers saw no reason to come back. The date now
comes from git history, which is the only honest source: if the file did not
change, the old date stays.

Needs full history: actions/checkout with fetch-depth: 0.

Run from the repo root: python3 .github/scripts/pp_sitemap_dates.py
Idempotent.
"""
import os
import re
import subprocess
import sys

SITEMAP = "sitemap.xml"
BASE = "https://mdnexa.online"


def file_for(loc):
    path = loc[len(BASE):].split("#")[0].split("?")[0]
    if path in ("", "/"):
        return "index.html"
    path = path.lstrip("/")
    if path.endswith("/"):
        return path + "index.html"
    if path.endswith((".html", ".xml", ".txt")):
        return path
    return path + "/index.html"


def git_date(path):
    if not os.path.exists(path):
        return ""
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", path],
                             capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""
    return out


def main():
    with open(SITEMAP, encoding="utf-8") as fh:
        text = fh.read()

    changed = []

    def fix(block):
        loc = re.search(r"<loc>([^<]+)</loc>", block)
        if not loc:
            return block
        date = git_date(file_for(loc.group(1).strip()))
        if not date:
            return block
        new = re.sub(r"<lastmod>[^<]*</lastmod>", "<lastmod>%s</lastmod>" % date, block, count=1)
        if new != block:
            changed.append((loc.group(1).strip().replace(BASE, "") or "/", date))
        return new

    new_text = re.sub(r"<url>.*?</url>", lambda m: fix(m.group(0)), text, flags=re.S)

    if new_text != text:
        with open(SITEMAP, "w", encoding="utf-8") as fh:
            fh.write(new_text)

    print("dates updated:", len(changed))
    for url, date in changed:
        print("  ", date, url)


if __name__ == "__main__":
    sys.exit(main())
