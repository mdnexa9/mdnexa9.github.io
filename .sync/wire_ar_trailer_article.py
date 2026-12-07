#!/usr/bin/env python3
import pathlib, sys

def edit(path, pairs):
    p = pathlib.Path(path)
    s = p.read_text(encoding='utf-8')
    for old, new, want in pairs:
        n = s.count(old)
        if n != want:
            sys.exit(f'FAIL {path}: expected {want}, found {n} for {old[:60]!r}')
        s = s.replace(old, new)
    p.write_text(s, encoding='utf-8')
    print(f'ok  {path}')

AR_ART = 'https://mdnexa.online/ar/articles/gameplay-trailer-without-a-camera/'
EN_ART = 'https://mdnexa.online/articles/gameplay-trailer-without-a-camera/'

card = ('<p><a class="link" href="/ar/articles/why-these-prices/">اقرأ المقال بالعربية ←</a></p></div>')
card_new = card + '''
      <div class="card"><span class="num">٠٣</span><h3>فيديو بلا كاميرا</h3><p>كيف صارت لعبة تعمل في المتصفح ملفَّ فيديو 16:9 وملفاً رأسياً 2:3 بلا كاميرا وبلا محرّر، والأخطاء التي كلّفتنا وقتاً.</p>
      <p><a class="link" href="/ar/articles/gameplay-trailer-without-a-camera/">اقرأ المقال بالعربية ←</a></p></div>'''
_store = pathlib.Path('ar/store/index.html').read_text(encoding='utf-8')
if 'فيديو بلا كاميرا' in _store:
    print('skip ar/store: the third note is already there')
else:
    edit('ar/store/index.html', [
    ('<p class="sec">المتجر شخص واحد وجدول حسابي واحد. صفحتان تشرحان الأرقام على هذه الصفحة: أي ملف يحلّ أي مشكلة، ولماذا سعر كل واحد هو ما هو.</p>',
     '<p class="sec">المتجر شخص واحد وجدول حسابي واحد. صفحتان تشرحان الأرقام على هذه الصفحة — أي ملف يحلّ أي مشكلة، ولماذا سعر كل واحد هو ما هو — وثالثة تشرح كيف سُجِّل فيديو اللعبة.</p>', 1),
    (card, card_new, 1),
    ])

sm = pathlib.Path('sitemap.xml')
s = sm.read_text(encoding='utf-8')
if AR_ART in s:
    print('skip sitemap: article already listed')
else:
    block = (
        '  <url>\n'
        f'    <loc>{AR_ART}</loc>\n'
        '    <lastmod>2026-12-07</lastmod>\n'
        '    <changefreq>monthly</changefreq>\n'
        '    <priority>0.7</priority>\n'
        f'    <xhtml:link rel="alternate" hreflang="ar" href="{AR_ART}"/>\n'
        f'    <xhtml:link rel="alternate" hreflang="en" href="{EN_ART}"/>\n'
        f'    <xhtml:link rel="alternate" hreflang="x-default" href="{EN_ART}"/>\n'
        '  </url>\n'
    )
    if s.count('</urlset>') != 1:
        sys.exit('FAIL sitemap: no single </urlset>')
    sm.write_text(s.replace('</urlset>', block + '</urlset>'), encoding='utf-8')
    print('ok  sitemap.xml: article added')

edit('llms.txt', [
    ('- Free downloads with no checkout:',
     '- Arabic product pages (all seven): https://mdnexa.online/ar/products/ — game-kit, landing-kit, play-launch-kit, nexa-dodge, trailer-kit, launch-copy-pack, launch-audit. Each English page links to its Arabic twin and back.\n- Free downloads with no checkout:', 1),
    ('## Other languages',
     '- Store notes in Arabic: [سبعة ملفات، سبع فجوات](https://mdnexa.online/ar/articles/five-products-one-store/) · [لماذا هذه الأسعار](https://mdnexa.online/ar/articles/why-these-prices/) · [فيديو بلا كاميرا](https://mdnexa.online/ar/articles/gameplay-trailer-without-a-camera/)\n\n## Other languages', 1),
])

edit('articles/gameplay-trailer-without-a-camera/index.html', [
    ('<link rel="alternate" hreflang="en" href="https://mdnexa.online/articles/gameplay-trailer-without-a-camera/">',
     '<link rel="alternate" hreflang="en" href="https://mdnexa.online/articles/gameplay-trailer-without-a-camera/">\n<link rel="alternate" hreflang="ar" href="https://mdnexa.online/ar/articles/gameplay-trailer-without-a-camera/">', 1),
])

print('loc count:', sm.read_text(encoding='utf-8').count('<loc>'))
