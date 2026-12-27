#!/usr/bin/env python3
"""Build the daily games page in both languages.

    /play/daily-games/      English
    /ar/play/daily-games/   Arabic

The page gives one reason to come back each day: a game picked from the arcade
by today's date (small inline script), the daily trivia run (Trivault) and the
Arabic word game (Kalima).

    python3 tools/build_daily_page.py
"""
import html
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_like_pages as B  # noqa: E402

PLAY, AR = ROOT / "play", ROOT / "ar" / "play"
BASE = "https://mdnexa.online"
SLUG = "daily-games"
esc = html.escape

T = {
    "en": dict(
        title="Daily Games — A New Free Browser Challenge Every Day | MD Nexa",
        desc="Daily games at MD Nexa: a fresh pick from the arcade every day, the same five trivia questions for everyone in Trivault, and Kalima for an Arabic word break. Free, no download, no account.",
        kw="daily games, game of the day, daily trivia, word game, free browser games, MD Nexa",
        word="daily browser games",
        h1="Daily browser games",
        install="Install arcade",
        lead="One new reason to come back each day: a game picked for today's date, the same trivia run for every player, and a word puzzle for a five-minute break.",
        h_today="Today's pick",
        today_note="A different game from the arcade is chosen for every date. Come back tomorrow for the next one.",
        today_link="Open today's pick: Trivault",
        h_daily="Daily games",
        h_faq="Questions",
        faq=[
            ("What is the daily game?",
             "Today's pick is one game from the MD Nexa arcade chosen by the date. It changes every day, and Trivault gives every player the same five trivia questions each day."),
            ("Is Trivault the same for everyone?",
             "Yes. Everyone gets the same five questions on the same day, twenty seconds for each one, and a result you can paste into a group chat."),
            ("Do I need an account?",
             "No. Every daily game is free in the browser, with no account and no download. Your best scores stay on your device."),
        ],
        h_more="More",
        also="Want a game picked by type? Browse",
        also_link="best free browser games",
        also_end="or",
        also2_link="games like the classics",
    ),
    "ar": dict(
        title="ألعاب يومية — تحدٍ جديد مجاني كل يوم في المتصفح | MD Nexa",
        desc="ألعاب يومية في MD Nexa: لعبة مختلفة من الأركيد كل يوم، ونفس أسئلة المعلومات الخمسة للجميع في تريفولت، وكلمة للّعب بالكلمات العربية. مجانية، بدون تحميل وبدون حساب.",
        kw="ألعاب يومية, لعبة اليوم, تحدي يومي, ألعاب كلمات, ألعاب مجانية في المتصفح, MD Nexa",
        word="ألعاب يومية",
        h1="ألعاب يومية في المتصفح",
        install="ثبّت الأركيد",
        lead="سبب جديد للعودة كل يوم: لعبة تُختار حسب تاريخ اليوم، وتحدي المعلومات نفسه لكل لاعب، ولغز كلمات لخمس دقائق.",
        h_today="لعبة اليوم",
        today_note="تُختار لعبة مختلفة من الأركيد لكل تاريخ. عُد غدًا للعبة التالية.",
        today_link="افتح لعبة اليوم: تريفولت",
        h_daily="ألعاب يومية",
        h_faq="أسئلة",
        faq=[
            ("ما هي لعبة اليوم؟",
             "لعبة اليوم هي لعبة واحدة من أركيد MD Nexa تُختار حسب التاريخ. تتغير كل يوم، وتريفولت تعطي كل اللاعبين نفس أسئلة المعلومات الخمسة كل يوم."),
            ("هل تريفولت نفسها للجميع؟",
             "نعم. يحصل الجميع على نفس الأسئلة الخمسة في نفس اليوم، بعشرين ثانية لكل سؤال، ونتيجة يمكن لصقها في محادثة جماعية."),
            ("هل أحتاج إلى حساب؟",
             "لا. كل لعبة يومية مجانية في المتصفح، بلا حساب وبلا تحميل. وأفضل نتائجك تبقى على جهازك."),
        ],
        h_more="المزيد",
        also="تريد لعبة مختارة حسب النوع؟ تصفّح",
        also_link="أفضل الألعاب المجانية",
        also_end="أو",
        also2_link="ألعاب مثل الألعاب المشهورة",
    ),
}

JS = """<script>
(function(){var el=document.getElementById('dotd');if(!el||!window.fetch)return;
fetch('/play/games.json').then(function(r){return r.json()}).then(function(gs){
if(!gs||!gs.length)return;
var d=new Date();var seed=Math.floor(Date.UTC(d.getFullYear(),d.getMonth(),d.getDate())/86400000);
var g=gs[seed%gs.length];
var a=document.createElement('a');a.className='card';a.href='@@A@@'+g.slug+'/';
var img=document.createElement('img');img.src='/play/covers/'+g.slug+'.webp';img.alt=g.title;img.width=480;img.height=360;img.loading='lazy';
img.onerror=function(){if(this.src.endsWith('.jpg'))this.remove();else this.src=this.src.replace('.webp','.jpg')};
var t=document.createElement('div');t.className='t';var b=document.createElement('b');b.textContent=g.title;
var p=document.createElement('p');p.textContent=g.blurb;t.appendChild(b);t.appendChild(p);
a.appendChild(img);a.appendChild(t);el.innerHTML='';el.appendChild(a);
}).catch(function(){});
})();
</script>"""


def page(lang, rows_by_slug, ar_names):
    t = T[lang]
    ui = B.UI[lang]
    arcade = ui["arcade"]
    canonical = "%s%s%s/" % (BASE, arcade, SLUG)
    other = "%s%s%s/" % (BASE, "/play/" if lang == "ar" else "/ar/play/", SLUG)
    daily = [rows_by_slug[s] for s in ("trivault", "kalima") if s in rows_by_slug]
    alts = [("ar", "%s/ar/play/%s/" % (BASE, SLUG)), ("en", "%s/play/%s/" % (BASE, SLUG)),
            ("x-default", "%s/play/%s/" % (BASE, SLUG))]
    ld = [
        {"@context": "https://schema.org", "@type": "CollectionPage",
         "name": t["h1"], "description": t["desc"], "url": canonical, "inLanguage": lang,
         "isPartOf": {"@type": "WebSite", "name": "MD Nexa", "url": BASE + "/"},
         "mainEntity": {"@type": "ItemList", "numberOfItems": len(daily),
                        "itemListElement": [
                            {"@type": "ListItem", "position": i + 1,
                             "name": ar_names.get(g["slug"], g["title"]) if lang == "ar" else g["title"],
                             "url": "%s%s%s/" % (BASE, arcade, g["slug"])}
                            for i, g in enumerate(daily)]}},
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": q,
                         "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]},
        {"@context": "https://schema.org", "@type": "BreadcrumbList",
         "itemListElement": [
             {"@type": "ListItem", "position": 1, "name": "MD Nexa", "item": BASE + "/"},
             {"@type": "ListItem", "position": 2, "name": ui["crumbs"], "item": BASE + arcade},
             {"@type": "ListItem", "position": 3, "name": t["word"], "item": canonical}]},
    ]
    cross = '<a href="%s" hreflang="%s" lang="%s">%s</a>' % (
        other, ui["cross_lang"], ui["cross_lang"], ui["cross_label"])
    cards = "".join(B.card(g, lang, arcade, ar_names) for g in daily)
    faq_html = "".join("<p><b>%s</b>%s</p>" % (esc(q), esc(a)) for q, a in t["faq"])
    out = [B.G.head(lang, title=t["title"], desc=t["desc"],
                    keywords=t["kw"],
                    canonical=canonical, alts=alts, ld=ld, indexable=True)]
    body = """<body class="arcade arcade-genre">
<main class="wrap">
<div class="top"><a class="brand" href="{arcade}" title="MD Nexa Arcade"><img class="blogo" src="/assets/logo-badge.svg" alt="" width="26" height="26">MD Nexa</a>
<nav><a href="{arcade}">{arcade_label}</a>
<a href="{offline_url}">{offline}</a>
{cross}</nav></div>

<nav class="crumbs" aria-label="breadcrumb"><a href="/">MD Nexa</a><span>·</span>
<a href="{arcade}">{arcade_label}</a><span>·</span><span>{word}</span></nav>

<header class="hero">
<p class="eyebrow"><i></i>{kicker}</p>
<h1>{h1}</h1>
<p class="lead">{lead}</p>
<button type="button" data-install-arcade hidden style="margin-top:16px;font-weight:700;font-size:14px;padding:11px 22px;border-radius:999px;border:1px solid rgba(255,255,255,.18);color:#e6ebfa;background:rgba(255,255,255,.03);cursor:pointer">{install}</button>
</header>

<h2>{h_today}</h2>
<p class="lead" style="margin-bottom:12px">{today_note}</p>
<div class="picks" id="dotd"><a class="card" href="{arcade}trivault/"><div class="t"><b>{today_link}</b></div></a></div>

<h2>{h_daily}</h2>
<div class="grid">{cards}</div>

<h2>{h_faq}</h2>
<div class="faq">{faq_html}
<p style="margin:0;font-size:13px;color:#7c87a4">{card_note}</p></div>

<h2>{h_more}</h2>
<div class="genres">{also} <a href="{arcade}best-browser-games/">{also_link}</a> {also_end} <a href="{arcade}games-like-minecraft/">{also2_link}</a>.</div>

<footer><a href="/">{home}</a> · <a href="{arcade}">{arcade_label}</a> · {cross}</footer>
</main>
@@JS@@
<script src="/play/arcade-pwa.js?v=16" defer></script>
</body>
</html>"""
    res = body.format(
        arcade=arcade, arcade_label=esc(ui["arcade_label"]), offline_url=ui["offline_url"],
        offline=esc(ui["offline"]), cross=cross, word=esc(t["word"]), kicker=esc(ui["kicker"]),
        h1=esc(t["h1"]), install=esc(t["install"]), lead=esc(t["lead"]), h_today=esc(t["h_today"]),
        today_note=esc(t["today_note"]), today_link=esc(t["today_link"]),
        h_daily=esc(t["h_daily"]), cards=cards, h_faq=esc(t["h_faq"]), faq_html=faq_html,
        card_note=esc(ui["card_note"]), h_more=esc(ui["h_more"]),
        also=esc(t["also"]), also_link=esc(t["also_link"]), also_end=esc(t["also_end"]),
        also2_link=esc(t["also2_link"]), home=esc(ui["home"]))
    return out[0] + res.replace("@@JS@@", JS).replace("@@A@@", arcade)


def main():
    rows_by_slug = {g["slug"]: g for g in json.loads((PLAY / "games.json").read_text(encoding="utf-8"))}
    from i18n_ar import GAMES as ARG
    ar_names = {k: v[0] for k, v in ARG.items()}
    for lang, folder in (("en", PLAY), ("ar", AR)):
        d = folder / SLUG
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(page(lang, rows_by_slug, ar_names), encoding="utf-8")
        print("daily page:", lang)


if __name__ == "__main__":
    main()
