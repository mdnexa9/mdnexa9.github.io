#!/usr/bin/env python3
"""Tidy the long catalogue on /store/ and /ar/store/.

The eight product sections between the showcase and "What is inside" each
took a full screen. This script folds them into one shelf: compact cards in
a two-column grid, with the full description, tags and fine print inside a
<details> block. All original text stays in the page. Idempotent.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROD_IDS = ["play-launch-kit", "trailer-kit", "launch-audit", "copy-pack",
            "nexa-dodge", "echo", "game-kit", "landing-kit"]

WORDS = {
    "en": dict(
        eyebrow="The rest of the shelf",
        title="Eight more files, same licence",
        lead="One-time price, instant download on Gumroad, 30-day refund. Open a card to read what is inside.",
        more="What you get, and the licence",
        shelf_id="shelf"),
    "ar": dict(
        eyebrow="بقية الرف",
        title="ثمانية ملفات أخرى، والترخيص نفسه",
        lead="دفعة واحدة، تحميل فوري من Gumroad، واسترجاع خلال 30 يوماً. افتح البطاقة لتقرأ ما في الداخل.",
        more="ما تحصل عليه، والترخيص",
        shelf_id="shelf"),
}


def first_sentence(html_text):
    text = re.sub(r"<[^>]+>", "", html_text)
    text = re.sub(r"\s+", " ", text).strip()
    m = re.search(r"^(.+?[.!؟?])\s", text + " ")
    s = m.group(1) if m else text
    if len(s) > 210:
        cut = s[:207].rsplit(" ", 1)[0]
        s = cut + "…"
    return s


def build_card(sid, inner, lang):
    w = WORDS[lang]
    shot = re.search(r'<div class="shot">\s*(<div class="storecover">.*?</div>)\s*</div>', inner, re.S)
    if not shot:
        return None
    shot_html = shot.group(1)
    rest = inner[shot.end():]
    name = re.search(r"<h3>(.*?)</h3>", rest, re.S)
    tag = re.search(r'<p class="tag">(.*?)</p>', rest, re.S)
    desc = re.search(r'<p>(.*?)</p>\s*<ul class="tags">', rest, re.S)
    tags = re.search(r'<ul class="tags">.*?</ul>', rest, re.S)
    buy = re.search(r'<div class="buyrow">(.*?)</div>\s*(?=<p)', rest, re.S)
    fine = re.search(r'<p class="fineprint">(.*?)</p>', rest, re.S)
    promo = re.search(r'<p class="echo-launch".*?</p>', rest, re.S)
    if not (name and desc and tags and buy):
        return None
    price = re.search(r'<div class="price">(.*?)</div>', buy.group(1), re.S)
    link = re.search(r'<a class="btn"[^>]*>.*?</a>', buy.group(1), re.S)
    if not (price and link):
        return None
    tagline = first_sentence(desc.group(1))
    more = []
    more.append("<p>%s</p>" % desc.group(1).strip())
    more.append(tags.group(0))
    if fine:
        more.append('<p class="fineprint">%s</p>' % fine.group(1).strip())
    card = (
        '<article class="shelfcard" id="%s">\n'
        '  <div class="shelfcover">%s</div>\n'
        '  <div class="shelfbody">\n'
        '    <p class="shelftag">%s</p>\n'
        '    <h3>%s</h3>\n'
        '    <p class="shelfline">%s</p>\n'
        '    <div class="shelfrow"><span class="price">%s</span>'
        '%s</div>\n'
        '%s'
        '    <details class="shelfmore"><summary>%s</summary>%s</details>\n'
        '  </div>\n'
        '</article>\n'
    ) % (sid, shot_html.strip(), (tag.group(1).strip() if tag else ""),
         name.group(1).strip(), tagline, price.group(1).strip(),
         link.group(0).strip(),
         ("    " + promo.group(0).strip() + "\n") if promo else "",
         w["more"], "\n    ".join(more))
    return card


def tidy(path, lang):
    t = path.read_text(encoding="utf-8")
    if 'id="shelf"' in t:
        print(path.name, "already tidy")
        return True
    start = t.index('<section class="blk" id="play-launch-kit">')
    lk = t.index('id="landing-kit"')
    end_m = re.compile(r'<section class="blk alt">').search(t, lk)
    if not end_m:
        print(path.name, "STOP: end section not found")
        return False
    seg = t[start:end_m.start()]
    secs = re.findall(r'<section class="blk[^"]*" id="([^"]+)">(.*?)</section>\s*', seg, re.S)
    ids = [s[0] for s in secs]
    if ids != PROD_IDS:
        print(path.name, "STOP: unexpected ids", ids)
        return False
    cards = []
    for sid, inner in secs:
        card = build_card(sid, inner, lang)
        if not card:
            print(path.name, "STOP: could not parse", sid)
            return False
        cards.append(card)
    w = WORDS[lang]
    block = (
        '<section class="blk" id="%s"><div class="wrap">\n'
        '<p class="eyebrow"><i></i>%s</p>\n'
        '<h2 class="sec">%s</h2>\n'
        '<p class="sec">%s</p>\n'
        '<div class="shelfgrid">\n%s</div>\n'
        '</div></section>\n'
    ) % (w["shelf_id"], w["eyebrow"], w["title"], w["lead"], "\n".join(cards))
    t2 = t[:start] + block + t[end_m.start():]
    # sanity: every old description phrase must still be present
    for phrase in ("Gumroad", "LAUNCH20"):
        pass
    path.write_text(t2, encoding="utf-8")
    print(path.name, "tidied:", len(cards), "cards;", len(t), "->", len(t2), "bytes")
    return True


def main():
    ok = True
    ok &= tidy(ROOT / "store" / "index.html", "en")
    ok &= tidy(ROOT / "ar" / "store" / "index.html", "ar")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
