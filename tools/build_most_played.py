#!/usr/bin/env python3
"""Build the "Most played this week" and "Game of the day" blocks.

Reads play/most-played.json (game opens from Google Analytics) and writes:

  * play/index.html and ar/play/index.html   -> two sections after the hero
  * index.html and ar/index.html             -> two sections before </main>
  * play/daily-card.js                       -> fills [data-daily-pick] with today's game

The blocks sit between markers, so a second run replaces them.

    python3 tools/build_most_played.py
"""
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAY, AR = ROOT / "play", ROOT / "ar" / "play"
BASE = "https://mdnexa.online"
esc = html.escape


def read(path):
    return path.read_text(encoding="utf-8")


def write(path, text):
    path.write_text(text, encoding="utf-8")


def arcade_json(folder):
    text = read(folder / "index.html")
    m = re.search(r'<script id="arcade-data" type="application/json">(.*?)</script>', text, re.S)
    return json.loads(m.group(1))


def strip_block(text, start, end):
    return re.sub(re.escape(start) + r".*?" + re.escape(end) + r"\n?", "", text, flags=re.S)


def replace_after(text, anchor, block):
    i = text.find(anchor)
    if i < 0:
        raise SystemExit("anchor not found: " + anchor)
    j = i + len(anchor)
    return text[:j] + block + text[j:]


def replace_before(text, anchor, block):
    i = text.rfind(anchor)
    if i < 0:
        raise SystemExit("anchor not found: " + anchor)
    return text[:i] + block + text[i:]


def esc_js(s):
    return s.replace("\\", "\\\\").replace("'", "\\'").replace("\n", " ")


def main():
    data = json.loads(read(PLAY / "most-played.json"))
    rows = {g["slug"]: g for g in json.loads(read(PLAY / "games.json"))}
    en = {g["s"]: g for g in arcade_json(PLAY)}
    ar = {g["s"]: g for g in arcade_json(AR)}
    top = [g for g in data["games"] if g["slug"] in rows]
    when = data["updated"]

    # ---------- arcade hub blocks (with one-tap rating on each game) ----------
    for lang, folder, rating in (("en", PLAY, True), ("ar", AR, False)):
        f = folder / "index.html"
        text = strip_block(read(f), "<!--arcade-ai-->", "<!--/arcade-ai-->")
        names = en if lang == "en" else ar
        base = "/play/" if lang == "en" else "/ar/play/"
        if lang == "en":
            daily_h, daily_fallback = "Game of the day", "Open today's pick in Daily games"
            most_h = "Most played this week"
            most_note = ("How many times each game was opened in the last 7 days (Google Analytics, up to %s). "
                         "Tap the stars to rate a game you played. <a href=\"%s\">All 70 games</a>." % (esc(when), base))
            aria = "Most played this week"
        else:
            daily_h, daily_fallback = "لعبة اليوم", "افتح لعبة اليوم في صفحة الألعاب اليومية"
            most_h = "الأكثر لعبًا هذا الأسبوع"
            most_note = ("عدد مرات فتح كل لعبة خلال آخر 7 أيام (Google Analytics حتى %s). "
                         "اضغط النجوم لتقييم لعبة لعبتها. <a href=\"%s\">كل الألعاب السبعين</a>." % (esc(when), base))
            aria = "الأكثر لعبًا هذا الأسبوع"
        items = []
        for g in top:
            name = names.get(g["slug"], {}).get("t") or rows[g["slug"]]["title"]
            rate = ' <span class="most-rate" data-rate="%s" data-compact></span>' % esc(g["slug"]) if rating else ""
            items.append(
                '<li><a href="%s%s/">%s <span class="n">%d</span></a>%s</li>'
                % (base, esc(g["slug"]), esc(name), g["opens"], rate))
        block = (
            '<!--arcade-ai-->'
            '<section class="genres" id="daily" aria-labelledby="daily-h">'
            '<h2 id="daily-h">%s</h2>'
            '<div class="gl" data-daily-pick><a href="%sdaily-games/">%s</a></div>'
            '</section>'
            '<section class="most" id="most-played" aria-labelledby="most-h">'
            '<h2 id="most-h">%s</h2>'
            '<ol>%s</ol>'
            '<p class="note">%s</p>'
            '</section>'
            '<!--/arcade-ai-->' % (daily_h, base, daily_fallback, most_h, "".join(items), most_note))
        text = replace_after(text, "</header>", block)
        write(f, text)

    # ---------- home blocks (plain links) ----------
    for lang, f in (("en", ROOT / "index.html"), ("ar", ROOT / "ar" / "index.html")):
        text = strip_block(read(f), "<!--home-ai-->", "<!--/home-ai-->")
        names = en if lang == "en" else ar
        base = "/play/" if lang == "en" else "/ar/play/"
        links = " · ".join(
            '<a class="link" href="%s%s/">%s</a> <span class="n">(%d)</span>'
            % (base, esc(g["slug"]), esc(names.get(g["slug"], {}).get("t") or rows[g["slug"]]["title"]), g["opens"])
            for g in top)
        if lang == "en":
            daily_h = "Game of the day"
            daily_fallback = ('A different game from the arcade is picked for every date. '
                              '<a class="link" href="%sdaily-games/">See all daily games</a>.' % base)
            most_h = "Most played this week"
            most_p = ("The most opened games in the last 7 days: " + links +
                      '. <a class="link" href="%s">All 70 games</a>.' % base)
        else:
            daily_h = "لعبة اليوم"
            daily_fallback = ('تُختار لعبة مختلفة من الأركيد لكل تاريخ. '
                              '<a class="link" href="%sdaily-games/">كل الألعاب اليومية</a>.' % base)
            most_h = "الأكثر لعبًا هذا الأسبوع"
            most_p = ("أكثر الألعاب فتحًا خلال آخر 7 أيام: " + links +
                      '. <a class="link" href="%s">كل الألعاب السبعين</a>.' % base)
        block = (
            '<!--home-ai-->'
            '<section class="blk" id="daily"><div class="wrap">'
            '<h2 class="sec">%s</h2>'
            '<p class="sec" data-daily-pick>%s</p>'
            '</div></section>'
            '<section class="blk" id="most-played"><div class="wrap">'
            '<h2 class="sec">%s</h2><p class="sec">%s</p>'
            '</div></section>'
            '<!--/home-ai-->' % (daily_h, daily_fallback, most_h, most_p))
        text = replace_before(text, "</main>", block)
        if 'src="/play/daily-card.js"' not in text:
            text = text.replace("</body>", '<script src="/play/daily-card.js" defer></script></body>', 1)
        write(f, text)
        print("home blocks:", f.relative_to(ROOT))

    # ---------- daily-card.js (today's pick, same date rule as daily-games) ----------
    names_ar = {slug: g["t"] for slug, g in ar.items()}
    js = """/* MD Nexa — game of the day card.
 * Fills every [data-daily-pick] with the game chosen for today's date.
 * Same rule as /play/daily-games/: a game from games.json picked by the date.
 * Without JavaScript the box keeps its plain link to the daily page.
 */
(function () {
  'use strict';
  var boxes = document.querySelectorAll('[data-daily-pick]');
  if (!boxes.length || !window.fetch) return;
  var AR = (document.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0;
  var NAMES_AR = %s;
  var TXT = AR
    ? { lead: 'لعبة اليوم: ', sep: ' · ', all: 'كل الألعاب اليومية' }
    : { lead: "Today's pick: ", sep: ' · ', all: 'All daily games' };
  fetch('/play/games.json').then(function (r) { return r.json(); }).then(function (gs) {
    if (!gs || !gs.length) return;
    var d = new Date();
    var seed = Math.floor(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 86400000);
    var g = gs[seed %% gs.length];
    var name = AR ? (NAMES_AR[g.slug] || g.title) : g.title;
    var root = AR ? '/ar/play/' : '/play/';
    Array.prototype.forEach.call(boxes, function (box) {
      var plain = box.tagName === 'P';
      while (box.firstChild) box.removeChild(box.firstChild);
      if (plain) box.appendChild(document.createTextNode(TXT.lead));
      var a = document.createElement('a');
      a.href = root + g.slug + '/';
      a.textContent = plain ? name : (TXT.lead + name);
      if (plain) a.className = 'link';
      box.appendChild(a);
      box.appendChild(document.createTextNode(TXT.sep));
      var b = document.createElement('a');
      b.href = root + 'daily-games/';
      b.textContent = TXT.all;
      if (plain) b.className = 'link';
      box.appendChild(b);
    });
  }).catch(function () {});
})();
""" % json.dumps(names_ar, ensure_ascii=False)
    write(PLAY / "daily-card.js", js)
    print("wrote play/daily-card.js", len(js))

    # ---------- hub CSS: rating line + most-played list, bump stylesheet version ----------
    css_path = ROOT / "assets" / "play-index.css"
    css = read(css_path)
    css = re.sub(r"\n?/\*most-played\*/.*?/\*end most-played\*/\n?", "\n", css, flags=re.S)
    css += """
/*most-played*/
.most{margin:30px 0 0;padding:20px 22px 22px;border:1px solid rgba(140,160,255,.16);border-radius:24px;background:linear-gradient(180deg,rgba(14,18,36,.84),rgba(8,11,22,.9));box-shadow:inset 0 1px 0 rgba(255,255,255,.04)}
.most h2{font-size:18px;margin:0 0 4px}
.most ol{list-style:none;margin:14px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px 14px}
.most li{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:10px 14px;border:1px solid rgba(140,160,255,.12);border-radius:14px;background:rgba(255,255,255,.02)}
.most li>a{color:#e6ebfa;font-weight:700;text-decoration:none;display:flex;align-items:baseline;gap:8px;min-width:0}
.most li>a:hover{color:#5ee7ff}
.most li>a .n{color:#7c87a4;font-weight:500;font-size:12px}
.most .most-rate{flex:0 0 auto;font-size:12px}
.most .note{margin:14px 0 0;padding:0;border:0;background:none;font-size:13px;line-height:1.7}
.most .note a{color:#5ee7ff}
.most .rate-w.rate-compact{border-top:0;margin-top:0;padding-top:0}
@media (max-width:520px){.most li{flex-wrap:wrap;gap:4px 10px}.most .rate-w.rate-compact{flex-basis:100%}}
/*end most-played*/
"""
    write(css_path, css)
    for f in (PLAY / "index.html", AR / "index.html"):
        t = read(f).replace("/assets/play-index.css?v=5", "/assets/play-index.css?v=6")
        t = t.replace("/assets/play-index.css?v=6?v=6", "/assets/play-index.css?v=6")
        write(f, t)

    print("most played:", ", ".join(g["slug"] for g in top))


if __name__ == "__main__":
    main()
