#!/usr/bin/env python3
"""Put horizontal rows of clean tiles on the home page.

Each tile is the cover alone with the game name under it, the same clean tile the
arcade index uses: no licence badge, no score, no description. The rows are:

  Popular this week   the twelve best scores
  New in the arcade   the twelve last games added
  More to try         a spread across the whole shelf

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
        "kicker": "Play now \u00b7 free \u00b7 no install",
        "head": "{n} games, one press away",
        "rows": ["Popular this week", "Our games \u00b7 made by MD Nexa", "Open-source games we host", "More to try"],
        "links": ["All {n} games", "Our games", "Hosted games", ""],
        "credit": "by {author} \u00b7 {license}",
        "all": "All {n} games",
    },
    "ar": {
        "kicker": "\u0627\u0644\u0639\u0628 \u0627\u0644\u0622\u0646 \u00b7 \u0645\u062c\u0627\u0646\u064a \u00b7 \u0628\u0644\u0627 \u062a\u062b\u0628\u064a\u062a",
        "head": "{n} \u0644\u0639\u0628\u0629 \u0639\u0644\u0649 \u0628\u0639\u062f \u0636\u063a\u0637\u0629",
        "rows": ["\u0627\u0644\u0623\u0643\u062b\u0631 \u0644\u0639\u0628\u064b\u0627 \u0647\u0630\u0627 \u0627\u0644\u0623\u0633\u0628\u0648\u0639", "\u0623\u0644\u0639\u0627\u0628\u0646\u0627 \u00b7 \u0645\u0646 \u062a\u0637\u0648\u064a\u0631 MD Nexa", "\u0623\u0644\u0639\u0627\u0628 \u0645\u0633\u062a\u0636\u0627\u0641\u0629 \u0645\u0641\u062a\u0648\u062d\u0629 \u0627\u0644\u0645\u0635\u062f\u0631", "\u062c\u0631\u0651\u0628 \u063a\u064a\u0631\u0647\u0627"],
        "links": ["\u0643\u0644 \u0627\u0644\u0623\u0644\u0639\u0627\u0628 ({n})", "\u0623\u0644\u0639\u0627\u0628\u0646\u0627", "\u0627\u0644\u0645\u0633\u062a\u0636\u0627\u0641\u0629", ""],
        "credit": "\u0628\u0648\u0627\u0633\u0637\u0629 {author} \u00b7 \u0631\u062e\u0635\u0629 {license}",
        "all": "\u0643\u0644 \u0627\u0644\u0623\u0644\u0639\u0627\u0628 ({n})",
    },
}

CSS = """
.hrows{margin:6px 0 22px}
.hrows .hw{max-width:1180px;margin:0 auto;padding:0 22px}
.hrows .hh{display:flex;align-items:baseline;justify-content:space-between;gap:14px;margin:16px 0 9px}
.hrows .hh h2{margin:0;font-size:20px;line-height:1.3;letter-spacing:-.01em;color:#f2f5fc}
.hrows .hh a{font-size:14px;color:#a3b3ff;white-space:nowrap;text-decoration:none}
.hrows .hr{display:flex;gap:12px;overflow-x:auto;overscroll-behavior-x:contain;
  scroll-snap-type:x proximity;padding:2px 2px 12px;scrollbar-width:none;-ms-overflow-style:none}
.hrows .hr::-webkit-scrollbar{display:none}
.hrows a.hr-tile{flex:0 0 auto;width:168px;scroll-snap-align:start;text-align:center;
  color:#eef1f9;text-decoration:none!important}
.hrows a.hr-tile img{display:block;width:168px;height:168px;object-fit:cover;border-radius:14px;
  background:#0e1324;border:1px solid #1b2236;transition:transform .15s ease,border-color .15s ease}
.hrows a.hr-tile:hover img,.hrows a.hr-tile:focus-visible img{transform:translateY(-3px);border-color:#4ed5ff}
.hrows a.hr-tile span{display:block;margin-top:9px;font-size:14.5px;line-height:1.4;color:#f0f3fb;
  overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.hrows a.hr-tile em{display:block;margin-top:3px;font-style:normal;font-size:12px;line-height:1.4;
  color:#a3aecb;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
@media(max-width:640px){
  .hrows .hw{padding:0 16px}
  .hrows a.hr-tile,.hrows a.hr-tile img{width:152px}
  .hrows a.hr-tile img{height:152px}
  .hrows a.hr-tile span{font-size:13.5px;line-height:1.4}
  .hrows a.hr-tile em{font-size:12px}
  .hrows .hh h2{font-size:18px}
  .hrows .hh a{font-size:13.5px}
}
"""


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
    rank = lambda g: (-float(g.get("score") or 0), g["slug"])
    popular = sorted(GAMES, key=rank)[:PER_ROW]
    ours_list = sorted((g for g in GAMES if g.get("own")), key=rank)[:PER_ROW]
    hosted_list = sorted((g for g in GAMES if not g.get("own")), key=rank)[:PER_ROW]
    seen = {g["slug"] for g in popular + ours_list + hosted_list}
    more = [g for g in GAMES[::7] if g["slug"] not in seen][:PER_ROW]
    if len(more) < PER_ROW:
        more += [g for g in GAMES[::5] if g["slug"] not in seen and g not in more][:PER_ROW - len(more)]
    return [popular, ours_list, hosted_list, more]


def tile(g, lang="en", credit=False):
    if lang == "ar" and g["slug"] in NAMES_AR:
        url = "/ar/play/%s/" % g["slug"]
        name = NAMES_AR[g["slug"]]
    else:
        url = g["url"]
        name = g["title"]
    title = name.replace('"', "&quot;")
    extra = ""
    if credit and not g.get("own"):
        extra = "<em>%s</em>" % WORDS[lang]["credit"].format(
            author=(g.get("author") or "").replace("&", "&amp;").replace("<", "&lt;"),
            license=(g.get("license") or "").replace("&", "&amp;").replace("<", "&lt;"))
    return ('<a class="hr-tile" href="%s"><img src="/play/covers/%s.jpg" alt="%s" loading="lazy" '
            'decoding="async" width="336" height="336"><span>%s</span>%s</a>'
            % (url, g["slug"], title, name, extra))


def block(lang):
    w = WORDS[lang]
    rows = pick()
    out = [START, '<section class="hrows" id="play-rows">', "<style>%s</style>" % CSS,
           '<div class="hw">',
           '<p class="eyebrow" style="margin:8px 0 0"><i></i>%s</p>' % w["kicker"],
           '<h2 class="sec" style="margin:6px 0 0">%s</h2>' % w["head"].format(n=len(GAMES))]
    links_to = ["/play/", "/play/#our-games", "/play/#hosted-games", ""]
    for i, r in enumerate(rows):
        label = w["links"][i].format(n=len(GAMES))
        link = '<a href="%s">%s</a>' % (links_to[i], label) if label and links_to[i] else ""
        out.append('<div class="hh"><h2>%s</h2>%s</div>' % (w["rows"][i], link))
        out.append('<div class="hr">%s</div>' % "".join(tile(g, lang, credit=(i == 2)) for g in r))
    out += ["</div>", "</section>", END]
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
