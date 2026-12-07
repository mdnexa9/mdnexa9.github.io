#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Keep sitemap.xml complete and honestly dated.

Two jobs:

1. Every indexable page in the repo is listed. The old file was written by hand
   and had 64 entries, missing /products/, /store/, /play/, /play/dodge/ and
   /play/2048/ — the catalogue and the two games the portals send people to.
   sitemap-games.xml, also declared in robots.txt, is regenerated from the same
   walk so the arcade can never fall behind the pages again.
2. Each <lastmod> is the day the page last changed, taken from git history, so a
   crawler that trusts the sitemap is not told everything changed on launch day.

Pages carrying <meta name="robots" content="noindex"> are never listed.

Needs full history: actions/checkout with fetch-depth: 0.

Run from the repo root: python3 .github/scripts/pp_sitemap_dates.py
Idempotent.
"""
import os
import re
import subprocess
import sys

SITEMAP = "sitemap.xml"
GAMES_SITEMAP = "sitemap-games.xml"
BASE = "https://mdnexa.online"
SKIP_DIRS = {".git", "node_modules", "assets", "public-files", "site"}
# The raw upstream build of a game and the fullscreen player are the same game
# under two more URLs: the player is noindex, and the raw build is a duplicate
# of the page that describes it, so neither belongs in a sitemap.
SKIP_PAGES = re.compile(r"^play/[^/]+/(game|play)(/|$)")

HEADER = ('<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
          'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n')


def git_date(path):
    try:
        return subprocess.run(["git", "log", "-1", "--format=%cs", "--", path],
                              capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def indexable_pages():
    """url -> (relative file, lastmod) for every page a crawler should see."""
    pages = {}
    for root, dirs, files in os.walk("."):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith("_")]
        if "index.html" not in files:
            continue
        rel = os.path.relpath(os.path.join(root, "index.html"), ".").replace(os.sep, "/")
        try:
            with open(rel, encoding="utf-8") as fh:
                html = fh.read()
        except OSError:
            continue
        if re.search(r'name="robots"[^>]*noindex', html):
            continue
        if SKIP_PAGES.match(rel):
            continue
        folder = rel[:-len("index.html")]
        url = BASE + "/" + folder
        pages[url] = (rel, git_date(rel))
    return pages


def priority(url):
    depth = len([p for p in url[len(BASE):].split("/") if p])
    return {0: "1.0", 1: "0.8", 2: "0.7"}.get(depth, "0.6")


def block(url, date, prio=None, freq="monthly"):
    prio = prio or priority(url)
    hreflang = ""
    if "/ar/" not in url and url != BASE + "/ar/":
        hreflang = ('    <xhtml:link rel="alternate" hreflang="en" href="%s"/>\n'
                    '    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>\n' % (url, url))
    return ('  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n'
            '    <changefreq>%s</changefreq>\n    <priority>%s</priority>\n%s  </url>\n'
            % (url, date, freq, prio, hreflang))


def games_block(url, date):
    prio = "1.0" if url == BASE + "/play/" else "0.8"
    return ('  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n'
            '    <changefreq>weekly</changefreq>\n    <priority>%s</priority>\n  </url>\n'
            % (url, date, prio))


def write_games_sitemap(pages):
    """sitemap-games.xml is the arcade only, and is derived from the same walk.

    It is listed in robots.txt next to sitemap.xml, so it has to be as complete
    as the main file: a hand-kept second copy is what left 36 game pages out.
    """
    blocks = []
    for url, (_rel, date) in sorted(pages.items(), key=lambda kv: (kv[0].count("/"), kv[0])):
        rest = url[len(BASE):]
        if rest != "/play/" and not re.match(r"^/play/[^/]+/$", rest):
            continue
        blocks.append(games_block(url, date))
    text = ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(blocks) + "</urlset>\n")
    try:
        old = open(GAMES_SITEMAP, encoding="utf-8").read()
    except OSError:
        old = ""
    if old != text:
        with open(GAMES_SITEMAP, "w", encoding="utf-8") as fh:
            fh.write(text)
    print("games sitemap:", len(blocks), "urls")


def main():
    with open(SITEMAP, encoding="utf-8") as fh:
        text = fh.read()

    existing = {}
    for m in re.finditer(r"<url>(.*?)</url>", text, re.S):
        loc = re.search(r"<loc>([^<]+)</loc>", m.group(1))
        if loc:
            existing[loc.group(1).strip()] = m.group(0)

    pages = indexable_pages()
    added, redated, dropped = [], [], []

    blocks = []
    for url, (rel, date) in sorted(pages.items()):
        if url in existing:
            old = existing[url]
            prio = re.search(r"<priority>([^<]+)</priority>", old)
            freq = re.search(r"<changefreq>([^<]+)</changefreq>", old)
            new = block(url, date, prio.group(1) if prio else None,
                        freq.group(1) if freq else "monthly")
            if new.strip() != old.strip():
                redated.append(url)
            blocks.append(new)
        else:
            blocks.append(block(url, date))
            added.append(url)

    for url in existing:
        if url not in pages:
            dropped.append(url)

    new_text = HEADER + "".join(blocks) + "</urlset>\n"
    if new_text != text:
        with open(SITEMAP, "w", encoding="utf-8") as fh:
            fh.write(new_text)

    write_games_sitemap(pages)

    print("pages:", len(pages), "| added:", len(added), "| redated:", len(redated),
          "| dropped:", len(dropped))
    for url in added:
        print("  +", url.replace(BASE, "") or "/")
    for url in dropped:
        print("  -", url.replace(BASE, "") or "/")


if __name__ == "__main__":
    sys.exit(main())
