#!/usr/bin/env python3
"""Build play/index.html and play/games.json from play/games*.txt.

Run by .github/workflows/arcade-build.yml. A games.txt row is
    title|category|score|licence|url|source repo|blurb
Our own games come from play/games-extra.txt with /play/<slug>/ as the url.
"""
import json, html, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
if not (ROOT / "play").is_dir():
    ROOT = pathlib.Path(__file__).resolve().parent
DATA_FILE = ROOT / "play" / "games.txt"
EXTRA_FILES = sorted((ROOT / "play").glob("games-extra*.txt"))
OUT_HTML = ROOT / "play" / "index.html"
OUT_JSON = ROOT / "play" / "games.json"

CATS = [
    ("action", "Action & reflex"),
    ("shooter", "Shooters"),
    ("platformer", "Platformers"),
    ("racing", "Racing"),
    ("puzzle", "Puzzles"),
    ("strategy", "Strategy & simulation"),
    ("rpg", "RPG & roguelike"),
    ("cards", "Cards & board"),
    ("idle", "Idle & clicker"),
    ("sports", "Sports"),
    ("fighting", "Fighting"),
    ("learn", "Learning & quizzes"),
]
COLORS = {
    "action": "#38e8ff", "shooter": "#ff5fd2", "platformer": "#ff8a4c", "racing": "#ffb454",
    "puzzle": "#b79bff", "strategy": "#5be3c5", "rpg": "#a98bff", "cards": "#7dd3fc",
    "idle": "#8ef0c0", "sports": "#ffd166", "fighting": "#ff5f7a", "learn": "#8fb8ff",
}


def slugify(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:48]


def licence_short(l):
    return l.replace("-only", "").replace("-or-later", "")


def load():
    games, seen = [], set()
    rows = []
    for path in [DATA_FILE] + EXTRA_FILES:
        if path.exists():
            rows += path.read_text(encoding="utf-8").splitlines()
    for raw in rows:
        raw = raw.strip()
        if not raw or raw.startswith("#"):
            continue
        parts = (raw.split("|") + [""] * 7)[:7]
        title, cat, score, lic, url, repo, blurb = [p.strip() for p in parts]
        own = url.startswith("/play/")
        slug = "dodge" if url == "/play/dodge/" else ("2048" if url == "/play/2048/" else slugify(title))
        if not own and not lic:
            raise SystemExit("no licence for " + title)
        base, n = slug, 2
        while slug in seen:
            slug = "%s-%d" % (base, n); n += 1
        seen.add(slug)
        games.append(dict(title=title, slug=slug, url=url, license=lic,
                          license_full="Our own code" if own else lic,
                          repo="" if repo in ("", "-") else repo,
                          author="MD Nexa" if own else repo.split("/")[-2] if repo.count("/") >= 1 else "MD Nexa",
                          category=cat, score=float(score), blurb=blurb, own=own))
    return games


def stars(score):
    full = int(score)
    half = 1 if score - full >= 0.5 else 0
    body = "★" * full + ("½" if half and full < 5 else "")
    return body + "☆" * (5 - full - (1 if half and full < 5 else 0))


def card(g):
    c = COLORS[g["category"]]
    cat_label = dict(CATS)[g["category"]]
    badge = "Made by MD Nexa" if g["own"] else "Open source"
    target = "" if g["own"] else ' target="_blank" rel="noopener noreferrer"'
    arrow = "Play →" if g["own"] else "Play ↗"
    src = ('<a class="src" href="%s"%s>source</a>' % (g["repo"], target)) if g["repo"] else '<span class="src">our code</span>'
    name = html.escape((g["title"] + " " + cat_label + " " + g["blurb"] + " " + g["license"]).lower(), quote=True)
    title = html.escape(g["title"])
    return f'''<article class="card" style="--c:{c}" data-name="{name}" data-cat="{g["category"]}" data-score="{g["score"]}">
<div class="cover">
<img src="/play/covers/{g["slug"]}.jpg" alt="Screenshot of {title}" loading="lazy" decoding="async" width="480" height="480" onerror="this.closest('.cover').classList.add('noimg')">
<span class="badge{" os" if not g["own"] else ""}">{badge}</span>
<span class="ph" aria-hidden="true">{title[:1].upper()}</span>
</div>
<div class="body">
<p class="meta"><span class="kind">{cat_label}</span><span class="lic">{licence_short(g["license"]) if not g["own"] else "Our code"}</span></p>
<h3><a href="{g["url"]}"{target}>{title}</a></h3>
<p class="d">{html.escape(g["blurb"])}</p>
<div class="foot"><span class="stars" aria-label="MD Nexa score {g["score"]} out of 5">{stars(g["score"])}<b>{g["score"]:.1f}</b></span>{src}<a class="play" href="{g["url"]}"{target}>{arrow}</a></div>
<div class="rate" data-rate="{g["slug"]}" data-no-label="1" aria-label="Rate {title} from 1 to 5"></div>
</div>
</article>'''


def main():
    games = load()
    by_cat = {k: [g for g in games if g["category"] == k] for k, _ in CATS}
    counts = {k: len(v) for k, v in by_cat.items()}
    total, own = len(games), [g for g in games if g["own"]]
    chips = "".join('<button class="chip" data-cat="%s">%s <b>%d</b></button>' % (k, label, counts[k])
                    for k, label in CATS)
    featured = "\n".join(card(g) for g in own)
    sections = ['<section class="group studio" id="g-own">\n'
                '<div class="group-head"><h2>Made by MD Nexa</h2>'
                '<span>%d games · our own code · plays right here</span></div>\n'
                '<div class="grid">\n' % len(own) + featured + "\n</div>\n</section>"]
    for k, label in CATS:
        items = [g for g in by_cat[k] if not g["own"]]
        if not items:
            continue
        sections.append('<section class="group" data-cat="%s">\n<div class="group-head"><h2>%s</h2><span>%d games</span></div>\n<div class="grid">\n' % (k, label, counts[k])
                        + "\n".join(card(g) for g in items) + "\n</div>\n</section>")
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": "MD Nexa Arcade",
          "numberOfItems": total,
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": g["title"],
                               "url": g["url"] if not g["own"] else "https://mdnexa.online" + g["url"]}
                              for i, g in enumerate(games)]}
    page = TEMPLATE.format(total=total, open_count=len(games) - len(own), own=len(own),
                           chips=chips, sections="\n\n".join(sections),
                           ld=json.dumps(ld, ensure_ascii=False, separators=(",", ":")))
    OUT_HTML.write_text(page, encoding="utf-8")
    OUT_JSON.write_text(json.dumps(games, ensure_ascii=False, indent=1), encoding="utf-8")
    print("games:", total, "open source:", len(games) - len(own), "ours:", len(own), "html bytes:", len(page))


TEMPLATE = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Arcade — {total} free browser games, no install | MD Nexa</title>
<meta name="description" content="{total} free browser games in one place: {own} made in our studio and {open_count} open-source games by other developers, each with its licence and its source. Filter by genre, search, no install, no account.">
<link rel="canonical" href="https://mdnexa.online/play/">
<link rel="manifest" href="/site.webmanifest">
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="any">
<meta name="theme-color" content="#060511">
<meta property="og:type" content="website">
<meta property="og:title" content="The MD Nexa arcade — {total} free browser games">
<meta property="og:description" content="{own} games built in our studio, plus {open_count} open-source classics. Free, no install, no account.">
<meta property="og:url" content="https://mdnexa.online/play/">
<meta property="og:image" content="https://mdnexa.online/assets/og-image.jpg">
<style>
:root{{--ink:#060511;--panel:#0b0a1c;--panel2:#100e26;--line:#241f45;--text:#f4f2ff;--muted:#a7a3c8;--grad:linear-gradient(100deg,#38e8ff,#a06bff 55%,#ff5fd2)}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--ink);color:var(--text);font:16px/1.65 -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;-webkit-font-smoothing:antialiased;overflow-x:hidden}}
body::before{{content:"";position:fixed;inset:0;pointer-events:none;z-index:0;background:
 radial-gradient(760px 460px at 8% -8%,rgba(56,232,255,.18),transparent 70%),
 radial-gradient(820px 520px at 95% 2%,rgba(160,107,255,.24),transparent 72%),
 radial-gradient(900px 620px at 50% 108%,rgba(255,95,210,.12),transparent 70%)}}
a{{color:inherit;text-decoration:none}}
.wrap{{position:relative;z-index:1;max-width:1160px;margin:0 auto;padding:30px 22px 64px}}
.top{{display:flex;align-items:center;justify-content:space-between;gap:16px;margin:0 0 34px;font-size:14px}}
.brand{{display:flex;align-items:center;gap:10px;font-weight:800;letter-spacing:-.02em}}
.brand i{{width:22px;height:22px;border-radius:7px;background:var(--grad);box-shadow:0 0 18px rgba(56,232,255,.4)}}
.top nav{{display:flex;gap:18px;color:var(--muted)}}
.top nav a:hover{{color:#fff}}
.eyebrow{{display:inline-flex;align-items:center;gap:10px;font-size:11.5px;letter-spacing:.2em;text-transform:uppercase;color:#b3aee0;margin:0 0 16px}}
.eyebrow i{{width:28px;height:2px;background:var(--grad);display:inline-block;border-radius:2px}}
h1{{font-size:clamp(36px,6vw,64px);line-height:.98;letter-spacing:-.045em;margin:0 0 16px;font-weight:850;background:linear-gradient(100deg,#fff,#d3ccff 55%,#8ef0ff);-webkit-background-clip:text;background-clip:text;color:transparent}}
.lead{{color:#bab5da;margin:0;max-width:70ch;font-size:16.5px}}
.lead b{{color:#fff}}
.stats{{display:flex;gap:10px;flex-wrap:wrap;margin:22px 0 0;padding:0;list-style:none}}
.stats li{{border:1px solid var(--line);background:rgba(16,14,38,.7);border-radius:999px;padding:7px 14px;font-size:12.5px;color:#cfcbe8}}
.stats b{{color:#fff}}
.tools{{position:sticky;top:0;z-index:5;margin:30px -22px 0;padding:14px 22px;background:linear-gradient(to bottom,rgba(6,5,17,.97),rgba(6,5,17,.9));backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}}
.search{{display:flex;align-items:center;gap:14px}}
.search input{{flex:1;min-width:0;background:var(--panel);border:1px solid var(--line);color:var(--text);border-radius:14px;padding:13px 17px;font:inherit;font-size:15px}}
.search input::placeholder{{color:#7c78a4}}
.search input:focus{{outline:none;border-color:#4a3f8c;box-shadow:0 0 0 3px rgba(160,107,255,.16)}}
.count{{color:#8a86ae;font-size:12px;white-space:nowrap;letter-spacing:.08em;text-transform:uppercase}}
.chips{{display:flex;gap:8px;overflow-x:auto;padding:12px 0 2px;scrollbar-width:none}}
.chips::-webkit-scrollbar{{display:none}}
.chip{{flex:0 0 auto;font:inherit;font-size:13px;color:#c9c5e6;background:var(--panel);border:1px solid var(--line);border-radius:999px;padding:8px 14px;cursor:pointer;white-space:nowrap}}
.chip b{{color:#8a86ae;font-weight:600;margin-inline-start:4px}}
.chip:hover{{border-color:#453a86;color:#fff}}
.chip[aria-pressed="true"]{{background:var(--grad);color:#060511;border-color:transparent;font-weight:700}}
.chip[aria-pressed="true"] b{{color:#1a1740}}
.group{{margin:36px 0 0}}
.group[hidden]{{display:none}}
.group-head{{display:flex;align-items:baseline;justify-content:space-between;gap:14px;border-bottom:1px solid var(--line);padding-bottom:11px;margin:0 0 18px}}
.group-head h2{{margin:0;font-size:12.5px;letter-spacing:.16em;text-transform:uppercase;color:#a9a4d6;font-weight:750}}
.group-head span{{color:#7c78a4;font-size:12.5px}}
.studio .group-head h2{{color:#8ef0c0}}
.studio .group-head{{border-bottom-color:rgba(142,240,192,.3)}}
.grid{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}}
.card{{--c:#7b8cf8;display:flex;flex-direction:column;background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);border-radius:20px;overflow:hidden;transition:border-color .16s,transform .16s,box-shadow .16s}}
.card:hover{{border-color:var(--c);transform:translateY(-3px);box-shadow:0 26px 60px -34px var(--c)}}
.card[hidden]{{display:none}}
.studio .card{{border-color:#302a5e;box-shadow:0 22px 54px -44px rgba(160,107,255,.9)}}
.cover{{position:relative;aspect-ratio:1/1;background:linear-gradient(150deg,color-mix(in srgb,var(--c) 34%,#0b0a1c),#080715 74%);border-bottom:1px solid var(--line);overflow:hidden}}
.cover img{{position:absolute;inset:0;z-index:1;width:100%;height:100%;object-fit:cover;display:block;transition:transform .45s ease}}
.card:hover .cover img{{transform:scale(1.05)}}
.cover .ph{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:56px;font-weight:900;color:rgba(244,242,255,.14);letter-spacing:-.04em}}
.cover.noimg img{{display:none}}
.badge{{position:absolute;z-index:2;top:10px;inset-inline-start:10px;font-size:9.5px;letter-spacing:.14em;text-transform:uppercase;padding:5px 9px;border-radius:999px;background:rgba(6,5,17,.8);border:1px solid var(--line);color:#e6e2ff;backdrop-filter:blur(4px)}}
.badge.os{{color:#8ef0c0;border-color:rgba(142,240,192,.34)}}
.body{{padding:14px 15px 15px;display:flex;flex-direction:column;gap:7px;flex:1}}
.meta{{display:flex;align-items:center;gap:10px;margin:0;font-size:10.5px;letter-spacing:.09em;text-transform:uppercase;color:#8a86ae}}
.kind{{color:var(--c);font-weight:700}}
.lic{{margin-inline-start:auto;text-transform:none;letter-spacing:.02em;font-size:11px;color:#a9a4d6;border:1px solid var(--line);border-radius:999px;padding:2px 8px;white-space:nowrap}}
.card h3{{margin:0;font-size:16.5px;letter-spacing:-.01em;line-height:1.3}}
.card h3 a:hover{{color:var(--c)}}
.d{{margin:0;color:var(--muted);font-size:13px;line-height:1.5}}
.foot{{margin-top:auto;padding-top:10px;display:flex;align-items:center;gap:8px;border-top:1px solid rgba(36,31,69,.8);font-size:12px}}
.stars{{color:#ffd166;font-size:12px;letter-spacing:1.5px;white-space:nowrap}}
.stars b{{color:#cfd8ee;font-size:12px;letter-spacing:0;font-weight:650;margin-inline-start:4px}}
.src{{color:#8a86ae;text-decoration:underline;text-decoration-color:#332e58}}
.src:hover{{color:#e6e2ff}}
.play{{margin-inline-start:auto;font-weight:750;color:var(--c);white-space:nowrap}}
.empty{{color:var(--muted);font-size:15px;margin:26px 0 0}}
.card .rate{{padding-top:7px;margin-top:2px}}
.card .rate .rb{{font-size:14px}}
.card .rate .rt-avg{{font-size:11.5px}}
.card .rate .rt-note{{font-size:10.5px}}
.note{{margin:44px 0 0;padding:18px 20px;border:1px solid var(--line);border-radius:16px;background:var(--panel2);color:#a7a3c8;font-size:13.6px;line-height:1.7}}
.note b{{color:#fff;font-weight:650}}
.note a{{color:#b9b3ff;text-decoration:underline;text-decoration-color:#453a86}}
footer{{margin-top:34px;color:#7c78a4;font-size:13px;border-top:1px solid var(--line);padding-top:18px;line-height:1.9}}
footer a{{color:#b9b3ff}}
@media(max-width:1000px){{.grid{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
@media(max-width:620px){{.grid{{grid-template-columns:1fr}}.wrap{{padding:22px 18px 52px}}.tools{{margin-inline:-18px;padding-inline:18px}}}}
</style>
<script type="application/ld+json">{ld}</script>
<script>(function(){{try{{var u="https://md-nexa-media-1i6jj1-preview.freebuff.site/api/hit",b=JSON.stringify({{p:location.pathname,r:document.referrer}});if(navigator.sendBeacon){{navigator.sendBeacon(u,new Blob([b],{{type:"text/plain"}}))}}else{{fetch(u,{{method:"POST",body:b,keepalive:true,headers:{{"content-type":"text/plain"}}}})}}}}catch(e){{}}}})();</script>
</head>
<body>
<main class="wrap">
<div class="top"><a class="brand" href="/"><i></i>MD Nexa</a><nav><a href="/play/">Arcade</a><a href="/products/">Apps</a><a href="/">Studio</a></nav></div>

<header>
<p class="eyebrow"><i></i>Browser games</p>
<h1>{total} games. One tab.<br>Nothing to install.</h1>
<p class="lead"><b>{own} games built in our studio</b>, plus {open_count} open-source games from other developers — each one credited, licensed and linked to its own source. Every studio game plays right here in a full-screen page with a leaderboard; the rest open on the author’s page. No account, no download.</p>
<ul class="stats"><li><b>{total}</b> games</li><li><b>{own}</b> made by us</li><li><b>0</b> installs</li><li><b>No</b> sign-ups</li></ul>
</header>

<div class="tools">
<div class="search"><input id="q" type="search" placeholder="Search {total} games — snake, puzzles, racing, roguelike…" aria-label="Search the arcade"><span class="count" id="count">{total} games</span></div>
<div class="chips" id="chips" role="group" aria-label="Filter by genre">
<button class="chip" data-cat="all" aria-pressed="true">All <b>{total}</b></button>
{chips}
</div>
</div>

{sections}

<p class="empty" id="empty" hidden>Nothing matches that — try a shorter word, or “All”.</p>

<p class="note"><b>How the arcade works, and why it is legal.</b> Our own games are served from this site. Every other card is a link, not a copy: pressing play opens the author’s own page, so you always get their latest build, their credit and their licence — MIT, Apache, GPL, AGPL, MPL, BSD or public domain, as shown on the card. The thumbnails are screenshots of those same pages, kept here so the index loads fast. If a game goes offline, or you are an author and would like a card removed, write to us and we will take it down the same day.</p>

<p class="note"><b>The stars are in two places, and they mean different things.</b> The gold score next to a card is our own editorial rating. The star row underneath is for players: tap it to rate the game out of five. One vote per device, re-voting replaces your old score, and the average appears as soon as people start voting.</p>

<footer>
  Made by <a href="/">MD Nexa</a> · all our apps on <a href="/products/">one page</a> · free apps on <a href="https://play.google.com/store/apps/developer?id=MD+Nexa">Google Play</a>.
</footer>
</main>
<script>(function(){{
var q=document.getElementById('q'),cards=[].slice.call(document.querySelectorAll('.card')),groups=[].slice.call(document.querySelectorAll('.group')),empty=document.getElementById('empty'),count=document.getElementById('count'),chips=[].slice.call(document.querySelectorAll('.chip')),cat='all';
function render(){{
  var t=q.value.trim().toLowerCase(),n=0;
  cards.forEach(function(el){{
    var okCat = cat==='all' || el.getAttribute('data-cat')===cat;
    var okText = !t || el.getAttribute('data-name').indexOf(t)>-1;
    var ok = okCat && okText;
    el.hidden=!ok; if(ok)n++;
  }});
  groups.forEach(function(g){{ g.hidden = g.querySelectorAll('.card:not([hidden])').length===0; }});
  empty.hidden=n>0; count.textContent=n+(n===1?' game':' games');
}}
q.addEventListener('input',render);
chips.forEach(function(c){{c.addEventListener('click',function(){{
  cat=c.getAttribute('data-cat');
  chips.forEach(function(x){{x.setAttribute('aria-pressed', x===c ? 'true':'false');}});
  render();
}});}});
render();
}})();</script>
</body>
</html>
'''

if __name__ == "__main__":
    main()
