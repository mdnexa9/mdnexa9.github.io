#!/usr/bin/env python3
"""Generate our own arcade game pages: play/<slug>/index.html.

Each page is self-contained: the game code is inlined, plus SEO metadata,
VideoGame + FAQPage JSON-LD, the player star-rating widget, the leaderboard
and a score-posting form (all from /play/ratings.js).

Run:  python3 arcade_games/build.py
"""
import json
import os
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
# In the repository the site root is the repo root; locally it is live_site/.
SITE = pathlib.Path(os.environ.get('SITE_ROOT') or HERE.parent)
OUT = SITE / 'play'
BASE = 'https://mdnexa.online/play/'

CSS = """:root{--line:#1b2236;--text:#eef1f9;--muted:#98a3bf;--grad:linear-gradient(96deg,#4ed5ff,#7b8cf8 55%,#9e6df7)}
*{box-sizing:border-box}
html,body{margin:0;background:#05060c;color:var(--text);font:16px/1.6 -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;overscroll-behavior:none}
body{-webkit-user-select:none;user-select:none}
.app{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;min-height:100vh;min-height:100dvh;padding:10px;touch-action:none}
.hud{width:min(100%,360px);display:flex;justify-content:space-between;align-items:baseline;gap:10px;font-size:12.5px;color:var(--muted);letter-spacing:.08em;text-transform:uppercase}
.hud b{display:block;font-size:22px;color:var(--text);letter-spacing:0;text-transform:none}
.hud .r{text-align:right}
.stage{position:relative;width:min(100%,360px);aspect-ratio:9/16;max-height:calc(100dvh - 110px)}
canvas{width:100%;height:100%;display:block;border-radius:22px;border:1px solid var(--line);background:#080a14;touch-action:none}
.ov{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;padding:24px;text-align:center;background:rgba(5,6,12,.88);backdrop-filter:blur(6px);border-radius:22px;z-index:3}
.ov.hide{display:none}
.ov h2{margin:0;font-size:26px}
.ov p{margin:0;color:var(--muted);font-size:15px}
.ov .big{font-size:46px;font-weight:750;background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent;line-height:1}
button{font:inherit;font-weight:650;border:0;border-radius:999px;padding:12px 24px;background:var(--grad);color:#08101f;cursor:pointer}
a.back{color:#9fb0ff;font-size:13px;text-decoration:none}
.row{display:flex;gap:10px;flex-wrap:wrap;justify-content:center}
.hint{margin:0;color:#6f7a96;font-size:12.5px;text-align:center}
.about{max-width:760px;margin:0 auto;padding:30px 20px 70px;-webkit-user-select:text;user-select:text}
.crumbs{display:flex;gap:10px;flex-wrap:wrap;font-size:13px;color:#7c87a4;margin:0 0 18px}
.crumbs a{color:#9fb0ff;text-decoration:none}
h1{font-size:clamp(28px,5vw,40px);letter-spacing:-.02em;line-height:1.1;margin:0 0 12px}
h2{font-size:18px;letter-spacing:-.01em;margin:30px 0 10px}
p{color:#b7c1d8;margin:0 0 13px}
ul{color:#b7c1d8;margin:0 0 14px;padding-inline-start:20px}
li{margin:0 0 5px}
a{color:#9fb0ff}
.card{background:#0a0d18;border:1px solid var(--line);border-radius:16px;padding:16px 18px;margin:18px 0 0}
.card h2{margin:0 0 8px;font-size:14px;letter-spacing:.14em;text-transform:uppercase;color:#9aa6c4}
.rate{font-size:13.5px}
.rate .rb{font-size:24px}
.faq{border-top:1px solid var(--line);margin-top:26px;padding-top:6px}
footer{margin-top:34px;border-top:1px solid var(--line);padding-top:16px;font-size:13px;color:#6f7a96;line-height:1.9}
.mgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;width:100%;height:100%;padding:18px}
.mcard{aspect-ratio:1;border-radius:14px;border:1px solid var(--line);background:#0a0d18;color:#4ed5ff;font-size:clamp(22px,7vw,34px);display:flex;align-items:center;justify-content:center;cursor:pointer;padding:0;transition:transform .12s,background .12s,border-color .12s}
.mcard .face{line-height:1;font-weight:700}
.mcard.open,.mcard.done{background:#111a33;border-color:#4ed5ff;box-shadow:0 0 22px rgba(78,213,255,.25)}
.mcard.done{opacity:.55}
.stage.dom{display:flex;flex-direction:column}
.tgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;width:100%;aspect-ratio:1;padding:14px}
.tcell{aspect-ratio:1;border-radius:16px;border:1px solid var(--line);background:#0a0d18;color:#eef1f9;font-size:clamp(30px,10vw,48px);font-weight:750;display:flex;align-items:center;justify-content:center;padding:0;cursor:pointer}
.tcell.x{color:#4ed5ff;text-shadow:0 0 22px rgba(78,213,255,.5)}
.tcell.o{color:#ff5fd2;text-shadow:0 0 22px rgba(255,95,210,.45)}
.tcell:disabled{cursor:default}
.levels{display:flex;gap:8px;justify-content:center;padding:0 14px 12px}
.levels button{padding:8px 14px;font-size:12.5px;background:#121729;color:#a7b2cc;border:1px solid var(--line)}
.levels button.on{background:var(--grad);color:#08101f;border-color:transparent}
.status{margin:0;padding:0 16px 14px;text-align:center;color:var(--muted);font-size:13.5px;min-height:22px}
.kwrap{display:flex;flex-direction:column;justify-content:center;gap:12px;width:100%;height:100%;padding:16px 14px;direction:rtl}
.word{display:flex;gap:7px;justify-content:center;flex-wrap:wrap;min-height:56px;align-items:center}
.wcell{width:42px;height:52px;border-radius:12px;border:1px solid var(--line);background:#0a0d18;display:flex;align-items:center;justify-content:center;font-size:26px;font-weight:700;color:#39415c}
.wcell.on{color:#eef1f9;border-color:#4ed5ff;box-shadow:0 0 18px rgba(78,213,255,.2)}
.khint{text-align:center;color:#98a3bf;font-size:14px;margin:0}
.kmsg{text-align:center;color:#8ef0c0;font-size:13px;margin:0;min-height:36px}
.keys{display:grid;grid-template-columns:repeat(7,1fr);gap:5px}
.kkey{border-radius:10px;border:1px solid var(--line);background:#0f1424;color:#dfe6f7;font-size:16px;padding:8px 0;cursor:pointer;font-weight:600}
.kkey.used{background:#0a2418;border-color:#2f7a52;color:#8ef0c0}
.kkey.bad{background:#2a1119;border-color:#7a2f44;color:#ff9bab}"""


def hud(items):
    out = []
    for i, (label, id_) in enumerate(items):
        cls = ' class="r"' if i % 2 else ''
        out.append(f'<div{cls}>{label}<b id="{id_}">{0}</b></div>')
    return '\n    '.join(out)


def render(g):
    slug = g['slug']
    url = BASE + slug + '/'
    js = (HERE / 'js' / (slug + '.js')).read_text(encoding='utf-8')
    faq_json = json.dumps({
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        'mainEntity': [
            {'@type': 'Question', 'name': q,
             'acceptedAnswer': {'@type': 'Answer', 'text': a}}
            for q, a in g['faq']
        ]
    }, ensure_ascii=False)
    game_json = json.dumps({
        '@context': 'https://schema.org',
        '@type': 'VideoGame',
        'name': g['title'],
        'url': url,
        'description': g['desc'],
        'genre': g['genre'],
        'gamePlatform': ['Web browser', 'Mobile browser'],
        'applicationCategory': 'Game',
        'operatingSystem': 'Any',
        'playMode': 'SinglePlayer',
        'author': {'@type': 'Organization', 'name': 'MD Nexa', 'url': 'https://mdnexa.online/'},
        'publisher': {'@type': 'Organization', 'name': 'MD Nexa', 'url': 'https://mdnexa.online/'},
        'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
        'inLanguage': g['lang'],
    }, ensure_ascii=False)

    howto = '\n'.join('    <li>%s</li>' % i for i in g['howto'])
    tips = '\n'.join('    <li>%s</li>' % i for i in g['tips'])
    faq_html = '\n'.join('    <p><b>%s</b> %s</p>' % (q, a) for q, a in g['faq'])
    links = ' \u00b7 '.join('<a href="%s">%s</a>' % (h, t) for h, t in g['links'])
    hud_html = hud(g['hud'])
    extra_css = ('\n' + g['css']) if g.get('css') else ''

    page = f'''<!doctype html>
<html lang="{g['lang']}"{' dir="rtl"' if g.get('rtl') else ''}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{g['meta_title']}</title>
<meta name="description" content="{g['desc']}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#05060c">
<meta property="og:type" content="website">
<meta property="og:title" content="{g['og_title']}">
<meta property="og:description" content="{g['og_desc']}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="https://mdnexa.online/play/covers/{slug}.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="any">
<style>
{CSS}{extra_css}
</style>
<script type="application/ld+json">{game_json}</script>
<script type="application/ld+json">{faq_json}</script>
<script>(function(){{try{{var u="https://md-nexa-media-1i6jj1-preview.freebuff.site/api/hit",b=JSON.stringify({{p:location.pathname,r:document.referrer}});if(navigator.sendBeacon){{navigator.sendBeacon(u,new Blob([b],{{type:"text/plain"}}))}}else{{fetch(u,{{method:"POST",body:b,keepalive:true,headers:{{"content-type":"text/plain"}}}})}}}}catch(e){{}}}})();</script>
</head>
<body>

<div class="app">
  <div class="hud">
    {hud_html}
  </div>
  <div class="stage{g['stage_class']}">
{g['stage']}
    <div id="ov" class="ov hide">
      <h2 id="ovTitle">{g['ov_title']}</h2>
      <div class="big" id="ovScore">0</div>
      <p id="ovNote">{g['ov_note']}</p>
      <div class="row"><button id="again">{g['again']}</button><a class="back" href="/play/">{g['all_games']}</a></div>
    </div>
  </div>
  <p class="hint">{g['hint']}</p>
</div>

<main class="about">
  <nav class="crumbs"><a href="/">MD Nexa</a><span>\u00b7</span><a href="/play/">{g['arcade']}</a><span>\u00b7</span><span>{g['title']}</span></nav>
  <h1>{g['h1']}</h1>
  <p>{g['hero']}</p>

  <div class="card">
    <h2>{g['rate_label']}</h2>
    <div class="rate" data-rate="{slug}"></div>
  </div>

  <h2>{g['howto_label']}</h2>
  <ul>
{howto}
  </ul>

  <h2>{g['tips_label']}</h2>
  <ul>
{tips}
  </ul>

  <div class="card">
    <h2>{g['scores_label']}</h2>
    <div data-scores="{slug}" data-limit="10"></div>
    <div data-submit-score="{slug}" data-over="#ov" data-score-src="#ovScore" style="display:none"></div>
  </div>

  <div class="faq">
    <h2>{g['faq_label']}</h2>
{faq_html}
  </div>

  <footer>
    {g['footer']}<br>
    {links}
  </footer>
</main>

<script src="/play/ratings.js" defer></script>
<script>
{js}
</script>
</body>
</html>
'''
    d = OUT / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(page, encoding='utf-8')
    return len(page.encode('utf-8'))


def main():
    total = 0
    for g in GAMES:
        n = render(g)
        total += n
        print('%-18s %6d bytes  %s' % (g['slug'], n, 'play/%s/index.html' % g['slug']))
    print('total', total, 'bytes in', len(GAMES), 'pages')


if __name__ == '__main__':
    main()
