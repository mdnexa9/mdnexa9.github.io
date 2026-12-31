#!/usr/bin/env python3
"""Build our arcade pages from the descriptions in games.py.

Every game gets two pages:

    play/<slug>/index.html        the game page: cover, rating, how to play,
                                  tips, FAQ, leaderboard, related games
    play/<slug>/play/index.html   the play page: just the game, full screen,
                                  with sound, fullscreen and score posting

Both pages are self-contained (CSS and game code inlined), so they load fast
and keep working offline.  The play page is canonical to the game page so
search engines index one page per game instead of two.

Run:  python3 arcade_games/build.py
"""
import json
import os
import pathlib
import re

from games import GAMES  # noqa: E402  (build_all.py may override this)

HERE = pathlib.Path(__file__).resolve().parent
SITE = pathlib.Path(os.environ.get('SITE_ROOT') or HERE.parent)
OUT = SITE / 'play'
BASE = 'https://mdnexa.online/play/'
ORIGIN = 'https://mdnexa.online'
COVER = ORIGIN + '/play/covers/%s.jpg'
OG = ORIGIN + '/assets/og/%s.jpg'
JS_V = '16'
_LIVE_META = {}
if (OUT / 'games.json').exists():
    for _x in json.loads((OUT / 'games.json').read_text(encoding='utf-8')):
        _LIVE_META[_x['slug']] = _x

CSS = """:root{--ink:#060511;--panel:#0b0a1c;--panel2:#100e26;--line:#241f45;--text:#f4f2ff;--muted:#a7a3c8;--a:#38e8ff;--b:#a06bff}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--ink);color:var(--text);font:16px/1.62 -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;-webkit-font-smoothing:antialiased;overflow-x:hidden}
a{color:inherit;text-decoration:none}
body::before{content:"";position:fixed;inset:0;pointer-events:none;z-index:0;background:
 radial-gradient(720px 420px at 12% -8%,color-mix(in srgb,var(--a) 22%,transparent),transparent 70%),
 radial-gradient(760px 480px at 92% 4%,color-mix(in srgb,var(--b) 24%,transparent),transparent 72%),
 radial-gradient(900px 620px at 50% 110%,color-mix(in srgb,var(--b) 16%,transparent),transparent 70%)}
.top{position:relative;z-index:2;display:flex;align-items:center;justify-content:space-between;gap:16px;max-width:1160px;margin:0 auto;padding:20px 22px}
.brand{display:flex;align-items:center;gap:10px;font-weight:800;letter-spacing:-.02em;font-size:16px}
.brand img{display:block;width:28px;height:28px;border-radius:9px;border:1px solid color-mix(in srgb,var(--a) 35%,rgba(157,180,255,.2));box-shadow:0 0 20px color-mix(in srgb,var(--a) 30%,transparent)}
.top nav{display:flex;gap:18px;font-size:14px;color:var(--muted)}
.top nav a:hover{color:var(--text)}
.wrap{position:relative;z-index:1;max-width:1100px;margin:0 auto;padding:8px 22px 70px}
.crumbs{display:flex;gap:10px;flex-wrap:wrap;font-size:13px;color:#817da6;margin:6px 0 20px}
.crumbs a:hover{color:var(--a)}

/* ---------- hero ---------- */
.hero{display:grid;grid-template-columns:minmax(0,420px) minmax(0,1fr);gap:clamp(20px,4vw,46px);align-items:center;margin:0 0 34px}
.art{position:relative;border-radius:26px;padding:2px;background:linear-gradient(150deg,color-mix(in srgb,var(--a) 70%,transparent),color-mix(in srgb,var(--b) 70%,transparent));box-shadow:0 40px 90px -50px color-mix(in srgb,var(--a) 85%,transparent)}
.art .inner{position:relative;aspect-ratio:1/1;border-radius:24px;overflow:hidden;background:
 radial-gradient(120% 100% at 20% 0%,color-mix(in srgb,var(--a) 34%,#0a0a1c),#080715 72%)}
.art img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}
.art .letter{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:96px;font-weight:900;color:rgba(244,242,255,.14)}
.art .glare{position:absolute;inset:0;background:linear-gradient(180deg,transparent 55%,rgba(4,4,14,.72));pointer-events:none}
.art .tag{position:absolute;left:14px;bottom:14px;font-size:11px;letter-spacing:.14em;text-transform:uppercase;padding:6px 11px;border-radius:999px;background:rgba(6,5,17,.75);border:1px solid var(--line);backdrop-filter:blur(6px)}
.kicker{display:inline-flex;align-items:center;gap:9px;font-size:12px;letter-spacing:.2em;text-transform:uppercase;color:var(--a);margin:0 0 14px}
.kicker i{width:26px;height:2px;background:linear-gradient(90deg,var(--a),var(--b));display:inline-block;border-radius:2px}
h1{font-size:clamp(38px,6.4vw,66px);line-height:.98;letter-spacing:-.045em;margin:0 0 14px;font-weight:850}
.tagline{color:#cfcbe8;font-size:clamp(16px,1.9vw,19px);margin:0 0 22px;max-width:44ch}
.cta{display:flex;align-items:center;gap:16px;flex-wrap:wrap;margin:0 0 20px}
.btn{display:inline-flex;align-items:center;gap:12px;font-weight:800;font-size:16.5px;padding:16px 30px;border-radius:999px;color:#050311;
 background:linear-gradient(100deg,var(--a),var(--b));box-shadow:0 18px 44px -18px color-mix(in srgb,var(--a) 80%,transparent);transition:transform .14s,box-shadow .14s}
.btn:hover{transform:translateY(-2px) scale(1.015);box-shadow:0 24px 54px -18px color-mix(in srgb,var(--b) 90%,transparent)}
.btn span{font-size:13px;opacity:.62;font-weight:700}
.free{color:#8b87b0;font-size:13px;line-height:1.5}
.free b{color:#cfcbe8;font-weight:650}
.meta{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 0;padding:0;list-style:none}
.meta li{font-size:11.5px;letter-spacing:.11em;text-transform:uppercase;color:#c9c5e6;border:1px solid var(--line);background:rgba(12,10,30,.7);border-radius:999px;padding:6px 12px}
.ratebox{margin:18px 0 0;padding:14px 16px;border:1px solid var(--line);border-radius:16px;background:rgba(10,9,24,.66);max-width:430px}
.ratebox .rate{font-size:13.5px}
.ratebox .rb{font-size:24px}
.rate-label{display:block;font-size:10.5px;letter-spacing:.16em;text-transform:uppercase;color:#8a86ae;margin:0 0 4px}

/* ---------- panels ---------- */
.grid2{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:18px;margin:0 0 18px}
.panel{border:1px solid var(--line);border-radius:22px;background:linear-gradient(180deg,rgba(16,14,38,.86),rgba(9,8,22,.86));padding:24px 26px;margin:0 0 18px}
.panel h2{font-size:11.5px;letter-spacing:.18em;text-transform:uppercase;color:#9691bd;margin:0 0 14px;font-weight:750}
.panel h3{font-size:19px;letter-spacing:-.02em;margin:0 0 8px}
.panel p,.panel li{color:#bdb8da}
.panel p{margin:0 0 12px}
.panel ul{margin:0;padding-inline-start:19px}
.panel li{margin:0 0 9px}
.panel li b{color:#fff}
.panel li::marker{color:var(--a)}
.faq{border-top:1px solid var(--line);margin:30px 0 0;padding-top:6px}
.faq p{margin:0 0 14px;color:#b6b1d6}
.faq b{color:#fff;display:block;margin:0 0 2px}
.scores .lb{margin-top:4px}
.rel{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.relcard{display:flex;gap:12px;align-items:center;padding:10px;border:1px solid var(--line);border-radius:16px;background:rgba(10,9,24,.6);transition:border-color .15s,transform .15s}
.relcard:hover{border-color:var(--a);transform:translateY(-2px)}
.relcard .rimg{width:54px;height:54px;flex:0 0 54px;border-radius:12px;overflow:hidden;background:linear-gradient(140deg,color-mix(in srgb,var(--a) 30%,#0b0a1c),#080715)}
.relcard img{width:100%;height:100%;object-fit:cover;display:block}
.relcard span{font-size:13.5px;font-weight:650;line-height:1.3}
footer.site{position:relative;z-index:1;max-width:1100px;margin:0 auto;padding:0 22px 46px;color:#726e94;font-size:13px;border-top:1px solid var(--line);padding-top:20px;line-height:1.9}
footer.site a{color:#a9a4d6;text-decoration:underline;text-decoration-color:#332e58}

/* ---------- the game itself ---------- */
.playbody{height:100dvh;overflow:hidden;display:flex;flex-direction:column;background:#04030c}
.playbody::before{display:none}
.pbar{position:relative;z-index:4;flex:0 0 auto;display:flex;align-items:center;gap:12px;padding:10px 14px;background:rgba(6,5,17,.8);border-bottom:1px solid var(--line);backdrop-filter:blur(10px)}
.pback{width:38px;height:38px;display:grid;place-items:center;border-radius:11px;border:1px solid var(--line);background:rgba(16,14,38,.8);font-size:17px;color:#cfcbe8}
.pback:hover{border-color:var(--a);color:#fff}
.pexit{width:auto;display:inline-flex;align-items:center;gap:7px;padding:0 13px;font-size:12.5px;font-weight:750;letter-spacing:.01em;white-space:nowrap}
.pexit:hover{border-color:#ff8a9b;color:#fff;background:rgba(255,77,109,.14)}
@media(max-width:560px){.pexit{padding:0 10px;font-size:11.5px;gap:5px}.ptitle s{display:none}
.pbrand{width:34px;padding:0;justify-content:center}.pbrand b{display:none}.pbar{gap:7px}.ptitle{font-size:13px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
.pbrand{display:inline-flex;align-items:center;gap:7px;height:32px;padding:0 11px 0 5px;border-radius:10px;border:1px solid var(--line);background:linear-gradient(100deg,rgba(56,232,255,.10),rgba(160,107,255,.13));color:#e6e2ff;font-weight:800;font-size:11px;letter-spacing:.04em;flex:0 0 auto}
.pbrand img{display:block;width:22px;height:22px;border-radius:7px;border:1px solid rgba(157,180,255,.2)}
.pbrand:hover{border-color:var(--a);color:#fff}
@media(max-width:460px){.pbrand{padding:0 5px}.pbrand b{display:none}}
.pfloat{display:none}
.pshell:fullscreen .pfloat{display:inline-flex;align-items:center;gap:7px;position:absolute;top:12px;inset-inline-start:12px;z-index:6;height:32px;padding:0 11px 0 5px;border-radius:10px;border:1px solid rgba(255,255,255,.18);background:rgba(8,7,20,.72);backdrop-filter:blur(8px);color:#e6e2ff;font-weight:800;font-size:11px;letter-spacing:.04em;opacity:.82}
.pshell:fullscreen .pfloat:hover{opacity:1;border-color:var(--a)}
.pshell:fullscreen .pfloat img{display:block;width:22px;height:22px;border-radius:7px;border:1px solid rgba(157,180,255,.2)}
.ptitle{font-weight:750;font-size:15px;letter-spacing:-.01em;display:flex;align-items:center;gap:9px;min-width:0}
.ptitle s{text-decoration:none;font-size:9.5px;letter-spacing:.14em;text-transform:uppercase;color:var(--a);border:1px solid color-mix(in srgb,var(--a) 40%,transparent);border-radius:999px;padding:3px 8px;white-space:nowrap}
.pactions{margin-inline-start:auto;display:flex;gap:8px}
.ico{width:38px;height:38px;border-radius:11px;border:1px solid var(--line);background:rgba(16,14,38,.8);color:#cfcbe8;font-size:16px;cursor:pointer;display:grid;place-items:center;padding:0}
.ico:hover{border-color:var(--a);color:#fff}
.ico:focus-visible,.pback:focus-visible{outline:2px solid var(--a);outline-offset:2px}
.pshell{position:relative;z-index:1;flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:9px;padding:10px;min-height:0}
.phud{width:min(100%,420px);display:flex;justify-content:space-between;align-items:baseline;gap:12px;font-size:10.5px;color:#8a86ae;letter-spacing:.13em;text-transform:uppercase}
.phud b{display:block;font-size:22px;color:#fff;letter-spacing:-.01em;text-transform:none;font-weight:800;line-height:1.15}
.phud .r{text-align:right}
.pstage{position:relative;width:min(100%,420px);aspect-ratio:9/16;max-height:calc(100dvh - 168px);border-radius:24px;overflow:hidden;
 box-shadow:0 0 0 1px var(--line),0 0 70px -18px color-mix(in srgb,var(--a) 70%,transparent),0 40px 90px -40px #000}
.pstage canvas{width:100%;height:100%;display:block;background:#04040c;touch-action:none}
.pstage.dom{display:flex;flex-direction:column;background:linear-gradient(180deg,#0b0a1e,#05040d)}
.pstage .pload{position:absolute;inset:0;z-index:5;display:grid;place-items:center;background:#05060c;color:#8d88b4;font:600 13px/1.5 system-ui,sans-serif;letter-spacing:.02em;transition:opacity .3s}
.pstage .pload.off{opacity:0;pointer-events:none}
.phint{margin:0;color:#7b77a0;font-size:12.5px;text-align:center;max-width:420px}
.ov{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:22px;text-align:center;background:rgba(5,4,14,.9);backdrop-filter:blur(7px);z-index:3}
.ov.hide{display:none}
.ov h2{margin:0;font-size:22px;letter-spacing:-.02em}
.ov .big{font-size:56px;font-weight:850;line-height:1;letter-spacing:-.04em;background:linear-gradient(96deg,var(--a),var(--b));-webkit-background-clip:text;background-clip:text;color:transparent}
.ov p{margin:0;color:var(--muted);font-size:13.5px}
.ov .row{display:flex;gap:10px;flex-wrap:wrap;justify-content:center;margin-top:4px}
.ov button{font:inherit;font-weight:750;border:0;border-radius:999px;padding:12px 24px;background:linear-gradient(96deg,var(--a),var(--b));color:#050311;cursor:pointer}
.ov a.back{color:#a9a4d6;font-size:12.5px;text-decoration:underline;text-decoration-color:#332e58;align-self:center}
.ov .postwrap{margin-top:8px;width:100%;max-width:320px}
.ov .post{justify-content:center}
.ov .post input{background:#0d0b22;border-color:var(--line)}

/* ---------- in-game DOM boards ---------- */
.mgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;width:100%;height:100%;padding:18px}
.mcard{aspect-ratio:1;border-radius:14px;border:1px solid var(--line);background:#0d0b22;color:var(--a);font-size:clamp(22px,7vw,34px);display:flex;align-items:center;justify-content:center;cursor:pointer;padding:0;transition:transform .12s,background .12s,border-color .12s}
.mcard:active{transform:scale(.96)}
.mcard .face{line-height:1;font-weight:700}
.mcard.open,.mcard.done{background:#171345;border-color:var(--a);box-shadow:0 0 24px color-mix(in srgb,var(--a) 40%,transparent)}
.mcard.done{opacity:.5}
.tgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;width:100%;aspect-ratio:1;padding:14px}
.tcell{aspect-ratio:1;border-radius:16px;border:1px solid var(--line);background:#0d0b22;color:#f4f2ff;font-size:clamp(30px,10vw,48px);font-weight:800;display:flex;align-items:center;justify-content:center;padding:0;cursor:pointer}
.tcell.x{color:var(--a);text-shadow:0 0 24px color-mix(in srgb,var(--a) 70%,transparent)}
.tcell.o{color:#ff5fd2;text-shadow:0 0 24px rgba(255,95,210,.6)}
.tcell:disabled{cursor:default}
.levels{display:flex;gap:8px;justify-content:center;padding:0 14px 12px}
.levels button{padding:8px 14px;font-size:12.5px;background:#141130;color:#b6b1d6;border:1px solid var(--line);border-radius:999px;cursor:pointer}
.levels button.on{background:linear-gradient(96deg,var(--a),var(--b));color:#050311;border-color:transparent;font-weight:700}
.status{margin:0;padding:0 16px 12px;text-align:center;color:var(--muted);font-size:13.5px;min-height:22px}
.kwrap{display:flex;flex-direction:column;justify-content:center;gap:12px;width:100%;height:100%;padding:16px 14px;direction:rtl}
.word{display:flex;gap:7px;justify-content:center;flex-wrap:wrap;min-height:56px;align-items:center}
.wcell{width:42px;height:52px;border-radius:12px;border:1px solid var(--line);background:#0d0b22;display:flex;align-items:center;justify-content:center;font-size:26px;font-weight:700;color:#3c3768}
.wcell.on{color:#fff;border-color:var(--a);box-shadow:0 0 20px color-mix(in srgb,var(--a) 35%,transparent)}
.khint{text-align:center;color:#a7a3c8;font-size:14px;margin:0}
.kmsg{text-align:center;color:#8ef0c0;font-size:13px;margin:0;min-height:36px}
.keys{display:grid;grid-template-columns:repeat(7,1fr);gap:5px}
.kkey{border-radius:10px;border:1px solid var(--line);background:#141130;color:#e6e2ff;font-size:16px;padding:8px 0;cursor:pointer;font-weight:650}
.kkey.used{background:#0c2a1e;border-color:#2f7a52;color:#8ef0c0}
.kkey.bad{background:#2a1119;border-color:#7a2f44;color:#ff9bab}

@media(max-width:860px){
 .hero{grid-template-columns:1fr;gap:22px}
 .art{max-width:420px;margin:0 auto;width:100%}
 h1{font-size:clamp(34px,9vw,48px)}
 .grid2{grid-template-columns:1fr}
 .rel{grid-template-columns:1fr 1fr}
 .wrap{padding:4px 18px 56px}
}
@media(max-width:520px){
 .rel{grid-template-columns:1fr}
 .panel{padding:20px}
 .top{padding:16px 18px}
}
@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
"""


def hud_html(items):
    out = []
    for i, (label, id_) in enumerate(items):
        cls = ' class="r"' if i % 2 else ''
        out.append('<div%s>%s<b id="%s">0</b></div>' % (cls, label, id_))
    return '\n      '.join(out)


def rel_slug(href):
    return href.strip('/').split('/')[-1]


_LIVE_FILE = OUT / 'games.json'
LIVE = ({g['slug'] for g in json.loads(_LIVE_FILE.read_text(encoding='utf-8'))}
        if _LIVE_FILE.exists() else set())


def related(g):
    cards = []
    for href, title in g['links']:
        if LIVE and rel_slug(href) not in LIVE:
            continue
        if len(cards) >= 6:
            break
        cards.append(
            "<a class=\"relcard\" href=\"%s\"><span class=\"rimg\"><img src=\"/play/covers/%s.webp\" alt=\"\" "
            "loading=\"lazy\" onerror=\"if(this.src.endsWith('.jpg'))this.remove();else this.src=this.src.replace('.webp','.jpg')\"></span><span>%s</span></a>"
            % (href, rel_slug(href), title))
    return '\n      '.join(cards)


def common_head(g):
    game_json = json.dumps({
        '@context': 'https://schema.org',
        '@type': 'VideoGame',
        'name': g['title'],
        'url': BASE + g['slug'] + '/',
        'description': g['desc'],
        'genre': g['genre'],
        'gamePlatform': ['Web browser', 'Mobile browser'],
        'applicationCategory': 'Game',
        'operatingSystem': 'Any',
        'playMode': 'SinglePlayer',
        'author': {'@type': 'Organization', 'name': 'MD Nexa', 'url': ORIGIN + '/'},
        'publisher': {'@type': 'Organization', 'name': 'MD Nexa', 'url': ORIGIN + '/'},
        'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
        'inLanguage': g['lang'],
        'image': OG % g['slug'],
        'isAccessibleForFree': True,
    }, ensure_ascii=False)
    faq_json = json.dumps({
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
            for q, a in g['faq']
        ]
    }, ensure_ascii=False)
    crumb_json = json.dumps({
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'MD Nexa', 'item': ORIGIN + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': g['arcade'], 'item': ORIGIN + '/play/'},
            {'@type': 'ListItem', 'position': 3, 'name': g['title'],
             'item': BASE + g['slug'] + '/'},
        ]
    }, ensure_ascii=False)
    steps = []
    for i, s in enumerate(g['howto']):
        text = re.sub(r'<[^>]+>', '', s)
        steps.append({'@type': 'HowToStep', 'position': i + 1,
                      'name': 'Step %d' % (i + 1), 'text': text.strip()})
    howto_json = json.dumps({
        '@context': 'https://schema.org',
        '@type': 'HowTo',
        'name': 'How to play ' + g['title'],
        'totalTime': 'PT5M',
        'step': steps,
    }, ensure_ascii=False)

    hit = '<script src="/assets/track.js" defer></script>'
    return game_json, faq_json, crumb_json, howto_json, hit


def render(g):
    try:
        import seo_tune
        seo_tune.apply_game(g)
    except Exception:
        pass
    slug = g['slug']
    base = float((_LIVE_META.get(slug) or {}).get('score') or 0)
    name = g['title']
    url = BASE + slug + '/'
    play_url = url + 'play/'
    js = (HERE / 'js' / (slug + '.js')).read_text(encoding='utf-8')
    kit_path = HERE / 'js' / '_kit.js'
    kit = kit_path.read_text(encoding='utf-8') if kit_path.exists() else ''
    lang_attr = ' lang="%s"' % g['lang'] + (' dir="rtl"' if g.get('rtl') else '')
    body_style = '--a:%s;--b:%s' % (g['accent'], g['accent2'])
    game_json, faq_json, crumb_json, howto_json, hit = common_head(g)

    howto = '\n        '.join('<li>%s</li>' % i for i in g['howto'])
    tips = '\n        '.join('<li>%s</li>' % i for i in g['tips'])
    faq_html = '\n        '.join('<p><b>%s</b>%s</p>' % (q, a) for q, a in g['faq'])
    meta_li = '\n        '.join('<li>%s</li>' % m for m in g['meta'])
    genre_li = ''
    genre_foot = ''
    if g.get('category'):
        import genres
        _slug, _label, _ = genres.CATS[g['category']]
        genre_li = ('<li><a href="/play/%s/" style="color:var(--a)">%s</a></li>'
                    % (_slug, _label))
        genre_foot = ' · <a href="/play/%s/">%s</a>' % (_slug, _label)

    cat_words = ' '.join(g['genre'] if isinstance(g['genre'], list) else [g['genre']])
    keywords = ', '.join([
        name, g['slug'], cat_words, g['arcade'], 'free browser game',
        'play ' + name + ' online', 'no download', 'mobile game', 'HTML5 game', 'MD Nexa'])

    import seo_links
    _arts = seo_links.en_articles(g)
    _arts_html = ''
    if _arts:
        _arts_html = ('\n  <section class="panel">\n    <h2>Read more</h2>\n    <ul>\n      '
                      + '\n      '.join('<li><a href="%s">%s</a></li>' % (h, t) for h, t in _arts)
                      + '\n    </ul>\n  </section>\n')

    landing = f'''<!doctype html>
<html{lang_attr}>
<head>
<meta charset="utf-8"><!-- Google tag (gtag.js) --><script async src="https://www.googletagmanager.com/gtm.js?id=GTM-T6RJDZLR"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());</script>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{g['meta_title']}</title>
<meta name="description" content="{g['desc']}">
<meta name="keywords" content="{keywords}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{url}">
<link rel="alternate" hreflang="ar" href="{ORIGIN}/ar/play/{slug}/">
<link rel="alternate" hreflang="x-default" href="{url}">
<meta name="theme-color" content="#060511">
<link rel="manifest" href="/site.webmanifest">
<meta property="og:type" content="website">
<meta property="og:site_name" content="MD Nexa">
<meta property="og:title" content="{g['og_title']}">
<meta property="og:description" content="{g['og_desc']}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{OG % slug}">
<meta property="og:image:alt" content="{name} gameplay screenshot">
<meta name="twitter:description" content="{g['og_desc']}">
<meta name="robots" content="max-image-preview:large">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{g['og_title']}">
<meta name="twitter:image" content="{OG % slug}">
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="any">
<style>{CSS}</style>
<link rel="stylesheet" href="/assets/arcade-theme.css">
<script type="application/ld+json">{game_json}</script>
<script type="application/ld+json">{faq_json}</script>
<script type="application/ld+json">{crumb_json}</script>
<script type="application/ld+json">{howto_json}</script>
{hit}
</head>
<body class="arcade arcade-game" style="{body_style}">
<header class="top">
  <a class="brand" href="/play/" title="Back to the arcade" aria-label="Back to the arcade"><img src="/assets/logo-badge.svg" alt="MD Nexa" width="28" height="28">Arcade</a>
  <nav><a href="/products/">Apps</a><a href="/studio/">Studio</a><a href="/ar/play/{slug}/" hreflang="ar" lang="ar">بالعربية</a></nav>
</header>

<main class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">MD Nexa</a><span>·</span><a href="/play/">{g['arcade']}</a><span>·</span><span>{name}</span></nav>

  <section class="hero">
    <div class="art">
      <div class="inner">
        <span class="letter" aria-hidden="true">{name[:1]}</span>
        <img src="/play/covers/{slug}.webp" alt="{name} gameplay" width="480" height="480" fetchpriority="high" onerror="if(this.src.endsWith('.jpg'))this.remove();else this.src=this.src.replace('.webp','.jpg')">
        <span class="glare"></span>
        <span class="tag">{g['own_tag']}</span>
      </div>
    </div>
    <div class="copy">
      <p class="kicker"><i></i>{g['kicker']}</p>
      <h1>{g['h1']}</h1>
      <p class="tagline">{g['tagline']}</p>
      <div class="cta">
        <a class="btn" href="{play_url}">{g['play_label']} <span>▶</span></a>
        <p class="free"><b>Free</b> · no install<br>no account · phone &amp; desktop</p>
      </div>
      <ul class="meta">
        {genre_li}
        {meta_li}
      </ul>
      <div class="ratebox">
        <span class="rate-label">{g['rate_label']}</span>
        <div class="rate" data-rate="{slug}" data-base="{base:.1f}"></div>
      </div>
      <div data-xp style="margin:14px 0 0;max-width:430px"></div>
    </div>
  </section>

  <div class="grid2">
    <section class="panel">
      <h2>{g['about_label']}</h2>
      <p>{g['hero']}</p>
      <h2 style="margin-top:22px">{g['howto_label']}</h2>
      <ul>
        {howto}
      </ul>
    </section>
    <aside>
      <section class="panel scores">
        <h2>{g['scores_label']}</h2>
        <div data-scores="{slug}" data-limit="10"></div>
        <p style="margin:12px 0 0;font-size:12.5px;color:#817da6">{g['scores_note']}</p>
      </section>
      <section class="panel">
        <h2>{g['tips_label']}</h2>
        <ul>
          {tips}
        </ul>
      </section>
    </aside>
  </div>

  <section class="panel">
    <h2>{g['faq_label']}</h2>
    <div class="faq">
      {faq_html}
    </div>
  </section>

  <section class="panel">
    <h2>{g['more_label']}</h2>
    <div class="rel">
      {related(g)}
    </div>
  </section>{_arts_html}
<section class="panel" id="reviews"><h2>Player reviews &amp; comments</h2><div data-reviews="{slug}"></div></section>
</main>

<footer class="site">
  {g['footer']}<br>
  <a href="/play/">{g['all_games']}</a> · <a href="/play/{slug}/play/">{g['play_label']}</a>{genre_foot}
  · <a href="/ar/play/{slug}/" hreflang="ar" lang="ar">العب {g['title']} بالعربية</a>
</footer>

<script src="/play/api.js?v=16" defer></script>
<script src="/play/points.js?v=16" defer></script>
<script src="/play/ratings.js?v=17" defer></script>
<script src="/play/player.js?v=16" defer></script>
<script src="/play/arcade-pwa.js?v=16" defer></script>
<script src="/play/arcade-events.js?v=16" defer></script>
<script src="/play/social/config.js?v=1" defer></script><script src="/play/social/social.js?v=3" defer></script><script src="/play/social/comments.js?v=1" defer></script>
<script src="/play/reviews.js?v=17" defer></script>
<script src="/play/share-score.js?v=16" defer></script>
<script src="/play/arcade-quests.js?v=16" defer></script>
<script src="/play/arcade-plus.js?v=16" defer></script>
</body>
</html>
'''

    psh = f'<script src="/play/play-shell.js?v={JS_V}" defer></script>\n' if '<iframe' in g['stage'] else ''
    play = f'''<!doctype html>
<html{lang_attr}>
<head>
<meta charset="utf-8"><!-- Google tag (gtag.js) --><script async src="https://www.googletagmanager.com/gtm.js?id=GTM-T6RJDZLR"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());</script>
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
<title>{name} — play | MD Nexa</title>
<meta name="description" content="{g['desc']}">
<link rel="canonical" href="{url}">
<meta name="robots" content="noindex,follow">
<meta name="theme-color" content="#04030c">
<link rel="manifest" href="/play/{slug}/manifest.webmanifest">
<meta property="og:type" content="website">
<meta property="og:title" content="{g['og_title']}">
<meta property="og:description" content="{g['og_desc']}">
<meta property="og:url" content="{play_url}">
<meta property="og:image" content="{OG % slug}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{OG % slug}">
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="any">
<style>{CSS}</style>
<link rel="stylesheet" href="/assets/arcade-theme.css">
<script src="/assets/track.js" defer></script>
</head>
<body class="playbody arcade" style="{body_style}">
<div class="pbar">
  <a class="pbrand" href="/play/" aria-label="All games" title="All games"><img src="/assets/logo-badge.svg" alt="" width="22" height="22"><b>Arcade</b></a>
  <a class="pback pexit" href="/play/" aria-label="Exit to all games" title="Exit to all games (Esc)"><span aria-hidden="true">←</span><b>Exit</b></a>
  <div class="ptitle">{name} <s>{g['own_tag']}</s></div>
  <div class="pactions">
    <button id="snd" class="ico" type="button" aria-pressed="false" title="Sound">🔊</button>
    <button id="fs" class="ico" type="button" title="Fullscreen" aria-label="Fullscreen">⛶</button>
  </div>
</div>

<div class="pshell">
  <div class="phud">
      {hud_html(g['hud'])}
  </div>
  <div class="pstage{g['stage_class']}">
  <a class="pfloat" href="/play/" aria-label="All games" title="All games"><img src="/assets/logo-badge.svg" alt="" width="22" height="22"><b>Arcade</b></a>
{g['stage']}
    <div id="ov" class="ov hide">
      <h2 id="ovTitle">{g['ov_title']}</h2>
      <div class="big" id="ovScore">0</div>
      <p id="ovNote">{g['ov_note']}</p>
      <div class="row"><button id="again" type="button">{g['again']}</button><a class="back" href="{url}">{g['game_page']}</a></div>
      <div class="postwrap" data-submit-score="{slug}" data-over="#ov" data-score-src="#ovScore"></div>
    </div>
  </div>
  <p class="phint">{g['hint']}</p>
</div>

<script src="/play/api.js?v={JS_V}" defer></script>
<script src="/play/points.js?v={JS_V}" defer></script>
<script src="/play/ratings.js?v={JS_V}" defer></script>
<script src="/play/player.js?v={JS_V}" defer></script>
<script>(function(){{var st=document.querySelector('.pstage');if(!st)return;var f=st.querySelector('iframe');if(!f)return;
var v=document.createElement('div');v.className='pload';v.setAttribute('aria-hidden','true');v.innerHTML='<span>Loading\u2026</span>';st.appendChild(v);
var off=function(){{v.classList.add('off');setTimeout(function(){{if(v.parentNode)v.parentNode.removeChild(v)}},400)}};
f.addEventListener('load',function(){{setTimeout(off,400)}});
var doc=null;try{{doc=f.contentDocument}}catch(e){{}}
if(doc&&doc.readyState==='complete'){{setTimeout(off,900)}}
setTimeout(off,25000);}})();</script>
<script>{kit}</script>
<script>
{js}
</script>
<script>
(function(){{
  var b=document.getElementById('fs'),s=document.querySelector('.pshell');
  if(b&&s&&s.requestFullscreen){{b.addEventListener('click',function(){{
    if(document.fullscreenElement){{document.exitFullscreen()}}else{{s.requestFullscreen().catch(function(){{}})}}
  }})}}
  else if(b){{b.style.display='none'}}
}})();
(function(){{
  var q=new URLSearchParams(location.search),ar=q.get('lang')==='ar';
  var exit=document.querySelector('.pexit'),back=q.get('from')==='ar'?'/ar/play/{slug}/':'{url}';
  if(exit)exit.href='/play/';
  if(ar){{
    document.documentElement.lang='ar';
    var lbl=document.querySelector('.pexit b');if(lbl)lbl.textContent='خروج';
    var re=document.getElementById('re');if(re)re.title='إعادة';
    if(exit){{exit.href='/ar/play/';exit.title='الخروج إلى الأركيد (Esc)';exit.setAttribute('aria-label','الخروج إلى الأركيد');}}
    var home=document.querySelector('.pbrand b');if(home)home.textContent='الأركيد';
  }}
  document.addEventListener('keydown',function(e){{
    if(e.key==='Escape'&&!document.fullscreenElement)location.href=ar?'/ar/play/':'/play/';
  }});
  var ov=document.getElementById('ov'),sc=document.getElementById('ovScore'),busy=false;
  if(ov&&sc&&window.MDNPoints){{
    var grant=function(){{
      if(busy||ov.classList.contains('hide'))return;
      busy=true;
      var v=parseInt(String(sc.textContent).replace(/[^0-9]/g,''),10)||0;
      MDNPoints.award('{slug}',v);
      setTimeout(function(){{busy=false;}},2000);
    }};
    new MutationObserver(grant).observe(ov,{{attributes:true,attributeFilter:['class']}});
    setTimeout(function(){{if(window.MDNPoints)MDNPoints.play('{slug}');}},1500);
  }}
}})();
</script>
<script src="/play/arcade-pwa.js?v=16" defer></script>
<script src="/play/arcade-startend.js?v=1" defer></script>
<script src="/play/arcade-events.js?v=17" defer></script>
<script src="/play/share-score.js?v=17" defer></script>
<script src="/play/arcade-quests.js?v=16" defer></script>
<script src="/play/arcade-plus.js?v=17" defer></script>
<script src="/play/arcade-game-hooks.js?v=16" defer></script>
<script src="/play/social/config.js?v=1" defer></script><script src="/play/social/social.js?v=3" defer></script>
{psh}</body>
</html>
'''
    d = OUT / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(landing, encoding='utf-8')
    pd = d / 'play'
    pd.mkdir(parents=True, exist_ok=True)
    (pd / 'index.html').write_text(play, encoding='utf-8')
    return len(landing.encode('utf-8')) + len(play.encode('utf-8'))


def main():
    total = 0
    for g in GAMES:
        total += render(g)
        print('%-18s play/%s/ + play/%s/play/' % (g['slug'], g['slug'], g['slug']))
    print('total', total, 'bytes in', len(GAMES), 'games,', len(GAMES) * 2, 'pages')


if __name__ == '__main__':
    main()
