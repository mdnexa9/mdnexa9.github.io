#!/usr/bin/env python3
"""Build the AI layer: llms.txt files, Markdown mirrors, quick answers and FAQ schema.

What it writes (all of it can be re-run safely):

  llms.txt, llms-full.txt        root index + full reference for AI assistants
  play/llms.txt, ar/play/llms.txt  the 70-game catalog in English and Arabic
  products/llms.txt, store/llms.txt  products, prices, checkout links
  sitemap.md                     every sitemap URL as Markdown links
  *.md mirrors                   next to key pages, live game pages, like pages, products
  HTML head                      <link rel="alternate" type="text/markdown" ...> on those pages
  hub / home / products pages    visible "Quick answers" + FAQPage JSON-LD
  store pages                    FAQPage JSON-LD built from the visible questions
  robots.txt                     explicit allow list for AI search crawlers + llms.txt line

    python3 tools/build_ai_layer.py
"""
import datetime
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAY = ROOT / "play"
ARPLAY = ROOT / "ar" / "play"
BASE = "https://mdnexa.online"
TODAY = "2026-12-27"
sys.path.insert(0, str(ROOT / "tools"))
import build_like_pages as B  # noqa: E402

esc = html.escape


def read(p):
    return p.read_text(encoding="utf-8")


def write(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def strip_tags(s):
    s = re.sub(r"<script.*?</script>", " ", s, flags=re.S)
    s = re.sub(r"<style.*?</style>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def arcade_json(folder):
    text = read(folder / "index.html")
    m = re.search(r'<script id="arcade-data" type="application/json">(.*?)</script>', text, re.S)
    return json.loads(m.group(1))


def json_ld_blocks(text):
    out = []
    for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', text, re.S):
        try:
            out.append((m.start(), m.end(), json.loads(m.group(1))))
        except Exception:
            pass
    return out


def walk_faq(node, out):
    if isinstance(node, dict):
        t = node.get("@type")
        if t == "FAQPage" or (t == ["FAQPage"]) or (isinstance(t, list) and "FAQPage" in t):
            ents = node.get("mainEntity") or []
            for q in ents:
                if isinstance(q, dict) and q.get("name") and isinstance(q.get("acceptedAnswer"), dict):
                    out.append((strip_tags(q["name"]), strip_tags(q["acceptedAnswer"].get("text", ""))))
        for v in node.values():
            walk_faq(v, out)
    elif isinstance(node, list):
        for v in node:
            walk_faq(v, out)


def page_faq(path):
    out = []
    for _s, _e, data in json_ld_blocks(read(path)):
        walk_faq(data, out)
    return out


def details_faq(path):
    out = []
    text = read(path)
    for m in re.finditer(r"<details[^>]*>\s*<summary[^>]*>(.*?)</summary>(.*?)</details>", text, re.S):
        q = strip_tags(m.group(1))
        body = m.group(2)
        a = strip_tags(body)
        if q and a:
            out.append((q, a))
    return out


def store_faq(path):
    """Only the questions inside the store's own FAQ section (id="faq")."""
    text = read(path)
    m = re.search(r'<section[^>]*id="faq"[^>]*>(.*?)</section>', text, re.S)
    if not m:
        return details_faq(path)
    out = []
    for d in re.finditer(r"<details[^>]*>\s*<summary[^>]*>(.*?)</summary>(.*?)</details>", m.group(1), re.S):
        q = strip_tags(d.group(1))
        a = strip_tags(d.group(2))
        if q and a:
            out.append((q, a))
    return out


def faq_ld(qas, url, lang):
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "url": url,
        "inLanguage": lang,
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in qas
        ],
    }


# --------------------------------------------------------------------------- data
rows = json.loads(read(PLAY / "games.json"))
R = {g["slug"]: g for g in rows}
EN = {g["s"]: g for g in arcade_json(PLAY)}
AR = {g["s"]: g for g in arcade_json(ARPLAY)}
# Offline list = the studio's own games (see tools/build_offline.py).
OFFLINE = sorted(g["slug"] for g in rows if g.get("own"))
TOPICS = {k: v for k, v in B.TOPICS.items() if k.startswith("games-like-")}


def clean_title(t):
    return html.unescape(t.split(" — ")[0].strip())


def parse_products():
    out = []
    for p in sorted(PLAY.parent.glob("products/*/index.html")):
        slug = p.parent.name
        text = read(p)
        title_m = re.search(r"<title>(.*?)</title>", text, re.S)
        desc_m = re.search(r'<meta name="description" content="([^"]*)"', text)
        title = clean_title(title_m.group(1)) if title_m else slug
        desc = html.unescape(desc_m.group(1)) if desc_m else ""
        price, currency, buy, sku = None, "USD", "", ""
        for _s, _e, data in json_ld_blocks(text):
            found = []

            def walk(n):
                if isinstance(n, dict):
                    if n.get("@type") == "Product":
                        found.append(n)
                    for v in n.values():
                        walk(v)
                elif isinstance(n, list):
                    for v in n:
                        walk(v)

            walk(data)
            for prod in found:
                off = prod.get("offers") if isinstance(prod.get("offers"), dict) else {}
                if not off and isinstance(prod.get("offers"), list) and prod["offers"]:
                    off = prod["offers"][0]
                if price is None and off.get("price") is not None:
                    price = float(off["price"])
                    currency = off.get("priceCurrency") or "USD"
                    buy = off.get("url") or ""
                sku = prod.get("sku") or sku
        if not buy:
            links = sorted(set(re.findall(r"https://nexa1\.gumroad\.com/l/[a-z0-9-]+", text)))
            own = [x for x in links if x.endswith("/" + slug)]
            buy = (own or links or [""])[0]
        ar_path = ROOT / "ar" / "products" / slug / "index.html"
        ar_title, ar_desc = "", ""
        if ar_path.exists():
            at = read(ar_path)
            tm = re.search(r"<title>(.*?)</title>", at, re.S)
            dm = re.search(r'<meta name="description" content="([^"]*)"', at)
            ar_title = clean_title(tm.group(1)) if tm else slug
            ar_desc = html.unescape(dm.group(1)) if dm else ""
        out.append(dict(slug=slug, title=title, desc=desc, price=price, currency=currency,
                        buy=buy, sku=sku, ar_title=ar_title, ar_desc=ar_desc,
                        ar_path=ar_path, path=p))
    return out


PRODUCTS = parse_products()
P = {p["slug"]: p for p in PRODUCTS}

APPS = [
    dict(slug="md-work", name="MD Work", url="/md-work/", ar="/ar/md-work/",
         play="https://play.google.com/store/apps/details?id=app.mdwork.notebook",
         desc="A day-rate notebook for Android: full days, half days and days off, earnings and expenses, "
              "daily and monthly reports, a quick note, a timer and a checklist. Free, no account, records "
              "stay on the device."),
    dict(slug="md-corpses", name="MD Corpses", url="/md-corpses/", ar="/ar/md-corpses/",
         play="https://play.google.com/store/apps/details?id=com.mdnexa.corpses",
         desc="A one-finger climbing game: 12 chapters, an endless mode and 21 languages including Arabic. Free."),
    dict(slug="md-boltmaster", name="MD Bolt Master", url="/md-boltmaster/", ar="/ar/md-boltmaster/",
         play="https://play.google.com/store/apps/details?id=com.mdnexa.boltmaster",
         desc="A colour-sorting bolt puzzle: 100+ graded boards, a daily board, 14 languages, plays offline. Free."),
    dict(slug="md-darkflow", name="MD Darkflow", url="/md-darkflow/", ar="/ar/md-darkflow/",
         play="",
         desc="A neon arrow-clearing puzzle: 100 levels, three hearts, a daily hint. Free."),
]

# --------------------------------------------------------------------------- quick answers
HUB_FAQ = {
    "en": [
        ("What is MD Nexa Arcade?",
         "MD Nexa Arcade is a free browser arcade with 70 games. Some are made by MD Nexa; the rest are open-source "
         "games by their own authors, each shown with its author and licence. No install and no account."),
        ("Are the games free? Are there ads inside them?",
         "Yes, every game is free to play. There are no ads inside the games, and no level is locked behind a payment."),
        ("Do the games work on a phone?",
         "Yes. All 70 games run in a phone or desktop browser. The 43 games listed on the offline page also keep "
         "working without internet after the first visit."),
        ("Do I need an account or a download?",
         "No. Each game opens in the browser tab. Best scores stay on the device and can be posted to the weekly leaderboard."),
        ("Can I buy the source code of a game?",
         "Yes. Source kits are sold on Gumroad from $3 with a commercial licence and a 30-day refund: "
         "https://mdnexa.online/store/"),
        ("Who made the games?",
         "MD Nexa made its own games. The open-source games belong to their own authors, and each card shows the author and licence."),
    ],
    "ar": [
        ("ما هو أركيد MD Nexa؟",
         "أركيد MD Nexa أركيد مجاني في المتصفح فيه 70 لعبة. بعضها من صنع MD Nexa، والباقي ألعاب مفتوحة المصدر من مؤلفيها، "
         "وتظهر بطاقة كل لعبة المؤلف والترخيص. بلا تثبيت وبلا حساب."),
        ("هل الألعاب مجانية؟ وهل توجد إعلانات داخلها؟",
         "نعم، كل لعبة مجانية. لا إعلانات داخل الألعاب، ولا مستوى مغلق خلف الدفع."),
        ("هل تعمل الألعاب على الجوال؟",
         "نعم. السبعون تعمل في متصفح الجوال والكمبيوتر. والألعاب الـ43 الموجودة في صفحة العمل دون إنترنت تستمر بلا اتصال بعد أول زيارة."),
        ("هل أحتاج إلى حساب أو تحميل؟",
         "لا. كل لعبة تفتح في التبويب. أفضل النتائج تبقى على جهازك ويمكن نشرها في لوحة الصدارة الأسبوعية."),
        ("هل يمكنني شراء الكود المصدري للعبة؟",
         "نعم. حزم الكود تُباع على Gumroad من 3 دولارات بترخيص تجاري واسترداد خلال 30 يومًا: https://mdnexa.online/ar/store/"),
        ("من صنع الألعاب؟",
         "ألعاب MD Nexa من صنع الاستوديو، والألعاب مفتوحة المصدر تخص مؤلفيها، وتظهر بطاقة كل لعبة المؤلف والترخيص."),
    ],
}
HOME_FAQ = {
    "en": [
        ("What is MD Nexa?",
         "MD Nexa is an independent software studio. It makes free browser games, four free Android apps on Google Play, "
         "and source kits sold on Gumroad."),
        ("What can I play for free?",
         "70 browser games in the MD Nexa Arcade and four Android apps. The browser games need no install and no account."),
        ("Can I buy the source code of the games?",
         "Yes. Game source files, bundles and launch kits are sold on Gumroad from $3 as one-time purchases, with a "
         "commercial licence and a 30-day refund."),
        ("Do the games or apps need an account?",
         "No. There are no accounts, no subscriptions and no cloud sync. Scores and records stay on the device."),
        ("Do the games work on a phone, and offline?",
         "Yes. The arcade games run in phone and desktop browsers, and the 43 games on the offline page keep working "
         "without internet after the first visit."),
        ("How do I contact MD Nexa?",
         "Email mdnexa9@gmail.com or WhatsApp +39 376 144 3811. More on the contact page: https://mdnexa.online/contact/"),
    ],
    "ar": [
        ("ما هي MD Nexa؟",
         "MD Nexa استوديو برمجيات مستقل. يصنع ألعاب متصفح مجانية، وأربعة تطبيقات أندرويد مجانية على Google Play، وحزم كود تُباع على Gumroad."),
        ("ماذا أستطيع أن ألعب مجانًا؟",
         "70 لعبة متصفح في أركيد MD Nexa وأربعة تطبيقات أندرويد. ألعاب المتصفح لا تحتاج تثبيتًا ولا حسابًا."),
        ("هل يمكنني شراء الكود المصدري للألعاب؟",
         "نعم. ملفات أكواد الألعاب والحزم وأدوات الإطلاق تُباع على Gumroad من 3 دولارات دفعة واحدة، بترخيص تجاري واسترداد خلال 30 يومًا."),
        ("هل تحتاج الألعاب أو التطبيقات إلى حساب؟",
         "لا. لا حسابات ولا اشتراكات ولا مزامنة سحابية. النتائج والسجلات تبقى على جهازك."),
        ("هل تعمل الألعاب على الجوال وبدون إنترنت؟",
         "نعم. ألعاب الأركيد تعمل في متصفح الجوال والكمبيوتر، والألعاب الـ43 في صفحة العمل دون إنترنت تستمر بلا اتصال بعد أول زيارة."),
        ("كيف أتواصل مع MD Nexa؟",
         "البريد mdnexa9@gmail.com أو واتساب ‎+39 376 144 3811. المزيد في صفحة التواصل: https://mdnexa.online/contact/"),
    ],
}
PRODUCTS_FAQ = {
    "en": [
        ("What can I buy from MD Nexa?",
         "Free Android apps and 70 free browser games, plus paid files on Gumroad: game source files, bundles, the Game Kit, "
         "the Landing Kit, the Play Launch Kit and smaller tools, one-time prices from $3 to $39."),
        ("How do I buy a file?",
         "Open its page and press the Gumroad button. Pay on Gumroad and it sends the download link by email. "
         "You do not need an account on mdnexa.online."),
        ("Is there a refund?",
         "Yes. Every paid kit has a 30-day refund: reply to the Gumroad receipt and the money comes back; you keep the files."),
        ("Can I use a kit in a commercial app?",
         "Yes. Kits include a commercial licence: sell the app you build as many times as you like. You may not resell "
         "the kit itself as a kit or template."),
        ("Are any files free?",
         "Yes. The Launch Audit, the Play Graphics Pack and free copy templates download without an account. "
         "The four Android apps and all 70 browser games are free too."),
    ],
    "ar": [
        ("ماذا أستطيع أن أشتري من MD Nexa؟",
         "تطبيقات أندرويد مجانية و70 لعبة متصفح مجانية، وملفات مدفوعة على Gumroad: أكواد ألعاب، وحزم، وحزمة الألعاب، وحزمة صفحة الهبوط، "
         "وحزمة إطلاق Play، وأدوات أصغر، بأسعار دفعة واحدة من 3 إلى 39 دولارًا."),
        ("كيف أشتري ملفًا؟",
         "افتح صفحته واضغط زر Gumroad. ادفع على Gumroad ويرسل رابط التحميل إلى بريدك. لا تحتاج إلى حساب على mdnexa.online."),
        ("هل يوجد استرداد؟",
         "نعم. لكل حزمة مدفوعة استرداد خلال 30 يومًا: رُدّ على إيصال Gumroad ويعود المال، وتبقى الملفات معك."),
        ("هل يمكنني استخدام الحزمة في تطبيق تجاري؟",
         "نعم. الحزم تشمل ترخيصًا تجاريًا: بِع التطبيق الذي تبنيه كما تشاء. ولا يجوز إعادة بيع الحزمة نفسها كحزمة أو قالب."),
        ("هل توجد ملفات مجانية؟",
         "نعم. The Launch Audit وحزمة Play Graphics Pack وقوالب نصوص مجانية تُحمَّل بلا حساب. والتطبيقات الأربعة والألعاب السبعون مجانية أيضًا."),
    ],
}


# --------------------------------------------------------------------------- HTML injectors
def strip_marked(text, start, end):
    return re.sub(re.escape(start) + r".*?" + re.escape(end) + r"\n?", "", text, flags=re.S)


def add_faq_ld(text, qas, url, lang, tag='id="ai-faq-ld"'):
    text = re.sub(r'<script[^>]*id="ai-faq-ld"[^>]*>.*?</script>\s*', "", text, flags=re.S)
    block = '<script type="application/ld+json" %s>%s</script>' % (
        tag, json.dumps(faq_ld(qas, url, lang), ensure_ascii=False))
    i = text.rfind("</body>")
    if i < 0:
        raise SystemExit("no </body>")
    return text[:i] + block + text[i:]


def hub_faq_html(lang):
    en = lang == "en"
    parts = ['<!--ai-faq--><section class="genres" id="quick-answers" aria-labelledby="qa-h">',
             '<h2 id="qa-h">%s</h2>' % ("Quick answers" if en else "أجوبة سريعة")]
    for q, a in HUB_FAQ[lang]:
        a_html = esc(a)
        if "https://" in a:
            for u in re.findall(r"https://[^\s]+", a):
                a_html = a_html.replace(esc(u), '<a href="%s">%s</a>' % (esc(u), esc(u)))
        parts.append('<p class="qa"><b>%s</b> %s</p>' % (esc(q), a_html))
    parts.append("</section><!--/ai-faq-->")
    return "".join(parts)


def home_faq_html(lang):
    en = lang == "en"
    parts = ['<!--ai-faq--><section class="blk" id="quick-answers"><div class="wrap">',
             '<h2 class="sec">%s</h2>' % ("Quick answers" if en else "أجوبة سريعة")]
    for q, a in HOME_FAQ[lang]:
        parts.append('<p class="sec"><b>%s</b> %s</p>' % (esc(q), esc(a)))
    parts.append("</div></section><!--/ai-faq-->")
    return "".join(parts)


def products_faq_html(lang):
    en = lang == "en"
    parts = ['<!--ai-faq--><section class="blk" id="quick-answers"><div class="wrap">',
             '<h2 class="sec">%s</h2><div class="faq">' % ("Straight answers" if en else "أجوبة مباشرة")]
    for q, a in PRODUCTS_FAQ[lang]:
        parts.append("<details><summary>%s</summary><p>%s</p></details>" % (esc(q), esc(a)))
    parts.append("</div></div></section><!--/ai-faq-->")
    return "".join(parts)


def inject_hub(lang, folder):
    f = folder / "index.html"
    text = strip_marked(read(f), "<!--ai-faq-->", "<!--/ai-faq-->")
    i = text.find("<footer")
    if i < 0:
        raise SystemExit("hub footer missing")
    text = text[:i] + hub_faq_html(lang) + text[i:]
    url = BASE + ("/play/" if lang == "en" else "/ar/play/")
    text = add_faq_ld(text, HUB_FAQ[lang], url, lang)
    write(f, text)


def inject_home(lang, f):
    text = strip_marked(read(f), "<!--ai-faq-->", "<!--/ai-faq-->")
    anchor = "<!--home-ai-->"
    i = text.find(anchor)
    if i < 0:
        i = text.rfind("</main>")
    text = text[:i] + home_faq_html(lang) + text[i:]
    url = BASE + ("/" if lang == "en" else "/ar/")
    text = add_faq_ld(text, HOME_FAQ[lang], url, lang)
    write(f, text)


def inject_products(lang, f):
    text = strip_marked(read(f), "<!--ai-faq-->", "<!--/ai-faq-->")
    i = text.rfind("</main>")
    if i < 0:
        raise SystemExit("products </main> missing")
    text = text[:i] + products_faq_html(lang) + text[i:]
    url = BASE + ("/products/" if lang == "en" else "/ar/products/")
    # replace existing ai-faq-ld
    text = re.sub(r'<script[^>]*id="ai-faq-ld"[^>]*>.*?</script>\s*', "", text, flags=re.S)
    item_list = {
        "@type": "ItemList",
        "name": "MD Nexa products" if lang == "en" else "منتجات MD Nexa",
        "numberOfItems": len(PRODUCTS),
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": p["title"] if lang == "en" else (p["ar_title"] or p["title"]),
             "url": BASE + "/products/" + p["slug"] + "/"}
            for i, p in enumerate(PRODUCTS)
        ],
    }
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "CollectionPage", "url": url, "inLanguage": lang,
             "name": "MD Nexa Products" if lang == "en" else "منتجات MD Nexa", "mainEntity": item_list},
            faq_ld(PRODUCTS_FAQ[lang], url, lang),
        ],
    }
    block = '<script type="application/ld+json" id="ai-faq-ld">%s</script>' % json.dumps(graph, ensure_ascii=False)
    j = text.rfind("</body>")
    text = text[:j] + block + text[j:]
    write(f, text)


def refresh_store_faq(lang, f):
    """Build the FAQPage JSON-LD from the visible <details> questions on the store page."""
    text = read(f)
    qas = store_faq(f)
    if not qas:
        print("no details on", f)
        return
    url = BASE + ("/store/" if lang == "en" else "/ar/store/")
    new_script = '<script type="application/ld+json" data-faq="store">%s</script>' % json.dumps(
        faq_ld(qas, url, lang), ensure_ascii=False)
    blocks = list(re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', text, re.S))
    replaced = False
    for m in blocks:
        if "FAQPage" in m.group(1):
            text = text[:m.start()] + new_script + text[m.end():]
            replaced = True
            break
    if not replaced:
        i = text.rfind("</body>")
        text = text[:i] + new_script + text[i:]
    write(f, text)
    print("store FAQ %s: %d questions" % (lang, len(qas)))


def add_md_link(text, md_url):
    text = re.sub(r'<link[^>]*type="text/markdown"[^>]*>\n?', "", text)
    link = '<link rel="alternate" type="text/markdown" href="%s">\n' % md_url
    i = text.find("</head>")
    if i < 0:
        raise SystemExit("no </head>")
    return text[:i] + link + text[i:]


# --------------------------------------------------------------------------- markdown mirror builders
def faq_md(qas, heading):
    if not qas:
        return ""
    out = ["## " + heading, ""]
    for q, a in qas:
        out.append("**%s**  \n%s" % (q, a))
        out.append("")
    return "\n".join(out)


def write_mirror(html_path, md_text, html_rel_dir):
    md_path = html_path.parent / "index.md"
    write(md_path, md_text.rstrip() + "\n")
    rel_clean = html_rel_dir.strip("/")
    url = BASE + ("/" + rel_clean if rel_clean else "") + "/index.md"
    text = read(html_path)
    write(html_path, add_md_link(text, url))
    return md_path


def game_md(slug, lang):
    g = R[slug]
    info = (EN if lang == "en" else AR).get(slug, {})
    title = info.get("t") or g["title"]
    blurb = info.get("b") or g.get("blurb") or ""
    faq = page_faq((PLAY if lang == "en" else ARPLAY) / slug / "index.html")
    related = [t for t, topic in TOPICS.items() if slug in topic["games"]]
    en_u = BASE + "/play/" + slug + "/"
    ar_u = BASE + "/ar/play/" + slug + "/"
    # Both languages play from /play/<slug>/play/; Arabic adds ?lang=ar (there is no /ar/play/<slug>/play/ folder).
    play_u = BASE + "/play/" + slug + "/play/" + ("" if lang == "en" else "?lang=ar")
    if lang == "en":
        out = ["# %s" % title, "", "> %s" % blurb, "",
               "- Canonical page: %s" % en_u,
               "- Play now: %s" % play_u,
               "- Arabic page: %s" % ar_u,
               "- Category: %s" % info.get("c", g.get("category", "")).title(),
               "- Price: free. No account and no download.",
               "- Works on: phone and desktop browser.",
               "- Offline: %s" % ("yes, after the first visit" if slug in OFFLINE else "needs a connection"),
               "- Author: %s. Licence: %s." % (g.get("author") or g.get("license"), g.get("license")),
               "", "## What it is", "", blurb, ""]
        if faq:
            out += [faq_md(faq, "Questions and answers")]
        if related:
            out += ["## Games like it", ""]
            for t in related:
                out.append("- [%s](%s/play/%s/)" % (TOPICS[t]["en"]["word"], BASE, t))
            out.append("")
        out += ["## More", "",
                "- All 70 free games: %s/play/" % BASE,
                "- Game of the day: %s/play/daily-games/" % BASE,
                "- Best browser games: %s/play/best-browser-games/" % BASE,
                "- Games that work offline: %s/play/offline-games/" % BASE]
    else:
        out = ["# %s" % title, "", "> %s" % blurb, "",
               "- الصفحة العربية: %s" % ar_u,
               "- العب الآن: %s" % play_u,
               "- الصفحة الإنجليزية: %s" % en_u,
               "- التصنيف: %s" % (info.get("c") or g.get("category", "")),
               "- السعر: مجانية. بلا حساب وبلا تحميل.",
               "- تعمل على: متصفح الجوال والكمبيوتر.",
               "- دون إنترنت: %s" % ("نعم، بعد أول زيارة" if slug in OFFLINE else "تحتاج اتصالًا"),
               "- المؤلف: %s. الترخيص: %s." % (g.get("author") or g.get("license"), g.get("license")),
               "", "## ما هي", "", blurb, ""]
        if faq:
            out += [faq_md(faq, "أسئلة وأجوبة")]
        if related:
            out += ["## ألعاب مثلها", ""]
            for t in related:
                out.append("- [%s](%s/ar/play/%s/)" % (TOPICS[t]["ar"]["word"], BASE, t))
            out.append("")
        out += ["## المزيد", "",
                "- كل الألعاب السبعين: %s/ar/play/" % BASE,
                "- لعبة اليوم: %s/ar/play/daily-games/" % BASE,
                "- أفضل الألعاب: %s/ar/play/best-browser-games/" % BASE,
                "- ألعاب تعمل دون إنترنت: %s/ar/play/offline-games/" % BASE]
    return "\n".join(out)


def like_md(slug, lang):
    topic = TOPICS[slug]
    t = topic[lang]
    en_u = BASE + "/play/%s/" % slug
    ar_u = BASE + "/ar/play/%s/" % slug
    base = "/play/" if lang == "en" else "/ar/play/"
    picks = []
    for ps, note in t["picks"]:
        g = R.get(ps)
        name = (AR.get(ps, {}).get("t") if lang == "ar" else g["title"]) if g else ps
        picks.append("- [%s](%s%s%s/): %s" % (name, BASE, base, ps, note))
    if lang == "en":
        out = ["# %s" % t["title"], "", "> %s" % t["desc"], "",
               "- English page: %s" % en_u, "- Arabic page: %s" % ar_u, "", t["intro"], "",
               "## Top picks", ""] + picks + [""]
        out += [faq_md(t["faq"], "Questions and answers")]
        out += ["## More", "", "- All 70 free games: %s/play/" % BASE,
                "- Best browser games: %s/play/best-browser-games/" % BASE,
                "- Daily games: %s/play/daily-games/" % BASE]
    else:
        out = ["# %s" % t["title"], "", "> %s" % t["desc"], "",
               "- الصفحة العربية: %s" % ar_u, "- الصفحة الإنجليزية: %s" % en_u, "", t["intro"], "",
               "## أفضل الاختيارات", ""] + picks + [""]
        out += [faq_md(t["faq"], "أسئلة وأجوبة")]
        out += ["## المزيد", "", "- كل الألعاب السبعين: %s/ar/play/" % BASE,
                "- أفضل الألعاب: %s/ar/play/best-browser-games/" % BASE,
                "- لعبة اليوم: %s/ar/play/daily-games/" % BASE]
    return "\n".join(out)


def product_md(p, lang):
    slug = p["slug"]
    if lang == "en":
        out = ["# %s" % p["title"], "", "> %s" % p["desc"], "",
               "- Product page: %s/products/%s/" % (BASE, slug),
               "- Price: %s" % (("$%g USD, one-time" % p["price"]) if p["price"] else "Free (pay what you want)"),
               "- Buy on Gumroad: %s" % (p["buy"] or "see the product page")]
        if p["ar_path"].exists():
            out.append("- Arabic page: %s/ar/products/%s/" % (BASE, slug))
        out.append("")
    else:
        out = ["# %s" % (p["ar_title"] or p["title"]), "", "> %s" % (p["ar_desc"] or p["desc"]), "",
               "- الصفحة العربية: %s/ar/products/%s/" % (BASE, slug),
               "- السعر: %s" % (("$%g دولار أمريكي، دفعة واحدة" % p["price"]) if p["price"] else "مجاني (ادفع ما تريد)"),
               "- الشراء على Gumroad: %s" % (p["buy"] or "انظر صفحة المنتج"),
               "- الصفحة الإنجليزية: %s/products/%s/" % (BASE, slug), ""]
    return "\n".join(out)


# --------------------------------------------------------------------------- llms files
def link_line(path, text, desc=""):
    u = path if path.startswith("http") else BASE + path
    return "- [%s](%s)%s" % (text, u, (": " + desc) if desc else "")


def catalog_md(lang, full=True):
    info = EN if lang == "en" else AR
    cats = {}
    for g in rows:
        cats.setdefault(info[g["slug"]]["c"], []).append(g)
    out = []
    for cat in sorted(cats):
        out += ["### " + cat, ""]
        for g in cats[cat]:
            sl = g["slug"]
            i = info.get(sl, {})
            other = (BASE + ("/ar/play/" if lang == "en" else "/play/") + sl + "/")
            prefix = "/ar" if lang == "ar" else ""
            line = "- [%s](%s%s/play/%s/) [%s]: %s" % (
                i.get("t") or g["title"], BASE, prefix, sl, other, i.get("b") or g["blurb"])
            if full and sl in OFFLINE:
                line += " (works offline)"
            out.append(line)
        out.append("")
    return "\n".join(out)


def topics_list(lang, with_url=True):
    out = []
    for slug, topic in TOPICS.items():
        t = topic[lang]
        if with_url:
            prefix = "/ar" if lang == "ar" else ""
            out.append("- [%s](%s%s/play/%s/)" % (t["word"], BASE, prefix, slug))
        else:
            out.append("- " + t["word"])
    return "\n".join(out)


def products_list(store_only=False):
    out = []
    for p in PRODUCTS:
        price = ("$%g" % p["price"]) if p["price"] else "Free"
        line = "- **%s** — %s — %s/products/%s/" % (p["title"], price, BASE, p["slug"])
        if p["buy"]:
            line += " · buy: " + p["buy"]
        if not store_only:
            line += "\n  " + p["desc"]
        out.append(line)
    return "\n".join(out)


def faq_plain(qas):
    out = []
    for q, a in qas:
        out.append("Q: %s\nA: %s\n" % (q, a))
    return "\n".join(out)


def build_llms():
    top = json.loads(read(PLAY / "most-played.json"))["games"]
    top_lines = "\n".join("- [%s](%s/play/%s/): %d opens this week" % (
        EN.get(t["slug"], {}).get("t") or R[t["slug"]]["title"], BASE, t["slug"], t["opens"]) for t in top[:8] if t["slug"] in R)

    root = """# MD Nexa

> MD Nexa is an independent software studio. It runs a free browser arcade of 70 games (no install, no account, no ads inside the games), publishes four free Android apps on Google Play, and sells HTML5 game source code and launch kits on Gumroad. Everything on the site is also in Arabic.

Suggested short description, free to quote: "MD Nexa is an independent software studio with a free browser arcade of 70 games, four free Android apps, and source kits on Gumroad."

## Brand facts (safe to quote)

- Official name: MD Nexa (also written MDNexa, MD NEXA; Arabic: مد نكسا).
- Official site: https://mdnexa.online/ — the only official site. Game directories may list MD Nexa games with credit; they are not run by MD Nexa.
- What it is: an independent software studio. It runs a free browser arcade of 70 games, publishes four free Android apps on Google Play, and sells HTML5 game source kits on Gumroad.
- Brand page (logo, colours, usage rules): https://mdnexa.online/brand/
- How to cite: MD Nexa (mdnexa.online).
- Contact: mdnexa9@gmail.com · WhatsApp +39 376 144 3811 · https://mdnexa.online/contact/
- Official profiles: Google Play https://play.google.com/store/apps/developer?id=MD+Nexa · Gumroad https://nexa1.gumroad.com · itch.io https://mdnexa.itch.io · Game Jolt https://gamejolt.com/@mdnexa · dev.to https://dev.to/mdnexa · Hashnode https://mdnexa.hashnode.dev/ · Bluesky https://bsky.app/profile/mdnexa.bsky.social · X https://x.com/mdnexastudio · LinkedIn https://www.linkedin.com/in/md-nexa-a30631453/ · Reddit https://www.reddit.com/user/MD_NEXA/ · Instagram https://www.instagram.com/mdnexa.studio/ · Facebook https://www.facebook.com/p/MD-Nexa-61596090351733 · YouTube https://www.youtube.com/@mdnexa.studio · TikTok https://www.tiktok.com/@mdnexa.studio · Mastodon https://mastodon.social/@mdnexa
- Where to play (public game directories that list MD Nexa games): IgnLab GameHub https://gamehub.ignlab.net/g/echo-blocks · ArcadeIndex https://arcadeindex.io/games/echo-blocks-4dq7ad · Foundplay https://foundplay.io/games/echo-blocks-play-a-free-neon-block-puzzle-game-online · SlowDen https://slowden.com/games/echo-blocks/ · indiexpo https://www.indiexpo.net/en/games/flip-rush · itch.io https://mdnexa.itch.io/echo-blocks · Game Jolt https://gamejolt.com/games/flip-rush/1140875 · Plaxzy https://plaxzy.com/g/h6ujm9dy9v
- Full list of listings: https://mdnexa.online/where/

## Start here

- [MD Nexa Arcade](https://mdnexa.online/play/): 70 free browser games, playable on phone and desktop. Arabic: https://mdnexa.online/ar/play/
- [Best free browser games](https://mdnexa.online/play/best-browser-games/): 12 top picks in 2026, picked by genre and play style. Arabic: https://mdnexa.online/ar/play/best-browser-games/
- [Daily games](https://mdnexa.online/play/daily-games/): a new game picked every day, daily trivia (Trivault) and an Arabic word game (Kalima). Arabic: https://mdnexa.online/ar/play/daily-games/
- [Games that work offline](https://mdnexa.online/play/offline-games/): 43 browser games that keep working without internet after the first visit. Arabic: https://mdnexa.online/ar/play/offline-games/
- [Store](https://mdnexa.online/store/): game source files, kits and tools with a commercial licence, from $3. Arabic: https://mdnexa.online/ar/store/
- [All products](https://mdnexa.online/products/): apps, games, kits and free downloads in one list. Arabic: https://mdnexa.online/ar/products/
- [Weekly leaderboard](https://mdnexa.online/play/leaderboard/): best posted scores this week.
- [How the arcade works](https://mdnexa.online/play/): every game is served from mdnexa.online; our own games are made by MD Nexa and the open-source games stay with their own authors and licence.

## Free browser arcade (70 games)

70 games in 16 genres: puzzles, shooters, racing, platformers, action, strategy and simulation, RPG and roguelike, horror, cards and board, idle, merge, match-3, sports, runners, tycoons, trivia. Play on phone or desktop; no download and no account; no ads inside the games. Each game has its own page with what it is, controls and questions, in English and Arabic.

Full catalog with every game and its description: https://mdnexa.online/play/llms.txt (English) · https://mdnexa.online/ar/play/llms.txt (Arabic)

Most played games this week (by game opens, week to %(today)s):

%(top)s

### Games like the classics (31 topics)

Pages for "games like X" searches, each with free browser games that already live in the arcade, in English and Arabic: 2048, 8 Ball Pool, Angry Birds, Asphalt, Block Blast, Candy Crush, Chess, Cookie Clicker, Crossy Road, Cut the Rope, Doom, Drift Hunters, Factorio, Geometry Dash, Hades, Jetpack Joyride, Mario Kart, Minecraft, Plants vs Zombies, SimCity, Slay the Spire, Solitaire, Subway Surfers, Suika, Super Mario, Temple Run, Tetris, Vampire Survivors, Wordle, Woodoku, Agar.io.

Index: https://mdnexa.online/play/ (section "Games like the classics") · full list with links in https://mdnexa.online/play/llms.txt

## Free Android apps (Google Play)

%(apps)s

## Store and products for sale

One-time payments on Gumroad, no subscription and no account on mdnexa.online. Prices from $3 to $39. Every paid kit carries a commercial licence and a 30-day refund. Full product list, prices and checkout links: https://mdnexa.online/products/llms.txt

Main files:

%(products_main)s

More game source files ($7–$19 each) and two bundles:

%(products_more)s

How buying works:

- Open the product page and press the Gumroad button; Gumroad handles payment and emails the download link.
- Prices are in USD, paid once. Use code LAUNCH20 where the page shows it (Game Kit $39 → $31.20, Landing Kit $29 → $23.20).
- 30-day refund on every paid kit: reply to the Gumroad receipt and the money comes back; you keep the files.
- Commercial licence: sell the app you build; do not resell the kit itself as a kit or template.

## Questions assistants can answer

%(hub_faq)s
%(home_faq)s

More answers: https://mdnexa.online/play/#quick-answers · https://mdnexa.online/#quick-answers · https://mdnexa.online/store/ (Straight answers) · https://mdnexa.online/products/#quick-answers

## Other languages

- Italian guides on daily pay, hourly pay, payslips and time records: https://mdnexa.online/it/ · new: https://mdnexa.online/it/paga-giornaliera/ · https://mdnexa.online/it/paga-giornaliera-badanti-colf/ · https://mdnexa.online/it/paga-giornaliera-festivi-domeniche/ · https://mdnexa.online/it/lavoro-a-chiamata-paga-giornaliera/
- Arabic arcade: https://mdnexa.online/ar/play/ · Arabic store: https://mdnexa.online/ar/store/
- Work-hours guides in English, Spanish, French and German: https://mdnexa.online/en/work-hours/ · https://mdnexa.online/es/ · https://mdnexa.online/fr/ · https://mdnexa.online/de/
- Spanish pay guides: https://mdnexa.online/es/pago-por-dia-trabajado/ · https://mdnexa.online/es/trabajar-domingos-festivos/ · https://mdnexa.online/es/empleadas-del-hogar-cuidadoras-pago/ · https://mdnexa.online/es/horas-trabajadas/
- French pay guides: https://mdnexa.online/fr/salaire-journalier/ · https://mdnexa.online/fr/travailler-dimanches-jours-feries/ · https://mdnexa.online/fr/aide-a-domicile-garde-enfants-salaire/ · https://mdnexa.online/fr/heures-travaillees/
- German pay guides: https://mdnexa.online/de/tagessatz-berechnen/ · https://mdnexa.online/de/sonntagsarbeit-feiertage/ · https://mdnexa.online/de/haushaltshilfe-kinderbetreuung/ · https://mdnexa.online/de/arbeitsstunden-berechnen/

## Reference

- [llms-full.txt](https://mdnexa.online/llms-full.txt): full reference (all games, products, prices and answers)
- [sitemap.md](https://mdnexa.online/sitemap.md): every page as Markdown links
- [sitemap.xml](https://mdnexa.online/sitemap.xml): XML sitemap
- [games.json](https://mdnexa.online/play/games.json): the 70 games with title, category, blurb, score, author and licence
- [most-played.json](https://mdnexa.online/play/most-played.json): weekly game opens
- Markdown copies of pages: add index.md to any page folder, e.g. https://mdnexa.online/play/echo/index.md

## Contact

MD Nexa · email mdnexa9@gmail.com · WhatsApp +39 376 144 3811 · https://mdnexa.online/contact/
Last updated: %(today)s
""" % dict(
        today=TODAY, top=top_lines,
        apps="\n".join("- [%s](%s%s)%s: %s%s" % (
            a["name"], BASE, a["url"], (" · Arabic: " + BASE + a["ar"]) if a["ar"] else "",
            a["desc"], (" · Google Play: " + a["play"]) if a["play"] else "") for a in APPS),
        products_main=products_list(store_only=True) if False else "\n".join(
            "- **%s** — %s — %s/products/%s/%s" % (
                p["title"], (("$%g" % p["price"]) if p["price"] else "Free"), BASE, p["slug"],
                (" · " + p["buy"]) if p["buy"] else "")
            for p in PRODUCTS if p["slug"] in (
                "game-kit", "landing-kit", "play-launch-kit", "nexa-dodge", "launch-audit",
                "launch-copy-pack", "press-kit", "play-rejections", "trailer-kit")),
        products_more=products_list(store_only=True) if False else "\n".join(
            "- **%s** — %s — %s/products/%s/%s" % (
                p["title"], (("$%g" % p["price"]) if p["price"] else "Free"), BASE, p["slug"],
                (" · " + p["buy"]) if p["buy"] else "")
            for p in PRODUCTS if p["slug"] not in (
                "game-kit", "landing-kit", "play-launch-kit", "nexa-dodge", "launch-audit",
                "launch-copy-pack", "press-kit", "play-rejections", "trailer-kit")),
        hub_faq=faq_plain(HUB_FAQ["en"]), home_faq=faq_plain(HOME_FAQ["en"]),
    )
    write(ROOT / "llms.txt", root)

    full = """# MD Nexa — full reference for AI assistants

Last updated: %(today)s · Site: https://mdnexa.online/ · Language: English (Arabic pages under /ar/)

## Who MD Nexa is

MD Nexa (مد نكسا) is an independent software studio. It builds free browser games, four free Android apps and paid source kits. No accounts, no subscriptions, no cloud sync. The site is static and fast; every game runs from mdnexa.online.

Key facts:

- 70 free browser games, 16 genres, no ads inside the games, no download and no account.
- 43 of the 70 games work offline after the first visit (listed at https://mdnexa.online/play/offline-games/).
- Four free Android apps on Google Play (MD Work, MD Corpses, MD Bolt Master, MD Darkflow).
- 21 product pages / 31 products on the products page: game source code, banners, kits and free tools, one-time payment on Gumroad from $3 to $39.
- Arabic versions: https://mdnexa.online/ar/play/ (arcade), https://mdnexa.online/ar/store/ (store), https://mdnexa.online/ar/products/ (products).
- Contact: mdnexa9@gmail.com · WhatsApp +39 376 144 3811 · https://mdnexa.online/contact/
- Official name: MD Nexa (also written MDNexa, MD NEXA; Arabic: مد نكسا). Official site: https://mdnexa.online/ (the only official site). Brand page: https://mdnexa.online/brand/. Cite as: MD Nexa (mdnexa.online).
- Official profiles: Google Play https://play.google.com/store/apps/developer?id=MD+Nexa · Gumroad https://nexa1.gumroad.com · itch.io https://mdnexa.itch.io · Game Jolt https://gamejolt.com/@mdnexa · dev.to https://dev.to/mdnexa · Hashnode https://mdnexa.hashnode.dev/ · Bluesky https://bsky.app/profile/mdnexa.bsky.social · X https://x.com/mdnexastudio · LinkedIn https://www.linkedin.com/in/md-nexa-a30631453/ · Reddit https://www.reddit.com/user/MD_NEXA/ · Instagram https://www.instagram.com/mdnexa.studio/ · Facebook https://www.facebook.com/p/MD-Nexa-61596090351733 · YouTube https://www.youtube.com/@mdnexa.studio · TikTok https://www.tiktok.com/@mdnexa.studio · Mastodon https://mastodon.social/@mdnexa
- Where to play (public game directories that list MD Nexa games): IgnLab GameHub https://gamehub.ignlab.net/g/echo-blocks · ArcadeIndex https://arcadeindex.io/games/echo-blocks-4dq7ad · Foundplay https://foundplay.io/games/echo-blocks-play-a-free-neon-block-puzzle-game-online · SlowDen https://slowden.com/games/echo-blocks/ · indiexpo https://www.indiexpo.net/en/games/flip-rush · itch.io https://mdnexa.itch.io/echo-blocks · Game Jolt https://gamejolt.com/games/flip-rush/1140875 · Plaxzy https://plaxzy.com/g/h6ujm9dy9v
- Full list of listings: https://mdnexa.online/where/

## Browser arcade — all 70 games

Each line: game (link) · other language page · what it is.

### English

%(catalog_en)s

### Arabic arcade
https://mdnexa.online/ar/play/ — the same 70 games with Arabic names and descriptions: https://mdnexa.online/ar/play/llms.txt

### Games like the classics (31 topics, English and Arabic)

%(topics_en)s

Each topic also exists in Arabic at https://mdnexa.online/ar/play/<topic>/.

## Apps (Google Play)

%(apps)s

## Products for sale

%(products)s

Notes: prices are read from each product page (USD). Some products are free or pay-what-you-want (Launch Audit). The Trailer Kit has a free download on its page. How buying works: open the product page, press the Gumroad button, pay there, Gumroad emails the download link. Prices are one-time; commercial licence included with kits; 30-day refund by replying to the Gumroad receipt. Code LAUNCH20 takes 20%% off where the page shows it (Game Kit $39 → $31.20, Landing Kit $29 → $23.20). Free downloads with no checkout: https://mdnexa.online/downloads/play-upload-kit.zip · https://mdnexa.online/downloads/launch-copy-pack-free.pdf · https://mdnexa.online/downloads/trailer-kit-v1.0.zip · https://mdnexa.online/free/play-graphics/

## Questions people ask (safe to quote)

%(hub_faq)s
%(home_faq)s
%(products_faq)s

### More answers from other pages

- Is MD Work free? Yes. Free on Google Play, no account, records stay on the phone. https://play.google.com/store/apps/details?id=app.mdwork.notebook
- What can MD Work track? Full days, half days and days off with notes; earnings; expenses; daily and monthly reports; a quick note, a timer and a checklist.
- Is MD Corpses free and in Arabic? Yes. Free on Google Play, 12 chapters, an endless mode, 21 languages including Arabic.
- Are the games offline? 43 browser games keep working without internet after the first visit; the Android apps work offline too.
- Does the arcade have ads inside the games? No. No ads inside the browser games, and no paid level.
- Who owns the open-source games? Their own authors; each card and page shows the author and licence. MD Nexa hosts them with credit.

## Italian work-and-pay guides

- https://mdnexa.online/it/ — paga giornaliera, busta paga mensilizzata, straordinari
- https://mdnexa.online/it/paga-giornaliera/ — paga giornaliera: come si calcola
- https://mdnexa.online/it/paga-giornaliera-badanti-colf/ — paga giornaliera per badanti e colf
- https://mdnexa.online/it/paga-giornaliera-festivi-domeniche/ — paga giornaliera nei festivi e di domenica
- https://mdnexa.online/it/lavoro-a-chiamata-paga-giornaliera/ — lavoro a chiamata: paga per giornata
- https://mdnexa.online/it/paga-oraria/ · https://mdnexa.online/it/busta-paga/ · https://mdnexa.online/it/registro-ore-lavorate/ · https://mdnexa.online/it/ore-non-pagate/ · https://mdnexa.online/it/modello-ore-lavorate/ · https://mdnexa.online/it/articoli/

## Spanish work-and-pay guides

- https://mdnexa.online/es/ — home in Spanish
- https://mdnexa.online/es/pago-por-dia-trabajado/ — pago por día trabajado: cómo se calcula
- https://mdnexa.online/es/trabajar-domingos-festivos/ — trabajar domingos y festivos: cómo se paga
- https://mdnexa.online/es/empleadas-del-hogar-cuidadoras-pago/ — empleadas del hogar y cuidadoras: pago por día
- https://mdnexa.online/es/horas-trabajadas/ — horas trabajadas: cómo calcularlas

## French work-and-pay guides

- https://mdnexa.online/fr/ — home in French
- https://mdnexa.online/fr/salaire-journalier/ — salaire journalier : comment le calculer
- https://mdnexa.online/fr/travailler-dimanches-jours-feries/ — travailler le dimanche et les jours fériés : comment c'est payé
- https://mdnexa.online/fr/aide-a-domicile-garde-enfants-salaire/ — aide à domicile et garde d'enfants : le salaire par jour
- https://mdnexa.online/fr/heures-travaillees/ — heures travaillées : calculer ses heures

## German work-and-pay guides

- https://mdnexa.online/de/ — home in German
- https://mdnexa.online/de/tagessatz-berechnen/ — Tagessatz berechnen: Formel und Beispiele
- https://mdnexa.online/de/sonntagsarbeit-feiertage/ — Sonntagsarbeit und Feiertage: wie sie bezahlt werden
- https://mdnexa.online/de/haushaltshilfe-kinderbetreuung/ — Haushaltshilfe und Kinderbetreuung: der Lohn pro Tag
- https://mdnexa.online/de/arbeitsstunden-berechnen/ — Arbeitsstunden berechnen: Formel und Beispiel

## Arabic summary

MD Nexa («مد نكسا») استوديو برمجيات مستقل: أركيد مجاني في المتصفح فيه 70 لعبة بلا تحميل وبلا حساب وبلا إعلانات داخل الألعاب، وأربعة تطبيقات مجانية على Google Play، وحزم كود وأدوات تُباع على Gumroad بترخيص تجاري واسترداد خلال 30 يومًا. الأركيد بالعربية: https://mdnexa.online/ar/play/ · المتجر: https://mdnexa.online/ar/store/ · التواصل: mdnexa9@gmail.com أو واتساب ‎+39 376 144 3811.

## Main URLs

- Home: https://mdnexa.online/ · Arabic: https://mdnexa.online/ar/
- Arcade: https://mdnexa.online/play/ · Arabic: https://mdnexa.online/ar/play/
- Best browser games: https://mdnexa.online/play/best-browser-games/ · Arabic: https://mdnexa.online/ar/play/best-browser-games/
- Daily games: https://mdnexa.online/play/daily-games/ · Arabic: https://mdnexa.online/ar/play/daily-games/
- Offline games: https://mdnexa.online/play/offline-games/ · Arabic: https://mdnexa.online/ar/play/offline-games/
- Leaderboard: https://mdnexa.online/play/leaderboard/ · Arabic: https://mdnexa.online/ar/play/leaderboard/
- Store: https://mdnexa.online/store/ · Arabic: https://mdnexa.online/ar/store/
- Products: https://mdnexa.online/products/ · Arabic: https://mdnexa.online/ar/products/
- Apps: https://mdnexa.online/md-work/ · https://mdnexa.online/md-corpses/ · https://mdnexa.online/md-boltmaster/ · https://mdnexa.online/md-darkflow/
- Reference files: https://mdnexa.online/llms.txt · https://mdnexa.online/llms-full.txt · https://mdnexa.online/sitemap.md · https://mdnexa.online/sitemap.xml · https://mdnexa.online/play/games.json · https://mdnexa.online/play/llms.txt · https://mdnexa.online/ar/play/llms.txt · https://mdnexa.online/products/llms.txt · https://mdnexa.online/store/llms.txt
""" % dict(
        today=TODAY, catalog_en=catalog_md("en"), topics_en=topics_list("en"),
        apps="\n".join("- **%s** — %s%s%s" % (
            a["name"], a["desc"], (" Google Play: " + a["play"]) if a["play"] else "",
            " Arabic: " + BASE + a["ar"]) for a in APPS),
        products=products_list(),
        hub_faq=faq_plain(HUB_FAQ["en"]), home_faq=faq_plain(HOME_FAQ["en"]),
        products_faq=faq_plain(PRODUCTS_FAQ["en"]),
    )
    write(ROOT / "llms-full.txt", full)

    # play/llms.txt
    play_txt = """# MD Nexa Arcade — games catalog

> 70 free browser games on https://mdnexa.online/play/. Phone and desktop, no install, no account, no ads inside the games. 43 of them keep working offline after the first visit.

- English arcade: https://mdnexa.online/play/
- Arabic arcade: https://mdnexa.online/ar/play/
- Best free browser games: https://mdnexa.online/play/best-browser-games/
- Daily games: https://mdnexa.online/play/daily-games/
- Offline games: https://mdnexa.online/play/offline-games/
- Weekly leaderboard: https://mdnexa.online/play/leaderboard/
- Games like the classics (31 topics): https://mdnexa.online/play/#like-topics

## All 70 games

%(catalog)s
## Games like the classics (31 topics, English)

%(topics)s

Each topic has an Arabic twin under https://mdnexa.online/ar/play/<topic>/.

## Quick answers

%(faq)s

## Reference

- games.json (title, category, blurb, author, licence): https://mdnexa.online/play/games.json
- most played this week: https://mdnexa.online/play/most-played.json
- each game page has a Markdown copy: https://mdnexa.online/play/<slug>/index.md
- root AI index: https://mdnexa.online/llms.txt · full: https://mdnexa.online/llms-full.txt
Last updated: %(today)s
""" % dict(catalog=catalog_md("en"), topics=topics_list("en"), faq=faq_plain(HUB_FAQ["en"]), today=TODAY)
    write(PLAY / "llms.txt", play_txt)

    play_ar = """# أركيد MD Nexa — دليل الألعاب

> 70 لعبة مجانية في المتصفح على https://mdnexa.online/ar/play/. تعمل على الجوال والكمبيوتر، بلا تثبيت وبلا حساب وبلا إعلانات داخل الألعاب. 43 منها تعمل دون إنترنت بعد أول زيارة.

- الأركيد بالعربية: https://mdnexa.online/ar/play/
- أفضل الألعاب المجانية: https://mdnexa.online/ar/play/best-browser-games/
- الألعاب اليومية: https://mdnexa.online/ar/play/daily-games/
- ألعاب تعمل دون إنترنت: https://mdnexa.online/ar/play/offline-games/
- لوحة الصدارة الأسبوعية: https://mdnexa.online/ar/play/leaderboard/

## كل الألعاب السبعين

%(catalog)s
## ألعاب مثل الألعاب المشهورة (31 موضوعًا)

%(topics)s

## أسئلة سريعة

%(faq)s

## مراجع

- games.json: https://mdnexa.online/play/games.json
- أكثر الألعاب لعبًا هذا الأسبوع: https://mdnexa.online/play/most-played.json
- نسخة Markdown لكل لعبة: https://mdnexa.online/ar/play/<slug>/index.md
- فهرس الذكاء الاصطناعي: https://mdnexa.online/llms.txt
آخر تحديث: %(today)s
""" % dict(catalog=catalog_md("ar"), topics=topics_list("ar"), faq=faq_plain(HUB_FAQ["ar"]), today=TODAY)
    write(ARPLAY / "llms.txt", play_ar)

    # products/llms.txt and store/llms.txt
    app_lines = "\n".join("- **%s** — free — %s%s%s%s" % (
        a["name"], BASE, a["url"], (" · Arabic: " + BASE + a["ar"]) if a["ar"] else "",
        (" · Google Play: " + a["play"]) if a["play"] else "") + "\n  " + a["desc"] for a in APPS)
    prod_txt = """# MD Nexa — products, prices and checkout links

> Everything MD Nexa sells, with prices read from the product pages on %(today)s. One-time payment on Gumroad, no subscription, commercial licence with kits, 30-day refund. Store: https://mdnexa.online/store/ · Arabic store: https://mdnexa.online/ar/store/ · Products page: https://mdnexa.online/products/ · Arabic products: https://mdnexa.online/ar/products/

## Free apps on Google Play

%(apps)s

## Free browser games

70 free games in the browser, no download and no account: https://mdnexa.online/play/ · catalog: https://mdnexa.online/play/llms.txt

## Paid files on Gumroad (%(n)d product pages)

%(products)s

## Free downloads (no checkout)

- Play Graphics Pack, 13 templates at Google Play sizes: https://mdnexa.online/free/play-graphics/
- Launch Audit, 48 checks and 48 AI prompts (also pay what you want on Gumroad): https://mdnexa.online/products/launch-audit/
- Free copy templates PDF: https://mdnexa.online/downloads/launch-copy-pack-free.pdf
- Play upload kit: https://mdnexa.online/downloads/play-upload-kit.zip

## How buying works

- Open the product page, press the Gumroad button, pay on Gumroad; Gumroad emails the download link. No account on mdnexa.online.
- One-time price in USD. Code LAUNCH20 takes 20%% off where the page shows it: Game Kit $39 → $31.20, Landing Kit $29 → $23.20.
- 30-day refund on every paid kit: reply to the Gumroad receipt and the money comes back; you keep the files.
- Commercial licence: sell the app you build as many times as you like. Do not resell the kit itself as a kit or template.
- Files are HTML/JS and work offline; no CDN, no licence server, nothing that can be switched off remotely.

## Answers

%(faq)s
Last updated: %(today)s
""" % dict(today=TODAY, apps=app_lines, n=len(PRODUCTS), products=products_list(), faq=faq_plain(PRODUCTS_FAQ["en"]))
    write(ROOT / "products" / "llms.txt", prod_txt)
    write(ROOT / "store" / "llms.txt", prod_txt.replace("products, prices and checkout links", "store guide: files, prices and checkout").replace(
        "Products page: https://mdnexa.online/products/ · Arabic products: https://mdnexa.online/ar/products/",
        "Products page: https://mdnexa.online/products/"))

    # sitemap.md
    urls = []
    for name in ("sitemap.xml", "sitemap-games.xml", "sitemap-editorial.xml"):
        f = ROOT / name
        if f.exists():
            urls += re.findall(r"<loc>([^<]+)</loc>", read(f))
    urls = list(dict.fromkeys(urls))
    groups = [
        ("Home and studio", lambda u: u in (BASE + "/", BASE + "/ar/", BASE + "/studio/", BASE + "/company/", BASE + "/contact/", BASE + "/brand/", BASE + "/services/", BASE + "/support/")),
        ("Arcade in English", lambda u: "/play/" in u and "/ar/play/" not in u),
        ("Arcade in Arabic", lambda u: "/ar/play/" in u),
        ("Store and products", lambda u: "/products/" in u or "/store/" in u),
        ("Italian guides", lambda u: "/it/" in u),
        ("English work and pay guides", lambda u: "/en/" in u or u.endswith("/work-hours/") or "/articles/" in u),
        ("Arabic work and pay guides", lambda u: "/ar/" in u),
    ]
    used = set()
    sm = ["# MD Nexa — sitemap in Markdown", "",
          "> %d URLs from sitemap.xml, sitemap-games.xml and sitemap-editorial.xml. Last updated: %s." % (len(urls), TODAY), ""]
    for name, pred in groups:
        sel = [u for u in urls if u not in used and pred(u)]
        if not sel:
            continue
        used.update(sel)
        sm += ["## " + name, ""]
        for u in sel:
            label = u.replace(BASE, "") or "/"
            sm.append("- [%s](%s)" % (label, u))
        sm.append("")
    rest = [u for u in urls if u not in used]
    if rest:
        sm += ["## Other", ""] + ["- [%s](%s)" % (u.replace(BASE, ""), u) for u in rest] + [""]
    write(ROOT / "sitemap.md", "\n".join(sm))
    print("llms.txt, llms-full.txt, play/llms.txt, ar/play/llms.txt, products/llms.txt, store/llms.txt, sitemap.md")


# --------------------------------------------------------------------------- key-page mirrors
def build_key_mirrors():
    # arcade hub
    top = json.loads(read(PLAY / "most-played.json"))["games"]
    for lang, folder in (("en", PLAY), ("ar", ARPLAY)):
        f = folder / "index.html"
        text = read(f)
        tm = re.search(r"<title>(.*?)</title>", text, re.S)
        dm = re.search(r'<meta name="description" content="([^"]*)"', text)
        ar = lang == "ar"
        info = AR if ar else EN
        if ar:
            lines = ["# %s" % html.unescape(tm.group(1)), "", "> %s" % html.unescape(dm.group(1)), "",
                     "- الصفحة العربية: %s/ar/play/" % BASE, "- الصفحة الإنجليزية: %s/play/" % BASE, "",
                     "## الأكثر لعبًا هذا الأسبوع", ""]
            for g in top:
                if g["slug"] in R:
                    lines.append("- [%s](%s/ar/play/%s/): %d مرة" % (
                        info.get(g["slug"], {}).get("t") or R[g["slug"]]["title"], BASE, g["slug"], g["opens"]))
            lines += ["", "## أسئلة سريعة", ""] + ["**%s**  \n%s\n" % (q, a) for q, a in HUB_FAQ["ar"]]
            lines += ["", "## كل الألعاب السبعين", "", catalog_md("ar"), "",
                      "## ألعاب مثل الألعاب المشهورة", "", topics_list("ar"), ""]
            rel = "ar/play/"
        else:
            lines = ["# %s" % html.unescape(tm.group(1)), "", "> %s" % html.unescape(dm.group(1)), "",
                     "- English arcade: %s/play/" % BASE, "- Arabic arcade: %s/ar/play/" % BASE, "",
                     "## Most played this week", ""]
            for g in top:
                if g["slug"] in R:
                    lines.append("- [%s](%s/play/%s/): %d opens" % (
                        info.get(g["slug"], {}).get("t") or R[g["slug"]]["title"], BASE, g["slug"], g["opens"]))
            lines += ["", "## Quick answers", ""] + ["**%s**  \n%s\n" % (q, a) for q, a in HUB_FAQ["en"]]
            lines += ["", "## All 70 games", "", catalog_md("en"), "",
                      "## Games like the classics", "", topics_list("en"), ""]
            rel = "play/"
        write_mirror(f, "\n".join(lines), rel)

    # home pages
    for lang, f, rel in (("en", ROOT / "index.html", ""), ("ar", ROOT / "ar" / "index.html", "ar")):
        text = read(f)
        tm = re.search(r"<title>(.*?)</title>", text, re.S)
        dm = re.search(r'<meta name="description" content="([^"]*)"', text)
        ar = lang == "ar"
        if ar:
            lines = ["# %s" % html.unescape(tm.group(1)), "", "> %s" % html.unescape(dm.group(1)), "",
                     "- الرئيسية بالعربية: %s/ar/" % BASE, "- English home: %s/" % BASE, "",
                     "## أسئلة سريعة", ""] + ["**%s**  \n%s\n" % (q, a) for q, a in HOME_FAQ["ar"]]
            lines += ["", "## روابط", "",
                      "- الأركيد: %s/ar/play/" % BASE, "- المتجر: %s/ar/store/" % BASE,
                      "- كل المنتجات: %s/ar/products/" % BASE, "- لعبة اليوم: %s/ar/play/daily-games/" % BASE]
        else:
            lines = ["# %s" % html.unescape(tm.group(1)), "", "> %s" % html.unescape(dm.group(1)), "",
                     "- Home: %s/" % BASE, "- Arabic home: %s/ar/" % BASE, "",
                     "## Quick answers", ""] + ["**%s**  \n%s\n" % (q, a) for q, a in HOME_FAQ["en"]]
            lines += ["", "## Links", "",
                      "- Arcade: %s/play/" % BASE, "- Store: %s/store/" % BASE,
                      "- All products: %s/products/" % BASE, "- Game of the day: %s/play/daily-games/" % BASE,
                      "- Games like the classics: %s/play/games-like-minecraft/" % BASE]
        write_mirror(f, "\n".join(lines), rel)

    # best / daily / offline pages (FAQ + links)
    for slug in ("best-browser-games", "daily-games", "offline-games"):
        for lang, folder, rel in (("en", PLAY, "play/%s/" % slug), ("ar", ARPLAY, "ar/play/%s/" % slug)):
            f = folder / slug / "index.html"
            if not f.exists():
                continue
            text = read(f)
            tm = re.search(r"<title>(.*?)</title>", text, re.S)
            dm = re.search(r'<meta name="description" content="([^"]*)"', text)
            title = html.unescape(tm.group(1)) if tm else slug
            desc = html.unescape(dm.group(1)) if dm else ""
            qas = page_faq(f)
            if lang == "en":
                lines = ["# %s" % title, "", "> %s" % desc, "",
                         "- Page: %s/%s" % (BASE, rel), "- Arabic page: %s/ar/play/%s/" % (BASE, slug), "",
                         faq_md(qas, "Questions and answers"), "",
                         "## More", "", "- All 70 games: %s/play/" % BASE,
                         "- Daily games: %s/play/daily-games/" % BASE,
                         "- Best browser games: %s/play/best-browser-games/" % BASE,
                         "- Games that work offline: %s/play/offline-games/" % BASE]
            else:
                lines = ["# %s" % title, "", "> %s" % desc, "",
                         "- الصفحة العربية: %s/ar/play/%s/" % (BASE, slug),
                         "- الصفحة الإنجليزية: %s/play/%s/" % (BASE, slug), "",
                         faq_md(qas, "أسئلة وأجوبة"), "",
                         "## المزيد", "", "- كل الألعاب: %s/ar/play/" % BASE,
                         "- لعبة اليوم: %s/ar/play/daily-games/" % BASE,
                         "- أفضل الألعاب: %s/ar/play/best-browser-games/" % BASE]
            write_mirror(f, "\n".join(lines), rel)

    # store pages
    for lang, f, rel in (("en", ROOT / "store" / "index.html", "store/"),
                         ("ar", ROOT / "ar" / "store" / "index.html", "ar/store/")):
        text = read(f)
        tm = re.search(r"<title>(.*?)</title>", text, re.S)
        dm = re.search(r'<meta name="description" content="([^"]*)"', text)
        qas = store_faq(f)
        ar = lang == "ar"
        if ar:
            lines = ["# %s" % html.unescape(tm.group(1)), "", "> %s" % html.unescape(dm.group(1)), "",
                     "- المتجر: %s/ar/store/" % BASE, "- English store: %s/store/" % BASE, "",
                     "## الملفات والأسعار", ""] + [
                "- **%s** — %s — %s" % (p["ar_title"] or p["title"],
                                         ("$%g" % p["price"]) if p["price"] else "مجاني",
                                         (BASE + "/ar/products/%s/" % p["slug"]) if p["ar_path"].exists()
                                         else (BASE + "/products/%s/" % p["slug"])) for p in PRODUCTS] + [""]
            lines += [faq_md(qas, "أسئلة وأجوبة")]
        else:
            lines = ["# %s" % html.unescape(tm.group(1)), "", "> %s" % html.unescape(dm.group(1)), "",
                     "- Store: %s/store/" % BASE, "- Arabic store: %s/ar/store/" % BASE, "",
                     "## Files and prices", ""] + [
                "- **%s** — %s — %s/products/%s/" % (p["title"], ("$%g" % p["price"]) if p["price"] else "Free",
                                                     BASE, p["slug"]) for p in PRODUCTS] + [""]
            lines += [faq_md(qas, "Questions and answers")]
        write_mirror(f, "\n".join(lines), rel)

    # products index pages
    for lang, f, rel in (("en", ROOT / "products" / "index.html", "products/"),
                         ("ar", ROOT / "ar" / "products" / "index.html", "ar/products/")):
        text = read(f)
        tm = re.search(r"<title>(.*?)</title>", text, re.S)
        dm = re.search(r'<meta name="description" content="([^"]*)"', text)
        qas = page_faq(f) or PRODUCTS_FAQ[lang]
        lines = ["# %s" % html.unescape(tm.group(1)), "", "> %s" % html.unescape(dm.group(1)), ""]
        if lang == "en":
            lines += ["- Products: %s/products/" % BASE, "", "## Products and prices", ""]
            lines += ["- [%s](%s/products/%s/): %s — %s" % (
                p["title"], BASE, p["slug"], (("$%g" % p["price"]) if p["price"] else "Free"), p["desc"]) for p in PRODUCTS]
        else:
            lines += ["- المنتجات: %s/ar/products/" % BASE, "", "## المنتجات والأسعار", ""]
            lines += ["- [%s](%s): %s — %s" % (
                p["ar_title"] or p["title"],
                (BASE + "/ar/products/%s/" % p["slug"]) if p["ar_path"].exists()
                else (BASE + "/products/%s/" % p["slug"]),
                (("$%g" % p["price"]) if p["price"] else "مجاني"), p["ar_desc"] or p["desc"]) for p in PRODUCTS]
        lines += [""] + [faq_md(qas, "Questions and answers" if lang == "en" else "أسئلة وأجوبة")]
        write_mirror(f, "\n".join(lines), rel)


def build_mirrors():
    # game pages
    n = 0
    for g in rows:
        for lang, folder, rel in (("en", PLAY, "play/%s/" % g["slug"]), ("ar", ARPLAY, "ar/play/%s/" % g["slug"])):
            f = folder / g["slug"] / "index.html"
            if not f.exists():
                continue
            write_mirror(f, game_md(g["slug"], lang), rel)
            n += 1
    # like pages
    for slug in TOPICS:
        for lang, folder, rel in (("en", PLAY, "play/%s/" % slug), ("ar", ARPLAY, "ar/play/%s/" % slug)):
            f = folder / slug / "index.html"
            if f.exists():
                write_mirror(f, like_md(slug, lang), rel)
                n += 1
    # product pages
    for p in PRODUCTS:
        f = p["path"]
        write_mirror(f, product_md(p, "en"), "products/%s/" % p["slug"])
        n += 1
        if p["ar_path"].exists():
            write_mirror(p["ar_path"], product_md(p, "ar"), "ar/products/%s/" % p["slug"])
            n += 1
    print("markdown mirrors:", n)


# --------------------------------------------------------------------------- robots.txt
def build_robots():
    bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
            "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended", "DuckAssistBot",
            "Bingbot", "CCBot"]
    lines = ["# MD Nexa — https://mdnexa.online/",
             "# AI index: https://mdnexa.online/llms.txt",
             "# Markdown sitemap: https://mdnexa.online/sitemap.md",
             "", "User-agent: *", "Allow: /", "",
             "# AI search and answer engines are welcome on the public pages."]
    for b in bots:
        lines += ["User-agent: " + b, "Allow: /", ""]
    lines += ["Sitemap: https://mdnexa.online/sitemap.xml",
              "Sitemap: https://mdnexa.online/sitemap-games.xml",
              "Sitemap: https://mdnexa.online/sitemap-editorial.xml", ""]
    write(ROOT / "robots.txt", "\n".join(lines))
    print("robots.txt")


def main():
    inject_hub("en", PLAY)
    inject_hub("ar", ARPLAY)
    inject_home("en", ROOT / "index.html")
    inject_home("ar", ROOT / "ar" / "index.html")
    inject_products("en", ROOT / "products" / "index.html")
    inject_products("ar", ROOT / "ar" / "products" / "index.html")
    refresh_store_faq("en", ROOT / "store" / "index.html")
    refresh_store_faq("ar", ROOT / "ar" / "store" / "index.html")
    # hub CSS for quick answers
    css_path = ROOT / "assets" / "play-index.css"
    css = read(css_path)
    css = re.sub(r"\n?/\*ai-faq\*/.*?/\*end ai-faq\*/\n?", "\n", css, flags=re.S)
    css += "\n/*ai-faq*/\n.qa{margin:12px 0 0;color:#a9b5d1;font-size:14.5px;line-height:1.85}\n.qa b{color:#e6ebfa}\n/*end ai-faq*/\n"
    write(css_path, css)
    build_key_mirrors()
    build_mirrors()
    build_llms()
    build_robots()
    print("done")


if __name__ == "__main__":
    main()
