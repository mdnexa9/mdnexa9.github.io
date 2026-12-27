#!/usr/bin/env python3
"""Build the "games without internet" hub in both languages.

    play/offline-games/index.html        English
    ar/play/offline-games/index.html     Arabic

Only the games MD Nexa makes are listed: they load from this site, so the
service worker (sw.js) saves them on the device on the first visit and they
start again with no connection. Hosted games are left out because they load
from other sites.

    python3 tools/build_offline.py
"""
import html
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAY = ROOT / "play"
AR = ROOT / "ar" / "play"
BASE = "https://mdnexa.online"
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "arcade_games"))
import build_genres as G  # noqa: E402

SLUG = "offline-games"
esc = html.escape

TEXT = {
    "ar": dict(
        lang="ar", dir="rtl",
        kicker="ألعاب مجانية · تعمل بدون اتصال",
        h1="ألعاب تعمل بدون إنترنت",
        title="ألعاب بدون إنترنت — {n} لعبة مجانية تعمل بدون نت في المتصفح | MD Nexa",
        desc=("ألعاب بدون إنترنت: {n} لعبة مجانية تعمل بدون نت بعد أول فتح. "
              "افتح اللعبة مرة واحدة وأنت متصل فيحفظها المتصفح على جهازك، "
              "ثم العب لاحقًا بلا اتصال. بدون تحميل وبدون حساب."),
        kw="ألعاب بدون نت, ألعاب بدون انترنت, العاب تعمل بدون نت, ألعاب اوفلاين, ألعاب مجانية بدون تحميل, ألعاب متصفح, MD Nexa",
        lead=("نعم، الألعاب المجانية هنا تعمل بدون إنترنت. افتح اللعبة مرة واحدة وأنت متصل، "
              "فيحفظها المتصفح على جهازك، وتفتحها بعد ذلك بلا اتصال. "
              "القائمة كلها من تطوير MD Nexa، لأنها تعمل من هذا الموقع مباشرة."),
        start="ابدأ من هنا",
        all_games="كل الألعاب التي تعمل بدون إنترنت ({n})",
        how_title="كيف تعمل بدون إنترنت؟",
        steps=[
            ("افتح اللعبة مرة وأنت متصل", "اضغط على أي لعبة في القائمة أدناه وانتظر حتى تبدأ."),
            ("اتركها ثانية واحدة", "المتصفح يحفظ ملفات اللعبة على جهازك تلقائيًا. لا تحتاج إلى تثبيت شيء."),
            ("أغلق الاتصال والعب", "ارجع إلى نفس اللعبة في نفس المتصفح ونفس الجهاز، وستعمل بلا إنترنت."),
        ],
        why_title="لماذا هذه الألعاب فقط؟",
        why=("هذه الألعاب من صنع MD Nexa وتعمل من موقعنا، فيقدر المتصفح على حفظها. "
             "الألعاب المستضافة من مواقع أخرى تحتاج اتصالًا، لذلك ليست في القائمة."),
        faq_title="أسئلة",
        faq=[
            ("هل هذه الألعاب تعمل فعلًا بدون إنترنت؟",
             "نعم، بعد أول فتح. افتح اللعبة مرة واحدة وأنت متصل، فيحفظها المتصفح على جهازك، وتعمل بعد ذلك بلا اتصال."),
            ("هل أحتاج إلى تحميل أو تثبيت؟",
             "لا. لا متجر تطبيقات ولا حساب ولا ملف. المتصفح يحفظ اللعبة وحده."),
            ("أين أجد ألعابًا أخرى؟",
             "كل الألعاب المجانية في صفحة الأركيد، ويمكنك تصفّحها حسب التصنيف."),
            ("هل تبقى نتائجي وأرقامي القياسية بدون إنترنت؟",
             "أفضل نتيجة على جهازك تبقى محفوظة. لوحة الصدارة الأسبوعية والتقييمات تحتاج اتصالًا."),
        ],
        note="اخترنا الألعاب من صنعنا لأنها الوحيدة التي يحفظها المتصفح وتعمل بدون اتصال. ترتيب القائمة حسب التقييم.",
        arcade="الأركيد", other_label="English", other_url=BASE + "/play/" + SLUG + "/",
        crumbs="ألعاب مجانية",
    ),
    "en": dict(
        lang="en", dir="ltr",
        kicker="Free games · no connection needed",
        h1="Games that work without internet",
        title="Free Offline Games — {n} Browser Games That Work Without Internet | MD Nexa",
        desc=("Free games that work offline: {n} browser games keep running with no internet and no Wi-Fi after the first visit. "
              "Open a game once while online and the browser saves it on your device. No download, no account."),
        kw="offline games, games without internet, play offline browser games, free offline games, games no wifi, games that work without internet, HTML5 games, MD Nexa",
        lead=("Yes, these free games work with no internet. Open a game once while you are online, "
              "the browser saves it on your device, and it opens again without a connection. "
              "Every game here is made by MD Nexa and runs from this site."),
        start="Start here",
        all_games="All {n} games that work offline",
        how_title="How offline play works",
        steps=[
            ("Open the game once while online", "Tap any game below and wait until it starts."),
            ("Give it a second", "The browser saves the game files on your device by itself. You install nothing."),
            ("Turn the connection off and play", "Come back to the same game in the same browser on the same device. It starts with no internet."),
        ],
        why_title="Why only these games?",
        why=("These games are made by MD Nexa and run from our site, so the browser can save them. "
             "Hosted games load from other sites and need a connection, so they are not in this list."),
        faq_title="Questions",
        faq=[
            ("Do these games really work without internet?",
             "Yes, after the first visit. Open the game once while connected, the browser saves it on your device, and it runs later with no connection."),
            ("Do I need to download or install anything?",
             "No. No app store, no account, no file. The browser saves the game for you."),
            ("Where can I find more games?",
             "All the free games are on the arcade page, grouped by genre."),
            ("Do my scores stay offline?",
             "Your best score on your device stays. The weekly leaderboard and reviews need a connection."),
        ],
        note="These are the games MD Nexa makes, because they are the ones the browser can save for offline play. Sorted by rating.",
        arcade="Arcade", other_label="العربية", other_url=BASE + "/ar/play/" + SLUG + "/",
        crumbs="Free games",
    ),
}


def page(lang, rows, ar_names):
    t = TEXT[lang]
    n = len(rows)
    canonical = BASE + ("/ar/play/" if lang == "ar" else "/play/") + SLUG + "/"
    other = BASE + ("/play/" if lang == "ar" else "/ar/play/") + SLUG + "/"
    title = t["title"].format(n=n)
    desc = t["desc"].format(n=n)
    picks = rows[:3]

    ld = [
        {"@context": "https://schema.org", "@type": "CollectionPage",
         "name": t["h1"], "description": desc, "url": canonical, "inLanguage": lang,
         "isPartOf": {"@type": "WebSite", "name": "MD Nexa", "url": BASE + "/"},
         "mainEntity": {"@type": "ItemList", "numberOfItems": n,
                        "itemListElement": [
                            {"@type": "ListItem", "position": i + 1,
                             "name": ar_names.get(g["slug"], g["title"]) if lang == "ar" else g["title"],
                             "url": BASE + ("/ar/play/" if lang == "ar" else "/play/") + g["slug"] + "/"}
                            for i, g in enumerate(rows)]}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList",
         "itemListElement": [
             {"@type": "ListItem", "position": 1, "name": "MD Nexa", "item": BASE + "/"},
             {"@type": "ListItem", "position": 2, "name": t["crumbs"],
              "item": BASE + ("/ar/play/" if lang == "ar" else "/play/")},
             {"@type": "ListItem", "position": 3, "name": t["h1"], "item": canonical}]},
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": q,
                         "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]},
    ]
    alts = [("ar", BASE + "/ar/play/" + SLUG + "/"), ("en", BASE + "/play/" + SLUG + "/"),
            ("x-default", BASE + "/play/" + SLUG + "/")]

    arcade = "/ar/play/" if lang == "ar" else "/play/"
    picks_html = "".join(
        '<a class="pick" href="%s%s/"><img src="/play/covers/%s.webp" alt="%s" loading="lazy" width="480" height="360" '
        'onerror="if(this.src.endsWith(&apos;.jpg&apos;))this.remove();else this.src=this.src.replace(&apos;.webp&apos;,&apos;.jpg&apos;)">'
        '<span class="n">%d</span><span class="t"><b>%s</b><em>★ %.1f</em></span></a>'
        % (arcade, g["slug"], g["slug"],
           esc(ar_names.get(g["slug"], g["title"]) if lang == "ar" else g["title"]), i + 1,
           esc(ar_names.get(g["slug"], g["title"]) if lang == "ar" else g["title"]), g["score"])
        for i, g in enumerate(picks))
    cards = "".join(G.card(g, lang, ar_names) for g in rows)
    steps = "".join("<li><b>%s</b>%s</li>" % (esc(a), esc(b)) for a, b in t["steps"])
    faqs = "".join("<p><b>%s</b>%s</p>" % (esc(q), esc(a)) for q, a in t["faq"])
    genres = "".join(
        '<a href="%s%s/">%s</a>' % (arcade, s, a if lang == "ar" else e)
        for k, (s, e, a) in G.CATS.items()
        if any(g["category"] == k for g in rows))

    out = [G.head(lang, title=title, desc=desc, keywords=t["kw"], canonical=canonical,
                  alts=alts, ld=ld, indexable=True)]
    out.append(f"""<body class="arcade arcade-genre">
<main class="wrap">
<div class="top"><a class="brand" href="{arcade}" title="Back to the arcade"><img class="blogo" src="/assets/logo-badge.svg" alt="" width="26" height="26">MD Nexa</a>
<nav><a href="{arcade}">{esc(t['arcade'])}</a>
<a href="{other}" hreflang="{'en' if lang == 'ar' else 'ar'}" lang="{'en' if lang == 'ar' else 'ar'}">{esc(t['other_label'])}</a></nav></div>

<nav class="crumbs" aria-label="breadcrumb"><a href="/">MD Nexa</a><span>·</span>
<a href="{arcade}">{esc(t['arcade'])}</a><span>·</span><span>{esc(t['crumbs'])}</span></nav>

<header class="hero">
<p class="eyebrow"><i></i>{esc(t['kicker'])}</p>
<h1>{esc(t['h1'])}</h1>
<p class="lead">{esc(t['lead'])}</p>
<div class="stats"><div class="stat"><b>{n}</b>{'لعبة' if lang == 'ar' else 'games'}</div>
<div class="stat"><b>0</b>{'تحميل' if lang == 'ar' else 'downloads'}</div>
<div class="stat"><b>0</b>{'حساب' if lang == 'ar' else 'accounts'}</div>
<div class="stat"><b>Wi-Fi</b>{'غير مطلوب' if lang == 'ar' else 'not needed'}</div></div>
</header>

<h2>{esc(t['how_title'])}</h2>
<ol class="steps">{steps}</ol>

<h2>{esc(t['start'])}</h2>
<div class="picks">{picks_html}</div>

<h2>{esc(t['all_games'].format(n=n))}</h2>
<div class="grid">{cards}</div>

<h2>{esc(t['why_title'])}</h2>
<p class="shelfnote">{esc(t['why'])}</p>

<h2>{esc(t['faq_title'])}</h2>
<div class="faq">{faqs}
<p style="margin:0;font-size:13px;color:#7c87a4">{esc(t['note'])}</p></div>

<h2>{'التصنيفات' if lang == 'ar' else 'By genre'}</h2>
<div class="genres">{genres}</div>

<footer><a href="/">{'الرئيسية' if lang == 'ar' else 'MD Nexa'}</a> · <a href="{arcade}">{esc(t['arcade'])}</a> ·
<a href="{other}" hreflang="{'en' if lang == 'ar' else 'ar'}" lang="{'en' if lang == 'ar' else 'ar'}">{esc(t['other_label'])}</a></footer>
</main>
<script src="/play/points.js" defer></script>
</body>
</html>""")
    return "".join(out)


def main():
    rows = [g for g in json.loads((PLAY / "games.json").read_text(encoding="utf-8")) if g.get("own")]
    rows.sort(key=lambda g: -g["score"])
    from i18n_ar import GAMES as ARG
    ar_names = {k: v[0] for k, v in ARG.items()}
    for lang, folder in (("en", PLAY), ("ar", AR)):
        d = folder / SLUG
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(page(lang, rows, ar_names), encoding="utf-8")
    print("offline page:", len(rows), "games in EN and AR")


if __name__ == "__main__":
    main()
