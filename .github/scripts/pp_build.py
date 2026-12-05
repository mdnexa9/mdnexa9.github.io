#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the four product pages, /where/, the five catalogue covers, and patch
the catalogue, the store pages, the footers and the sitemap.

Run from the repo root:  python3 .github/scripts/pp_build.py
Idempotent: running it twice changes nothing the second time.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pp_content as C  # noqa: E402

TODAY = "2026-12-05"
FONT = "'-apple-system','Segoe UI',Roboto,'Helvetica Neue',Arial,sans-serif"
MONO = "ui-monospace,Menlo,Consolas,monospace"

HEAD = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{url}">
<link rel="alternate" hreflang="x-default" href="{url}">
<meta name="theme-color" content="#05060c">
<meta property="og:type" content="website">
<meta property="og:site_name" content="MD Nexa">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{ogtitle}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{image}">
<link rel="stylesheet" href="/assets/site.css">
<link rel="manifest" href="/site.webmanifest">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/icon-32.png">
<link rel="apple-touch-icon" sizes="180x180" href="/assets/apple-touch-icon.png">
<script type="application/ld+json">{schema}</script>
<script>(function(){{try{{var u="https://md-nexa-ndryar-preview.freebuff.site/api/hit",b=JSON.stringify({{p:location.pathname,r:document.referrer}});if(navigator.sendBeacon){{navigator.sendBeacon(u,new Blob([b]),{{type:"text/plain"}})}}else{{fetch(u,{{method:"POST",body:b,keepalive:true,headers:{{"content-type":"text/plain"}}}})}}}}catch(e){{}}}})();</script>
</head><body>
<header class="site"><div class="wrap bar"><a class="brand" href="/"><img src="/assets/logo.svg" alt="">MD NEXA</a><nav class="main"><a href="/products/" aria-current="page">Products</a><a href="/play/">Browser games</a><a href="/store/">Store</a><a href="/studio/">Studio</a><a href="/contact/">Contact</a><a href="/ar/products/" hreflang="ar" lang="ar">العربية</a></nav></div></header>
"""

FOOT = """<footer class="site"><div class="wrap"><div class="cols">
<div><h4>Studio</h4><a href="/studio/">About</a><a href="/brand/">Brand</a><a href="/contact/">Contact</a><a href="/privacy/">Privacy</a></div>
<div><h4>Products</h4><a href="/products/">All products</a><a href="/products/game-kit/">Game Kit</a><a href="/products/landing-kit/">Landing Kit</a><a href="/products/launch-copy-pack/">Launch Copy Pack</a><a href="/products/launch-audit/">Launch Audit</a></div>
<div><h4>Store</h4><a href="/store/">Store</a><a href="/play/launch-kit/">Play Launch Kit — $12</a><a href="/tools/app-assets/">App Asset Forge — free</a><a href="/where/">Where to find us</a></div>
<div><h4>Elsewhere</h4><a href="https://play.google.com/store/apps/developer?id=MD+Nexa">Google Play</a><a href="https://nexa1.gumroad.com">Gumroad</a><a href="https://mdnexa.itch.io">itch.io</a><a href="https://lowtimegames.com/games/neon-dodge/">Low Time Games</a><a href="https://antgames.ai/community/neon-dodge/">Ant Games</a><a href="/ar/products/" hreflang="ar" lang="ar">العربية</a></div>
</div><div class="bottom"><span>© 2026 MD Nexa — independent software studio.</span><span>Free on Google Play · kits on Gumroad · games in the browser.</span></div></div></footer>
</body></html>
"""

# Listings that went live after pp_content.py was written. Kept here so the
# /where/ page can be refreshed without touching the content module.
EXTRA_PLACES = [
    ("https://slowden.com/games/neon-dodge/", "Nexa Dodge on SlowDen",
     "Their page embeds the build hosted at mdnexa.online/play/dodge/ in a frame, so a play there is a play on our "
     "server, and the page links back to it."),
    ("https://gamehub.ignlab.net/g/neon-dodge", "Nexa Dodge on GameHub",
     "An indie-game listing that links to mdnexa.online/play/dodge/ and to the studio, so a visitor there can reach "
     "the game and the rest of the work."),
]

PLACE_NAMES = {
    "mdnexa.online": "mdnexa.online",
    "play.google.com": "MD Nexa on Google Play",
    "nexa1.gumroad.com": "The MD Nexa storefront",
    "mdnexa.itch.io": "MD Nexa on itch.io",
    "lowtimegames.com": "Nexa Dodge on Low Time Games",
    "antgames.ai": "Nexa Dodge on Ant Games",
    "slowden.com": "Nexa Dodge on SlowDen",
    "gamehub.ignlab.net": "Nexa Dodge on GameHub",
}

NUM_WORDS = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "Eight",
             9: "Nine", 10: "Ten", 11: "Eleven", 12: "Twelve"}


def places():
    out = list(C.PLACES) + EXTRA_PLACES
    return [(h, label, note, PLACE_NAMES.get(h.split("/")[2], label)) for h, label, note in out]


def crumbs(name, url):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "MD Nexa", "item": "https://mdnexa.online/"},
        {"@type": "ListItem", "position": 2, "name": "Products", "item": "https://mdnexa.online/products/"},
        {"@type": "ListItem", "position": 3, "name": name, "item": url}]}


def offer_schema(p):
    return {"@context": "https://schema.org", "@type": "Product", "name": p["h1"], "description": p["product_desc"],
            "image": [p["image"]], "sku": p["sku"], "brand": {"@type": "Brand", "name": "MD Nexa"},
            "offers": {"@type": "Offer", "url": p["offer"], "priceCurrency": "USD", "price": p["price"],
                       "availability": "https://schema.org/InStock",
                       "seller": {"@type": "Organization", "name": "MD Nexa"}}}


def render_page(p):
    url = "https://mdnexa.online/products/%s/" % p["slug"]
    head = HEAD.format(title=p["title"], desc=p["desc"], url=url, ogtitle=p["ogtitle"], image=p["image"],
                       schema=json.dumps([offer_schema(p), crumbs(p["h1"], url)], ensure_ascii=False))
    buttons = "".join('<a class="btn%s" href="%s">%s</a>' % (" ghost" if g else "", h, l) for h, l, g in p["buttons"])
    trust = "".join("<span>%s</span>" % t for t in p["trust"])
    body = ['<main>', '<section class="hero"><div class="wrap">',
            '<p class="eyebrow"><i></i>%s</p>' % p["eyebrow"],
            '<h1 class="display">%s<br><em>%s</em></h1>' % (p["display"][0], p["display"][1]),
            '<p class="lead">%s</p>' % p["lead"], '<div class="cta">%s</div>' % buttons,
            '<div class="trust">%s</div>' % trust, '</div></section>']
    src, alt, cap = p["cover"]
    body.append('<section class="blk" style="padding-top:0"><div class="wrap"><div class="shot">'
                '<img src="%s" width="1280" height="720" alt="%s"></div>'
                '<p style="color:#6f7a96;font-size:13px;margin:14px 0 0">%s</p></div></section>' % (src, alt, cap))
    first_alt = True
    for sec in p["sections"]:
        kind = sec[0]
        cls = "blk alt" if first_alt else "blk"
        first_alt = not first_alt
        body.append('<section class="%s"><div class="wrap">' % cls)
        if kind == "cards":
            body.append('<h2 class="sec">%s</h2><p class="sec">%s</p><div class="grid3">' % (sec[1], sec[2]))
            body.extend('<div class="card"><h3>%s</h3><p>%s</p></div>' % (h, t) for h, t in sec[3])
            body.append('</div>')
        elif kind == "specs":
            body.append('<h2 class="sec">%s</h2><p class="sec">%s</p><ul class="specs">' % (sec[1], sec[2]))
            body.extend('<li><b>%s</b><span>%s</span></li>' % (b, s) for b, s in sec[3])
            body.append('</ul>')
        elif kind == "note":
            body.append('<h2 class="sec">%s</h2>' % sec[1])
            body.extend('<p class="sec">%s</p>' % t for t in sec[2])
        elif kind == "faq":
            body.append('<h2 class="sec">%s</h2><div class="faq">' % sec[1])
            body.extend('<details><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in sec[3])
            body.append('</div>')
        elif kind == "links":
            body.append('<h2 class="sec">%s</h2><p class="sec">%s</p>'
                        '<div class="pgrid" style="grid-template-columns:repeat(auto-fit,minmax(240px,1fr))">' % (sec[1], sec[2]))
            for href, kind_, name, note in sec[3]:
                body.append('<a class="pitem" href="%s"><div class="body" style="padding:18px">'
                            '<p class="meta">%s</p><h3>%s</h3><p>%s</p><p class="price">Open <em>↗</em></p></div></a>'
                            % (href, kind_, name, note))
            body.append('</div><p style="color:var(--muted);font-size:14.5px;margin:22px 0 0">More of our work: %s</p>'
                        % " · ".join('<a class="link" href="%s">%s</a>' % (h, n) for h, n in sec[4]))
            body.append('<link rel="stylesheet" href="/assets/products.css">')
        body.append('</div></section>')
    body.append('</main>')
    body.append('<style>.faq details{border-top:1px solid var(--line);padding:16px 0}'
                '.faq summary{cursor:pointer;font-weight:650;font-size:16.5px}'
                '.faq p{color:var(--muted);margin:10px 0 0;max-width:70ch}</style>')
    body.append(FOOT)
    return head + "\n".join(body)


def render_where():
    url = "https://mdnexa.online/where/"
    pl = places()
    org = {"@context": "https://schema.org", "@type": "Organization", "name": "MD Nexa",
           "url": "https://mdnexa.online/", "email": "mdnexa9@gmail.com",
           "sameAs": [p[0] for p in pl[1:]]}
    head = HEAD.format(
        title="Where to find MD Nexa — Google Play, Gumroad, itch.io, SlowDen, GameHub, Low Time Games, Ant Games",
        desc="Every place MD Nexa publishes: the Google Play developer page, the Gumroad storefront, itch.io, SlowDen, "
             "GameHub, Low Time Games and Ant Games — what each one holds, and the link from each back to mdnexa.online.",
        url=url, ogtitle="Where to find MD Nexa", image=C.OG, schema=json.dumps(org, ensure_ascii=False))
    cards = []
    for i, (href, label, note, name) in enumerate(pl, 1):
        cards.append('<div class="card"><span class="num">%02d</span><h3>%s</h3>'
                     '<p style="margin:0 0 14px">%s</p><a class="link" href="%s">%s ↗</a></div>'
                     % (i, name, note, href, label))
    body = ['<main>', '<section class="hero"><div class="wrap">',
            '<p class="eyebrow"><i></i>Where we are</p>',
            '<h1 class="display">%s places,<br><em>one studio</em></h1>' % NUM_WORDS.get(len(pl), "All"),
            '<p class="lead">MD Nexa is small enough that every listing below is ours: the same four free apps, the '
            'same two browser games and the same files, published where you already are. Where a listing can hold a '
            'link it points back here, and the portals that embed the game play the build hosted at '
            'mdnexa.online/play/dodge/ rather than a copy of it.</p>',
            '<div class="cta"><a class="btn" href="/products/">All products</a>'
            '<a class="btn ghost" href="https://play.google.com/store/apps/developer?id=MD+Nexa">Google Play</a></div>',
            '<div class="trust"><span>%d listings</span><span>All point back to this site</span>'
            '<span>No account needed</span><span>Checked 5 Dec 2026</span></div>' % len(pl),
            '</div></section>',
            '<section class="blk" style="padding-top:0"><div class="wrap">',
            '<h2 class="sec">The listings</h2>',
            '<p class="sec">Stores, app directories and game portals. What each one holds, and the link we keep an eye '
            'on.</p><div class="grid3">%s</div>' % "".join(cards),
            '<link rel="stylesheet" href="/assets/products.css"></div></section>',
            '<section class="blk alt"><div class="wrap"><h2 class="sec">Why this page exists</h2>',
            '<p class="sec">Because a listing you cannot find is not a listing. This is the one page that says where '
            'the studio is, without a search box in the way.</p><div class="grid3">',
            '<div class="card"><h3>The portals play our build</h3><p>SlowDen frames mdnexa.online/play/dodge/ '
            'directly, and the listing pages link to it, so the game they send people to is the one we ship.</p></div>',
            '<div class="card"><h3>Nothing is exclusive</h3><p>No listing has a version we do not sell everywhere '
            'else. If a price is different, the store page is the one that is right.</p></div>',
            '<div class="card"><h3>One address for support</h3><p>Whatever store you bought from, the refund and the '
            'questions go to mdnexa9@gmail.com and we answer from there.</p></div>',
            '</div></div></section>',
            '<section class="blk"><div class="wrap"><h2 class="sec">If you run a portal or a store</h2>',
            '<p class="sec">We submit to browser-game directories by hand and answer every reply. If you would like '
            'Nexa Dodge, 2048 or one of the kits listed with you, write to '
            '<a class="link" href="mailto:mdnexa9@gmail.com">mdnexa9@gmail.com</a> — the game is at '
            '<a class="link" href="/play/dodge/">mdnexa.online/play/dodge/</a> and it does not move.</p>',
            '<p class="sec" style="margin-bottom:0">Everything we make is on '
            '<a class="link" href="/products/">one page</a>, and the free tools are '
            '<a class="link" href="/tools/app-assets/">App Asset Forge</a> and '
            '<a class="link" href="/products/launch-audit/">the Launch Audit</a>.</p>',
            '</div></section>', '</main>', FOOT]
    return head + "\n".join(body)


# ----------------------------------------------------------------- SVG covers
def svg_head():
    return """<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720" role="img">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#07080f"/><stop offset="1" stop-color="#0f0c1f"/></linearGradient>
<radialGradient id="g1" cx="0.88" cy="0.06" r="0.62"><stop offset="0" stop-color="#6a4bd6" stop-opacity="0.55"/><stop offset="1" stop-color="#6a4bd6" stop-opacity="0"/></radialGradient>
<radialGradient id="g2" cx="0.02" cy="0.98" r="0.5"><stop offset="0" stop-color="#1d8ba8" stop-opacity="0.35"/><stop offset="1" stop-color="#1d8ba8" stop-opacity="0"/></radialGradient>
<linearGradient id="ac" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#4ed5ff"/><stop offset="0.55" stop-color="#7b8cf8"/><stop offset="1" stop-color="#9e6df7"/></linearGradient>
<linearGradient id="pn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d1120"/><stop offset="1" stop-color="#0a0d18"/></linearGradient>
<pattern id="gr" width="64" height="64" patternUnits="userSpaceOnUse"><path d="M64 0H0V64" fill="none" stroke="#ffffff" stroke-opacity="0.05"/></pattern>
</defs>
<rect width="1280" height="720" fill="url(#bg)"/><rect width="1280" height="720" fill="url(#g1)"/>
<rect width="1280" height="720" fill="url(#g2)"/><rect width="1280" height="720" fill="url(#gr)"/>
"""


def svg_footer(text):
    return ('<line x1="72" y1="636" x2="1208" y2="636" stroke="#202842"/>\n'
            '<text x="72" y="668" font-family="%s" font-size="15" fill="#7c88a6" letter-spacing="2.4">%s</text>'
            % (MONO, text))


def eyebrow(text):
    return ('<line x1="72" y1="72" x2="98" y2="72" stroke="url(#ac)" stroke-width="2"/>'
            '<text x="112" y="78" font-family="%s" font-size="17" font-weight="600" fill="#7fd8f4" '
            'letter-spacing="4.2">%s</text>' % (FONT, text))


def title(lines, y=170, size=76):
    out = []
    for i, line in enumerate(lines):
        out.append('<text x="70" y="%d" font-family="%s" font-size="%d" font-weight="800" letter-spacing="-2.4" '
                   'fill="%s">%s</text>' % (y + i * (size + 6), FONT, size, "#eef1f9" if i == 0 else "#a9a0ff", line))
    return "".join(out)


def wrap(text, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if len(trial) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(text, y, width, size=23):
    return "".join('<text x="72" y="%d" font-family="%s" font-size="%d" fill="#98a3bf">%s</text>'
                   % (y + i * 34, FONT, size, line) for i, line in enumerate(wrap(text, width)))


def chip_row(items, y, accent=False):
    out, x = [], 72
    for item in items:
        w = int(len(item) * 10.4) + 34
        out.append('<rect x="%d" y="%d" width="%d" height="44" rx="22" fill="%s" stroke="%s"/>'
                   % (x, y, w, "#102a26" if accent else "#0c0f1b", "#2b5c52" if accent else "#28304a"))
        out.append('<text x="%d" y="%d" font-family="%s" font-size="19" font-weight="500" fill="%s">%s</text>'
                   % (x + 17, y + 29, FONT, "#a9f0dd" if accent else "#bac4dc", item))
        x += w + 12
    return "".join(out)


def cover_guide():
    art = eyebrow("MD NEXA  ·  FIELD NOTES") + title(["Getting onto", "the portals"])
    art += para("What eleven browser-game directories actually ask for, the subject lines that get a submission "
                "filed correctly, and the two mistakes that get it ignored.", 330, 46)
    stats = [("11", "directories, each\nwith its own form", 120), ("2", "mistakes that get a\nsubmission ignored", 262),
             ("7 min", "to read, no email\nand no account", 404)]
    for num, cap, y in stats:
        art += ('<rect x="700" y="%d" width="500" height="126" rx="18" fill="#0b0e1a" stroke="#202842"/>'
                '<text x="726" y="%d" font-family="%s" font-size="44" font-weight="700" fill="#4ed5ff">%s</text>'
                % (y, y + 62, FONT, num))
        for i, line in enumerate(cap.split("\n")):
            art += ('<text x="726" y="%d" font-family="%s" font-size="17" fill="#98a3bf">%s</text>'
                    % (y + 92 + i * 24, FONT, line))
    return art, "MDNEXA.ONLINE / ARTICLES / BROWSER-GAME-PORTALS"


def cover_forge():
    art = eyebrow("MD NEXA  ·  FREE BROWSER TOOL") + title(["App Asset Forge"])
    art += para("One square image in. Every Google Play size out — store icon, five launcher mipmaps, the "
                "1024×500 feature graphic, web icons, all in one ZIP. Nothing leaves the browser.", 240, 72)
    art += ('<rect x="72" y="352" width="1136" height="182" rx="16" fill="url(#pn)" stroke="#242c46"/>'
            '<rect x="98" y="380" width="250" height="126" rx="10" fill="#11172a" stroke="#2a3350"/>'
            '<text x="114" y="406" font-family="%s" font-size="13" fill="#7c88a6">FEATURE GRAPHIC</text>'
            '<text x="114" y="428" font-family="%s" font-size="12" fill="#5d6885">1024 × 500</text>'
            '<rect x="114" y="442" width="158" height="44" rx="6" fill="url(#ac)" opacity="0.45"/>'
            '<text x="384" y="410" font-family="%s" font-size="13" fill="#7c88a6">MIPMAPS</text>'
            '<text x="384" y="434" font-family="%s" font-size="12" fill="#5d6885">mdpi to xxxhdpi</text>'
            '<text x="690" y="410" font-family="%s" font-size="13" fill="#7c88a6">WEB ICONS</text>'
            '<text x="690" y="434" font-family="%s" font-size="12" fill="#5d6885">32 / 180 / 192 / 512</text>'
            '<text x="960" y="410" font-family="%s" font-size="13" fill="#7c88a6">ONE FILE</text>'
            '<text x="960" y="434" font-family="%s" font-size="12" fill="#5d6885">assets.zip</text>'
            % ((MONO,) * 8))
    x = 72
    for label, side in [("512", 64), ("192", 48), ("144", 40), ("96", 34), ("72", 26), ("48", 20)]:
        art += ('<rect x="%d" y="%d" width="%d" height="%d" rx="%d" fill="url(#ac)" opacity="0.9"/>'
                '<text x="%d" y="634" font-family="%s" font-size="12" fill="#7c88a6">%s</text>'
                % (x, 620 - side, side, side, max(4, side // 6), x, MONO, label))
        x += side + 26
    return art, "MDNEXA.ONLINE / TOOLS / APP-ASSETS"


def cover_plk():
    art = eyebrow("MD NEXA  ·  ANDROID KIT") + title(["Play Launch Kit"])
    art += para("Your HTML5 game, wrapped into one Play-ready app: one activity, one WebView, the game inside the "
                "APK. No Capacitor, no Node, no server to keep alive.", 266, 44)
    art += chip_row(["$12 one time", "Android Studio project", "Play the demo first"], 470)
    art += ('<rect x="838" y="60" width="300" height="560" rx="40" fill="#0b0f1c" stroke="#2a3350" stroke-width="2"/>'
            '<rect x="852" y="82" width="272" height="516" rx="30" fill="#05060c"/>'
            '<rect x="866" y="96" width="244" height="488" rx="24" fill="#080a14"/>')
    for i in range(1, 5):
        art += '<line x1="%d" y1="96" x2="%d" y2="584" stroke="#111a2e" stroke-width="2"/>' % (866 + i * 48.8, 866 + i * 48.8)
    for x, y, col in [(900, 180, "#4ed5ff"), (1030, 240, "#ff7ab6"), (960, 320, "#ffb86b"), (1060, 400, "#4ed5ff")]:
        art += '<rect x="%d" y="%d" width="34" height="12" rx="6" fill="%s" opacity="0.9"/>' % (x, y, col)
    art += '<path d="M988 540 l26 -34 l26 34 z" fill="#eef1f9" opacity="0.95"/>'
    art += ('<text x="866" y="124" font-family="%s" font-size="12" fill="#5d6885" letter-spacing="2">SCORE</text>'
            '<text x="866" y="152" font-family="%s" font-size="26" font-weight="700" fill="#eef1f9">1240</text>'
            % (MONO, FONT))
    return art, "MDNEXA.ONLINE / PLAY / LAUNCH-KIT"


def cover_dodge():
    art = eyebrow("BROWSER GAME  ·  FREE") + title(["Nexa Dodge"])
    art += para("Drag, or use the arrow keys, and stay clear of blocks that keep speeding up the longer you survive. "
                "Nothing to install, no account, plays on a phone.", 266, 44)
    art += chip_row(["Free in the browser", "No account", "Reflex"], 470, accent=True)
    art += ('<rect x="860" y="60" width="300" height="560" rx="34" fill="#080b15" stroke="#242c46" stroke-width="2"/>'
            '<rect x="884" y="88" width="252" height="504" rx="20" fill="#05060c"/>'
            '<text x="902" y="118" font-family="%s" font-size="11" fill="#5d6885" letter-spacing="2">72</text>' % MONO)
    for i in range(1, 7):
        art += '<line x1="884" y1="%d" x2="1136" y2="%d" stroke="#0d1526"/>' % (88 + i * 72, 88 + i * 72)
    for x, y, col in [(1050, 150, "#ff9a5c"), (910, 250, "#ff9a5c"), (1000, 350, "#4ed5ff"), (940, 450, "#ff7ab6")]:
        art += '<rect x="%d" y="%d" width="60" height="20" rx="7" fill="%s" opacity="0.92"/>' % (x, y, col)
    art += '<path d="M1010 540 l22 -30 l22 30 z" fill="#eef1f9"/>'
    return art, "MDNEXA.ONLINE / PLAY / DODGE"


def cover_2048():
    art = eyebrow("BROWSER GAME  ·  FREE") + title(["2048"])
    art += para("Our build of the sliding-tile classic: swipe or use the arrow keys, and the best score stays on your "
                "device between visits.", 266, 44)
    art += chip_row(["Free in the browser", "No account", "Numbers"], 470, accent=True)
    art += ('<text x="880" y="172" font-family="%s" font-size="12" fill="#5d6885" letter-spacing="2">SCORE 20</text>'
            '<rect x="880" y="190" width="320" height="320" rx="22" fill="#0b0f1c" stroke="#242c46" stroke-width="2"/>'
            % MONO)
    tiles = [("4", "#3c4a7a", 0, 0), ("8", "#4059a8", 1, 0), ("32", "#5b6ddb", 2, 0), ("256", "#8f6df0", 3, 0),
             ("2", "#2f3a5e", 0, 1), ("16", "#4b5fb8", 2, 1), ("64", "#6c7ce8", 0, 2), ("128", "#7a86f2", 1, 2),
             ("512", "#9e6df7", 2, 2), ("8", "#4059a8", 3, 2), ("4", "#3c4a7a", 1, 3), ("32", "#5b6ddb", 3, 3)]
    for label, color, cx, cy in tiles:
        x, y = 894 + cx * 76, 204 + cy * 76
        art += ('<rect x="%d" y="%d" width="64" height="64" rx="10" fill="%s"/>'
                '<text x="%d" y="%d" text-anchor="middle" font-family="%s" font-size="%d" font-weight="700" '
                'fill="#eef1f9">%s</text>' % (x, y, color, x + 32, y + 41, FONT, 18 if len(label) <= 2 else 21, label))
    return art, "MDNEXA.ONLINE / PLAY / 2048"


COVERS = {"portals-guide": cover_guide, "app-asset-forge": cover_forge, "play-launch-kit": cover_plk,
          "dodge": cover_dodge, "2048": cover_2048}


def write(path, text):
    """Write only when the content differs, so a second run leaves git clean."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            if fh.read() == text:
                return False
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return True


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def patch_catalogue(text, arabic):
    img = {"guide": ("/assets/covers/portals-guide.svg", "Getting onto the portals — field notes"),
           "forge": ("/assets/covers/app-asset-forge.svg", "App Asset Forge — one image, every Google Play size"),
           "kit": ("/assets/covers/play-launch-kit.svg", "Play Launch Kit — the demo game in an Android app")}
    thumb = lambda k: '<div class="thumb"><img src="%s" alt="%s" loading="lazy"></div>' % img[k]
    text = text.replace('<div class="thumb soon"><b>GUIDE</b><span>Free · 7 min read</span></div>', thumb("guide"))
    text = text.replace('<div class="thumb soon"><b>FREE</b><span>icon sizes · zip</span></div>', thumb("forge"))
    text = text.replace('<div class="thumb soon"><b>KIT</b><span>$12 · play the demo</span></div>', thumb("kit"))
    if arabic:
        text = text.replace('<div class="thumb soon"><b>دليل</b><span>مجاني · قراءة ٧ دقائق</span></div>', thumb("guide"))
        text = text.replace('<div class="thumb soon"><b>FREE</b><span>أيقونات · ZIP</span></div>', thumb("forge"))
        text = text.replace('<div class="thumb soon"><b>حزمة</b><span>١٢ دولاراً · جرّب اللعبة</span></div>', thumb("kit"))
    text = text.replace('src="/play/covers/dodge.jpg"', 'src="/play/covers/dodge.svg"')
    text = text.replace('src="/play/covers/2048.jpg"', 'src="/play/covers/2048.svg"')
    for old, new in [("https://nexa1.gumroad.com/l/game-kit", "/products/game-kit/"),
                     ("https://nexa1.gumroad.com/l/landing-kit", "/products/landing-kit/"),
                     ("https://nexa1.gumroad.com/l/launch-copy-pack", "/products/launch-copy-pack/"),
                     ("https://nexa1.gumroad.com/l/launch-audit", "/products/launch-audit/"),
                     ("https://mdnexa.itch.io/the-launch-audit-a-free-pre-launch-checklist", "/products/launch-audit/#itch-io")]:
        pattern = re.compile(r'(<a class="pitem"[^>]*?)href="' + re.escape(old) + '"')
        text = pattern.sub(lambda m, new=new: m.group(1) + 'href="' + new + '"', text)
    text = text.replace("<span>13 products</span>", "<span>14 products</span>")
    return text


def main():
    changed = []

    def touch(path, text):
        if write(path, text):
            changed.append(path)

    # 1. pages
    for p in C.PAGES:
        touch("products/%s/index.html" % p["slug"], render_page(p))
    touch("where/index.html", render_where())

    # 2. covers (vector, so they stay sharp and stay editable as text)
    for name, fn in COVERS.items():
        art, footer = fn()
        svg = svg_head() + art + "\n" + svg_footer(footer) + "\n</svg>\n"
        folder = "play/covers" if name in ("dodge", "2048") else "assets/covers"
        touch("%s/%s.svg" % (folder, name), svg)

    # 3. catalogue pages
    for path, arabic in [("products/index.html", False), ("ar/products/index.html", True)]:
        text = read(path)
        touch(path, patch_catalogue(text, arabic))

    # 4. the Gumroad cover for Play Launch Kit returns 403 — serve a local one
    for path in ("store/index.html", "ar/store/index.html"):
        text = read(path)
        touch(path, text.replace("https://public-files.gumroad.com/qq74wn05bh21o0urf6nonh5nl86",
                                 "/assets/covers/play-launch-kit.svg"))

    # 5. one link to /where/ in every footer
    for path in ("index.html", "store/index.html", "products/index.html", "ar/products/index.html",
                 "articles/browser-game-portals/index.html"):
        text = read(path)
        if 'href="/where/"' not in text and "<h4>Elsewhere</h4>" in text:
            touch(path, text.replace("<h4>Elsewhere</h4>", '<h4>Elsewhere</h4><a href="/where/">Where to find us</a>', 1))
    tools = "tools/app-assets/index.html"
    text = read(tools)
    if 'href="/where/"' not in text:
        touch(tools, text.replace('<a href="/privacy/">Privacy</a></footer>',
                                  '<a href="/privacy/">Privacy</a> · <a href="/where/">Where to find us</a></footer>'))
    dodge = "play/dodge/index.html"
    text = read(dodge)
    if 'href="/where/"' not in text:
        touch(dodge, text.replace('our apps on <a href="/products/">one page</a>.',
                                  'our apps on <a href="/products/">one page</a>, and the full list of places we '
                                  'publish on <a href="/where/">one page more</a>.'))

    # 6. catalogue thumbnails are 16:10 now: the covers are 16:9 and were being cut in half
    css = "assets/products.css"
    text = read(css)
    if ".pitem .thumb{aspect-ratio:1/1;" in text:
        touch(css, text.replace(".pitem .thumb{aspect-ratio:1/1;", ".pitem .thumb{aspect-ratio:16/10;"))

    # 7. sitemap
    sm = read("sitemap.xml")
    add = ""
    for loc, prio in [("https://mdnexa.online/products/game-kit/", "0.8"),
                      ("https://mdnexa.online/products/landing-kit/", "0.8"),
                      ("https://mdnexa.online/products/launch-copy-pack/", "0.8"),
                      ("https://mdnexa.online/products/launch-audit/", "0.8"),
                      ("https://mdnexa.online/where/", "0.7")]:
        if loc in sm:
            continue
        add += ('  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n    <changefreq>monthly</changefreq>\n'
                '    <priority>%s</priority>\n    <xhtml:link rel="alternate" hreflang="en" href="%s"/>\n'
                '    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>\n  </url>\n' % (loc, TODAY, prio, loc, loc))
    if add:
        touch("sitemap.xml", sm.replace("</urlset>", add + "</urlset>"))

    print("updated:", len(changed), "files")
    for c in changed:
        print("  ", c)


if __name__ == "__main__":
    main()
