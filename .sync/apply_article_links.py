#!/usr/bin/env python3
# Applies the store-page + sitemap edits for the seven-file catalogue and the
# two new Arabic articles. Run from the site root. Asserts every anchor exists.
import pathlib, sys

def rep(path, old, new, count=1):
    p = pathlib.Path(path)
    s = p.read_text(encoding='utf-8')
    n = s.count(old)
    if n != count:
        sys.exit(f"FAIL {path}: expected {count} occurrence(s), found {n}: {old[:60]!r}")
    p.write_text(s.replace(old, new), encoding='utf-8')
    print(f"ok  {path}: {old[:48]!r}")

rep('store/index.html',
    'allows is the same across all five &mdash;',
    'allows is the same across all six &mdash;')
rep('store/index.html',
    '<h2 class="sec">How these five got priced</h2>',
    '<h2 class="sec">How these seven got priced</h2>')
rep('store/index.html',
    '<h3>Five products, five gaps</h3>',
    '<h3>Seven files, seven gaps</h3>')
rep('store/index.html',
    '<h3>Why $12, $5, $39 and free</h3>',
    '<h3>Why $5, $7, $12, $29, $39 and free</h3>')

rep('ar/store/index.html',
    'صفحتان بالإنجليزية تشرحان الأرقام على هذه الصفحة',
    'صفحتان تشرحان الأرقام على هذه الصفحة')
rep('ar/store/index.html',
    '<h3>خمسة منتجات، خمس فجوات</h3>',
    '<h3>سبعة ملفات، سبع فجوات</h3>')
rep('ar/store/index.html',
    '<a class="link" href="/articles/five-products-one-store/" hreflang="en" lang="en">Read in English ←</a>',
    '<a class="link" href="/ar/articles/five-products-one-store/">اقرأ المقال بالعربية ←</a>')
rep('ar/store/index.html',
    '<h3>لماذا ١٢ و٥ و٣٩ ومجاني</h3>',
    '<h3>لماذا ٥ و٧ و١٢ و٢٩ و٣٩ ومجاني</h3>')
rep('ar/store/index.html',
    '<a class="link" href="/articles/why-these-prices/" hreflang="en" lang="en">Read in English ←</a>',
    '<a class="link" href="/ar/articles/why-these-prices/">اقرأ المقال بالعربية ←</a>')

EN_FIVE = 'https://mdnexa.online/articles/five-products-one-store/'
EN_WHY = 'https://mdnexa.online/articles/why-these-prices/'
AR_FIVE = 'https://mdnexa.online/ar/articles/five-products-one-store/'
AR_WHY = 'https://mdnexa.online/ar/articles/why-these-prices/'

blocks = ''
for loc, alts, prio in [
    (EN_FIVE, [('en', EN_FIVE), ('ar', AR_FIVE), ('x-default', EN_FIVE)], '0.6'),
    (EN_WHY, [('en', EN_WHY), ('ar', AR_WHY), ('x-default', EN_WHY)], '0.6'),
    (AR_FIVE, [('ar', AR_FIVE), ('en', EN_FIVE), ('x-default', EN_FIVE)], '0.6'),
    (AR_WHY, [('ar', AR_WHY), ('en', EN_WHY), ('x-default', EN_WHY)], '0.6'),
]:
    b = f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>2026-12-07</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>{prio}</priority>\n"
    for h, href in alts:
        b += f'    <xhtml:link rel="alternate" hreflang="{h}" href="{href}"/>\n'
    b += "  </url>\n"
    blocks += b

p = pathlib.Path('sitemap.xml')
s = p.read_text(encoding='utf-8')
if AR_FIVE in s:
    print('skip sitemap: entries already present')
else:
    if s.count('</urlset>') != 1:
        sys.exit('FAIL sitemap: no single </urlset>')
    s = s.replace('</urlset>', blocks + '</urlset>')
    p.write_text(s, encoding='utf-8')
    print('ok  sitemap.xml: four entries appended')

print('loc count:', p.read_text(encoding='utf-8').count('<loc>'))
