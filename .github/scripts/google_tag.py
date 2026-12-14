#!/usr/bin/env python3
"""Load the Google tag on every page of mdnexa.online.

The GTM container (GTM-T6RJDZLR -> GA4 G-NDWQ5X5407) was only on a handful of
pages and missing from the homepage, so Analytics saw almost no page views.
This puts the same snippet in the <head> of every page, right after the charset
meta so it never delays the encoding declaration.

Idempotent: a page that already loads googletagmanager is left alone.
Game frames under play/<slug>/game/ are skipped on purpose: they are
third-party builds and the privacy page promises no third-party scripts there.
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
SNIPPET = (
    "<!-- Google tag (gtag.js) -->"
    '<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-T6RJDZLR"></script>'
    "<script>window.dataLayer=window.dataLayer||[];"
    "function gtag(){dataLayer.push(arguments);}"
    "gtag('js',new Date());</script>"
)

HEAD = re.compile(r"<head>", re.I)
CHARSET = re.compile(r"<meta[^>]*charset[^>]*>", re.I)

changed, skipped, already = [], [], 0

for path in sorted(ROOT.rglob("*.html")):
    rel = path.relative_to(ROOT)
    if ".git" in rel.parts or "node_modules" in rel.parts:
        continue
    # Hidden folders hold source and build copies, not pages of the site.
    if any(p.startswith(".") for p in rel.parts[:-1]):
        skipped.append(str(rel))
        continue
    parts = rel.parts
    if len(parts) >= 4 and parts[0] == "play" and "game" in parts[1:-1]:
        skipped.append(str(rel))
        continue
    html = path.read_text(encoding="utf-8", errors="surrogateescape")
    if "googletagmanager" in html:
        already += 1
        continue
    m = HEAD.search(html)
    if not m:
        skipped.append(str(rel))
        continue
    cs = CHARSET.search(html, m.end(), m.end() + 2000)
    at = cs.end() if cs else m.end()
    path.write_text(html[:at] + SNIPPET + html[at:], encoding="utf-8", errors="surrogateescape")
    changed.append(str(rel))

print(f"tagged {len(changed)} pages, already had it {already}, skipped {len(skipped)}")
for p in skipped:
    print("  skipped", p)
