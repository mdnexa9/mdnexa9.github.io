#!/usr/bin/env python3
"""Put one compact arcade strip on the home page.

The strip is a single dedicated section: a title, a link to the full arcade and
one horizontal row of covers from our own games. It replaces the old block of
five long rows (sixty tiles) that pushed the rest of the home page far down.

The block sits between two markers, so running the script again replaces it and
never doubles it. English goes into index.html, Arabic into ar/index.html, where
the Arabic name and the Arabic page are used when we already have them.

Usage:  python3 tools/add_home_rows.py
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
GAMES = json.loads((ROOT / "play" / "games.json").read_text(encoding="utf-8"))
START = "<!-- arcade-rows:start -->"
END = "<!-- arcade-rows:end -->"
PER_ROW = 12

WORDS = {
    "en": {
        "kicker": "MD Nexa Arcade \u00b7 {n} games \u00b7 free \u00b7 no install",
        "head": "Our games, one press away",
        "sub": "Made by MD Nexa, in the tab you already have. The other {rest} games are one click away in the arcade.",
        "all": "All {n} games",
        "badge": "Our game",
    },
    "ar": {
        "kicker": "\u0623\u0631\u0643\u064a\u062f MD Nexa \u00b7 {n} \u0644\u0639\u0628\u0629 \u00b7 \u0645\u062c\u0627\u0646\u064a\u0629 \u00b7 \u0628\u0644\u0627 \u062a\u062b\u0628\u064a\u062a",
        "head": "\u0623\u0644\u0639\u0627\u0628\u0646\u0627 \u0639\u0644\u0649 \u0628\u0639\u062f \u0636\u063a\u0637\u0629",
        "sub": "\u0645\u0646 \u062a\u0637\u0648\u064a\u0631 MD Nexa\u060c \u062f\u0627\u062e\u0644 \u0627\u0644\u0645\u062a\u0635\u0641\u062d \u0645\u0628\u0627\u0634\u0631\u0629. \u0648\u0628\u0627\u0642\u064a \u0627\u0644\u0623\u0644\u0639\u0627\u0628 ({rest}) \u0639\u0644\u0649 \u0628\u0639\u062f \u0646\u0642\u0631\u0629 \u0641\u064a \u0627\u0644\u0623\u0631\u0643\u064a\u062f.",
        "all": "\u0643\u0644 \u0627\u0644\u0623\u0644\u0639\u0627\u0628 ({n})",
        "badge": "\u0645\u0646 \u0635\u0646\u0639\u0646\u0627",
    },
}


def arabic_names():
    """slug -> Arabic name, read from the Arabic arcade page we already build."""
    page = ROOT / "ar" / "play" / "index.html"
    if not page.exists():
        return {}
    html = page.read_text(encoding="utf-8")
    return {m.group(1): m.group(2) for m in re.finditer(
        r'<a href="/ar/play/([a-z0-9-]+)/">([^<]+)</a>', html)}


NAMES_AR = arabic_names()


def pick():
    """Twelve of our own games: newest first, then the best rated."""
    rank = lambda g: (-float(g.get("score") or 0), g["slug"])
    own = [g for g in GAMES if g.get("own")]
    newest = list(reversed(own))
    popular = sorted(own, key=rank)
    out, seen = [], set()
    for g in newest + popular:
        if g["slug"] in seen:
            continue
        seen.add(g["slug"])
        out.append(g)
        if len(out) >= PER_ROW:
            break
    return out


def tile(g, lang="en"):
    if lang == "ar" and g["slug"] in NAMES_AR:
        url = "/ar/play/%s/" % g["slug"]
        name = NAMES_AR[g["slug"]]
    else:
        url = g["url"]
        name = g["title"]
    title = name.replace('"', "&quot;")
    return ('<a class="hr-tile" href="%s"><img src="/play/covers/%s.webp" alt="%s" loading="lazy" '
            'decoding="async" width="160" height="160" onerror="if(this.src.endsWith(&apos;.jpg&apos;))this.remove();else this.src=this.src.replace(&apos;.webp&apos;,&apos;.jpg&apos;)"><span>%s</span></a>'
            % (url, g["slug"], title, name))


def block(lang):
    w = WORDS[lang]
    rows = pick()
    n = len(GAMES)
    rest = max(0, n - len(rows))
    out = [START, '<section class="hrows arcade-band" id="play-rows" aria-labelledby="arcade-band-title">',
           '<div class="hw">',
           '<div class="hb-head">',
           '<div class="hb-copy">',
           '<p class="eyebrow"><i></i>%s</p>' % w["kicker"].format(n=n),
           '<h2 class="sec" id="arcade-band-title">%s</h2>' % w["head"],
           '<p class="hb-sub">%s</p>' % w["sub"].format(rest=rest),
           '</div>',
           '<a class="hb-all" href="/play/">%s <span aria-hidden="true">\u2192</span></a>' % w["all"].format(n=n),
           '</div>',
           '<div class="hr">%s</div>' % "".join(tile(g, lang) for g in rows),
           '</div>', '</section>', END]
    return "\n".join(out)


def apply(path, lang):
    p = ROOT / path
    html = p.read_text(encoding="utf-8")
    new = block(lang)
    if START in html and END in html:
        html = re.sub(re.escape(START) + r".*?" + re.escape(END), new, html, flags=re.S)
    else:
        anchor = '<section class="bento-blk">'
        if anchor in html:
            html = html.replace(anchor, new + "\n" + anchor, 1)
        else:
            html = html.replace("</main>", new + "\n</main>", 1)
    p.write_text(html, encoding="utf-8")
    print("rows written:", path, len(new), "bytes")


apply("index.html", "en")
apply("ar/index.html", "ar")
