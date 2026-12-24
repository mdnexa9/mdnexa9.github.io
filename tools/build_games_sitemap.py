#!/usr/bin/env python3
"""Write sitemap-games.xml for the arcade, in both languages.

Every game appears twice — the English page and the Arabic page — and each
entry carries the full hreflang set, so Google treats the pair as one page with
two languages instead of two thin duplicates. The retired slugs are skipped.

    python3 tools/build_games_sitemap.py
"""
import datetime
import json
import pathlib
import xml.dom.minidom

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAY = ROOT / "play"
OUT = ROOT / "sitemap-games.xml"
BASE = "https://mdnexa.online"
RETIRED = {'pacman', 'flappy', 'doodle-jump', 'dino-run', 'skifree', 'night-circuit',
           'prism-reaper', 'beatline', 'gloam', 'rampart', 'inklands',
           'vellum', 'memory-grid', 'orbit-hook', 'slay-the-web'}

AR = ROOT / "ar" / "play"


def main():
    rows = [g for g in json.loads((PLAY / "games.json").read_text(encoding="utf-8"))
            if g["slug"] not in RETIRED]
    day = datetime.date.today().isoformat()
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
           '        xmlns:xhtml="http://www.w3.org/1999/xhtml">']

    def entry(loc, prio, alts):
        out.append("  <url>")
        out.append("    <loc>%s</loc>" % loc)
        out.append("    <lastmod>%s</lastmod>" % day)
        out.append("    <changefreq>weekly</changefreq>")
        out.append("    <priority>%.1f</priority>" % prio)
        for lang, href in alts:
            out.append('    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>'
                       % (lang, href))
        out.append("  </url>")

    arcade = [("en", BASE + "/play/"), ("ar", BASE + "/ar/play/"),
              ("x-default", BASE + "/play/")]
    out.append('  <url>')
    out.append('    <loc>%s/play/</loc>' % BASE)
    out.append('    <lastmod>%s</lastmod>' % day)
    out.append('    <changefreq>daily</changefreq>')
    out.append('    <priority>1.0</priority>')
    for lang, href in arcade:
        out.append('    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (lang, href))
    out.append('  </url>')

    for g in rows:
        slug = g["slug"]
        en = BASE + "/play/" + slug + "/"
        ar = BASE + "/ar/play/" + slug + "/"
        entry(en, 0.8, [("en", en), ("ar", ar), ("x-default", en)])
        if (AR / slug / "index.html").exists():
            entry(ar, 0.7, [("ar", ar), ("en", en), ("x-default", en)])

    # Genre hubs. A genre with one or two games is built but noindex, so it is
    # deliberately absent here (see tools/build_genres.py).
    import sys
    sys.path.insert(0, str(ROOT / "arcade_games"))
    from genres import CATS, MIN_INDEXABLE
    seen = {}
    for g in rows:
        seen[g["category"]] = seen.get(g["category"], 0) + 1
    for cat, (slug, _en, _ar) in CATS.items():
        if seen.get(cat, 0) < MIN_INDEXABLE:
            continue
        en = BASE + "/play/" + slug + "/"
        ar = BASE + "/ar/play/" + slug + "/"
        entry(en, 0.9, [("en", en), ("ar", ar), ("x-default", en)])
        entry(ar, 0.9, [("ar", ar), ("en", en), ("x-default", en)])

    out.append("</urlset>")
    text = "\n".join(out) + "\n"
    xml.dom.minidom.parseString(text)
    OUT.write_text(text, encoding="utf-8")
    print("sitemap-games.xml:", text.count("<loc>"), "urls,", len(rows), "games")


if __name__ == "__main__":
    main()
