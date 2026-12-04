#!/usr/bin/env python3
"""Catalogue card for App Asset Forge, plus the $12 price across the site."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]

EN_CARD = ('<a class="pitem" data-t="tool" data-name="app asset forge play store icon sizes '
           'feature graphic 1024x500 favicon generator free browser tool" href="/tools/app-assets/">'
           '<div class="thumb soon"><b>FREE</b><span>icon sizes \u00b7 zip</span></div>'
           '<div class="body"><p class="meta">Tool \u00b7 Browser</p><h3>App Asset Forge</h3>'
           '<p>One image into every Google Play icon size, a 1024\u00d7500 feature graphic and the web '
           'icons \u2014 zipped in your browser, nothing uploaded.</p>'
           '<p class="price">Free <em>in the browser</em></p></div></a>')

AR_CARD = ('<a class="pitem" data-t="tool" data-name="\u0623\u062f\u0627\u0629 \u0645\u0642\u0627\u0633\u0627\u062a \u0623\u064a\u0642\u0648\u0646\u0629 \u062c\u0648\u062c\u0644 \u0628\u0644\u0627\u064a \u0635\u0648\u0631\u0629 \u0645\u0645\u064a\u0632\u0629 1024x500 \u063a\u0644\u0627\u0641 \u0645\u062a\u062c\u0631 \u0645\u062c\u0627\u0646\u064a" href="/tools/app-assets/">'
           '<div class="thumb soon"><b>FREE</b><span>\u0623\u064a\u0642\u0648\u0646\u0627\u062a \u00b7 ZIP</span></div>'
           '<div class="body"><p class="meta">\u0623\u062f\u0627\u0629 \u00b7 \u0627\u0644\u0645\u062a\u0635\u0641\u062d</p><h3>App Asset Forge</h3>'
           '<p>\u0635\u0648\u0631\u0629 \u0648\u0627\u062d\u062f\u0629 \u062a\u062e\u0631\u062c \u0628\u0643\u0644 \u0645\u0642\u0627\u0633\u0627\u062a \u0623\u064a\u0642\u0648\u0646\u0629 Google Play\u060c \u0648\u0635\u0648\u0631\u0629 \u0645\u0645\u064a\u0632\u0629 1024\u00d7500\u060c \u0648\u0623\u064a\u0642\u0648\u0646\u0627\u062a \u0627\u0644\u0648\u064a\u0628 \u2014 '
           '\u0641\u064a \u0645\u0644\u0641 ZIP\u060c \u0648\u0625\u0644\u0649 \u062c\u0647\u0627\u0632\u0643 \u0648\u062d\u062f\u0647.</p>'
           '<p class="price">\u0645\u062c\u0627\u0646\u064a <em>\u0641\u064a \u0627\u0644\u0645\u062a\u0635\u0641\u062d</em></p></div></a>')

EN_ANCHOR = '<a class="pitem" data-t="kit" data-name="md nexa game kit'
AR_ANCHOR = '<a class="pitem" data-t="kit" data-name="\u062d\u0632\u0645\u0629 \u0627\u0644\u0639\u0627\u0628 md nexa'


def patch(path, anchor, card, counters):
    p = ROOT / path
    s = p.read_text(encoding='utf-8')
    changed = []
    if '/tools/app-assets/' not in s:
        if anchor not in s:
            raise SystemExit('anchor missing in ' + path)
        s = s.replace(anchor, card + '\n' + anchor, 1)
        changed.append('card')
    for a, b in counters:
        if a in s:
            s = s.replace(a, b, 1)
            changed.append(a)
    if changed:
        p.write_text(s, encoding='utf-8')
    print(path, changed or 'no change')


patch('products/index.html', EN_ANCHOR, EN_CARD, [('All 13', 'All 14')])
patch('ar/products/index.html', AR_ANCHOR, AR_CARD, [('\u0627\u0644\u0643\u0644 \u0661\u0663', '\u0627\u0644\u0643\u0644 \u0661\u0664')])

sm = ROOT / 'sitemap.xml'
s = sm.read_text(encoding='utf-8')
if '/tools/app-assets/' not in s:
    entry = ('<url><loc>https://mdnexa.online/tools/app-assets/</loc>'
             '<lastmod>2026-12-04</lastmod><changefreq>monthly</changefreq><priority>0.6</priority></url>')
    sm.write_text(s.replace('</urlset>', entry + '\n</urlset>', 1), encoding='utf-8')
    print('sitemap updated')
else:
    print('sitemap already has the tool')

# The Play icon is a 32-bit PNG; say that instead of claiming the file has no alpha.
page = ROOT / 'tools/app-assets/index.html'
if page.exists():
    t = page.read_text(encoding='utf-8')
    t2 = t.replace('(512x512, no alpha)', '(512x512, 32-bit PNG, nothing see-through)')
    t2 = t2.replace('Play rejects an app icon with an alpha channel, so the 512 icon here is flattened',
                    'The 512 icon here is flattened')
    if t2 != t:
        page.write_text(t2, encoding='utf-8')
        print('tool copy fixed')
    else:
        print('tool copy already fixed')

# Play Launch Kit: $19 -> $12 everywhere it is quoted.
PRICED = ['products/index.html', 'play/launch-kit/index.html', 'store/index.html',
          'ar/products/index.html', 'ar/store/index.html']
for rel in PRICED:
    p = ROOT / rel
    if not p.exists():
        continue
    s = p.read_text(encoding='utf-8')
    n = s.count('$19') + s.count('\u0661\u0669 \u062f\u0648\u0644\u0627\u0631\u0627\u064b')
    s2 = s.replace('$19', '$12').replace('\u0661\u0669 \u062f\u0648\u0644\u0627\u0631\u0627\u064b', '\u0661\u0662 \u062f\u0648\u0644\u0627\u0631\u0627\u064b')
    if s2 != s:
        p.write_text(s2, encoding='utf-8')
    print(rel, 'price mentions:', n)
