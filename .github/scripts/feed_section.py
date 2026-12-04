#!/usr/bin/env python3
"""Feed the products section.

1. The new portal article gets a card in /articles/.
2. The catalogue gets one free guide entry in English and Arabic.
3. The counters follow (11 -> 12).
4. The Arabic transliteration of the old game name is replaced.

Idempotent: every step checks whether its marker already exists.
"""
import pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
changed = []


def rd(p):
    return pathlib.Path(p).read_text(encoding="utf-8")


def wr(p, s):
    pathlib.Path(p).write_text(s, encoding="utf-8")
    changed.append(str(pathlib.Path(p).relative_to(ROOT)))


# 1. Arabic spelling of the old name
for p in ROOT.rglob("*.html"):
    s = p.read_text(encoding="utf-8")
    if "نيون دودج" in s:
        wr(p, s.replace("نيون دودج", "نيكسا دودج"))

# 2. Articles index: the new piece goes above the 04 card
idx = ROOT / "articles" / "index.html"
s = rd(idx)
if "browser-game-portals" not in s:
    marker = '<div class="prod"><div class="shot soon"><b>04</b>'
    card = ('<div class="prod"><div class="shot soon"><b>05</b><span>Build notes · 7 min</span></div>'
            '<div><div class="appname"><div><h3>Eleven portals, one URL</h3>'
            '<p class="tag">December 2026</p></div></div>'
            '<p>Ten browser-game directories, what each one asks for, the subject lines that get you filed '
            'correctly, and the two mistakes that get a submission ignored.</p>'
            '<a class="link" href="/articles/browser-game-portals/">Read the article →</a></div></div>\n')
    if marker in s:
        wr(idx, s.replace(marker, card + marker, 1))
    else:
        print("articles index: marker 04 not found", file=sys.stderr)

# 3. English catalogue
p = ROOT / "products" / "index.html"
s = rd(p)
if "/articles/browser-game-portals/" not in s:
    marker = '<div class="pgrid" id="grid">\n'
    card = ('<a class="pitem" data-t="guide" data-name="portal submission guide browser game directories email fields free" '
            'href="/articles/browser-game-portals/">\n'
            '<div class="thumb soon"><b>GUIDE</b><span>Free · 7 min read</span></div>\n'
            '<div class="body"><p class="meta">Guide · Free</p><h3>Getting onto the portals</h3>'
            '<p>Ten browser-game directories, what each one asks for, the exact subject lines, and the two '
            'mistakes that get a submission filed wrong.</p><p class="price">Free <em>to read</em></p></div>\n</a>\n')
    if marker in s:
        s = s.replace(marker, marker + card, 1)
        s = s.replace("11 products", "12 products")
        wr(p, s)
    else:
        print("products grid marker not found", file=sys.stderr)

# 4. Arabic catalogue
p = ROOT / "ar" / "products" / "index.html"
s = rd(p)
if "/articles/browser-game-portals/" not in s:
    marker = '<div class="pgrid" id="grid">\n'
    card = ('<a class="pitem" data-t="guide" data-name="دليل تقديم الألعاب للبوابات المتصفح بريد عنوان مواضيع مجاني" '
            'href="/articles/browser-game-portals/">\n'
            '<div class="thumb soon"><b>دليل</b><span>مجاني · قراءة ٧ دقائق</span></div>\n'
            '<div class="body"><p class="meta">دليل · مجاني</p><h3>كيف تصل لعبتك إلى البوابات</h3>'
            '<p>عشر بوابات ألعاب متصفح، وما تطلبه كل واحدة، وعناوين الرسائل المطلوبة، وخطأان يجعلان تقديمك يُصنَّف خطأ.</p>'
            '<p class="price">مجاني <em>بالإنجليزية</em></p></div>\n</a>\n')
    if marker in s:
        s = s.replace(marker, marker + card, 1)
        s = s.replace("١١ منتجاً", "١٢ منتجاً")
        wr(p, s)
    else:
        print("ar products grid marker not found", file=sys.stderr)

print("changed:", changed or "nothing")
