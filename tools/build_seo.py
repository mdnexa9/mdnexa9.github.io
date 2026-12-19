#!/usr/bin/env python3
"""Clean the three sitemaps and check every URL in them.

Rules:
  * A URL appears in exactly one sitemap: pages in sitemap.xml, arcade pages in
    sitemap-games.xml, editorial pages in sitemap-editorial.xml.
  * Every URL answers 200 locally, is indexable, and its canonical points to
    itself. A URL that fails is removed and reported.
  * The three Arabic product pages that were missing are added to sitemap.xml.

    python3 tools/build_seo.py          # clean and check
    python3 tools/build_seo.py --check  # check only, exit 1 on a problem
"""
import datetime
import pathlib
import re
import sys
import xml.dom.minidom

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://mdnexa.online"
FILES = ["sitemap.xml", "sitemap-games.xml", "sitemap-editorial.xml"]
ADD = [
    ("/ar/products/echo/", "2026-12-19", "monthly", "0.7"),
    ("/ar/products/play-rejections/", "2026-12-19", "monthly", "0.7"),
    ("/ar/products/press-kit/", "2026-12-19", "monthly", "0.7"),
]
BLOCK = re.compile(r"[ \t]*<url>\s*<loc>([^<]+)</loc>.*?</url>[ \t]*\n?", re.S)


def local_file(url):
    p = url.replace(BASE, "").strip("/")
    f = ROOT / p / "index.html" if p else ROOT / "index.html"
    if f.exists():
        return f
    raw = ROOT / p
    return raw if raw.is_file() else None


def page_state(url):
    """Return (ok, reason)."""
    f = local_file(url)
    if f is None:
        return False, "missing file"
    if f.suffix != ".html":
        return True, ""
    head = f.read_text(encoding="utf-8", errors="ignore")[:6000]
    if re.search(r'<meta[^>]+name="robots"[^>]+noindex', head) or \
       re.search(r'<meta[^>]+content="[^"]*noindex[^"]*"[^>]+name="robots"', head):
        return False, "noindex"
    can = re.search(r'rel="canonical"[^>]+href="([^"]+)"', head) or \
          re.search(r'href="([^"]+)"[^>]+rel="canonical"', head)
    if can and can.group(1) != url:
        return False, "canonical=" + can.group(1)
    if not can:
        return False, "no canonical"
    return True, ""


def read_blocks(path):
    text = path.read_text(encoding="utf-8")
    out = []
    for m in BLOCK.finditer(text):
        out.append((m.group(1), m.group(0)))
    return out


def render(blocks):
    head = ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n')
    body = []
    for _loc, raw in blocks:
        raw = raw.strip()
        if not raw.startswith("<url>"):
            raw = raw[raw.index("<url>"):]
        body.append("  " + raw.replace("\n", "\n  "))
    text = head + "\n".join(body) + "\n</urlset>\n"
    xml.dom.minidom.parseString(text)
    return text


def new_block(path, prio, lastmod):
    return ('<url><loc>%s</loc><lastmod>%s</lastmod>'
            '<changefreq>%s</changefreq><priority>%s</priority></url>\n'
            % (BASE + path, lastmod, "monthly", prio))


def main():
    check_only = "--check" in sys.argv
    src = {name: ROOT / name for name in FILES}
    blocks = {name: read_blocks(src[name]) for name in FILES}
    by_name = {}
    for name in FILES:
        for loc, raw in blocks[name]:
            by_name.setdefault(loc, []).append(name)

    game_locs = {loc for loc, _ in blocks["sitemap-games.xml"]}
    ed_locs = {loc for loc, _ in blocks["sitemap-editorial.xml"]}
    changed = {}

    # sitemap.xml: keep only pages that live in no other sitemap and are healthy.
    out = []
    seen = set()
    removed = []
    for loc, raw in blocks["sitemap.xml"]:
        if loc in seen:
            removed.append((loc, "duplicate")); continue
        seen.add(loc)
        if loc in game_locs:
            removed.append((loc, "in sitemap-games")); continue
        if loc in ed_locs:
            removed.append((loc, "in sitemap-editorial")); continue
        ok, why = page_state(loc)
        if not ok:
            removed.append((loc, why)); continue
        out.append((loc, raw))
    have = {loc for loc, _ in out}
    for path, lastmod, _cf, prio in ADD:
        url = BASE + path
        if url not in have:
            out.append((url, new_block(path, prio, lastmod)))
            have.add(url)
    out.sort(key=lambda b: b[0])
    changed["sitemap.xml"] = render(out)
    print("sitemap.xml: %d urls (%d removed, %d added)" % (len(out), len(removed), len(have) - (len(out) - len(removed) - len(ADD)) if False else len([a for a in ADD if BASE + a[0] in have])))
    for loc, why in removed:
        print("  removed", loc.replace(BASE, ""), "-", why)

    # sitemap-editorial.xml: drop duplicates, noindex and missing pages.
    out = []
    seen = set()
    for loc, raw in blocks["sitemap-editorial.xml"]:
        if loc in seen:
            print("  editorial duplicate dropped:", loc.replace(BASE, ""))
            continue
        seen.add(loc)
        if loc in game_locs:
            print("  editorial overlap dropped:", loc.replace(BASE, "")); continue
        ok, why = page_state(loc)
        if not ok:
            print("  editorial dropped:", loc.replace(BASE, ""), "-", why); continue
        out.append((loc, raw))
    changed["sitemap-editorial.xml"] = render(out)
    print("sitemap-editorial.xml: %d urls" % len(out))

    # sitemap-games.xml: only verify (it is rebuilt by tools/build_games_sitemap.py).
    for loc, _ in blocks["sitemap-games.xml"]:
        ok, why = page_state(loc)
        if not ok:
            print("  WARN sitemap-games has a bad url:", loc.replace(BASE, ""), "-", why)

    if not check_only:
        for name, text in changed.items():
            if src[name].read_text(encoding="utf-8") != text:
                src[name].write_text(text, encoding="utf-8")

    # Final check across all three files.
    bad = 0
    locs = {}
    for name in FILES:
        for loc, _ in read_blocks(src[name]):
            locs.setdefault(loc, []).append(name)
    for loc, names in sorted(locs.items()):
        if len(names) > 1:
            print("FAIL duplicate across sitemaps:", loc.replace(BASE, ""), names); bad += 1
        ok, why = page_state(loc)
        if not ok:
            print("FAIL", loc.replace(BASE, ""), "-", why); bad += 1
    print("CHECK", len(locs), "unique urls,", bad, "problems")
    return 1 if bad and check_only else 0


if __name__ == "__main__":
    sys.exit(main())
