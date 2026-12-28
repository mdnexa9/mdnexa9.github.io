#!/usr/bin/env python3
"""Add a 'Get the source code' bar and panel to the play pages of the five
games that are sold as source on Gumroad.

Idempotent: pages that already carry data-src-cta are skipped.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

GAMES = {
    "level-liar": dict(name="Level Liar", price="7", ar_price="٧ دولار"),
    "tiny-planet": dict(name="Tiny Planet", price="7", ar_price="٧ دولار"),
    "echo-survivors": dict(name="ECHO: Survivors", price="7", ar_price="٧ دولار"),
    "echo-cosmos": dict(name="ECHO: Cosmos", price="9", ar_price="٩ دولارات"),
    "echo": dict(name="ECHO", price="19", ar_price="١٩ دولاراً"),
    "ink-road": dict(name="Ink Road", price="7", ar_price="٧ دولار"),
    "merge-lab": dict(name="Merge Lab", price="0.99", ar_price="٠٫٩٩ دولار"),
    "echo-blocks": dict(name="ECHO: Blocks", price="9", ar_price="٩ دولارات"),
    "flip-rush": dict(name="Flip Rush", price="7", ar_price="٧ دولار"),
    "rubber-grab": dict(name="Rubber Grab", price="7", ar_price="٧ دولار"),
    "one-shot": dict(name="One Shot", price="7", ar_price="٧ دولار"),
    "loop": dict(name="Loop", price="7", ar_price="٧ دولار"),
}

CSS = ('<style id="src-cta-css">'
       '.srcbar{font-size:13.5px;color:#a7a3c8;margin:0 0 16px}'
       '.srcbar a{color:#38e8ff;font-weight:700;text-decoration:underline;text-underline-offset:3px}'
       '.srcbtn{display:inline-flex;align-items:center;font-weight:700;font-size:14.5px;padding:12px 22px;'
       'border-radius:999px;border:1px solid #2a2648;color:#e9e6ff;background:rgba(12,10,30,.7)}'
       '.srcbtn:hover{border-color:#38e8ff;color:#fff}'
       '</style>')


def gumroad(slug):
    return ("https://nexa1.gumroad.com/l/%s?utm_source=mdnexa&utm_medium=play&utm_campaign=%s"
            "&utm_content=%s-play&wanted=true&code=LAUNCH20" % (slug, slug, slug))


def bar(lang, slug, g):
    price = g["ar_price"] if lang == "ar" else "$" + g["price"]
    if lang == "ar":
        return ('<p class="srcbar" data-src-cta>أعجبتك؟ <a href="%s">اشترِ الكود المصدري — %s</a>'
                ' · ملف HTML واحد، ترخيص تجاري</p>\n      ' % (gumroad(slug), price))
    return ('<p class="srcbar" data-src-cta>Like it? <a href="%s">Get the source code — %s</a>'
            ' · one HTML file, commercial licence</p>\n      ' % (gumroad(slug), price))


def panel(lang, slug, g):
    price = g["ar_price"] if lang == "ar" else "$" + g["price"]
    if lang == "ar":
        return ('<section class="panel" id="source" data-src-cta>'
                '<h2>احصل على الكود المصدري</h2>'
                '<h3>امتلك %s — %s</h3>'
                '<p>نفس ملف HTML الواحد الذي لعبته للتو، مع ملف README قصير وترخيص تجاري. '
                'عدّل المستويات، وغيّر الرسم، وانشره على موقعك أو داخل تطبيق. '
                'دفعة واحدة، بلا حساب، وبلا اشتراك.</p>'
                '<div class="cta"><a class="btn" href="%s">اشترِ الكود المصدري — %s</a>'
                '<a class="srcbtn" href="/ar/products/%s/">ماذا يوجد داخل الحزمة</a></div>'
                '</section>\n\n' % (g["name"], price, gumroad(slug), price, slug))
    return ('<section class="panel" id="source" data-src-cta>'
            '<h2>Get the source code</h2>'
            '<h3>Own %s — %s</h3>'
            '<p>The same single HTML file you just played, with a short README and a commercial licence. '
            'Edit the levels, change the art, publish it on your own site or inside an app. '
            'One payment, no account, no subscription.</p>'
            '<div class="cta"><a class="btn" href="%s">Get the source — %s</a>'
            '<a class="srcbtn" href="/products/%s/">What is inside</a></div>'
            '</section>\n\n  ' % (g["name"], price, gumroad(slug), price, slug))


def patch(path, lang, slug, g):
    html = path.read_text(encoding="utf-8")
    if "data-src-cta" in html:
        return "skip (already done)"
    if "</head>" not in html or '<ul class="meta"' not in html:
        return "SKIP: anchor missing"
    html = html.replace("</head>", CSS + "</head>", 1)
    html = html.replace('<ul class="meta"', bar(lang, slug, g) + '<ul class="meta"', 1)
    if lang == "ar":
        anchor = '<section class="panel"><h2>ألعاب مشابهة</h2>'
    else:
        anchor = '<section class="panel">\n    <h2>More from the studio</h2>'
    if anchor not in html:
        return "PARTIAL: panel anchor missing"
    html = html.replace(anchor, panel(lang, slug, g) + anchor, 1)
    path.write_text(html, encoding="utf-8")
    return "patched"


def main():
    for slug, g in GAMES.items():
        for lang, base in (("en", ROOT / "play"), ("ar", ROOT / "ar" / "play")):
            p = base / slug / "index.html"
            if not p.exists():
                print(slug, lang, "missing", p)
                continue
            print(slug, lang, patch(p, lang, slug, g))


if __name__ == "__main__":
    sys.exit(main())
