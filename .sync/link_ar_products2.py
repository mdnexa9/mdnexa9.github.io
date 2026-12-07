#!/usr/bin/env python3
import pathlib, sys

EN = 'https://mdnexa.online'
SLUGS = ['game-kit', 'nexa-dodge', 'trailer-kit']

sm = pathlib.Path('sitemap.xml')
s = sm.read_text(encoding='utf-8')
added = 0
blocks = ''
for slug in SLUGS:
    ar = f'{EN}/ar/products/{slug}/'
    en = f'{EN}/products/{slug}/'
    if ar in s:
        print(f'skip sitemap: {slug} already present')
        continue
    blocks += (
        '  <url>\n'
        f'    <loc>{ar}</loc>\n'
        '    <lastmod>2026-12-07</lastmod>\n'
        '    <changefreq>monthly</changefreq>\n'
        '    <priority>0.8</priority>\n'
        f'    <xhtml:link rel="alternate" hreflang="ar" href="{ar}"/>\n'
        f'    <xhtml:link rel="alternate" hreflang="en" href="{en}"/>\n'
        f'    <xhtml:link rel="alternate" hreflang="x-default" href="{en}"/>\n'
        '  </url>\n'
    )
    added += 1
if added:
    if s.count('</urlset>') != 1:
        sys.exit('FAIL sitemap: no single </urlset>')
    sm.write_text(s.replace('</urlset>', blocks + '</urlset>'), encoding='utf-8')
print('sitemap entries added:', added)

for slug in SLUGS:
    p = pathlib.Path('ar/store/index.html')
    s = p.read_text(encoding='utf-8')
    old = f'"url": "{EN}/products/{slug}/"'
    if old in s:
        p.write_text(s.replace(old, f'"url": "{EN}/ar/products/{slug}/"'), encoding='utf-8')
        print(f'ok  ar/store ItemList: {slug}')
    else:
        print(f'skip ar/store ItemList: {slug}')

for slug in SLUGS:
    p = pathlib.Path('ar/products/index.html')
    s = p.read_text(encoding='utf-8')
    old = f'href="/products/{slug}/"'
    if old in s:
        p.write_text(s.replace(old, f'href="/ar/products/{slug}/"'), encoding='utf-8')
        print(f'ok  ar/products/index: {slug}')
    else:
        print(f'skip ar/products/index: {slug}')

print('loc count:', sm.read_text(encoding='utf-8').count('<loc>'))
