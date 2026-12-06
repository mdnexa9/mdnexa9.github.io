#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Give the homepage three doors: the arcade, the store, Google Play.

The old homepage opened with two buttons and then a bento whose largest pane was
the four Google Play apps — so a visitor who came for a free browser game met a
page about apps they would have to install. The arcade was three text rows in a
side column.

This rewrites the body of index.html and ar/index.html around what is actually
free and immediate:

  hero        three buttons: Play now (173 games) · The store · Google Play
  #play       ten covers from the arcade, twenty-two of the 173 games are ours
  #store      the four things we sell, with prices on the card
  #products   the free Play apps, kept but no longer first
  #studio     unchanged

Only the region between <main> and </main> is replaced, and the free-stuff block
that pp_home_free.py owns sits outside it, untouched.

Run from the repo root: python3 .github/scripts/pp_home_doors.py
Idempotent: the <main> is rebuilt from this file every run.
"""
import os
import re

MARK = 'data-home="doors"'

CSS = """<style id="doors-css">
/* three doors under the headline */
.cta.three{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-top:24px;max-width:600px}
.cta.three .btn{justify-content:center;text-align:center;padding:12px 12px;font-size:13.6px;white-space:nowrap}
@media(max-width:760px){.cta.three{grid-template-columns:1fr 1fr}.cta.three .btn:first-child{grid-column:1/-1}}
@media(max-width:430px){.cta.three .btn{font-size:12.4px;padding:11px 6px;white-space:normal}}
/* arcade covers */
.agrid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px;margin:24px 0 0}
.agame{position:relative;display:block;border-radius:14px;overflow:hidden;border:1px solid var(--line);background:#0a0e1a;aspect-ratio:1;line-height:0;text-decoration:none}
.agame img{width:100%;height:100%;object-fit:cover;transition:transform .4s ease}
.agame:hover img{transform:scale(1.05)}
.agame .nm{position:absolute;inset:auto 0 0 0;padding:26px 12px 10px;background:linear-gradient(to top,rgba(5,6,12,.95),rgba(5,6,12,.45) 58%,transparent);color:#eef2ff;font-size:12.8px;font-weight:650;line-height:1.25;text-align:start;z-index:1}
.agame .k{position:absolute;top:9px;inset-inline-start:9px;z-index:1;font-size:9.5px;letter-spacing:.12em;text-transform:uppercase;background:rgba(6,9,18,.74);border:1px solid rgba(255,255,255,.16);color:#cfd8ee;padding:3px 7px;border-radius:999px}
.agame:hover{border-color:#33405e}
.blk-foot{display:flex;flex-wrap:wrap;align-items:center;gap:8px 16px;margin-top:22px}
.blk-foot span{color:var(--muted);font-size:13.2px}
/* store cards */
.sgrid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin-top:22px}
.scard{display:flex;flex-direction:column;gap:7px;padding:18px;border:1px solid var(--line);border-radius:18px;background:var(--panel2);text-decoration:none;color:inherit;transition:border-color .2s,transform .2s}
.scard:hover{border-color:#33405e;transform:translateY(-1px)}
.scard .pr{font-size:25px;font-weight:750;letter-spacing:-.02em;color:#5ee7ff;line-height:1}
.scard h3{margin:2px 0 0;font-size:15.6px;letter-spacing:-.01em}
.scard p{margin:0;font-size:13.2px;line-height:1.5;color:var(--muted)}
.scard .go{margin-top:auto;padding-top:8px;font-size:12.4px;color:#9fb0ff}
.onegame{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px;margin:16px 0 0;font-size:13.4px;color:var(--muted)}
.onegame a{color:var(--text);text-decoration:none;border-bottom:1px solid #2d3a63}
.onegame a:hover{color:#5ee7ff;border-bottom-color:#5ee7ff}
/* four Play apps across one row — .pgrid has no display of its own */
.pane .pgrid.four{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}
@media(max-width:1180px){.pane .pgrid.four{grid-template-columns:repeat(2,minmax(0,1fr))}.sgrid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:980px){.agrid{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:620px){.agrid{grid-template-columns:1fr 1fr;gap:9px}.agrid .agame:nth-child(n+7){display:none}.sgrid{grid-template-columns:1fr}.pane .pgrid.four{grid-template-columns:1fr}}
</style>"""

# slug, label EN, label AR
GAMES = [
    ("tiny-world", "World", "عالم"),
    ("dodge", "Reflex", "ردّ فعل"),
    ("hole-city", "Arcade", "صالة"),
    ("hexapipes", "Puzzle", "ألغاز"),
    ("neon-runner", "Runner", "عدو"),
    ("2048", "Numbers", "أرقام"),
    ("neon-snake", "Classic", "كلاسيك"),
    ("turbo-drift", "Racing", "سباق"),
    ("memory-grid", "Memory", "ذاكرة"),
    ("kalima", "Words", "كلمات"),
]

TITLES = {
    "tiny-world": ("TinyWorld", "TinyWorld"),
    "dodge": ("Neon Dodge", "Nexa Dodge"),
    "hole-city": ("Hole City", "Hole City"),
    "hexapipes": ("Pipeworks 3D", "Pipeworks 3D"),
    "neon-runner": ("Neon Runner", "Neon Runner"),
    "2048": ("2048", "2048"),
    "neon-snake": ("Neon Snake", "Neon Snake"),
    "turbo-drift": ("Turbo Drift", "Turbo Drift"),
    "memory-grid": ("Memory Grid 3D", "Memory Grid 3D"),
    "kalima": ("Kalima", "كلمة"),
}


def arcade(ar):
    out = []
    for slug, tag_en, tag_ar in GAMES:
        name = TITLES[slug][1 if ar else 0]
        tag = tag_ar if ar else tag_en
        alt = ("لقطة من %s" % name) if ar else ("Screenshot of %s" % name)
        out.append(
            '<a class="agame" href="/play/%s/"><img src="/play/covers/%s.jpg" alt="%s" loading="lazy" width="480" height="480">'
            '<span class="k">%s</span><span class="nm">%s</span></a>' % (slug, slug, alt, tag, name)
        )
    return "\n".join(out)


STORES = {
    False: [
        ("$39", "MD Nexa Game Kit", "Five complete browser games — the HTML, the CSS and the JavaScript, commented so you can change the rules.", "https://nexa1.gumroad.com/l/game-kit", "On Gumroad"),
        ("$29", "MD Nexa Landing Kit", "The kind of page you are reading: sections, a price table, and the CSS that keeps it readable on a phone.", "https://nexa1.gumroad.com/l/landing-kit", "On Gumroad"),
        ("$5", "The Launch Copy Pack", "The store page, the launch posts and the follow-up emails, written once and reused.", "https://nexa1.gumroad.com/l/launch-copy-pack", "On Gumroad"),
        ("Free", "The Launch Audit", "Forty-eight checks to run before you press publish.", "https://nexa1.gumroad.com/l/launch-audit", "On Gumroad"),
    ],
    True: [
        ("٣٩ دولاراً", "حزمة ألعاب MD Nexa", "خمس ألعاب كاملة: الـHTML والـCSS والـJavaScript، معلّقة بحيث تستطيع تغيير القواعد.", "https://nexa1.gumroad.com/l/game-kit", "على Gumroad"),
        ("٢٩ دولاراً", "حزمة صفحات الهبوط", "صفحة من نوع هذه: أقسام، جدول أسعار، والـCSS الذي يبقيها مقروءة على الهاتف.", "https://nexa1.gumroad.com/l/landing-kit", "على Gumroad"),
        ("٥ دولارات", "حزمة نصوص الإطلاق", "صفحة المنتج، ومنشورات الإطلاق، ورسائل المتابعة — تُكتب مرة وتُستخدم مراراً.", "https://nexa1.gumroad.com/l/launch-copy-pack", "على Gumroad"),
        ("مجاناً", "تدقيق الإطلاق", "ثمانية وأربعون فحصاً قبل أن تضغط نشر.", "https://nexa1.gumroad.com/l/launch-audit", "على Gumroad"),
    ],
}

APPS = {
    False: [
        ("/md-darkflow/", "EwGoiVShhbIgD8r6Z5tNQuB69IH5POex7WTQd1b5W-CDrGgs-TOarmKCTr7rviQ1oI8=w1200", "MD Darkflow key art", "Puzzle · Android", "MD Darkflow", "Tap an arrow out of the board when its path is clear. A hundred levels, three hearts."),
        ("/md-boltmaster/", "EOpc2deXIaDpmEWtNEsp5xJWX-EBV4wKI86L8iG7gwfefNr_vZPuMTAAyCvAu6NNsPukH1WJy0qylEiKV6WCssM=w1200", "MD Bolt Master key art", "Puzzle · Android", "MD Bolt Master", "Sort every colour onto its own screw: graded boards, stars, and a daily board."),
        ("/md-corpses/", "GzHzL2VDNQCNln8oRg0lk77uZw_iUSq5AMGS5iJCJO3VaHBuJMBjMAPRPrItG0MEP4ebjS5tCZmk7Md6j5X1YA=w1200", "MD Corpses key art", "Game · Android", "MD Corpses", "A ragdoll climb where every fall leaves a body, and the bodies become the bridge."),
        ("/md-work/", "FJi0GJN3tft3242F5FSrswH8puUx8b-nNjKNqtMpOks88URYHXkKdwaU6h0qjoziCXhg2a14qLlypZJ7GL2I52E=w1200", "MD Work key art", "Tool · Android", "MD Work", "A day-rate notebook for freelancers: log a day, read the month, send a clean figure."),
    ],
    True: [
        ("/ar/md-darkflow/", "EwGoiVShhbIgD8r6Z5tNQuB69IH5POex7WTQd1b5W-CDrGgs-TOarmKCTr7rviQ1oI8=w1200", "MD Darkflow", "ألغاز · أندرويد", "MD Darkflow", "أخرج السهم من اللوحة إن كان طريقه واضحاً. مئة مستوى وثلاثة قلوب."),
        ("/ar/md-boltmaster/", "EOpc2deXIaDpmEWtNEsp5xJWX-EBV4wKI86L8iG7gwfefNr_vZPuMTAAyCvAu6NNsPukH1WJy0qylEiKV6WCssM=w1200", "MD Bolt Master", "ألغاز · أندرويد", "MD Bolt Master", "رتّب كل لون على برغيه: لوحات متدرّجة، نجوم، ولوحة يومية."),
        ("/ar/md-corpses/", "GzHzL2VDNQCNln8oRg0lk77uZw_iUSq5AMGS5iJCJO3VaHBuJMBjMAPRPrItG0MEP4ebjS5tCZmk7Md6j5X1YA=w1200", "MD Corpses", "لعبة · أندرويد", "MD Corpses", "تسلّق دمية: كل سقوط يترك جسداً، والأجساد تصبح الجسر إلى السطح."),
        ("/ar/md-work/", "FJi0GJN3tft3242F5FSrswH8puUx8b-nNjKNqtMpOks88URYHXkKdwaU6h0qjoziCXhg2a14qLlypZJ7GL2I52E=w1200", "MD Work", "أداة · أندرويد", "MD Work", "دفتر أجر يومي للمستقلين: سجّل اليوم، واقرأ الشهر، وسلّم رقماً واضحاً."),
    ],
}


def store_cards(ar):
    out = []
    for price, name, desc, url, go in STORES[ar]:
        out.append(
            '<a class="scard" href="%s" rel="noopener"><span class="pr">%s</span><h3>%s</h3><p>%s</p>'
            '<span class="go">%s ↗</span></a>' % (url, price, name, desc, go)
        )
    return "\n".join(out)


def app_cards(ar):
    out = []
    for href, img, alt, meta, name, desc in APPS[ar]:
        src = img if img.startswith("/") else "https://lh3.googleusercontent.com/" + img
        out.append(
            '<a class="pitem" href="%s">\n<div class="thumb wide"><img src="%s" alt="%s" loading="lazy"></div>\n'
            '<div class="body"><p class="meta">%s</p><h3>%s</h3><p>%s</p><p class="price">%s</p></div>\n</a>'
            % (href, src, alt, meta, name, desc, "مجاني <em>على Google Play</em>" if ar else "Free <em>on Google Play</em>")
        )
    return "\n".join(out)


def mosaic(ar):
    if ar:
        tiles = [
            ('/play/tiny-world/', "tiny-world", "TinyWorld — ثلاث جزر", "span2"),
            ('/play/dodge/', "dodge", "Nexa Dodge", "small"),
            ('/play/neon-runner/', "neon-runner", "Neon Runner", "small"),
        ]
    else:
        tiles = [
            ('/play/tiny-world/', "tiny-world", "TinyWorld — a 3D island you can walk", "span2"),
            ('/play/dodge/', "dodge", "Neon Dodge", "small"),
            ('/play/neon-runner/', "neon-runner", "Neon Runner", "small"),
        ]
    return "\n".join(
        '<a class="tile %s" href="%s"><img src="/play/covers/%s.jpg" alt="%s" loading="%s"><span>%s</span></a>'
        % (cls, href, slug, txt, "eager" if cls == "span2" else "lazy", txt)
        for href, slug, txt, cls in tiles
    )


def main_html(ar):
    if ar:
        return """<main %s>
<section class="hero split"><div class="wrap hgrid">
<div class="hcopy">
<p class="eyebrow"><i></i>استوديو ومتجر</p>
<h1 class="display">تطبيقات وألعاب وحزم.<br><em>تبقى لك.</em></h1>
<p class="lead">١٧٣ لعبة تفتح في التبويب الذي بيدك الآن، وأربعة تطبيقات مجانية على Google Play، والكود الذي بُني بها كله يُشترى مرة واحدة على Gumroad. بلا حساب، وبلا اشتراك، وبلا إعلان قبل أول حركة.</p>
<div class="cta three"><a class="btn" href="/play/">العب الآن · ١٧٣ لعبة</a><a class="btn" href="/ar/store/">المتجر · من ٥ دولارات</a><a class="btn ghost" href="https://play.google.com/store/apps/developer?id=MD+Nexa" rel="noopener">Google Play · تطبيقات مجانية</a></div>
<div class="trust"><span>بلا حساب</span><span>١٧٣ لعبة في المتصفح</span><span>الحزم من ٥ دولارات</span><span>ترخيص تجاري</span></div>
</div>
<div class="hmosaic">
%s
</div>
</div></section>

<section class="bento-blk"><div class="wrap"><div class="bento">

<div class="pane span2" id="play" style="scroll-margin-top:96px">
<p class="eyebrow"><i></i>العب الآن · مجاني · بلا تثبيت</p>
<h2 class="sec">١٧٣ لعبة في التبويب الذي بيدك</h2>
<p class="sec">اضغط واحدة وتبدأ: بلا تنزيل، بلا حساب، وبلا إعلان قبل الحركة الأولى. اثنتان وعشرون منها كودنا، والباقي كلاسيكيات مفتوحة المصدر نستضيفها هنا.</p>
<div class="agrid">
%s
</div>
<div class="blk-foot"><a class="btn" href="/play/">افتح صالة الألعاب</a><span>ابحث في ١٧٣ لعبة بالاسم أو بالمزاج — الصالة تصفّي أثناء الكتابة.</span></div>
</div>

<div class="pane span2" id="store">
<p class="eyebrow"><i></i>المتجر</p>
<h2 class="sec">حزم وأدوات تملكها</h2>
<p class="sec">كود مصدر يُشترى مرة واحدة على Gumroad، بترخيص تجاري واسترجاع ٣٠ يوماً. الحزمة ملف تنزّله وتملكه — بلا اشتراك، وبلا خادم تراخيص، وبلا زر نستطيع إطفاءه لاحقاً.</p>
<div class="sgrid">
%s
</div>
<p class="onegame"><span>تريد لعبة واحدة فقط؟</span><a href="https://nexa1.gumroad.com/l/nexa-dodge" rel="noopener">Nexa Dodge — ١٢ دولاراً ↗</a></p>
<div class="cta"><a class="btn" href="/ar/store/">زيارة المتجر</a><a class="btn ghost" href="https://nexa1.gumroad.com" rel="noopener">Gumroad ↗</a><a class="btn ghost" href="https://nexa1.gumroad.com/affiliates" rel="noopener">الشراكة بالعمولة</a></div>
</div>

<div class="pane span2" id="products">
<p class="eyebrow"><i></i>على Google Play</p>
<h2 class="sec">أربعة تطبيقات مجانية</h2>
<p class="sec">كلها بلا حساب وبلا اشتراك وبلا إعلان بينك وبين ما فتحته. تُثبَّت من المتجر، وتعمل دون إنترنت.</p>
<div class="pgrid four">
%s
</div>
<div class="cta"><a class="btn ghost" href="https://play.google.com/store/apps/developer?id=MD+Nexa" rel="noopener">كل التطبيقات على Google Play ↗</a><a class="btn ghost" href="/ar/products/">صفحاتها هنا</a></div>
</div>

<div class="pane span2" id="studio">
<p class="eyebrow"><i></i>الاستوديو</p>
<h2 class="sec">صغير، مستقل، وبطيء عن قصد</h2>
<p class="sec">خطّان للعمل ومعيار واحد: تطبيقات وألعاب يستخدمها الناس مجاناً، وحزم يملكها الناس كاملة. لا شيء منهما يطلب حساباً.</p>
<div class="grid3">
<div class="card"><span class="num">٠١</span><h3>منتج واحد في كل مرة</h3><p>نُنهي منتجاً قبل بدء التالي. التحديثات إصلاحات وصقل، لا مطاردة محتوى لا ينتهي.</p></div>
<div class="card"><span class="num">٠٢</span><h3>مكتوب بأيدي بشر</h3><p>كل قائمة وكل صفحة متجر وكل دليل يُكتب ويُراجع في كل لغة نُصدر بها، والعربية منها.</p></div>
<div class="card"><span class="num">٠٣</span><h3>تحتفظ بما تشتريه</h3><p>الحزمة ملف تنزّله وتملكه. بلا اشتراك، وبلا خادم تراخيص، وبلا زر نستطيع إطفاءه لاحقاً.</p></div>
</div>
<div class="cta"><a class="btn ghost" href="/company/">عن الاستوديو</a><a class="btn ghost" href="/support/">تواصل</a></div>
</div>

</div></div></section>
</main>""" % (MARK, mosaic(True), arcade(True), store_cards(True), app_cards(True))

    return """<main %s>
<section class="hero split"><div class="wrap hgrid">
<div class="hcopy">
<p class="eyebrow"><i></i>Studio and store</p>
<h1 class="display">Apps and games.<br><em>Yours to keep.</em></h1>
<p class="lead">173 browser games open in the tab you already have, four apps are free on Google Play, and the source behind all of it is sold once on Gumroad. No account, no subscription, and no advert before the first move.</p>
<div class="cta three"><a class="btn" href="/play/">Play now · 173 games</a><a class="btn" href="/store/">The store · from $5</a><a class="btn ghost" href="https://play.google.com/store/apps/developer?id=MD+Nexa" rel="noopener">Google Play · free apps</a></div>
<div class="trust"><span>No account</span><span>173 browser games</span><span>Kits from $5</span><span>Commercial licence</span></div>
</div>
<div class="hmosaic">
%s
</div>
</div></section>

<section class="bento-blk"><div class="wrap"><div class="bento">

<div class="pane span2" id="play" style="scroll-margin-top:96px">
<p class="eyebrow"><i></i>Play now · free · no install</p>
<h2 class="sec">173 games in the tab you already have</h2>
<p class="sec">Press one and it starts: no download, no account, no advert before the first move. Twenty-two of them are our own code; the rest are open-source classics we host here.</p>
<div class="agrid">
%s
</div>
<div class="blk-foot"><a class="btn" href="/play/">Open the arcade</a><span>Search 173 games by name or by mood — the arcade filters as you type.</span></div>
</div>

<div class="pane span2" id="store">
<p class="eyebrow"><i></i>The store</p>
<h2 class="sec">Source you keep</h2>
<p class="sec">Bought once on Gumroad, with a commercial licence and a 30-day refund. The kit is a file you download and own — no subscription, no licence server, nothing we can switch off later.</p>
<div class="sgrid">
%s
</div>
<p class="onegame"><span>Just want one game?</span><a href="https://nexa1.gumroad.com/l/nexa-dodge" rel="noopener">Neon Dodge — $12 ↗</a></p>
<div class="cta"><a class="btn" href="/store/">Visit the store</a><a class="btn ghost" href="https://nexa1.gumroad.com" rel="noopener">Gumroad ↗</a><a class="btn ghost" href="https://nexa1.gumroad.com/affiliates" rel="noopener">Affiliates</a></div>
</div>

<div class="pane span2" id="products">
<p class="eyebrow"><i></i>On Google Play</p>
<h2 class="sec">Four apps, free</h2>
<p class="sec">No account, no subscription, and no advert between you and what you opened. Installed from the store, and they keep working offline.</p>
<div class="pgrid four">
%s
</div>
<div class="cta"><a class="btn ghost" href="https://play.google.com/store/apps/developer?id=MD+Nexa" rel="noopener">All of them on Google Play ↗</a><a class="btn ghost" href="/products/">Their pages here</a></div>
</div>

<div class="pane span2" id="studio">
<p class="eyebrow"><i></i>The studio</p>
<h2 class="sec">Independent, small, and deliberately slow</h2>
<p class="sec">MD Nexa is a software studio, not a publisher with a catalogue. The apps and games are free, the kits are paid once, and none of it asks you to create an account before you can use it.</p>
<div class="grid3">
<div class="card"><span class="num">01</span><h3>One product at a time</h3><p>We finish a game before starting the next one. Updates are bugs and refinements, not a content treadmill.</p></div>
<div class="card"><span class="num">02</span><h3>Written by people</h3><p>Every menu and every store page is written and checked in each of the fourteen languages we ship.</p></div>
<div class="card"><span class="num">03</span><h3>Your data stays yours</h3><p>No account is needed to play. Nothing is synced to us unless a product says so on its own page.</p></div>
</div>
<div class="cta"><a class="btn ghost" href="/studio/">About the studio</a><a class="btn ghost" href="/contact/">Contact</a></div>
</div>

</div></div></section>
</main>""" % (MARK, mosaic(False), arcade(False), store_cards(False), app_cards(False))


DESC = {
    "index.html": ('content="MD Nexa ships free apps and games on Google Play, and sells complete source kits on Gumroad. Free browser games, one-time prices, no account."',
                   'content="MD Nexa: 173 free browser games, four free apps on Google Play, and the source kits behind them on Gumroad. One-time prices, no account."'),
}


def patch(path, ar):
    if not os.path.exists(path):
        return False
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    body = main_html(ar)
    if MARK in text:
        start = text.find("<main %s>" % MARK)
        end = text.find("</main>", start)
        if start == -1 or end == -1:
            print("%s: main not found" % path)
            return False
        new = text[:start] + body + text[end + len("</main>"):]
    else:
        start = text.find("<main>")
        end = text.find("</main>", start)
        if start == -1 or end == -1:
            print("%s: no <main> to replace" % path)
            return False
        new = text[:start] + body + text[end + len("</main>"):]

    if '<style id="doors-css">' in new:
        new = re.sub(r'<style id="doors-css">.*?</style>', lambda m: CSS, new, count=1, flags=re.S)
    else:
        new = new.replace("</head>", CSS + "</head>", 1)

    for src, dst in [(DESC["index.html"][0], DESC["index.html"][1])] if path == "index.html" else []:
        new = new.replace(src, dst)

    if new != text:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(new)
        print("%s: rewritten (%d bytes)" % (path, len(new)))
    else:
        print("%s: unchanged" % path)
    return True


def main():
    ok = patch("index.html", False)
    ok = patch("ar/index.html", True) and ok
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
