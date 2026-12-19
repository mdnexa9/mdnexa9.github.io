#!/usr/bin/env python3
"""Build product pages and store/product cards for the new MD Nexa arcade games
and the two bundles (Level Liar, Tiny Planet, ECHO: Survivors, ECHO: Cosmos,
ECHO Universe Bundle, MD Nexa Arcade Bundle).

Idempotent: pages are rewritten in full; blocks inside store/index.html,
products/index.html and sitemap.xml are replaced between markers.
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODAY = "2026-12-18"
BUY = ("https://nexa1.gumroad.com/l/{slug}?wanted=true&amp;utm_source=mdnexa"
       "&amp;utm_medium=product&amp;utm_campaign={slug}&amp;utm_content={slug}&amp;code=LAUNCH20")

GAMES = [
    dict(slug="level-liar", name="Level Liar", price=7, kb="120 KB", cover="level-liar.jpg",
         desc="Level Liar is a 100-room trap platformer in one HTML file, about 120 KB, plain HTML, CSS and JavaScript with no engine. Commercial licence for $7. Play it free first.",
         lead="One trap platformer, 100 rooms, no engine: $7 with the source.",
         blurb="100 trap rooms in one HTML file, about 120 KB, plain JavaScript with no engine. Commercial licence.",
         og_alt="Level Liar cover: a small dark character beside a glowing door over a collapsing floor",
         specs=[("One file", "<code>index.html</code>, about 120 KB. No build step, no npm, no engine, no CDN, no network calls: it runs from a folder, offline, on desktop and on a phone."),
                ("The same build as this site", "Not a demo: this is the game in <a class=\"link\" href=\"/play/level-liar/\">/play/level-liar/</a>, all 100 rooms."),
                ("A README that shows the knobs", "The <code>LEVELS</code> array where every room is written, the colours in <code>:root</code>, and the controls for keyboard and touch."),
                ("The commercial licence", "Ship it inside unlimited apps of your own, charge for them, ads or not, modify it and rebrand it. Not resale of the game as a template.")]),
    dict(slug="tiny-planet", name="Tiny Planet", price=7, kb="21 KB", cover="tiny-planet.jpg",
         desc="Tiny Planet is a 3D endless runner on a small planet, one WebGL HTML file of about 21 KB with no engine. Commercial licence for $7. Play it free first.",
         lead="A 3D runner on a small planet, one WebGL file: $7 with the source.",
         blurb="A 3D endless runner on a small planet, about 21 KB of WebGL and plain JavaScript. Commercial licence.",
         og_alt="Tiny Planet cover: a runner on a small blue planet with crystals ahead",
         specs=[("One file", "<code>index.html</code>, about 21 KB. WebGL and the browser audio engine, no build step, no npm, no CDN, no network calls: it runs offline on desktop and on a phone."),
                ("The same build as this site", "Not a demo: this is the game in <a class=\"link\" href=\"/play/tiny-planet/\">/play/tiny-planet/</a>."),
                ("A README that shows the knobs", "Speed, jump height, obstacle spacing and the palette for each world sit in one constants block."),
                ("The commercial licence", "Ship it inside unlimited apps of your own, charge for them, ads or not, modify it and rebrand it. Not resale of the game as a template.")]),
    dict(slug="echo-survivors", name="ECHO: Survivors", price=7, kb="33 KB", cover="echo-survivors.jpg",
         desc="ECHO: Survivors is a neon survival arena in one HTML file, about 33 KB of canvas JavaScript with no engine. Commercial licence for $7. Play it free first.",
         lead="A neon survival arena, auto-fire ship, one canvas file: $7 with the source.",
         blurb="A neon survival arena in one HTML file, about 33 KB of canvas JavaScript, with sound from the browser. Commercial licence.",
         og_alt="ECHO: Survivors cover: a neon ship firing at a swarm of glowing enemies",
         specs=[("One file", "<code>index.html</code>, about 33 KB. 2D canvas and the browser audio engine, no build step, no npm, no CDN, no network calls: it runs offline on desktop and on a phone."),
                ("The same build as this site", "Not a demo: this is the game in <a class=\"link\" href=\"/play/echo-survivors/\">/play/echo-survivors/</a>."),
                ("A README that shows the knobs", "The balance block, the upgrade shop, and the share text you can point at your own site."),
                ("The commercial licence", "Ship it inside unlimited apps of your own, charge for them, ads or not, modify it and rebrand it. Not resale of the game as a template.")]),
    dict(slug="echo-cosmos", name="ECHO: Cosmos", price=9, kb="410 KB", cover="echo-cosmos.jpg",
         desc="ECHO: Cosmos is a planet merge puzzle in a glass jar, one HTML file of about 410 KB with no engine. Commercial licence for $9. Play it free first.",
         lead="A planet merge puzzle in a glass jar, one canvas file: $9 with the source.",
         blurb="A planet merge puzzle in a glass jar, about 410 KB of canvas JavaScript with layered sound. Commercial licence.",
         og_alt="ECHO: Cosmos cover: planets and a sun inside a glass jar",
         specs=[("One file", "<code>index.html</code>, about 410 KB. 2D canvas and layered synthesized sound, no build step, no npm, no CDN, no network calls: it runs offline on desktop and on a phone."),
                ("The same build as this site", "Not a demo: this is the game in <a class=\"link\" href=\"/play/echo-cosmos/\">/play/echo-cosmos/</a>."),
                ("A README that shows the knobs", "The eleven planets with their sizes and points, the themes, and the share text you can point at your own site."),
                ("The commercial licence", "Ship it inside unlimited apps of your own, charge for them, ads or not, modify it and rebrand it. Not resale of the game as a template.")]),
]

BUNDLES = [
    dict(slug="echo-universe-bundle", name="ECHO Universe Bundle", price=24, was=35, cover="echo-universe-bundle.jpg",
         desc="Three ECHO games in one bundle: ECHO, ECHO: Survivors and ECHO: Cosmos, each a single HTML file with a commercial licence. $24 instead of $35. Try all three free.",
         lead="Three ECHO games, source included, for $24 instead of $35.",
         blurb="ECHO, ECHO: Survivors and ECHO: Cosmos in one bundle. Three ZIP files, commercial licence, $24 instead of $35.",
         og_alt="ECHO Universe Bundle cover: ECHO: Cosmos and ECHO: Survivors tiles",
         items=[("ECHO — 3D sonar horror game", "$19 on its own. First-person horror in the dark: you see only what your sonar ping shows you. One HTML file, about 1.5 MB, Three.js inside.", "/play/echo/"),
                ("ECHO: Survivors", "$7 on its own. A neon survival arena: drag to move, the ship fires on its own, pulse the swarm back and spend gold on upgrades.", "/play/echo-survivors/"),
                ("ECHO: Cosmos", "$9 on its own. A planet merge puzzle in a glass jar, from stardust to the Sun, with a daily challenge.", "/play/echo-cosmos/")]),
    dict(slug="arcade-bundle", name="MD Nexa Arcade Bundle", price=19, was=30, cover="arcade-source-bundle.jpg",
         desc="Four new MD Nexa browser games in one bundle: Level Liar, Tiny Planet, ECHO: Survivors and ECHO: Cosmos. Four ZIP files with commercial licences, $19 instead of $30.",
         lead="Four new games, source included, for $19 instead of $30.",
         blurb="Level Liar, Tiny Planet, ECHO: Survivors and ECHO: Cosmos in one bundle. Four ZIP files, commercial licence, $19 instead of $30.",
         og_alt="MD Nexa Arcade Bundle cover: Level Liar, Tiny Planet, ECHO: Survivors and ECHO: Cosmos tiles",
         items=[("Level Liar", "$7 on its own. A 100-room trap platformer where the floor collapses, the exit slides away and the signs lie.", "/play/level-liar/"),
                ("Tiny Planet", "$7 on its own. A 3D endless runner on a small planet: jump ridges and spikes, collect crystals, charge a shield.", "/play/tiny-planet/"),
                ("ECHO: Survivors", "$7 on its own. A neon survival arena with an auto-fire ship, a sonar pulse and an upgrade shop.", "/play/echo-survivors/"),
                ("ECHO: Cosmos", "$9 on its own. A planet merge puzzle in a glass jar, from stardust to the Sun, with a daily challenge.", "/play/echo-cosmos/")]),
]



HEAD = """<!doctype html><html lang="en"><head><meta charset="utf-8"><!-- Google tag (gtag.js) --><script async src="https://www.googletagmanager.com/gtm.js?id=GTM-T6RJDZLR"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());</script><meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@title@@</title>
<meta name="description" content="@@desc@@">
<link rel="canonical" href="https://mdnexa.online/products/@@slug@@/">
<meta name="theme-color" content="#05060c">
<meta property="og:type" content="product">
<meta property="og:site_name" content="MD Nexa">
<meta property="og:url" content="https://mdnexa.online/products/@@slug@@/">
<meta property="og:title" content="@@ogtitle@@">
<meta property="og:description" content="@@desc@@">
<meta property="og:image" content="https://mdnexa.online/assets/covers/@@cover@@">
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="720">
<meta property="og:image:alt" content="@@alt@@">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="https://mdnexa.online/assets/covers/@@cover@@">
<meta name="twitter:image:alt" content="@@alt@@">
<link rel="stylesheet" href="/assets/site.css">
<link rel="manifest" href="/site.webmanifest">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/icon-32.png">
<link rel="apple-touch-icon" sizes="180x180" href="/assets/apple-touch-icon.png">
<script type="application/ld+json">@@ld_article@@</script>
<script src="/assets/track.js" defer></script>
<script type="application/ld+json">@@ld_product@@</script>
</head><body>
<header class="site"><div class="wrap bar"><a class="brand" href="/"><img src="/assets/logo.svg" alt="MD Nexa logo" decoding="async" loading="eager" width="34" height="34">MD NEXA</a><nav class="main" aria-label="Main"><a href="/products/">Products</a><a href="/play/">Browser games</a><a href="/store/">Store</a><a href="/studio/">Studio</a><a href="/contact/">Contact</a><a href="/ar/products/" hreflang="ar" lang="ar">العربية</a></nav></div></header>
"""

FOOT = """</main>

<footer class="site"><div class="wrap"><div class="cols">
<div><h4>Studio</h4><a href="/studio/">About</a><a href="/brand/">Brand</a><a href="/contact/">Contact</a><a href="/privacy/">Privacy</a></div>
<div><h4>Products</h4><a href="/products/">All products</a><a href="/products/level-liar/">Level Liar</a><a href="/products/tiny-planet/">Tiny Planet</a><a href="/products/echo-survivors/">ECHO: Survivors</a><a href="/products/echo-cosmos/">ECHO: Cosmos</a></div>
<div><h4>Store</h4><a href="/store/">Store</a><a href="/store/#own-games">New arcade games</a><a href="/play/">Play free in the browser</a><a href="/where/">Where to find us</a></div>
<div><h4>Elsewhere</h4><a href="https://play.google.com/store/apps/developer?id=MD+Nexa">Google Play</a><a href="https://nexa1.gumroad.com?utm_source=mdnexa&utm_medium=product&utm_campaign=storefront&utm_content=@@slug@@">Gumroad</a><a href="https://mdnexa.itch.io">itch.io</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.instagram.com/mdnexa.studio/">Instagram</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.facebook.com/p/MD-Nexa-61596090351733">Facebook</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.youtube.com/@mdnexa.studio">YouTube</a> <a rel="me" style="margin:0 14px 0 0" href="https://mastodon.social/@mdnexa">Mastodon</a><a href="/ar/products/" hreflang="ar" lang="ar">العربية</a></div>
</div><div class="social"><span style="margin:0 14px 0 0">Follow</span> <a rel="me" style="margin:0 14px 0 0" href="https://bsky.app/profile/mdnexa.bsky.social">Bluesky</a> <a rel="me" style="margin:0 14px 0 0" href="https://x.com/mdnexastudio">X</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.linkedin.com/in/md-nexa-a30631453/">LinkedIn</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.reddit.com/user/MD_NEXA/">Reddit</a> <a rel="me" style="margin:0 14px 0 0" href="https://mdnexa.hashnode.dev/">Hashnode</a> <a rel="me" style="margin:0 14px 0 0" href="https://mdnexa.itch.io/">itch.io</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.instagram.com/mdnexa.studio/">Instagram</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.facebook.com/p/MD-Nexa-61596090351733">Facebook</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.youtube.com/@mdnexa.studio">YouTube</a> <a rel="me" style="margin:0 14px 0 0" href="https://mastodon.social/@mdnexa">Mastodon</a></div>
<div class="bottom"><span>© 2026 MD Nexa — independent software studio.</span><span>Free on Google Play · kits on Gumroad · games in the browser.</span></div></div></footer>
</body></html>
"""

def fill(tpl, **kw):
    out = tpl
    for k, v in kw.items():
        out = out.replace("@@" + k + "@@", str(v))
    return out


def esc(s):
    return html.escape(s, quote=True)


def game_page(g):
    title = f"{esc(g['name'])} — ${g['price']} — MD Nexa"
    ogtitle = f"{esc(g['name'])} — ${g['price']}"
    slug = g["slug"]
    buy = BUY.format(slug=slug)
    cover = g["cover"]
    article = {
        "@context": "https://schema.org", "@type": "Article", "headline": f"{g['name']} — ${g['price']}",
        "description": g["desc"], "datePublished": TODAY, "dateModified": TODAY, "inLanguage": "en",
        "author": {"@type": "Organization", "name": "MD Nexa", "url": "https://mdnexa.online/"},
        "publisher": {"@type": "Organization", "name": "MD Nexa", "logo": {"@type": "ImageObject", "url": "https://mdnexa.online/assets/icon-512.png"}},
        "mainEntityOfPage": {"@type": "WebPage", "@id": f"https://mdnexa.online/products/{slug}/"},
        "image": f"https://mdnexa.online/assets/covers/{cover}",
    }
    import json
    ld_article = json.dumps([
        article,
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "MD Nexa", "item": "https://mdnexa.online/"},
            {"@type": "ListItem", "position": 2, "name": "Store", "item": "https://mdnexa.online/store/"},
            {"@type": "ListItem", "position": 3, "name": g["name"], "item": f"https://mdnexa.online/products/{slug}/"}]}])
    ld_product = json.dumps({
        "@context": "https://schema.org", "@type": "Product", "name": g["name"], "description": g["desc"],
        "image": [f"https://mdnexa.online/assets/covers/{cover}"], "sku": "md-nexa-" + slug,
        "brand": {"@type": "Brand", "name": "MD Nexa"},
        "offers": {"@type": "Offer", "url": f"https://nexa1.gumroad.com/l/{slug}", "priceCurrency": "USD",
                   "price": f"{g['price']}.00", "availability": "https://schema.org/InStock",
                   "seller": {"@type": "Organization", "name": "MD Nexa"}}})
    specs = "\n".join(f"<li><b>{t}</b><span>{d}</span></li>" for t, d in g["specs"])
    other_bundle = '<a class="link" href="/products/arcade-bundle/">MD Nexa Arcade Bundle — $19</a>' if slug != "echo-cosmos" else '<a class="link" href="/products/echo-universe-bundle/">ECHO Universe Bundle — $24</a>'
    body = f"""<main>
<section class="blk"><div class="wrap phead">
<div class="pbody"><h1 class="display">{esc(g['name'])}</h1>
<p class="lead">{esc(g['lead'])}</p>
<div class="cta"><a class="btn" href="/play/{slug}/">Play it free first</a>
<a class="btn ghost" href="{buy}">Buy on Gumroad — ${g['price']}</a></div></div>
<figure class="pcover"><img src="/assets/covers/{cover}" width="1280" height="720" alt="{esc(g['og_alt'])}" loading="eager" decoding="async"></figure>
</div></section>
<section class="blk alt"><div class="wrap">
<h2 class="sec">What ${g['price']} gets you</h2>
<ol class="specs">
{specs}
</ol>
</div></section>
<section class="blk"><div class="wrap">
<h2 class="sec">Try it, then decide</h2>
<p class="sec">The whole game is free in your browser — no install and no account: <a class="link" href="/play/{slug}/">play {esc(g['name'])}</a>.
If you want the file to change, rebrand and ship, the Gumroad ZIP has <code>index.html</code>, a README and the commercial licence.
A bundle with the other new games is cheaper than two singles: {other_bundle}.</p>
<div class="cta"><a class="btn" href="{buy}">Buy on Gumroad — ${g['price']}</a>
<a class="btn ghost" href="/store/#own-games">In the store</a></div>
<p class="fineprint">Gumroad checkout, 30-day refund: reply to the receipt and the files are yours. Questions: <a class="link" href="mailto:mdnexa9@gmail.com">mdnexa9@gmail.com</a>.</p>
</div></section>
"""
    out = fill(HEAD, title=title, desc=esc(g["desc"]), slug=slug, ogtitle=esc(ogtitle), cover=cover,
               alt=esc(g["og_alt"]), ld_article=ld_article, ld_product=ld_product)
    return out + body + fill(FOOT, slug=slug)


def bundle_page(b):
    import json
    slug = b["slug"]
    title = f"{esc(b['name'])} — ${b['price']} — MD Nexa"
    ogtitle = f"{esc(b['name'])} — ${b['price']}"
    buy = BUY.format(slug=slug)
    cover = b["cover"]
    article = {
        "@context": "https://schema.org", "@type": "Article", "headline": f"{b['name']} — ${b['price']}",
        "description": b["desc"], "datePublished": TODAY, "dateModified": TODAY, "inLanguage": "en",
        "author": {"@type": "Organization", "name": "MD Nexa", "url": "https://mdnexa.online/"},
        "publisher": {"@type": "Organization", "name": "MD Nexa", "logo": {"@type": "ImageObject", "url": "https://mdnexa.online/assets/icon-512.png"}},
        "mainEntityOfPage": {"@type": "WebPage", "@id": f"https://mdnexa.online/products/{slug}/"},
        "image": f"https://mdnexa.online/assets/covers/{cover}",
    }
    ld_article = json.dumps([
        article,
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "MD Nexa", "item": "https://mdnexa.online/"},
            {"@type": "ListItem", "position": 2, "name": "Store", "item": "https://mdnexa.online/store/"},
            {"@type": "ListItem", "position": 3, "name": b["name"], "item": f"https://mdnexa.online/products/{slug}/"}]}])
    ld_product = json.dumps({
        "@context": "https://schema.org", "@type": "Product", "name": b["name"], "description": b["desc"],
        "image": [f"https://mdnexa.online/assets/covers/{cover}"], "sku": "md-nexa-" + slug,
        "brand": {"@type": "Brand", "name": "MD Nexa"},
        "offers": {"@type": "Offer", "url": f"https://nexa1.gumroad.com/l/{slug}", "priceCurrency": "USD",
                   "price": f"{b['price']}.00", "availability": "https://schema.org/InStock",
                   "seller": {"@type": "Organization", "name": "MD Nexa"}}})
    items = "\n".join(
        f'<li><b>{esc(name)}</b><span>{esc(txt)} <a class="link" href="{href}">Play it free &rarr;</a></span></li>'
        for name, txt, href in b["items"])
    try_links = " &nbsp;·&nbsp; ".join(f'<a class="link" href="{href}">{esc(name.split(" —")[0])}</a>' for name, _, href in b["items"])
    body = f"""<main>
<section class="blk"><div class="wrap phead">
<div class="pbody"><h1 class="display">{esc(b['name'])}</h1>
<p class="lead">{esc(b['lead'])}</p>
<div class="cta"><a class="btn" href="/play/">Play them free first</a>
<a class="btn ghost" href="{buy}">Buy the bundle — ${b['price']}</a></div></div>
<figure class="pcover"><img src="/assets/covers/{cover}" width="1280" height="720" alt="{esc(b['og_alt'])}" loading="eager" decoding="async"></figure>
</div></section>
<section class="blk alt"><div class="wrap">
<h2 class="sec">What ${b['price']} gets you</h2>
<ol class="specs">
{items}
<li><b>Every file, one library</b><span>Each game arrives as its own ZIP in your Gumroad library, with <code>index.html</code>, a README and a commercial licence. Bought separately: ${b['was']}. This bundle: ${b['price']}.</span></li>
<li><b>The commercial licence</b><span>Ship each game inside unlimited apps and sites of your own, free or paid, with ads or not, modify and rebrand it. Not resale of the game files as templates.</span></li>
</ol>
</div></section>
<section class="blk"><div class="wrap">
<h2 class="sec">Play them free in the browser</h2>
<p class="sec">{try_links}</p>
<div class="cta"><a class="btn" href="{buy}">Buy the bundle — ${b['price']}</a>
<a class="btn ghost" href="/store/#own-games">In the store</a></div>
<p class="fineprint">Gumroad checkout, 30-day refund: reply to the receipt and the files are yours. Questions: <a class="link" href="mailto:mdnexa9@gmail.com">mdnexa9@gmail.com</a>.</p>
</div></section>
"""
    out = fill(HEAD, title=title, desc=esc(b["desc"]), slug=slug, ogtitle=esc(ogtitle), cover=cover,
               alt=esc(b["og_alt"]), ld_article=ld_article, ld_product=ld_product)
    return out + body + fill(FOOT, slug=slug)


def replace_block(text, start, end, block):
    pat = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
    if pat.search(text):
        return pat.sub(lambda m: block, text, count=1)
    return text.replace(end, block + end, 1) if end in text else text


def store_section():
    cards = []
    for g in GAMES:
        slug = g["slug"]
        buy = BUY.format(slug=slug)
        cards.append(
            f'<div class="card"><img src="/assets/covers/{g["cover"]}" width="1280" height="720" alt="{esc(g["name"])} cover" loading="lazy" decoding="async" '
            f'style="width:100%;height:auto;border-radius:12px;border:1px solid var(--line);display:block;margin:0 0 12px">'
            f'<span class="num">Game source · ${g["price"]}</span><h3><a href="/products/{slug}/">{esc(g["name"])}</a></h3>'
            f'<p>{esc(g["blurb"])}</p>'
            f'<p><a class="link" href="/play/{slug}/">Play free first &rarr;</a><br><a class="link" href="{buy}">Buy — ${g["price"]} &rarr;</a></p></div>')
    for b in BUNDLES:
        slug = b["slug"]
        buy = BUY.format(slug=slug)
        try_links = " · ".join(f'<a class="link" href="{href}">{esc(name.split(" —")[0])}</a>' for name, _, href in b["items"])
        cards.append(
            f'<div class="card"><img src="/assets/covers/{b["cover"]}" width="1280" height="720" alt="{esc(b["name"])} cover" loading="lazy" decoding="async" '
            f'style="width:100%;height:auto;border-radius:12px;border:1px solid var(--line);display:block;margin:0 0 12px">'
            f'<span class="num">Bundle · ${b["price"]} (was ${b["was"]})</span><h3><a href="/products/{slug}/">{esc(b["name"])}</a></h3>'
            f'<p>{esc(b["blurb"])}</p>'
            f'<p>{try_links}</p>'
            f'<p><a class="link" href="{buy}">Buy the bundle — ${b["price"]} &rarr;</a></p></div>')
    return ('<!-- arcade-new:start -->\n'
            '<section class="blk" id="own-games">\n<div class="wrap">\n'
            '<p class="eyebrow"><i></i>New &mdash; four games from our own arcade</p>\n'
            '<h2 class="sec">Play free. Buy the source if you want it.</h2>\n'
            '<p class="sec">Level Liar, Tiny Planet, ECHO: Survivors and ECHO: Cosmos came out of our own arcade this week. '
            'Every one is free in the browser &mdash; no install, no account &mdash; and every one is also a single HTML file '
            'with a README and a commercial licence for $7&ndash;$9. Two bundles cost less than buying the singles one by one.</p>\n'
            '<div class="grid3" style="margin-top:22px">\n' + "\n".join(cards) + '\n</div>\n'
            '<p class="fineprint" style="margin-top:14px">Every buy button opens Gumroad checkout with the 20% launch code '
            '<b>LAUNCH20</b> already applied. 30-day refund: reply to the receipt and you keep the files.</p>\n'
            '</div>\n</section>\n<!-- arcade-new:end -->\n\n')


def products_cards():
    rows = []
    g_names = {
        "level-liar": "level liar trap platformer 100 rooms html5 game source code javascript gumroad",
        "tiny-planet": "tiny planet 3d webgl endless runner browser game source code gumroad",
        "echo-survivors": "echo survivors neon survival arena html5 game source code gumroad",
        "echo-cosmos": "echo cosmos planet merge puzzle html5 game source code gumroad",
    }
    for g in GAMES:
        slug = g["slug"]
        rows.append(
            f'<a class="pitem" data-t="kit" data-name="{g_names[slug]}" href="/products/{slug}/">\n'
            f'<div class="thumb"><img src="/assets/covers/{g["cover"]}" alt="{esc(g["name"])}" loading="lazy" decoding="async" width="1280" height="720"></div>\n'
            f'<div class="body"><p class="meta">Game source · Gumroad</p><h3>{esc(g["name"])} — one HTML file</h3>'
            f'<p>{esc(g["blurb"])}</p><p class="price">${g["price"]} <em>one-time · commercial licence</em></p></div>\n</a>')
    for b in BUNDLES:
        slug = b["slug"]
        rows.append(
            f'<a class="pitem" data-t="kit" data-name="{slug} bundle arcade games source code gumroad" href="/products/{slug}/">\n'
            f'<div class="thumb"><img src="/assets/covers/{b["cover"]}" alt="{esc(b["name"])}" loading="lazy" decoding="async" width="1280" height="720"></div>\n'
            f'<div class="body"><p class="meta">Bundle · Gumroad</p><h3>{esc(b["name"])}</h3>'
            f'<p>{esc(b["blurb"])}</p><p class="price">${b["price"]} <em>one-time · saves ${b["was"] - b["price"]}</em></p></div>\n</a>')
    return "<!-- arcade-new:start -->\n" + "\n".join(rows) + "\n<!-- arcade-new:end -->\n"


def main():
    for g in GAMES:
        d = ROOT / "products" / g["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(game_page(g), encoding="utf-8")
    for b in BUNDLES:
        d = ROOT / "products" / b["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(bundle_page(b), encoding="utf-8")

    # store page: insert the new section before the arcade licence section
    sp = ROOT / "store" / "index.html"
    s = sp.read_text(encoding="utf-8")
    marker_old = '<section class="blk alt" id="arcade-licence">'
    block = store_section()
    if "<!-- arcade-new:start -->" in s:
        s = re.sub(r"<!-- arcade-new:start -->.*?<!-- arcade-new:end -->\n\n", lambda m: block, s, count=1, flags=re.S)
    else:
        assert marker_old in s, "arcade-licence section not found"
        s = s.replace(marker_old, block + marker_old, 1)
    # refresh the outdated "no bundle" note and the studio-game counts
    s = s.replace("The eight paid files together come to <b>$116.40</b> &mdash; $130 at list price. There is no bundle\n    and no cart here on purpose: buy the one that matches your week, ship it, and come back for the next one when\n    you have a reason. A $94 basket bought in one go is usually three files nobody opens.",
                  "The eight paid files together come to <b>$116.40</b> &mdash; $130 at list price. The two bundles above are the\nexception: ECHO Universe is $24 for $35 of games and the MD Nexa Arcade Bundle is $19 for $30 of games. Every other\nfile is sold on its own, so buy the one that matches your week and ship it.")
    s = s.replace("18 games, under your name.", "37 games, under your name.")
    s = s.replace("The arcade lists 117 games and 18 of them are ours:", "The arcade lists 70 games and 37 of them are ours:")
    s = s.replace("Those 18 are the ones we can license outright", "Those 37 are the ones we can license outright")
    s = s.replace("All 18 studio games, categories and search", "All 37 studio games, categories and search")
    s = s.replace("Arcade licence — the 18 studio games, white-label", "Arcade licence — the 37 studio games, white-label")
    sp.write_text(s, encoding="utf-8")

    # products index: new cards + counts
    pp = ROOT / "products" / "index.html"
    t = pp.read_text(encoding="utf-8")
    if "<!-- arcade-new:start -->" in t:
        t = re.sub(r"<!-- arcade-new:start -->.*?<!-- arcade-new:end -->\n", lambda m: products_cards(), t, count=1, flags=re.S)
    else:
        anchor = '<div class="pgrid" id="grid">\n'
        assert anchor in t
        t = t.replace(anchor, anchor + products_cards(), 1)
    t = t.replace("<span>18 products</span>", "<span>24 products</span>")
    t = t.replace(">All 18</button>", ">All 24</button>")
    t = t.replace("18 of them ours, four source products", "37 of them ours, four new game sources and two new bundles")
    t = t.replace("four free apps and games on Google Play, +100 browser games in the arcade, 18 of them ours",
                  "four free apps and games on Google Play, 70 browser games in the arcade, 37 of them ours")
    t = t.replace("Four free apps and games on Google Play, +100 browser games in the arcade, 18 of them ours",
                  "Four free apps and games on Google Play, 70 browser games in the arcade, 37 of them ours")
    pp.write_text(t, encoding="utf-8")

    # sitemap entries
    sm = ROOT / "sitemap.xml"
    x = sm.read_text(encoding="utf-8")
    known = set(re.findall(r"<loc>https://mdnexa\.online/products/([a-z0-9-]+)/</loc>", x))
    entries = []
    for item in GAMES + BUNDLES:
        slug = item["slug"]
        if slug in known:
            continue
        entries.append(f"""  <url>
    <loc>https://mdnexa.online/products/{slug}/</loc>
    <lastmod>{TODAY}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.8</priority>
    <xhtml:link rel="alternate" hreflang="en" href="https://mdnexa.online/products/{slug}/"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="https://mdnexa.online/products/{slug}/"/>
  </url>
""")
    if entries:
        x = x.replace("</urlset>", "".join(entries) + "</urlset>")
        sm.write_text(x, encoding="utf-8")
    print("built", len(GAMES), "game pages,", len(BUNDLES), "bundle pages,", len(entries), "new sitemap entries")


if __name__ == "__main__":
    main()
