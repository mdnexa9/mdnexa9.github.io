#!/usr/bin/env python3
import pathlib, sys

def rep(path, old, new, count=1):
    p = pathlib.Path(path)
    s = p.read_text(encoding='utf-8')
    n = s.count(old)
    if n != count:
        sys.exit(f'FAIL {path}: expected {count}, found {n}: {old[:70]!r}')
    p.write_text(s.replace(old, new), encoding='utf-8')
    print(f'ok  {path}')

EN = 'https://mdnexa.online'
slugs = [('landing-kit', 'حزمة الصفحات'), ('launch-audit', 'تدقيق الإطلاق'), ('launch-copy-pack', 'حزمة نصوص الإطلاق')]

sm = pathlib.Path('sitemap.xml')
s = sm.read_text(encoding='utf-8')
if EN + '/ar/products/landing-kit/' in s:
    print('skip sitemap: entries already present')
else:
    blocks = ''
    for slug, _ in slugs:
        ar = f'{EN}/ar/products/{slug}/'
        en = f'{EN}/products/{slug}/'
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
    if s.count('</urlset>') != 1:
        sys.exit('FAIL sitemap: no single </urlset>')
    sm.write_text(s.replace('</urlset>', blocks + '</urlset>'), encoding='utf-8')
    print('ok  sitemap.xml: three entries added')

for slug in ('landing-kit', 'launch-audit', 'launch-copy-pack'):
    rep('ar/store/index.html',
        f'"url": "{EN}/products/{slug}/"',
        f'"url": "{EN}/ar/products/{slug}/"')

for slug in ('landing-kit', 'launch-audit', 'launch-copy-pack'):
    p = pathlib.Path('ar/products/index.html')
    s = p.read_text(encoding='utf-8')
    old = f'href="/products/{slug}/"'
    if old in s:
        p.write_text(s.replace(old, f'href="/ar/products/{slug}/"'), encoding='utf-8')
        print(f'ok  ar/products/index.html: {slug} -> Arabic page')

print('loc count:', pathlib.Path('sitemap.xml').read_text(encoding='utf-8').count('<loc>'))
