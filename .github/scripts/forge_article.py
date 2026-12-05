#!/usr/bin/env python3
"""Wire the Google Play icon-size article into the site.

Idempotent: running it twice changes nothing the second time.
- adds the card at the top of /articles/
- adds the <url> block to sitemap.xml
- adds one internal link from /tools/app-assets/ to the article
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SLUG = "google-play-icon-sizes"
URL = f"https://mdnexa.online/articles/{SLUG}/"
TITLE = "Every Google Play icon size"
BLURB = ("512 × 512 with alpha, 1024 × 500 without, five mipmap folders and the "
         "screenshot ratio rule — the numbers we check before every upload.")

changes = []


def write(path, text, note):
    path.write_text(text, encoding="utf-8")
    changes.append(f"{note}: {path.relative_to(ROOT)}")


# ---------------------------------------------------------------- writing index
index = ROOT / "articles" / "index.html"
html = index.read_text(encoding="utf-8")
if f"/articles/{SLUG}/" not in html:
    card = (
        '<div class="prod"><div class="shot soon"><b>06</b><span>Reference · 6 min</span></div>'
        "<div><div class=\"appname\"><div><h3>" + TITLE + "</h3>"
        '<p class="tag">December 2026</p></div></div>'
        f"<p>{BLURB}</p>"
        f'<a class="link" href="/articles/{SLUG}/">Read the article →</a></div></div>\n'
    )
    anchor = '<div class="prod"><div class="shot soon"><b>05</b>'
    at = html.find(anchor)
    if at < 0:
        sys.exit("article index: could not find the 05 card to insert before")
    html = html[:at] + card + html[at:]
    write(index, html, "card added")
else:
    print("article index: already linked")

# ------------------------------------------------------------------- sitemap
sitemap = ROOT / "sitemap.xml"
xml = sitemap.read_text(encoding="utf-8")
if URL not in xml:
    block = (
        "  <url>\n"
        f"    <loc>{URL}</loc>\n"
        "    <lastmod>2026-12-05</lastmod>\n"
        "    <changefreq>monthly</changefreq>\n"
        "    <priority>0.7</priority>\n"
        f'    <xhtml:link rel="alternate" hreflang="en" href="{URL}"/>\n'
        f'    <xhtml:link rel="alternate" hreflang="x-default" href="{URL}"/>\n'
        "  </url>\n"
    )
    loc = "    <loc>https://mdnexa.online/articles/</loc>"
    at = xml.find(loc)
    if at < 0:
        sys.exit("sitemap: /articles/ entry not found")
    end = xml.find("</url>", at)
    if end < 0:
        sys.exit("sitemap: unterminated /articles/ entry")
    end += len("</url>\n")
    xml = xml[:end] + block + xml[end:]
    write(sitemap, xml, "sitemap entry added")
else:
    print("sitemap: already listed")

# ------------------------------------------------------------- the tool page
tool = ROOT / "tools" / "app-assets" / "index.html"
page = tool.read_text(encoding="utf-8")
if f"/articles/{SLUG}/" not in page:
    link = ('<p>Why each number is what it is, and the two formats that get a file '
            f'refused, is in <a href="/articles/{SLUG}/">the size guide</a>.</p>')
    anchor = "  </section>\n\n  <section class=\"blk\">\n    <h2>What the ZIP contains</h2>"
    if anchor not in page:
        anchor = '<section class="blk">\n    <h2>What the ZIP contains</h2>'
    at = page.find(anchor)
    if at < 0:
        sys.exit("tool page: could not find the ZIP section anchor")
    page = page[:at] + link + "\n" + page[at:]
    write(tool, page, "tool page link added")
else:
    print("tool page: already linked")

for line in changes:
    print(line)
print("done")
