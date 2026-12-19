#!/usr/bin/env python3
"""Arabic product pages and product-index cards for the four new MD Nexa
arcade games and the two bundles.

Idempotent: ar pages are rewritten in full; the product index block is
replaced between markers; sitemap entries are added once.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODAY = "2026-12-18"
BUY = ("https://nexa1.gumroad.com/l/{slug}?wanted=true&amp;utm_source=mdnexa"
       "&amp;utm_medium=product&amp;utm_campaign={slug}&amp;utm_content={slug}&amp;code=LAUNCH20")

GAMES = [
    dict(slug="level-liar", name="Level Liar", price=7, cover="level-liar.jpg",
         desc="Level Liar لعبة منصات فخاخ من ١٠٠ غرفة في ملف HTML واحد، نحو ١٢٠ كيلوبايت، بجافاسكربت خالصة بلا محرّك. ترخيص تجاري بـ٧ دولارات. جرّبها مجاناً أولاً.",
         lead="لعبة منصات من ١٠٠ غرفة فخ، بلا محرّك: ٧ دولارات مع الكود المصدري.",
         blurb="١٠٠ غرفة فخاخ في ملف HTML واحد، نحو ١٢٠ كيلوبايت، بجافاسكربت خالصة بلا محرّك. ترخيص تجاري.",
         alt="غلاف Level Liar: شخصية صغيرة داكنة بجانب باب متوهّج فوق أرضية تنهار",
         specs=[("ملف واحد", "<code>index.html</code>، نحو ١٢٠ كيلوبايت. بلا خطوة بناء ولا npm ولا محرّك ولا CDN ولا أي طلب شبكة: تعمل من مجلد، دون إنترنت، على الحاسب والهاتف."),
                ("النسخة نفسها التي على هذا الموقع", "ليست عرضاً تجريبياً: هذه هي اللعبة في <a class=\"link\" href=\"/play/level-liar/\">/play/level-liar/</a>، بكل الغرف المئة."),
                ("README يشرح الإعدادات", "مصفوفة <code>LEVELS</code> حيث تُكتب كل غرفة، والألوان في <code>:root</code>، والتحكّم بلوحة المفاتيح واللمس."),
                ("الترخيص التجاري", "ضمّنها داخل عدد غير محدود من تطبيقاتك ومواقعك، واشترِ منها، بإعلانات أو بلا إعلانات، وعدّلها وأعد تسميتها. لا إعادة بيع اللعبة كقالب.")]),
    dict(slug="tiny-planet", name="Tiny Planet", price=7, cover="tiny-planet.jpg",
         desc="Tiny Planet لعبة جري لا نهائية ثلاثية الأبعاد على كوكب صغير، ملف WebGL واحد نحو ٢١ كيلوبايت بلا محرّك. ترخيص تجاري بـ٧ دولارات. جرّبها مجاناً أولاً.",
         lead="لعبة جري ثلاثية الأبعاد على كوكب صغير، ملف WebGL واحد: ٧ دولارات مع الكود المصدري.",
         blurb="لعبة جري لا نهائية ثلاثية الأبعاد على كوكب صغير، نحو ٢١ كيلوبايت من WebGL وجافاسكربت خالصة. ترخيص تجاري.",
         alt="غلاف Tiny Planet: عدّاء على كوكب أزرق صغير أمامه بلّورات",
         specs=[("ملف واحد", "<code>index.html</code>، نحو ٢١ كيلوبايت. WebGL ومحرّك الصوت في المتصفح، بلا خطوة بناء ولا npm ولا CDN ولا أي طلب شبكة: تعمل دون إنترنت على الحاسب والهاتف."),
                ("النسخة نفسها التي على هذا الموقع", "ليست عرضاً تجريبياً: هذه هي اللعبة في <a class=\"link\" href=\"/play/tiny-planet/\">/play/tiny-planet/</a>."),
                ("README يشرح الإعدادات", "السرعة وارتفاع القفز وتباعد العقبات وألوان كل عالم في كتلة ثوابت واحدة."),
                ("الترخيص التجاري", "ضمّنها داخل عدد غير محدود من تطبيقاتك ومواقعك، واشترِ منها، بإعلانات أو بلا إعلانات، وعدّلها وأعد تسميتها. لا إعادة بيع اللعبة كقالب.")]),
    dict(slug="echo-survivors", name="ECHO: Survivors", price=7, cover="echo-survivors.jpg",
         desc="ECHO: Survivors ساحة نجاة نيون في ملف HTML واحد، نحو ٣٣ كيلوبايت بجافاسكربت canvas بلا محرّك. ترخيص تجاري بـ٧ دولارات. جرّبها مجاناً أولاً.",
         lead="ساحة نجاة نيون، مركبة تطلق النار تلقائياً، ملف canvas واحد: ٧ دولارات مع الكود المصدري.",
         blurb="ساحة نجاة نيون في ملف HTML واحد، نحو ٣٣ كيلوبايت بجافاسكربت canvas، مع صوت من المتصفح. ترخيص تجاري.",
         alt="غلاف ECHO: Survivors: مركبة نيون تطلق النار على سرب من الأعداء المتوهّجين",
         specs=[("ملف واحد", "<code>index.html</code>، نحو ٣٣ كيلوبايت. canvas ثنائي الأبعاد ومحرّك الصوت في المتصفح، بلا خطوة بناء ولا npm ولا CDN ولا أي طلب شبكة: تعمل دون إنترنت على الحاسب والهاتف."),
                ("النسخة نفسها التي على هذا الموقع", "ليست عرضاً تجريبياً: هذه هي اللعبة في <a class=\"link\" href=\"/play/echo-survivors/\">/play/echo-survivors/</a>."),
                ("README يشرح الإعدادات", "كتلة التوازن، ومتجر الترقيات، ونص المشاركة الذي توجّهه إلى موقعك أنت."),
                ("الترخيص التجاري", "ضمّنها داخل عدد غير محدود من تطبيقاتك ومواقعك، واشترِ منها، بإعلانات أو بلا إعلانات، وعدّلها وأعد تسميتها. لا إعادة بيع اللعبة كقالب.")]),
    dict(slug="echo-cosmos", name="ECHO: Cosmos", price=9, cover="echo-cosmos.jpg",
         desc="ECHO: Cosmos لعبة دمج كواكب في مرطبان زجاجي، ملف HTML واحد نحو ٤١٠ كيلوبايت بلا محرّك. ترخيص تجاري بـ٩ دولارات. جرّبها مجاناً أولاً.",
         lead="لعبة دمج كواكب في مرطبان زجاجي، ملف canvas واحد: ٩ دولارات مع الكود المصدري.",
         blurb="لعبة دمج كواكب في مرطبان زجاجي، نحو ٤١٠ كيلوبايت من جافاسكربت canvas بصوت متعدّد الطبقات. ترخيص تجاري.",
         alt="غلاف ECHO: Cosmos: كواكب وشمس داخل مرطبان زجاجي",
         specs=[("ملف واحد", "<code>index.html</code>، نحو ٤١٠ كيلوبايت. canvas ثنائي الأبعاد وصوت متعدّد الطبقات مُركّب، بلا خطوة بناء ولا npm ولا CDN ولا أي طلب شبكة: تعمل دون إنترنت على الحاسب والهاتف."),
                ("النسخة نفسها التي على هذا الموقع", "ليست عرضاً تجريبياً: هذه هي اللعبة في <a class=\"link\" href=\"/play/echo-cosmos/\">/play/echo-cosmos/</a>."),
                ("README يشرح الإعدادات", "الكواكب الأحد عشر بأحجامها ونقاطها، والثيمات، ونص المشاركة الذي توجّهه إلى موقعك أنت."),
                ("الترخيص التجاري", "ضمّنها داخل عدد غير محدود من تطبيقاتك ومواقعك، واشترِ منها، بإعلانات أو بلا إعلانات، وعدّلها وأعد تسميتها. لا إعادة بيع اللعبة كقالب.")]),
]

BUNDLES = [
    dict(slug="echo-universe-bundle", name="ECHO Universe Bundle", price=24, was=35, save=11,
         cover="echo-universe-bundle.jpg",
         desc="ثلاث ألعاب ECHO في حزمة واحدة: ECHO وECHO: Survivors وECHO: Cosmos، كل واحدة ملف HTML واحد بترخيص تجاري. ٢٤ دولاراً بدل ٣٥. جرّب الثلاث مجاناً.",
         lead="ثلاث ألعاب ECHO بكودها المصدري بـ٢٤ دولاراً بدل ٣٥.",
         blurb="ECHO وECHO: Survivors وECHO: Cosmos في حزمة واحدة. ثلاثة ملفات ZIP، ترخيص تجاري، ٢٤ دولاراً بدل ٣٥.",
         alt="غلاف ECHO Universe Bundle: لعبتا ECHO: Cosmos وECHO: Survivors",
         items=[("ECHO — لعبة رعب بالنبضة الصوتية", "١٩ دولاراً وحدها. رعب بالمنظور الأول في العتمة: لا ترى إلا ما تكشفه نبضتك الصوتية. ملف HTML واحد، نحو ١٫٥ ميغابايت، وThree.js بداخله.", "/play/echo/"),
                ("ECHO: Survivors", "٧ دولارات وحدها. ساحة نجاة نيون: اسحب لتتحرّك، والمركبة تطلق النار تلقائياً، وارجع السرب بنبضة، وصرف الذهب على الترقيات.", "/play/echo-survivors/"),
                ("ECHO: Cosmos", "٩ دولارات وحدها. لعبة دمج كواكب في مرطبان زجاجي، من غبار النجوم إلى الشمس، مع تحدٍّ يومي.", "/play/echo-cosmos/")]),
    dict(slug="arcade-bundle", name="MD Nexa Arcade Bundle", price=19, was=30, save=11,
         cover="arcade-source-bundle.jpg",
         desc="أربع ألعاب جديدة من MD Nexa في حزمة واحدة: Level Liar وTiny Planet وECHO: Survivors وECHO: Cosmos. أربعة ملفات ZIP بتراخيص تجارية، ١٩ دولاراً بدل ٣٠.",
         lead="أربع ألعاب جديدة بكودها المصدري بـ١٩ دولاراً بدل ٣٠.",
         blurb="Level Liar وTiny Planet وECHO: Survivors وECHO: Cosmos في حزمة واحدة. أربعة ملفات ZIP، ترخيص تجاري، ١٩ دولاراً بدل ٣٠.",
         alt="غلاف MD Nexa Arcade Bundle: Level Liar وTiny Planet وECHO: Survivors وECHO: Cosmos",
         items=[("Level Liar", "٧ دولارات وحدها. لعبة منصات من ١٠٠ غرفة فخ: الأرض تنهار، والمخرج ينزلق بعيداً، واللافتات تكذب.", "/play/level-liar/"),
                ("Tiny Planet", "٧ دولارات وحدها. لعبة جري لا نهائية ثلاثية الأبعاد على كوكب صغير: اقفز فوق التلال والأشواك، واجمع البلّورات، واشحن درعاً.", "/play/tiny-planet/"),
                ("ECHO: Survivors", "٧ دولارات وحدها. ساحة نجاة نيون بمركبة تطلق النار تلقائياً، ونبضة صوتية، ومتجر ترقيات.", "/play/echo-survivors/"),
                ("ECHO: Cosmos", "٩ دولارات وحدها. لعبة دمج كواكب في مرطبان زجاجي، من غبار النجوم إلى الشمس، مع تحدٍّ يومي.", "/play/echo-cosmos/")]),
]

AR_HEAD = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8"><!-- Google tag (gtag.js) --><script async src="https://www.googletagmanager.com/gtm.js?id=GTM-T6RJDZLR"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());</script>
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@title@@</title>
<meta name="description" content="@@desc@@">
<link rel="canonical" href="https://mdnexa.online/ar/products/@@slug@@/">
<link rel="alternate" hreflang="en" href="https://mdnexa.online/products/@@slug@@/">
<link rel="alternate" hreflang="ar" href="https://mdnexa.online/ar/products/@@slug@@/">
<link rel="alternate" hreflang="x-default" href="https://mdnexa.online/products/@@slug@@/">
<meta name="theme-color" content="#05060c">
<meta property="og:type" content="website">
<meta property="og:site_name" content="MD Nexa">
<meta property="og:url" content="https://mdnexa.online/ar/products/@@slug@@/">
<meta property="og:title" content="@@ogtitle@@">
<meta property="og:description" content="@@desc@@">
<meta property="og:image" content="https://mdnexa.online/assets/covers/@@cover@@">
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="720">
<meta property="og:image:alt" content="@@alt@@">
<meta property="og:locale" content="ar_AR">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="https://mdnexa.online/assets/covers/@@cover@@">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css">
<link rel="manifest" href="/site.webmanifest">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/icon-32.png">
<link rel="apple-touch-icon" sizes="180x180" href="/assets/apple-touch-icon.png">
<style>body{font-family:'Cairo',-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif}.display,h1,h2,h3,h4{font-family:'Cairo',sans-serif}</style>
<script type="application/ld+json">@@ld@@</script>
<script src="/assets/track.js" defer></script></head>
<body>
<header class="site"><div class="wrap bar"><a class="brand" href="/ar/"><img src="/assets/logo.svg" alt="MD Nexa logo" decoding="async" loading="eager" width="34" height="34">MD NEXA</a><nav class="main" aria-label="أقسام الموقع"><a href="/ar/products/">المنتجات</a><a href="/play/">الألعاب أونلاين</a><a href="/ar/store/">المتجر</a><a href="/company/">الاستوديو</a><a href="/support/">الدعم</a><a href="/products/@@slug@@/" hreflang="en" lang="en">English</a></nav></div></header>
"""

AR_FOOT = """<footer class="site"><div class="wrap"><div class="cols">
<div><h4>الاستوديو</h4><a href="/company/">عن الاستوديو</a><a href="/brand/">الهوية</a><a href="/support/">الدعم</a><a href="/ar/privacy/">الخصوصية</a></div>
<div><h4>المنتجات</h4><a href="/ar/products/">كل المنتجات</a><a href="/ar/products/level-liar/">Level Liar</a><a href="/ar/products/tiny-planet/">Tiny Planet</a><a href="/ar/products/echo-survivors/">ECHO: Survivors</a><a href="/ar/products/echo-cosmos/">ECHO: Cosmos</a></div>
<div><h4>المتجر</h4><a href="/ar/store/">المتجر</a><a href="/ar/store/#own-games">الألعاب الجديدة</a><a href="/play/">العب مجاناً في المتصفح</a><a href="/ar/products/arcade-bundle/">حزمة Arcade — ١٩$</a></div>
<div><h4>في مكان آخر</h4><a href="https://play.google.com/store/apps/developer?id=MD+Nexa">Google Play</a><a href="https://nexa1.gumroad.com?utm_source=mdnexa&utm_medium=product&utm_campaign=storefront&utm_content=@@slug@@">Gumroad</a><a href="https://mdnexa.itch.io">itch.io</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.instagram.com/mdnexa.studio/">Instagram</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.facebook.com/p/MD-Nexa-61596090351733">Facebook</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.youtube.com/@mdnexa.studio">YouTube</a> <a rel="me" style="margin:0 14px 0 0" href="https://mastodon.social/@mdnexa">Mastodon</a><a href="/products/@@slug@@/" hreflang="en" lang="en">English</a></div>
</div><div class="social"><span style="margin:0 14px 0 0">Follow</span> <a rel="me" style="margin:0 14px 0 0" href="https://bsky.app/profile/mdnexa.bsky.social">Bluesky</a> <a rel="me" style="margin:0 14px 0 0" href="https://x.com/mdnexastudio">X</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.linkedin.com/in/md-nexa-a30631453/">LinkedIn</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.reddit.com/user/MD_NEXA/">Reddit</a> <a rel="me" style="margin:0 14px 0 0" href="https://mdnexa.hashnode.dev/">Hashnode</a> <a rel="me" style="margin:0 14px 0 0" href="https://mdnexa.itch.io/">itch.io</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.instagram.com/mdnexa.studio/">Instagram</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.facebook.com/p/MD-Nexa-61596090351733">Facebook</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.youtube.com/@mdnexa.studio">YouTube</a> <a rel="me" style="margin:0 14px 0 0" href="https://mastodon.social/@mdnexa">Mastodon</a></div>
<div class="bottom"><span>© 2026 MD Nexa — استوديو برمجيات مستقل.</span><span>أندرويد اليوم، وليس أندرويد للأبد.</span></div></div></footer>
</body>
</html>
"""


def esc(s):
    return html.escape(s, quote=True)


def fill(tpl, **kw):
    out = tpl
    for k, v in kw.items():
        out = out.replace("@@" + k + "@@", str(v))
    return out


def ld_for(name, desc, slug, cover, price):
    return json.dumps([
        {"@context": "https://schema.org", "@type": "Product", "name": name, "description": desc,
         "image": [f"https://mdnexa.online/assets/covers/{cover}"], "sku": "md-nexa-" + slug,
         "brand": {"@type": "Brand", "name": "MD Nexa"},
         "offers": {"@type": "Offer", "url": f"https://nexa1.gumroad.com/l/{slug}", "priceCurrency": "USD",
                    "price": f"{price}.00", "availability": "https://schema.org/InStock",
                    "seller": {"@type": "Organization", "name": "MD Nexa"}}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "MD Nexa", "item": "https://mdnexa.online/"},
            {"@type": "ListItem", "position": 2, "name": "المتجر", "item": "https://mdnexa.online/ar/store/"},
            {"@type": "ListItem", "position": 3, "name": name, "item": f"https://mdnexa.online/ar/products/{slug}/"}]}],
        ensure_ascii=False)


def game_page(g):
    slug = g["slug"]
    buy = BUY.format(slug=slug)
    specs = "\n".join(f"<li><b>{t}</b><span>{d}</span></li>" for t, d in g["specs"])
    other = ('<a class="link" href="/ar/products/arcade-bundle/">MD Nexa Arcade Bundle — ١٩$</a>'
             if slug != "echo-cosmos" else
             '<a class="link" href="/ar/products/echo-universe-bundle/">ECHO Universe Bundle — ٢٤$</a>')
    body = f"""<main>
<section class="blk"><div class="wrap">
<h1 class="display">{esc(g['name'])}</h1>
<p class="lead">{esc(g['lead'])}</p>
<div class="cta"><a class="btn" href="/play/{slug}/">جرّبها مجاناً أولاً</a>
<a class="btn ghost" href="{buy}">الشراء على Gumroad — ${g['price']}</a></div>
<figure class="pcover"><img src="/assets/covers/{g['cover']}" width="1280" height="720" alt="{esc(g['alt'])}" loading="eager" decoding="async"></figure>
</div></section>
<section class="blk alt"><div class="wrap">
<h2 class="sec">ماذا يمنحك ${g['price']}</h2>
<ol class="specs">
{specs}
</ol>
</div></section>
<section class="blk"><div class="wrap">
<h2 class="sec">جرّبها ثم قرّر</h2>
<p class="sec">اللعبة كاملة مجاناً في متصفحك — بلا تثبيت وبلا حساب: <a class="link" href="/play/{slug}/">العب {esc(g['name'])}</a>.
إن أردت الملف لتعدّله وتعيد تسميته وتنشره، فملف ZIP على Gumroad فيه <code>index.html</code> وREADME والترخيص التجاري.
والحزمة مع الألعاب الجديدة الأخرى أرخص من لعبتين منفردتين: {other}.</p>
<div class="cta"><a class="btn" href="{buy}">الشراء على Gumroad — ${g['price']}</a>
<a class="btn ghost" href="/ar/store/#own-games">في المتجر</a></div>
<p class="fineprint">الدفع على Gumroad، واسترجاع خلال ٣٠ يوماً: ردّ على الإيصال وتبقى الملفات لك. الأسئلة: <a class="link" href="mailto:mdnexa9@gmail.com">mdnexa9@gmail.com</a>.</p>
</div></section>
</main>
"""
    head = fill(AR_HEAD, title=esc(f"{g['name']} — ${g['price']} — MD Nexa"), desc=esc(g["desc"]),
                slug=slug, ogtitle=esc(f"{g['name']} — ${g['price']}"), cover=g["cover"],
                alt=esc(g["alt"]), ld=ld_for(g["name"], g["desc"], slug, g["cover"], g["price"]))
    return head + body + fill(AR_FOOT, slug=slug)


def bundle_page(b):
    slug = b["slug"]
    buy = BUY.format(slug=slug)
    items = "\n".join(
        f'<li><b>{esc(name)}</b><span>{esc(txt)} <a class="link" href="{href}">جرّبها مجاناً ←</a></span></li>'
        for name, txt, href in b["items"])
    try_links = " &nbsp;·&nbsp; ".join(
        f'<a class="link" href="{href}">{esc(name.split(" —")[0])}</a>' for name, _, href in b["items"])
    body = f"""<main>
<section class="blk"><div class="wrap">
<h1 class="display">{esc(b['name'])}</h1>
<p class="lead">{esc(b['lead'])}</p>
<div class="cta"><a class="btn" href="/play/">جرّبها مجاناً أولاً</a>
<a class="btn ghost" href="{buy}">اشترِ الحزمة — ${b['price']}</a></div>
<figure class="pcover"><img src="/assets/covers/{b['cover']}" width="1280" height="720" alt="{esc(b['alt'])}" loading="eager" decoding="async"></figure>
</div></section>
<section class="blk alt"><div class="wrap">
<h2 class="sec">ماذا يمنحك ${b['price']}</h2>
<ol class="specs">
{items}
<li><b>كل الملفات في مكتبة واحدة</b><span>كل لعبة تصل كملف ZIP خاص بها في مكتبتك على Gumroad، فيه <code>index.html</code> وREADME وترخيص تجاري. شراؤها فرادى: ${b['was']}. هذه الحزمة: ${b['price']}.</span></li>
<li><b>الترخيص التجاري</b><span>ضمّن كل لعبة داخل عدد غير محدود من تطبيقاتك ومواقعك، مجاناً أو بمقابل، بإعلانات أو بلا إعلانات، وعدّلها وأعد تسميتها. لا إعادة بيع ملفات اللعبة كقوالب.</span></li>
</ol>
</div></section>
<section class="blk"><div class="wrap">
<h2 class="sec">جرّبها مجاناً في المتصفح</h2>
<p class="sec">{try_links}</p>
<div class="cta"><a class="btn" href="{buy}">اشترِ الحزمة — ${b['price']}</a>
<a class="btn ghost" href="/ar/store/#own-games">في المتجر</a></div>
<p class="fineprint">الدفع على Gumroad، واسترجاع خلال ٣٠ يوماً: ردّ على الإيصال وتبقى الملفات لك. الأسئلة: <a class="link" href="mailto:mdnexa9@gmail.com">mdnexa9@gmail.com</a>.</p>
</div></section>
</main>
"""
    head = fill(AR_HEAD, title=esc(f"{b['name']} — ${b['price']} — MD Nexa"), desc=esc(b["desc"]),
                slug=slug, ogtitle=esc(f"{b['name']} — ${b['price']}"), cover=b["cover"],
                alt=esc(b["alt"]), ld=ld_for(b["name"], b["desc"], slug, b["cover"], b["price"]))
    return head + body + fill(AR_FOOT, slug=slug)


def ar_cards():
    rows = []
    keys = {
        "level-liar": "level liar فخاخ منصات ١٠٠ غرفة كود مصدر لعبة html5 gumroad",
        "tiny-planet": "tiny planet جري ثلاثي الأبعاد webgl كوكب كود مصدر لعبة gumroad",
        "echo-survivors": "echo survivors ساحة نجاة نيون كود مصدر لعبة html5 gumroad",
        "echo-cosmos": "echo cosmos دمج كواكب مرطبان كود مصدر لعبة html5 gumroad",
    }
    for g in GAMES:
        slug = g["slug"]
        rows.append(
            f'<a class="pitem" data-t="kit" data-name="{keys[slug]}" href="/ar/products/{slug}/">\n'
            f'<div class="thumb"><img src="/assets/covers/{g["cover"]}" alt="{esc(g["name"])}" loading="lazy" decoding="async" width="1280" height="720"></div>\n'
            f'<div class="body"><p class="meta">مصدر لعبة · Gumroad</p><h3>{esc(g["name"])} — ملف HTML واحد</h3>'
            f'<p>{esc(g["blurb"])}</p><p class="price">${g["price"]} <em>دفعة واحدة · ترخيص تجاري</em></p></div>\n</a>')
    for b in BUNDLES:
        slug = b["slug"]
        rows.append(
            f'<a class="pitem" data-t="kit" data-name="{slug} حزمة ألعاب كود مصدر gumroad" href="/ar/products/{slug}/">\n'
            f'<div class="thumb"><img src="/assets/covers/{b["cover"]}" alt="{esc(b["name"])}" loading="lazy" decoding="async" width="1280" height="720"></div>\n'
            f'<div class="body"><p class="meta">حزمة · Gumroad</p><h3>{esc(b["name"])}</h3>'
            f'<p>{esc(b["blurb"])}</p><p class="price">${b["price"]} <em>دفعة واحدة · توفّر ${b["save"]}</em></p></div>\n</a>')
    return "<!-- arcade-new-ar:start -->\n" + "\n".join(rows) + "\n<!-- arcade-new-ar:end -->\n"


def replace_block(text, start, end, block):
    pat = re.compile(re.escape(start) + r".*?" + re.escape(end) + r"\n?", re.S)
    if pat.search(text):
        return pat.sub(lambda m: block, text, count=1)
    return text.replace(end, block + end, 1) if end in text else text


def main():
    slugs = [x["slug"] for x in GAMES + BUNDLES]
    for g in GAMES:
        d = ROOT / "ar" / "products" / g["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(game_page(g), encoding="utf-8")
    for b in BUNDLES:
        d = ROOT / "ar" / "products" / b["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(bundle_page(b), encoding="utf-8")

    # English pages: add Arabic alternate links
    for slug in slugs:
        p = ROOT / "products" / slug / "index.html"
        t = p.read_text(encoding="utf-8")
        if f'hreflang="ar" href="https://mdnexa.online/ar/products/{slug}/"' not in t:
            canon = f'<link rel="canonical" href="https://mdnexa.online/products/{slug}/">\n'
            assert canon in t, slug
            t = t.replace(canon, canon +
                          f'<link rel="alternate" hreflang="ar" href="https://mdnexa.online/ar/products/{slug}/">\n'
                          f'<link rel="alternate" hreflang="x-default" href="https://mdnexa.online/products/{slug}/">\n', 1)
            p.write_text(t, encoding="utf-8")

    # Arabic products index: cards + counts
    ip = ROOT / "ar" / "products" / "index.html"
    t = ip.read_text(encoding="utf-8")
    anchor = '<div class="pgrid" id="grid">\n'
    assert anchor in t
    if "<!-- arcade-new-ar:start -->" not in t:
        # the grid was closed too early, before the last five items; move the
        # close to just before the empty-state note so every card is filtered
        stray = '</div>\n<a class="pitem" data-t="kit" data-name="nexa dodge'
        assert stray in t
        t = t.replace(stray, '<a class="pitem" data-t="kit" data-name="nexa dodge', 1)
        t = t.replace('<p class="empty-state"', '</div>\n<p class="empty-state"', 1)
    if "<!-- arcade-new-ar:start -->" in t:
        t = replace_block(t, "<!-- arcade-new-ar:start -->", "<!-- arcade-new-ar:end -->", ar_cards())
    else:
        t = t.replace(anchor, anchor + ar_cards(), 1)
    t = t.replace("<span>١٧ منتجاً</span>", "<span>٢٥ منتجاً</span>")
    t = t.replace(">الكل ١٧</button>", ">الكل ٢٥</button>")
    t = t.replace("أربعة تطبيقات وألعاب مجانية على Google Play، ولعبتان تلعبانها في المتصفح بلا تنزيل، وخمسة منتجات كود مصدر وتدقيق مجاني على Gumroad، والتدقيق نفسه على itch.io. رشّح بالنوع أو ابحث بالاسم.",
                  "أربعة تطبيقات وألعاب مجانية على Google Play، وألعاب في المتصفح، وأربع ألعاب جديدة وحزمتان على Gumroad، ومنتجات كود مصدر وتدقيق مجاني. رشّح بالنوع أو ابحث بالاسم.")
    t = t.replace("أربعة تطبيقات مجانية، و++100 لعبة في المتصفح، وأربعة منتجات كود، وتدقيق مجاني — في صفحة واحدة.",
                  "أربعة تطبيقات مجانية، وألعاب في المتصفح، وأربع ألعاب جديدة وحزمتان، ومنتجات كود وتدقيق مجاني — في صفحة واحدة.")
    t = t.replace("أربعة تطبيقات وألعاب مجانية على Google Play، و++100 لعبة في المتصفح، وخمسة منتجات كود مصدر وحزمة كتابة وتدقيق مجاني على Gumroad، والتدقيق نفسه على itch.io. صفحة واحدة بلا مفاجآت في أسفلها — رشّح بالنوع أو ابحث بالاسم.",
                  "أربعة تطبيقات وألعاب مجانية على Google Play، وألعاب في المتصفح، وأربع ألعاب جديدة وحزمتان على Gumroad، ومنتجات كود مصدر وتدقيق مجاني. صفحة واحدة بلا مفاجآت في أسفلها — رشّح بالنوع أو ابحث بالاسم.")
    ip.write_text(t, encoding="utf-8")

    # sitemap
    sm = ROOT / "sitemap.xml"
    x = sm.read_text(encoding="utf-8")
    entries = []
    for slug in slugs:
        loc = f"https://mdnexa.online/ar/products/{slug}/"
        if f"<loc>{loc}</loc>" in x:
            continue
        entries.append(f"""  <url>
    <loc>{loc}</loc>
    <lastmod>{TODAY}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.7</priority>
    <xhtml:link rel="alternate" hreflang="en" href="https://mdnexa.online/products/{slug}/"/>
    <xhtml:link rel="alternate" hreflang="ar" href="{loc}"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="https://mdnexa.online/products/{slug}/"/>
  </url>
""")
    if entries:
        anchor = "  <url>\n    <loc>https://mdnexa.online/ar/store/</loc>"
        assert anchor in x
        x = x.replace(anchor, "".join(entries) + anchor, 1)
        sm.write_text(x, encoding="utf-8")
    print("built", len(GAMES), "ar game pages,", len(BUNDLES), "ar bundle pages,", len(entries), "sitemap entries")


if __name__ == "__main__":
    main()
