#!/usr/bin/env python3
"""Home page: turn the #play pane into a showcase of our own games.

Six published-style cards with promo covers, a genre tag, one line and the
Play free pill. Idempotent: panes that already carry class "showgrid" are
skipped. Run for the English and the Arabic home page.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

GAMES = [
    dict(slug="tiny-world", cover="/play/covers/tiny-world-wide.jpg", w=1024, h=430,
         en=("TinyWorld", "3D world", "A 3D island you can walk: three islands, a beacon to follow and a boat at the dock."),
         ar=("TinyWorld", "عالم ثلاثي الأبعاد", "جزيرة ثلاثية الأبعاد تمشي فيها: ثلاث جزر، منارة تتبعها، وقارب عند الرصيف.")),
    dict(slug="level-liar", cover="/assets/covers/level-liar.jpg", w=1280, h=720,
         en=("Level Liar", "Puzzle", "A room of traps that lie to you. 100 rooms in one small HTML file, no engine."),
         ar=("Level Liar", "ألغاز", "غرفة فخاخ تكذب عليك. ١٠٠ غرفة في ملف HTML واحد صغير بلا محرّك.")),
    dict(slug="tiny-planet", cover="/assets/covers/tiny-planet.jpg", w=1280, h=720,
         en=("Tiny Planet", "Runner", "A 3D endless runner on a small planet. Steer, jump, and keep going."),
         ar=("Tiny Planet", "عدّاء", "عدّاء لا نهائي ثلاثي الأبعاد على كوكب صغير. راوغ واقفز ولا تتوقف.")),
    dict(slug="echo-survivors", cover="/assets/covers/echo-survivors.jpg", w=1280, h=720,
         en=("ECHO: Survivors", "Survival", "A neon survival arena. The ship fires by itself; you keep moving."),
         ar=("ECHO: Survivors", "نجاة", "حلبة نجاة نيون. السفينة تطلق النار وحدها، وأنت تُبقي نفسك متحركاً.")),
    dict(slug="echo-cosmos", cover="/assets/covers/echo-cosmos.jpg", w=1280, h=720,
         en=("ECHO: Cosmos", "Puzzle", "A planet merge puzzle in a glass jar: drop stardust and build up to the Sun."),
         ar=("ECHO: Cosmos", "ألغاز", "لغز دمج الكواكب في جرة زجاج: ألقِ الغبار النجمي واصعد حتى الشمس.")),
    dict(slug="echo", cover="/assets/covers/echo-game.jpg", w=1280, h=720,
         en=("ECHO", "3D horror", "First-person 3D horror in one file. Only the sonar shows the room, and what is in it."),
         ar=("ECHO", "رعب ثلاثي الأبعاد", "رعب ثلاثي الأبعاد من منظور أول في ملف واحد. السونار وحده يكشف الغرفة وما فيها.")),
]

TEXT = {
    "en": dict(
        eyebrow="Play now · free · no install",
        title="Our games, made here",
        lead="Seventy games open in the tab you already have, and 37 of them are our own code. "
             "These six are the ones we are proudest of: press Play and the game starts, with no download and no account.",
        play="&#9654; Play free",
        more="Open the arcade · 70 games",
        hint="Filter all 70 games by name or by mood."),
    "ar": dict(
        eyebrow="العب الآن · مجاني · بلا تثبيت",
        title="ألعابنا التي صنعناها هنا",
        lead="سبعون لعبة تفتح في التبويب الذي بيدك، و37 منها كودنا. هذه الست نفتخر بها أكثر: "
             "اضغط «العب» وتبدأ اللعبة، بلا تنزيل وبلا حساب.",
        play="&#9654; العب مجاناً",
        more="افتح الأركيد · 70 لعبة",
        hint="رشّح السبعين بالاسم أو بالمزاج."),
}


def card(g, lang):
    name, meta, line = g[lang]
    t = TEXT[lang]
    return (
        '<a class="showcard" href="/play/%s/">\n'
        '<div class="showcover"><img src="%s" alt="%s gameplay" loading="lazy" decoding="async" width="%d" height="%d">'
        '<span class="showplay">%s</span></div>\n'
        '<div class="showbody"><p class="showmeta">%s</p><h3>%s</h3><p>%s</p></div>\n'
        '</a>\n'
    ) % (g["slug"], g["cover"], name, g["w"], g["h"], t["play"], meta, name, line)


def pane(lang):
    t = TEXT[lang]
    cards = "\n".join(card(g, lang) for g in GAMES)
    return (
        '\n<p class="eyebrow"><i></i>%s</p>\n'
        '<h2 class="sec">%s</h2>\n'
        '<p class="sec">%s</p>\n'
        '<div class="showgrid">\n%s</div>\n'
        '<div class="blk-foot"><a class="btn" href="/play/">%s</a><span>%s</span></div>\n'
        '</div>\n\n'
    ) % (t["eyebrow"], t["title"], t["lead"], cards, t["more"], t["hint"])


def patch(path, lang):
    html = path.read_text(encoding="utf-8")
    if 'class="showgrid"' in html:
        print(path.name, "already has the showcase")
        return True
    m = re.search(r'(<div class="pane span2" id="play"[^>]*>)', html)
    store_idx = html.find('<div class="pane span2" id="store"', m.end() if m else 0)
    if not m or store_idx < 0:
        print(path.name, "STOP: anchors not found", bool(m), store_idx)
        return False
    html2 = html[:m.end()] + pane(lang) + html[store_idx:]
    path.write_text(html2, encoding="utf-8")
    print(path.name, "patched:", len(html), "->", len(html2))
    return True


def main():
    ok = True
    ok &= patch(ROOT / "index.html", "en")
    ok &= patch(ROOT / "ar" / "index.html", "ar")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
