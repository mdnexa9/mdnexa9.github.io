#!/usr/bin/env python3
"""Build the genre hubs in both languages.

    play/<slug>/index.html        English hub, e.g. /play/puzzle-games/
    ar/play/<slug>/index.html     Arabic hub, e.g. /ar/play/puzzle-games/

Each hub is a real landing page for one search: an editorial introduction
written for that genre (arcade_games/genres.py), the three best games to start
with, the full list, a two-question FAQ, JSON-LD (CollectionPage, ItemList,
BreadcrumbList) and links to every other genre hub so the category graph is
crawlable from any page.

A genre with fewer than three games is still built — navigation should not have
holes — but it is marked noindex,follow and left out of the sitemap: a
one-game list is thin content, not a landing page.

    python3 tools/build_genres.py
"""
import html
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAY = ROOT / "play"
AR = ROOT / "ar" / "play"
BASE = "https://mdnexa.online"
sys.path.insert(0, str(ROOT / "arcade_games"))
from genres import (CATS, INTRO, FAQ, FAQ_AR, MIN_INDEXABLE, games,  # noqa: E402
                    GUIDE, NOTES, COMPARE, EXTRA_FAQ)

CSS = """
:root{--ink:#05060f;--panel:#0a0d18;--line:#1b2236;--text:#eef1f9;--muted:#9aa6c4;--a:#4ed5ff;--b:#9e6df7;--grad:linear-gradient(96deg,#4ed5ff,#7b8cf8 55%,#9e6df7)}
*{box-sizing:border-box}
body{margin:0;background:var(--ink);color:var(--text);font-family:__FONT__;font-size:16px;line-height:1.7;-webkit-font-smoothing:antialiased;overflow-x:clip}
a{color:inherit;text-decoration:none}img{max-width:100%}
.wrap{max-width:1180px;margin:0 auto;padding:24px 22px 70px}
.top{display:flex;align-items:center;gap:14px;margin:0 0 22px;font-size:13.5px;color:#8b96b4;flex-wrap:wrap}
.top .brand{display:inline-flex;align-items:center;gap:9px;font-weight:750;color:#eef1f9;font-size:15px}
.top .brand .blogo{width:26px;height:26px;border-radius:8px;border:1px solid rgba(157,180,255,.2)}
.top .dot{width:7px;height:7px;border-radius:50%;background:#4ed5ff;box-shadow:0 0 12px #4ed5ff}
.top nav{margin-inline-start:auto;display:flex;gap:16px;flex-wrap:wrap}
.top nav a{color:#9fb0ff}
.crumbs{display:flex;gap:9px;flex-wrap:wrap;font-size:12.5px;color:#817da6;margin:0 0 16px}
.hero{border:1px solid var(--line);border-radius:24px;padding:30px 30px 26px;background:radial-gradient(120% 160% at 88% -30%,rgba(158,109,247,.26),transparent 58%),radial-gradient(90% 120% at 4% 120%,rgba(78,213,255,.20),transparent 60%),#070a14;margin:0 0 24px}
.eyebrow{display:inline-flex;align-items:center;gap:9px;font-size:11.5px;letter-spacing:.16em;text-transform:uppercase;color:#a9b6d6;margin:0 0 10px}
.eyebrow i{width:24px;height:1px;background:var(--grad);display:inline-block}
h1{font-size:clamp(30px,5vw,52px);line-height:1.1;letter-spacing:-.03em;margin:0 0 12px;font-weight:800}
.lead{color:#c3cde4;margin:0;font-size:17px;max-width:70ch}
.stats{display:flex;flex-wrap:wrap;gap:9px;margin:18px 0 0}
.stat{border:1px solid rgba(255,255,255,.10);background:rgba(255,255,255,.045);border-radius:12px;padding:8px 14px;font-size:12.5px;color:#c9d3ea}
.stat b{color:#fff;font-size:16px;margin-inline-end:5px}
h2{font-size:12px;letter-spacing:.16em;text-transform:uppercase;color:#9aa6c4;margin:30px 0 12px;font-weight:750}
.picks{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}
.pick{position:relative;display:block;border:1px solid var(--line);border-radius:18px;overflow:hidden;background:var(--panel)}
.pick img{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;background:#0b0f1c}
.pick .n{position:absolute;top:10px;inset-inline-start:10px;background:rgba(5,6,15,.82);border:1px solid rgba(255,255,255,.16);border-radius:999px;font-size:11px;font-weight:800;padding:4px 10px}
.pick .t{padding:11px 13px 13px;display:block}
.pick b{display:block;font-size:15px}
.pick em{font-style:normal;color:#8b96b4;font-size:12px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(228px,1fr));gap:14px}
.card{display:flex;flex-direction:column;background:var(--panel);border:1px solid var(--line);border-radius:16px;overflow:hidden;transition:border-color .15s,transform .15s}
.card:hover{border-color:#3d4d78;transform:translateY(-2px)}
.card img{display:block;width:100%;height:auto;aspect-ratio:1/1;object-fit:cover;background:#0b0f1c}
.card .t{padding:11px 13px 13px}
.card b{display:block;font-size:15px;line-height:1.35}
.card p{margin:4px 0 0;color:var(--muted);font-size:12.5px;line-height:1.55;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.badge{display:inline-block;font-size:11px;color:#ffd166;margin-inline-start:6px}
.lic{display:inline-block;font-size:10.5px;color:#9aa6c4;border:1px solid var(--line);border-radius:999px;padding:0 7px;margin-inline-start:6px;vertical-align:1px}
.faq{border:1px solid var(--line);border-radius:18px;background:#0a0f1c;padding:20px 22px}
.faq p{margin:0 0 12px;color:#b6b1d6}
.faq b{color:#fff;display:block}
.genres{display:flex;flex-wrap:wrap;gap:8px}
.genres a{border:1px solid var(--line);background:#0a0f1c;border-radius:999px;padding:7px 14px;font-size:13px;color:#c3cde4}
.genres a[aria-current]{background:#eef1f9;color:#05060c}
footer{margin-top:34px;color:#6b7183;font-size:13px;border-top:1px solid var(--line);padding-top:18px;line-height:1.9}
footer a{color:#9fb0ff}
@media(max-width:620px){.wrap{padding:18px 14px 54px}.hero{padding:22px 18px}.grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.card p{display:none}.picks{grid-template-columns:1fr}}
.shelfnote{color:#8b96b4;font-size:13.5px;margin:-4px 0 12px;max-width:78ch}
.tblwrap{overflow-x:auto;border:1px solid var(--line);border-radius:16px;background:#0a0f1c}
table{border-collapse:collapse;width:100%;font-size:13.5px;min-width:620px}
th,td{text-align:start;padding:10px 14px;border-bottom:1px solid #141a2c;vertical-align:top}
thead th{font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:#9aa6c4;white-space:nowrap}
tbody tr:last-child td{border-bottom:0}
td b{color:#fff}
.steps{margin:0;padding:0;list-style:none;counter-reset:s;display:grid;gap:11px}
.steps li{counter-increment:s;position:relative;padding-inline-start:42px;color:#c3cde4;font-size:14.5px}
.steps li:before{content:counter(s);position:absolute;inset-inline-start:0;top:2px;width:26px;height:26px;border-radius:50%;display:grid;place-items:center;font-size:12px;font-weight:800;background:rgba(255,77,109,.16);border:1px solid rgba(255,77,109,.45);color:#ffa5b4}
.steps b{color:#fff;display:block;font-size:14.5px}
.notes{border:1px solid rgba(255,77,109,.28);background:rgba(255,77,109,.06);border-radius:16px;padding:16px 18px;color:#e6cfd6;font-size:13.5px}
.notes ul{margin:8px 0 0;padding-inline-start:18px}
.notes li{margin:0 0 7px}
.notes b{color:#fff;display:block;margin:0 0 2px}
@media(max-width:620px){
.tblwrap{overflow:visible;border:0;background:none}
table{min-width:0;display:block;font-size:13px}
thead{display:none}
tbody{display:grid;gap:10px}
tr{display:block;border:1px solid var(--line);border-radius:14px;background:#0a0f1c;padding:12px 14px}
td{display:block;border:0;padding:2px 0}
td:first-child{font-size:15px;margin:0 0 4px}
td:not(:first-child):before{content:attr(data-l);color:#8b96b4;font-size:11px;letter-spacing:.08em;text-transform:uppercase;display:block}
}
"""

EN = dict(
    font="-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif",
    free_q="Are these games free?",
    free_a="Yes. Every game on MD Nexa is free, runs in the browser and needs no account, install or plug-in — and nothing is loaded from another site.",
    start="Start here",
    all_games="All {n} {label}",
    faq_title="Questions",
    genres="Every genre",
    home="MD Nexa", arcade="Arcade", play="Play", other="English",
    note="Picked by rating and by how quickly they get you playing. Every game runs from this site. Our own games are made by MD Nexa; the open-source games we host carry their author and licence.",
)

ARtext = dict(
    font="-apple-system,BlinkMacSystemFont,'Segoe UI',Tahoma,'Noto Kufi Arabic','IBM Plex Sans Arabic',Arial,sans-serif",
    free_q="هل هذه الألعاب مجانية؟",
    free_a="نعم. كل لعبة على MD Nexa مجانية وتعمل داخل المتصفح بلا حساب أو تثبيت أو إضافة، ولا يُحمَّل أي شيء من موقع آخر.",
    start="ابدأ من هنا",
    all_games="كل ألعاب {label} ({n})",
    faq_title="أسئلة",
    genres="كل التصنيفات",
    home="MD Nexa", arcade="الأركيد", play="العب", other="English",
    note="اخترناها حسب التقييم وسرعة الدخول في اللعب. كل لعبة تعمل من هذا الموقع: ألعابنا من تطوير MD Nexa، والألعاب المستضافة من مشاريع مفتوحة المصدر تحمل اسم مؤلفها ورخصتها.",
)


def esc(s):
    return html.escape(str(s), quote=True)


def ar_count(n):
    """Arabic counts: 1 لعبة واحدة, 3-10 ألعاب, 11+ لعبة."""
    if n == 1:
        return "لعبة واحدة"
    if 2 <= n <= 10:
        return "%d ألعاب" % n
    return "%d لعبة" % n


def head(lang, *, title, desc, keywords, canonical, alts, ld, indexable):
    alt = "\n".join('<link rel="alternate" hreflang="%s" href="%s">' % (l, u) for l, u in alts)
    blocks = "\n".join('<script type="application/ld+json">%s</script>'
                       % json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in ld)
    robots = "index,follow,max-image-preview:large" if indexable else "noindex,follow"
    return f"""<!doctype html>
<html lang="{lang}" dir="{'rtl' if lang == 'ar' else 'ltr'}">
<head>
<meta charset="utf-8"><!-- Google tag (gtag.js) --><script async src="https://www.googletagmanager.com/gtm.js?id=GTM-T6RJDZLR"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());</script>
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="keywords" content="{esc(keywords)}">
<link rel="canonical" href="{canonical}">
{alt}
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#05060f">
<meta property="og:type" content="website">
<meta property="og:site_name" content="MD Nexa">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{BASE}/assets/og-card-v5.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{BASE}/assets/og-card-v5.jpg">
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
<style>{CSS.replace('__FONT__', ARtext['font'] if lang == 'ar' else EN['font'])}</style>
<link rel="stylesheet" href="/assets/arcade-theme.css">
{blocks}
<script src="/play/api.js"></script>
<script src="/assets/track.js" defer></script>
</head>"""


def card(g, lang, ar_names):
    name = ar_names.get(g["slug"], g["title"]) if lang == "ar" else g["title"]
    blurb = g["blurb"]
    href = ("/ar/play/" if lang == "ar" else "/play/") + g["slug"] + "/"
    lic = ""
    if not g.get("own") and g.get("license"):
        lic = f'<span class="lic">{esc(g["license"])}</span>'
    return (f'<a class="card" href="{href}"><img src="/play/covers/{g["slug"]}.webp" alt="{esc(name)}" '
            f'loading="lazy" decoding="async" width="480" height="360" onerror="if(this.src.endsWith(&apos;.jpg&apos;))this.remove();else this.src=this.src.replace(&apos;.webp&apos;,&apos;.jpg&apos;)">'
            f'<span class="t"><b>{esc(name)}<span class="badge">★ {g["score"]:.1f}</span>{lic}</b>'
            f'<p>{esc(blurb)}</p></span></a>')


def extras(lang, cat, rows_all, ar_names):
    """Sections only some shelves need: horror gets a compare table, a
    first-ten-minutes guide and content notes."""
    if cat != "horror":
        return ""
    out = []
    head, rows = COMPARE[lang]
    thead = "".join(f"<th>{esc(h)}</th>" for h in head)
    tbody = "".join("<tr>" + "".join(
        (f'<td data-l="{esc(head[i])}"><b>{esc(c)}</b></td>' if i == 0
         else f'<td data-l="{esc(head[i])}">{esc(c)}</td>')
        for i, c in enumerate(r)) + "</tr>" for r in rows)
    out.append(f'<h2>{"مقارنة سريعة" if lang == "ar" else "Compare them"}</h2>\n'
               f'<div class="tblwrap"><table><thead><tr>{thead}</tr></thead><tbody>{tbody}</tbody></table></div>')
    gtitle, steps = GUIDE[lang]
    out.append(f'<h2>{esc(gtitle)}</h2>\n<ol class="steps">' + "".join(
        f"<li><b>{esc(t)}</b>{esc(d)}</li>" for t, d in steps) + "</ol>")
    ntitle, items = NOTES[lang]
    out.append(f'<h2>{"تنبيهات" if lang == "ar" else "Content notes"}</h2>\n'
               f'<div class="notes"><b>{esc(ntitle)}</b><ul>' + "".join(
        f"<li>{esc(x)}</li>" for x in items) + "</ul></div>")
    return "\n".join(out) + "\n"


def topic_links(lang, cat, rows_all):
    """Links to the "games like ..." pages that include a game of this genre."""
    try:
        from build_like_pages import TOPICS
    except Exception:
        return ""
    cats = {g["slug"]: g["category"] for g in rows_all}
    base = "/ar/play/" if lang == "ar" else "/play/"
    items = []
    for slug, topic in TOPICS.items():
        if not slug.startswith("games-like-"):
            continue
        if not any(cats.get(x) == cat for x in topic["games"]):
            continue
        word = topic[lang]["word"]
        if lang == "en":
            word = word[0].upper() + word[1:]
        items.append('<a href="%s%s/">%s</a>' % (base, slug, esc(word)))
    if not items:
        return ""
    head = "ألعاب مثل الألعاب المشهورة" if lang == "ar" else "Games like the classics"
    return '<h2>%s</h2>\n<div class="genres">%s</div>\n' % (esc(head), "".join(items))


def page(lang, cat, rows_all, ar_names):
    from genres import CATS as C
    slug, en_label, ar_label = C[cat]
    label = ar_label if lang == "ar" else en_label
    t = ARtext if lang == "ar" else EN
    group = sorted((g for g in rows_all if g["category"] == cat), key=lambda g: -g["score"])
    if not group:
        return None
    n = len(group)
    indexable = n >= MIN_INDEXABLE
    canonical = f"{BASE}{'/ar/play/' if lang == 'ar' else '/play/'}{slug}/"
    other = f"{BASE}{'/play/' if lang == 'ar' else '/ar/play/'}{slug}/"
    intro = INTRO[cat][1 if lang == "ar" else 0]
    faq_q, faq_a = (FAQ_AR if lang == "ar" else FAQ)[cat]
    faqs = [(faq_q, faq_a)] + EXTRA_FAQ.get(cat, {}).get(lang, []) + [(t["free_q"], t["free_a"])]
    faq_html = "".join("<p><b>%s</b>%s</p>" % (esc(q), esc(a)) for q, a in faqs)
    extra = extras(lang, cat, rows_all, ar_names)
    topics = topic_links(lang, cat, rows_all)
    picks = group[:3]

    if lang == "ar":
        title = f"{ar_label} مجانية في المتصفح — {ar_count(n)} بدون تحميل | MD Nexa"
        desc = (f"{ar_label}: {ar_count(n)} مجانية تعمل في المتصفح مباشرة، بلا تثبيت أو حساب. "
                f"ابدأ من {'، '.join(ar_names.get(g['slug'], g['title']) for g in picks[:2])} "
                f"والعب على الجوال أو الكمبيوتر.")
        kw = f"{ar_label}, ألعاب {ar_label}, ألعاب مجانية, ألعاب بدون تحميل, ألعاب متصفح, ألعاب جوال, MD Nexa"
        crumb2 = "ألعاب مجانية"
        # "ألعاب رعب" + "كل ألعاب" would read "كل ألعاب ألعاب رعب".
        all_label = f"كل ألعاب {ar_label[len('ألعاب '):] if ar_label.startswith('ألعاب ') else ar_label} ({ar_count(n)})"
    else:
        title = f"{en_label.capitalize()} — {n} free browser games, no download | MD Nexa"
        desc = (f"{en_label.capitalize()} that run in the browser: {n} free games, no install and no account. "
                f"Start with {', '.join(g['title'] for g in picks[:2])} and play on phone or desktop.")
        kw = f"free {en_label.lower()}, {en_label.lower()} online, browser {en_label.lower()}, no download, HTML5 games, mobile games, MD Nexa"
        crumb2 = "Free games"
        all_label = f"All {n} {en_label.lower()}"

    try:
        import pathlib as _pl, sys as _sys
        _ag = str(_pl.Path(__file__).resolve().parent.parent / "arcade_games")
        if _ag not in _sys.path:
            _sys.path.insert(0, _ag)
        from seo_tune import genre
        _ov = genre(lang, slug)
        if _ov:
            title, desc = _ov
    except Exception:
        pass

    ld = [
        {"@context": "https://schema.org", "@type": "CollectionPage",
         "name": label, "description": desc, "url": canonical, "inLanguage": lang,
         "isPartOf": {"@type": "WebSite", "name": "MD Nexa", "url": BASE + "/"},
         "mainEntity": {"@type": "ItemList", "numberOfItems": n,
                        "itemListElement": [
                            {"@type": "ListItem", "position": i + 1,
                             "name": ar_names.get(g["slug"], g["title"]) if lang == "ar" else g["title"],
                             "url": f"{BASE}{'/ar/play/' if lang == 'ar' else '/play/'}{g['slug']}/"}
                            for i, g in enumerate(group)]}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList",
         "itemListElement": [
             {"@type": "ListItem", "position": 1, "name": "MD Nexa", "item": BASE + "/"},
             {"@type": "ListItem", "position": 2, "name": crumb2,
              "item": f"{BASE}{'/ar/play/' if lang == 'ar' else '/play/'}"},
             {"@type": "ListItem", "position": 3, "name": label, "item": canonical}]},
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [
             {"@type": "Question", "name": q,
              "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]},
    ]
    alts = [("ar", f"{BASE}/ar/play/{slug}/"), ("en", f"{BASE}/play/{slug}/"),
            ("x-default", f"{BASE}/play/{slug}/")]
    out = [head(lang, title=title, desc=desc, keywords=kw, canonical=canonical,
                alts=alts, ld=ld, indexable=indexable)]
    arcade = "/ar/play/" if lang == "ar" else "/play/"
    home_lang = "ar" if lang == "ar" else "/"
    other_lang = "en"
    genre_links = "".join(
        '<a href="%s"%s>%s <b style="color:#6f7a96">%d</b></a>'
        % (("/ar/play/" if lang == "ar" else "/play/") + s + "/",
           ' aria-current="page"' if k == cat else "",
           a if lang == "ar" else e,
           sum(1 for g in rows_all if g["category"] == k))
        for k, (s, e, a) in C.items()
        if any(g["category"] == k for g in rows_all))
    picks_html = "".join(
        '<a class="pick" href="%s%s/"><img src="/play/covers/%s.webp" alt="%s" loading="lazy" width="480" height="360" onerror="if(this.src.endsWith(&apos;.jpg&apos;))this.remove();else this.src=this.src.replace(&apos;.webp&apos;,&apos;.jpg&apos;)">'
        '<span class="n">%d</span><span class="t"><b>%s</b><em>★ %.1f</em></span></a>'
        % (("/ar/play/" if lang == "ar" else "/play/"), g["slug"], g["slug"],
           esc(ar_names.get(g["slug"], g["title"])), i + 1,
           esc(ar_names.get(g["slug"], g["title"]) if lang == "ar" else g["title"]), g["score"])
        for i, g in enumerate(picks))
    cross_label = "العربية" if lang == "en" else "English"
    cross_lang = "ar" if lang == "en" else "en"
    out.append(f"""<body class="arcade arcade-genre">
<main class="wrap">
<div class="top"><a class="brand" href="{arcade}" title="Back to the arcade"><img class="blogo" src="/assets/logo-badge.svg" alt="" width="26" height="26">MD Nexa</a>
<nav><a href="{arcade}">{t['arcade']}</a><a href="{'/ar/play/leaderboard/' if lang == 'ar' else '/play/leaderboard/'}">{'لوحة الصدارة' if lang == 'ar' else 'Leaderboard'}</a>
<a href="{other}" hreflang="{cross_lang}" lang="{cross_lang}">{cross_label}</a></nav></div>

<nav class="crumbs" aria-label="breadcrumb"><a href="/">MD Nexa</a><span>·</span>
<a href="{arcade}">{t['arcade']}</a><span>·</span><span>{esc(label)}</span></nav>

<header class="hero">
<p class="eyebrow"><i></i>{'ألعاب مجانية · من تطويرنا ومستضافة' if lang == 'ar' else 'Free browser games · ours and hosted'}</p>
<h1>{esc(label)}</h1>
<p class="lead">{esc(intro)}</p>
<div class="stats"><div class="stat"><b>{n}</b>{'لعبة' if lang == 'ar' else 'games'}</div>
<div class="stat"><b>0</b>{'تحميل' if lang == 'ar' else 'downloads'}</div>
<div class="stat"><b>1</b>{'نقرة للعب' if lang == 'ar' else 'tap to play'}</div>
<div class="stat"><b>{'عربي' if lang == 'ar' else 'AR'}</b>{'واجهة كاملة' if lang == 'ar' else 'also in Arabic'}</div></div>
</header>

<h2>{t['start']}</h2>
<div class="picks">{picks_html}</div>

<h2>{all_label}</h2>
<div class="grid">{''.join(card(g, lang, ar_names) for g in group)}</div>

{extra}
<h2>{t['faq_title']}</h2>
<div class="faq">{faq_html}
<p style="margin:0;font-size:13px;color:#7c87a4">{esc(t['note'])}</p></div>

<h2>{t['genres']}</h2>
<div class="genres">{genre_links}</div>

{topics}
<footer><a href="/">{t['home']}</a> · <a href="{arcade}">{t['arcade']}</a> ·
<a href="{other}" hreflang="{cross_lang}" lang="{cross_lang}">{cross_label}</a> ·
<a href="{'/ar/play/leaderboard/' if lang == 'ar' else '/play/leaderboard/'}">{'لوحة الصدارة' if lang == 'ar' else 'Weekly leaderboard'}</a></footer>
</main>
<script src="/play/points.js" defer></script>
</body>
</html>""")
    return "".join(out)


def main():
    from genres import CATS as C
    rows = games()
    sys.path.insert(0, str(ROOT / "arcade_games"))
    from i18n_ar import GAMES as ARG
    ar_names = {k: v[0] for k, v in ARG.items()}
    made = {"en": 0, "ar": 0}
    for cat, (slug, _e, _a) in C.items():
        if not any(g["category"] == cat for g in rows):
            continue
        en = page("en", cat, rows, ar_names)
        if en:
            d = PLAY / slug
            d.mkdir(parents=True, exist_ok=True)
            (d / "index.html").write_text(en, encoding="utf-8")
            made["en"] += 1
        ar = page("ar", cat, rows, ar_names)
        if ar:
            d = AR / slug
            d.mkdir(parents=True, exist_ok=True)
            (d / "index.html").write_text(ar, encoding="utf-8")
            made["ar"] += 1
    print("genre hubs:", made)


if __name__ == "__main__":
    main()
