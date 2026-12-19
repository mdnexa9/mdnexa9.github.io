#!/usr/bin/env python3
"""Refresh the store and the catalogue: showcase cards for the new games and bundles,
real arcade counts (70 games, 37 own from play/games.json), the two missing files
(Press Kit, Play Rejection List), and the new store stylesheet. Idempotent enough to
re-run: it rebuilds the arcade-new block and replaces known old strings."""
import json, re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
GAMES = json.loads((ROOT / 'play/games.json').read_text(encoding='utf-8'))
TOTAL = len(GAMES)
OWN = sum(1 for g in GAMES if g.get('own'))
OTHER = TOTAL - OWN

PAID = [
    ('play-launch-kit', 'Play Launch Kit', 19), ('game-kit', 'MD Nexa Game Kit', 39),
    ('landing-kit', 'MD Nexa Landing Kit', 29), ('nexa-dodge', 'Nexa Dodge', 9),
    ('trailer-kit', 'The Trailer Kit', 7), ('press-kit', 'The Press Kit', 6),
    ('launch-copy-pack', 'The Launch Copy Pack', 5), ('play-rejections', 'The Play Rejection List', 3),
    ('echo', 'ECHO', 19), ('level-liar', 'Level Liar', 7), ('tiny-planet', 'Tiny Planet', 7),
    ('echo-survivors', 'ECHO: Survivors', 7), ('echo-cosmos', 'ECHO: Cosmos', 9),
    ('arcade-bundle', 'MD Nexa Arcade Bundle', 19), ('echo-universe-bundle', 'ECHO Universe Bundle', 24),
]
PAID_TOTAL = sum(p for _, _, p in PAID)

GUM = 'https://nexa1.gumroad.com/l/'
UTM = '?wanted=true&amp;utm_source=mdnexa&amp;utm_medium=store&amp;utm_campaign={s}&amp;utm_content={c}&amp;code=LAUNCH20'


def card(lang, slug, name, price, cover, desc, meta, play=None, unit=''):
    utm = UTM.format(s=slug, c='ar-store' if lang == 'ar' else 'store')
    play_href = play or f'/play/{slug}/'
    if lang == 'ar':
        play_lbl, play2, buy = 'جرّبها مجاناً', 'جرّب مجاناً', f'اشترِ المصدر — {price}$'
        al = 'alt="غلاف ' + name + '"'
    else:
        play_lbl, play2, buy = 'Play free', 'Play free', f'Buy the source — {price}'
        al = f'alt="{name} cover"'
    return f'''<article class="gcard{unit}" id="{slug}">
<a class="gcover" href="{play_href}" aria-label="{play2}: {name}"><img src="/assets/covers/{cover}" width="1280" height="720" {al} loading="lazy" decoding="async"><span class="playdot"><b>&#9654;</b> {play2}</span></a>
<div class="gbody">
<div class="gtop"><h3><a href="/products/{slug}/" style="color:inherit;text-decoration:none">{name}</a></h3><span class="gprice">{price}</span></div>
<p class="gdesc">{desc}</p>
<p class="gmeta">{meta}</p>
<div class="gacts"><a class="gplay" href="{play_href}">{play2}</a><a class="gbuy" href="{GUM}{slug}{utm}">{buy}</a></div>
</div>
</article>'''


def bundle(lang, slug, name, price, cover, desc, meta, play_href, play_name, ribbon):
    utm = UTM.format(s=slug, c='ar-store' if lang == 'ar' else 'store')
    play2 = 'جرّب مجاناً' if lang == 'ar' else 'Play free'
    buy = f'اشترِ الباقة — {price}$' if lang == 'ar' else f'Buy the bundle — {price}'
    al = ('alt="غلاف ' + name + '"') if lang == 'ar' else f'alt="{name} cover"'
    return f'''<article class="gcard bundle" id="{slug}">
<span class="ribbon">{ribbon}</span>
<a class="gcover" href="{play_href}" aria-label="{play2}: {play_name}"><img src="/assets/covers/{cover}" width="1280" height="720" {al} loading="lazy" decoding="async"><span class="playdot"><b>&#9654;</b> {play2}</span></a>
<div class="gbody">
<div class="gtop"><h3><a href="/products/{slug}/" style="color:inherit;text-decoration:none">{name}</a></h3><span class="gprice">{price}</span></div>
<p class="gdesc">{desc}</p>
<p class="gmeta">{meta}</p>
<div class="gacts"><a class="gplay" href="{play_href}">{play2}</a><a class="gbuy" href="{GUM}{slug}{utm}">{buy}</a></div>
</div>
</article>'''


def mini(lang, href, title, price, cover, desc, buy_url, buy_lbl, read_lbl, cid=''):
    return f'''<div class="card" id="{cid}"><img src="/assets/covers/{cover}" width="1280" height="720" alt="{title}" loading="lazy" decoding="async">
<div><span class="num">{price}</span><h3><a href="{href}">{title}</a></h3><p>{desc}</p>
<p><a class="link" href="{href}">{read_lbl}</a> &nbsp;·&nbsp; <a class="link" href="{buy_url}">{buy_lbl} &rarr;</a></p></div></div>'''


def own_block_en():
    cards = [
        card('en', 'level-liar', 'Level Liar', '$7', 'level-liar.jpg',
             '100 trap rooms in one HTML file, about 120 KB, plain JavaScript with no engine. Commercial licence.',
             'Game source · one HTML file'),
        card('en', 'tiny-planet', 'Tiny Planet', '$7', 'tiny-planet.jpg',
             'A 3D endless runner on a small planet, about 21 KB of WebGL and plain JavaScript. Commercial licence.',
             'Game source · one HTML file'),
        card('en', 'echo-survivors', 'ECHO: Survivors', '$7', 'echo-survivors.jpg',
             'A neon survival arena in one HTML file, about 33 KB of canvas JavaScript, with sound from the browser. Commercial licence.',
             'Game source · one HTML file'),
        card('en', 'echo-cosmos', 'ECHO: Cosmos', '$9', 'echo-cosmos.jpg',
             'A planet merge puzzle in a glass jar, from stardust to the Sun, about 410 KB with layered sound. Commercial licence.',
             'Game source · one HTML file'),
        bundle('en', 'arcade-bundle', 'MD Nexa Arcade Bundle', '$19', 'arcade-source-bundle.jpg',
               'Level Liar, Tiny Planet, ECHO: Survivors and ECHO: Cosmos in one bundle. Four ZIP files, commercial licence, $19 instead of $30.',
               'Bundle · 4 games + source', '/play/level-liar/', 'Level Liar', 'Bundle · save $11'),
        bundle('en', 'echo-universe-bundle', 'ECHO Universe Bundle', '$24', 'echo-universe-bundle.jpg',
               'ECHO, ECHO: Survivors and ECHO: Cosmos in one bundle. Three ZIP files, commercial licence, $24 instead of $35.',
               'Bundle · 3 ECHO games', '/play/echo/', 'ECHO', 'Bundle · save $11'),
    ]
    minis = [
        mini('en', '/products/press-kit/', 'The Press Kit', '$6 · press page + checklist', 'press-kit.jpg',
             'A press page in one HTML file: fact sheet, three descriptions, screenshot and logo slots, English and Arabic with right-to-left. Plus a 42-item printable checklist.',
             GUM + 'press-kit' + UTM.format(s='press-kit', c='store'), 'Buy — $6', 'Open the page'),
        mini('en', '/products/play-rejections/', 'The Play Rejection List', '$3 · four fixes', 'play-rejections.jpg',
             'The four sentences Play review sends a wrapped browser game back with, the wording it uses, the fix for each, and the closed test that holds a new account back.',
             GUM + 'play-rejections' + UTM.format(s='play-rejections', c='store'), 'Buy — $3', 'Open the page', 'press-kit'),
    ]
    return f'''<!-- arcade-new:start -->
<section class="blk" id="own-games">
<div class="wrap">
<p class="eyebrow"><i></i>New &mdash; four games from our own arcade</p>
<h2 class="sec">Play free. Buy the source if you want it.</h2>
<p class="sec">Level Liar, Tiny Planet, ECHO: Survivors and ECHO: Cosmos came out of our own arcade this week. Every one is free in the browser &mdash; no install, no account &mdash; and every one is also a single HTML file with a README and a commercial licence for $7&ndash;$9. Two bundles cost less than buying the singles one by one.</p>
<div class="shopgrid">
{chr(10).join(cards)}
</div>
<h2 class="sec" style="margin-top:52px;font-size:clamp(22px,2.6vw,30px)">Two more files behind the counter</h2>
<div class="shopmini">
{chr(10).join(minis)}
</div>
<p class="fineprint" style="margin-top:18px">Every buy button opens Gumroad checkout with the 20% launch code <b>LAUNCH20</b> already applied. 30-day refund: reply to the receipt and you keep the files.</p>
</div>
</section>
<!-- arcade-new:end -->'''


def own_block_ar():
    cards = [
        card('ar', 'level-liar', 'Level Liar', '٧', 'level-liar.jpg',
             '١٠٠ غرفة فخاخ في ملف HTML واحد بحجم ١٢٠ كيلوبايت، بلا محرّك. ترخيص تجاري.',
             'مصدر اللعبة · ملف HTML واحد'),
        card('ar', 'tiny-planet', 'Tiny Planet', '٧', 'tiny-planet.jpg',
             'عدّاء لا نهائي ثلاثي الأبعاد على كوكب صغير، ملف WebGL واحد بحجم ٢١ كيلوبايت. ترخيص تجاري.',
             'مصدر اللعبة · ملف HTML واحد'),
        card('ar', 'echo-survivors', 'ECHO: Survivors', '٧', 'echo-survivors.jpg',
             'حلبة نجاة نيون: سفينة تطلق النار وحدها، نبضة سونار ومتجر ترقيات. ملف واحد ٣٣ كيلوبايت. ترخيص تجاري.',
             'مصدر اللعبة · ملف HTML واحد'),
        card('ar', 'echo-cosmos', 'ECHO: Cosmos', '٩', 'echo-cosmos.jpg',
             'لغز دمج الكواكب داخل جرة زجاج، من الغبار النجمي إلى الشمس. ملف واحد ٤١٠ كيلوبايت. ترخيص تجاري.',
             'مصدر اللعبة · ملف HTML واحد'),
        bundle('ar', 'arcade-bundle', 'باقة MD Nexa Arcade', '١٩', 'arcade-source-bundle.jpg',
               'الألعاب الأربع الجديدة معاً: Level Liar و Tiny Planet و ECHO: Survivors و ECHO: Cosmos. أربعة ملفات ZIP بترخيص تجاري، ١٩$ بدل ٣٠$.',
               'باقة · ٤ ألعاب + المصدر', '/play/level-liar/', 'Level Liar', 'باقة · وفّر ١١$'),
        bundle('ar', 'echo-universe-bundle', 'باقة ECHO Universe', '٢٤', 'echo-universe-bundle.jpg',
               'ثلاث ألعاب ECHO معاً: ECHO و ECHO: Survivors و ECHO: Cosmos. ثلاثة ملفات ZIP بترخيص تجاري، ٢٤$ بدل ٣٥$.',
               'باقة · ٣ ألعاب ECHO', '/play/echo/', 'ECHO', 'باقة · وفّر ١١$'),
    ]
    minis = [
        mini('ar', '/ar/products/press-kit/', 'حزمة الصحافة', '٦$ · صفحة صحفية وقائمة', 'press-kit.jpg',
             'صفحة صحفية في ملف HTML واحد: بطاقة حقائق، وثلاثة أوصاف، وحقول الصور بمقاساتها، وبالإنجليزية والعربية بترتيب من اليمين. ومعها قائمة ٤٢ فحصاً للطباعة.',
             GUM + 'press-kit' + UTM.format(s='press-kit', c='ar-store'), 'اشترِ — ٦$', 'افتح الصفحة'),
        mini('ar', '/ar/products/play-rejections/', 'قائمة رفض Play', '٣$ · أربعة إصلاحات', 'play-rejections.jpg',
             'الجمل الأربع التي تعيد بها مراجعة Play لعبة متصفح مغلّفة، وسبب كل واحدة والإصلاح الدقيق لها، والاختبار المغلق الذي يعطّل الحساب الجديد.',
             GUM + 'play-rejections' + UTM.format(s='play-rejections', c='ar-store'), 'اشترِ — ٣$', 'افتح الصفحة', 'press-kit'),
    ]
    return f'''<!-- arcade-new:start -->
<section class="blk" id="own-games">
<div class="wrap">
<p class="eyebrow"><i></i>جديد &mdash; أربع ألعاب من أركيدنا</p>
<h2 class="sec">جرّبها مجاناً. واشترِ المصدر إن أردت.</h2>
<p class="sec">Level Liar و Tiny Planet و ECHO: Survivors و ECHO: Cosmos خرجت من أركيدنا هذا الأسبوع. كل واحدة مجانية في المتصفح &mdash; بلا تثبيت وبلا حساب &mdash; وكل واحدة أيضاً ملف HTML واحد مع README وترخيص تجاري بـ٧ إلى ٩ دولارات. والباقتان أوفر من شراء الألعاب فرادى.</p>
<div class="shopgrid">
{chr(10).join(cards)}
</div>
<h2 class="sec" style="margin-top:52px;font-size:clamp(22px,2.6vw,30px)">ملفان آخران خلف المنضدة</h2>
<div class="shopmini">
{chr(10).join(minis)}
</div>
<p class="fineprint" style="margin-top:18px">كل زر شراء يفتح دفع Gumroad مع كود الإطلاق <b>LAUNCH20</b> مطبّقاً (خصم ٢٠٪). استرجاع ٣٠ يوماً: ردّ على الإيصال وتحتفظ بالملفات.</p>
</div>
</section>
<!-- arcade-new:end -->'''


def itemlist(lang):
    names = {
        'play-launch-kit': 'Play Launch Kit', 'game-kit': 'MD Nexa Game Kit', 'landing-kit': 'MD Nexa Landing Kit',
        'nexa-dodge': 'Nexa Dodge', 'trailer-kit': 'The Trailer Kit', 'press-kit': 'The Press Kit',
        'launch-copy-pack': 'The Launch Copy Pack', 'play-rejections': 'The Play Rejection List', 'echo': 'ECHO',
        'level-liar': 'Level Liar', 'tiny-planet': 'Tiny Planet', 'echo-survivors': 'ECHO: Survivors',
        'echo-cosmos': 'ECHO: Cosmos', 'arcade-bundle': 'MD Nexa Arcade Bundle', 'echo-universe-bundle': 'ECHO Universe Bundle',
    }
    items = [{'@type': 'ListItem', 'position': i + 1, 'name': names[s], 'url': f'https://mdnexa.online/products/{s}/'}
             for i, (s, _, _) in enumerate(PAID)]
    items.append({'@type': 'ListItem', 'position': len(items) + 1, 'name': 'Arcade licence — the 37 studio games, white-label',
                  'url': 'https://mdnexa.online/store/#arcade-licence'})
    items.append({'@type': 'ListItem', 'position': len(items) + 1, 'name': 'The Launch Audit (free)', 'url': 'https://mdnexa.online/products/launch-audit/'})
    items.append({'@type': 'ListItem', 'position': len(items) + 1, 'name': 'Play Graphics Pack (free)', 'url': 'https://mdnexa.online/free/play-graphics/'})
    name = 'متجر MD Nexa — ١٨ منتجاً رقمياً' if lang == 'ar' else 'MD Nexa Store — 18 digital products'
    data = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': name, 'numberOfItems': len(items),
            'itemListOrder': 'https://schema.org/ItemListOrderAscending', 'itemListElement': items}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + '</script>'


def rep(s, old, new, count=1, files=''):
    if old not in s:
        if new in s:
            return s
        raise SystemExit(f'MISSING in {files}: {old[:90]!r}')
    return s.replace(old, new, count)


def patch_store(f, lang):
    p = ROOT / f
    s = p.read_text(encoding='utf-8')
    if '/assets/store.css' not in s:
        s = rep(s, '<link rel="stylesheet" href="/assets/site.css">',
                '<link rel="stylesheet" href="/assets/site.css">\n<link rel="stylesheet" href="/assets/store.css">', files=f)
    s = re.sub(r'<!-- arcade-new:start -->.*?<!-- arcade-new:end -->', own_block_en() if lang == 'en' else own_block_ar(), s, flags=re.S)
    s = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema\.org", "@type": "ItemList".*?</script>', itemlist(lang), s, count=1, flags=re.S)
    if lang == 'en':
        s = rep(s, 'The eight paid files together come to <b>$116.40</b> &mdash; $130 at list price.',
                f'The fifteen paid files together come to <b>${PAID_TOTAL}</b> &mdash; ${round(PAID_TOTAL * 0.8, 2):.2f} with LAUNCH20.', files=f)
        s = rep(s, 'allows is the same across all eight', 'allows is the same across all fifteen', files=f)
        s = rep(s, 'Nine files and one licence, ten different problems.', 'Fifteen paid files, two free files and one licence. Every problem has a file.', files=f)
        s = rep(s, '<h2 class="sec">41 games, under your name.</h2>', f'<h2 class="sec">{OWN} games, under your name.</h2>', files=f)
        s = rep(s, 'The arcade lists 74 games and 41 of them are ours:', f'The arcade lists {TOTAL} games and {OWN} of them are ours:', files=f)
        s = rep(s, 'Those 41 are the ones we can license outright', f'Those {OWN} are the ones we can license outright', files=f)
        s = rep(s, 'All 41 studio games', f'All {OWN} studio games', files=f)
        s = rep(s, 'The other 99 games in the arcade', f'The other {OTHER} games in the arcade', files=f)
        s = rep(s, 'One licence, seven files, no tiers', 'One licence, every file, no tiers', files=f)
        s = rep(s, 'it is the same line in all seven products', 'it is the same line in all fifteen products', files=f)
        # pick list: add the new games and bundles
        anchor = '      <a href="/products/play-rejections/">'
        extra = ('      <a href="#arcade-bundle"><b>I want four finished games and their source, cheaper together.</b><span>MD Nexa Arcade Bundle</span><em>$19</em></a>\n'
                 '      <a href="#echo-universe-bundle"><b>I want every ECHO game in one go.</b><span>ECHO Universe Bundle</span><em>$24</em></a>\n'
                 '      <a href="#own-games"><b>I want a quirky trap platformer, or a tiny 3D planet runner.</b><span>Level Liar · Tiny Planet</span><em>$7</em></a>\n'
                 '      <a href="#press-kit"><b>I need a press page with my facts, logo and screenshots.</b><span>The Press Kit</span><em>$6</em></a>\n')
        if 'href="#arcade-bundle"' not in s:
            s = rep(s, anchor, extra + anchor, files=f)
    else:
        s = rep(s, 'الملفات المدفوعة الثمانية معاً تساوي <b>١١٦٫٤٠ دولاراً</b> — و١٣٠ بالسعر الأصلي.',
                'الملفات المدفوعة الخمسة عشر معاً تساوي <b>٢٠٩ دولارات</b> — و<b>١٦٧٫٢٠ دولاراً</b> بكود LAUNCH20.', files=f)
        s = rep(s, 'الترخيص واحد في التسعة كلها', 'الترخيص واحد في الخمسة عشر كلها', files=f)
        s = rep(s, '<h2 class="sec">٤١ لعبة، باسمك.</h2>', f'<h2 class="sec">{_ar(OWN)} لعبة، باسمك.</h2>', files=f)
        s = rep(s, 'الأركيد يعرض ٧٤ لعبة، منها ٤١ لنا:', f'الأركيد يعرض {_ar(TOTAL)} لعبة، منها {_ar(OWN)} لنا:', files=f)
        s = rep(s, 'هذه الـ٤١ هي التي نستطيع ترخيصها فعلاً', f'هذه الـ{_ar(OWN)} هي التي نستطيع ترخيصها فعلاً', files=f)
        s = rep(s, 'ألعاب الاستوديو الـ٤١ كلها', f'ألعاب الاستوديو الـ{_ar(OWN)} كلها', files=f)
        # remaining stale count (other games) if present
        s = s.replace('والـ٩٩ لعبة الأخرى', f'والـ{_ar(OTHER)} لعبة الأخرى')
        s = s.replace('الـ٩٩ لعبة', f'الـ{_ar(OTHER)} لعبة')
    p.write_text(s, encoding='utf-8')
    print('patched', f, len(s))


AR_D = {0: '٠', 1: '١', 2: '٢', 3: '٣', 4: '٤', 5: '٥', 6: '٦', 7: '٧', 8: '٨', 9: '٩'}


def _ar(n):
    return ''.join(AR_D[int(c)] for c in str(n))


def patch_products(f, lang):
    p = ROOT / f
    s = p.read_text(encoding='utf-8')
    if lang == 'en':
        if '/products/press-kit/' not in s:
            new_cards = '''<a class="pitem" data-t="kit" data-name="press kit press page media kit html template english arabic fact sheet screenshots checklist gumroad" href="/products/press-kit/">
<div class="thumb"><img src="/assets/covers/press-kit.jpg" alt="The Press Kit — a press page in one HTML file" loading="lazy" decoding="async" width="1280" height="720"></div>
<div class="body"><p class="meta">Kit · Press page</p><h3>The Press Kit</h3><p>A press page in one HTML file: fact sheet, three descriptions, screenshot and logo slots, English and Arabic with right-to-left, plus a 42-item checklist. $6.</p><p class="price">$6 <em>Gumroad</em></p></div>
</a>
<a class="pitem" data-t="kit" data-name="play rejection list webview google play rejected four reasons fix closed test gumroad" href="/products/play-rejections/">
<div class="thumb"><img src="/assets/covers/play-rejections.jpg" alt="The Play Rejection List — four reasons a WebView game is sent back" loading="lazy" decoding="async" width="1280" height="720"></div>
<div class="body"><p class="meta">Guide · Gumroad</p><h3>The Play Rejection List</h3><p>Four reasons Play review sends a WebView game back, the wording it uses and the fix for each — plus the closed test that holds a new account back. $3.</p><p class="price">$3 <em>Gumroad</em></p></div>
</a>
'''
            anchor = '<a class="pitem" data-t="kit" data-name="trailer kit'
            s = rep(s, anchor, new_cards + anchor, files=f)
        s = rep(s, 'All 24</button>', 'All 26</button>', files=f)
        s = rep(s, '<span>24 products</span>', '<span>26 products</span>', files=f)
        s = rep(s, '41 of them ours, six new game sources and two bundles', '37 of them ours, four new game sources and two new bundles', files=f)
        s = rep(s, '<h1 class="display">All products</h1>', '<h1 class="display">All products</h1>', files=f)  # anchor check
    else:
        if '/ar/products/press-kit/' not in s:
            new_cards = '''<a class="pitem" data-t="kit" data-name="حزمة الصحافة صفحة صحفية ملف واحد عربية إنجليزية بطاقة حقائق قائمة gumroad" href="/ar/products/press-kit/">
<div class="thumb"><img src="/assets/covers/press-kit.jpg" alt="حزمة الصحافة — صفحة صحفية في ملف HTML واحد" loading="lazy" decoding="async" width="1280" height="720"></div>
<div class="body"><p class="meta">حزمة · صفحة صحفية</p><h3>حزمة الصحافة</h3><p>صفحة صحفية في ملف HTML واحد: بطاقة حقائق، وثلاثة أوصاف، وحقول الصور بمقاساتها، وبالإنجليزية والعربية بترتيب من اليمين، ومعها قائمة ٤٢ فحصاً. ٦ دولارات.</p><p class="price">٦ دولارات <em>Gumroad</em></p></div>
</a>
<a class="pitem" data-t="kit" data-name="قائمة رفض play جوجل بلاي webview أسباب الرفض الإصلاح اختبار مغلق gumroad" href="/ar/products/play-rejections/">
<div class="thumb"><img src="/assets/covers/play-rejections.jpg" alt="قائمة رفض Play — أربعة أسباب تعيد بها Play لعبة WebView" loading="lazy" decoding="async" width="1280" height="720"></div>
<div class="body"><p class="meta">دليل · Gumroad</p><h3>قائمة رفض Play</h3><p>أربعة أسباب تعيد بها مراجعة Play لعبة WebView، بنصّ الرسالة وسبب كل سبب والإصلاح الدقيق، ومعها الاختبار المغلق الذي يعطّل الحساب الجديد. ٣ دولارات.</p><p class="price">٣ دولارات <em>Gumroad</em></p></div>
</a>
'''
            anchor = '<a class="pitem" data-t="free" data-name="حزمة الفيديو'
            s = rep(s, anchor, new_cards + anchor, files=f)
        s = rep(s, 'الكل ٢٣</button>', 'الكل ٢٥</button>', files=f)
        s = rep(s, '<span>٢٣ منتجاً</span>', '<span>٢٥ منتجاً</span>', files=f)
        # trailer kit is paid now, not "free now"
        s = s.replace('data-t="free" data-name="حزمة الفيديو تسجيل لعبة', 'data-t="kit" data-name="حزمة الفيديو تسجيل لعبة')
        s = s.replace('وصورة غلاف — مجاناً الآن، و٧ دولارات حين يُفتح الدفع.</p><p class="price">مجاني الآن <em>٧ دولارات لاحقاً</em></p>',
                      'وصورة غلاف — ٧ دولارات، دفعة واحدة، وترخيص تجاري.</p><p class="price">٧ دولارات <em>Gumroad</em></p>')
    p.write_text(s, encoding='utf-8')
    print('patched', f, len(s))


if __name__ == '__main__':
    patch_store('store/index.html', 'en')
    patch_store('ar/store/index.html', 'ar')
    patch_products('products/index.html', 'en')
    patch_products('ar/products/index.html', 'ar')
    print(f'games total={TOTAL} own={OWN} other={OTHER} paid={len(PAID)} sum=${PAID_TOTAL}')
