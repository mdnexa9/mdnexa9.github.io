#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Write the article that goes after the search the big bundles own.

"html5 games bundle" is how a buyer looks for this, and the pages that answer it
are 24-game packs at $69. This article takes that query on honestly: it does the
arithmetic, lists the five questions a bundle should answer before anyone pays,
and places our five-game kit inside that answer instead of pretending the
comparison is not there. It also lists itself on the articles index.

Run from the repo root: python3 .github/scripts/pp_article_bundle.py
Idempotent: the file is rewritten only when the words change.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pp_build as B  # noqa: E402

SLUG = "bundles-vs-kits"
URL = "https://mdnexa.online/articles/%s/" % SLUG

TITLE = "What a $69 bundle of 24 HTML5 games actually costs you"
DESC = ("The per-game price of a big HTML5 bundle is real, and it is not the whole price. Five questions "
        "to ask before paying, and where a five-game kit at $39 sits in that answer.")

ARTICLE = {
    "@context": "https://schema.org", "@type": "Article", "headline": TITLE, "description": DESC,
    "datePublished": "2026-12-05", "dateModified": "2026-12-05", "inLanguage": "en",
    "author": {"@type": "Organization", "name": "MD Nexa", "url": "https://mdnexa.online/"},
    "publisher": {"@type": "Organization", "name": "MD Nexa",
                  "logo": {"@type": "ImageObject", "url": "https://mdnexa.online/assets/icon-512.png"}},
    "mainEntityOfPage": {"@type": "WebPage", "@id": URL},
    "image": "https://mdnexa.online/assets/covers/play-launch-kit.svg",
}

BODY = """<main>
<section class="hero"><div class="wrap">
<p class="eyebrow"><i></i>Field notes · buying source</p>
<h1 class="display">Twenty-four games,<br><em>or five you can read</em></h1>
<p class="lead">A bundle of 24 HTML5 games sells for $69 on CodeCanyon. That is $2.90 a game. Our kit is
five games for $39, which is $7.80 a game. If price per game settled this, there would be nothing left to
say — so here is everything the price per game leaves out, including the parts that do not flatter us.</p>
<div class="cta"><a class="btn" href="/products/game-kit/">The five games — $39</a>
<a class="btn ghost" href="/play/dodge/">Play one first, free</a></div>
<div class="trust"><span>No affiliate links</span><span>Prices read 5 Dec 2026</span>
<span>10 min read</span></div>
</div></section>

<section class="blk" style="padding-top:0"><div class="wrap">
<h2 class="sec">The arithmetic, including the uncomfortable part</h2>
<p class="sec">$69 for 24 games is $2.90 each. $339 for 25 games is $13.56 each. $219 for 10 action games is
$21.90 each — unless you need the extended licence, which is $1,089, and then it is $108.90 a game. Our $39
for five is $7.80. On volume we lose to the first number and win against nothing else, so volume is not the
argument and we are not going to make it.</p>
<p class="sec">The argument is that the price per game measures how many folders arrive, not how many games
you can ship. Those are different things, and the gap between them is the licence, the code, and whether
anyone will answer an email in eleven months.</p>
</div></section>

<section class="blk alt"><div class="wrap">
<h2 class="sec">Five questions to ask any bundle, at any price</h2>
<p class="sec">Ask them in this order. If a listing cannot answer the first one, the rest do not matter.</p>
<ol class="specs">
<li><b>1. Can I play one of them before I pay?</b><span>A screenshot is not a demo. If the listing has no
playable build, the only thing you are buying is the description.</span></li>
<li><b>2. Which licence am I buying?</b><span>"Regular licence" usually means a product your users do not
pay for. Charging for the app is the "extended" one, and on the bundles above that is a separate purchase —
$1,089 on the Action Games Bundle. Read the tier before the price.</span></li>
<li><b>3. Is the code minified?</b><span>Minified code is shipped for the browser, not for the person who
bought it. If the bundle only contains a <code>.min.js</code>, you are buying a black box with a colour
picker, and every change is guesswork.</span></li>
<li><b>4. Does it need a build step?</b><span>npm, a bundler, a framework version pinned to 2021 — each one
is a way for the project to stop running while you are on holiday. A folder that opens with
<code>index.html</code> is a folder you can still fix in three years.</span></li>
<li><b>5. Who answers in a year?</b><span>Look at the comments and the last update date, not the sales
counter. A bundle with 5 sales and a reply to every comment is a better bet than 400 sales and silence.</span></li>
</ol>
</div></section>

<section class="blk"><div class="wrap">
<h2 class="sec">Where our kit sits in that answer</h2>
<p class="sec">It is five games, not twenty-four: Stack Tower, Color Sort, Arrow Out, 2048 and Nexa Dodge. It
is $39, one time, with the licence that lets you publish and charge for what you build — the tier the big
bundles sell separately. The code is about 1,500 unminified lines in plain JavaScript, no npm, no bundler, no
CDN, and the folder opens with <code>index.html</code>. Two of the five run on this site right now, so the
demo is not a video.</p>
<p class="sec">What it does not have: an engine, a level editor, twenty-four games, or a team behind it. It is
one person's work, and it will be supported like one person's work — the difference is that the source is in
front of you, so you are not waiting for me to fix it.</p>
<p class="sec">If that trade sounds wrong, buy the 24-game bundle: at $2.90 a game it is a lot of code for
$69, and I would rather you bought the right thing than bought ours. Either way, play the free one first —
<a class="link" href="/play/dodge/">Nexa Dodge</a> and <a class="link" href="/play/2048/">2048</a> are the
same files, and they cost nothing.</p>
</div></section>

<section class="blk alt"><div class="wrap">
<h2 class="sec">The other bundles we looked at, in the open</h2>
<div class="grid3">
<div class="card"><h3>24 HTML5 Games Bundle</h3><p>$69 · 24 games · about $2.90 each. The reference point for
this article.</p></div>
<div class="card"><h3>Action Games Bundle</h3><p>$219 regular, $1,089 extended · 10 games. The clearest case
of the licence sitting outside the price.</p></div>
<div class="card"><h3>HTML5 Mini Game Starter Bundle</h3><p>$5.99 · 3 projects · about $2 each. Starters to
learn from, not finished games.</p></div>
</div>
<p class="sec" style="margin-top:22px">We do not know how those authors write code, and this is not a review
of their work. The numbers above are what their public pages said on 5 December 2026.</p>
<p class="sec">Everything we make is on <a class="link" href="/products/">one page</a>, the free checklist is
<a class="link" href="/products/launch-audit/">here</a>, and the places we publish — including the game
portals that list the same build — are on <a class="link" href="/where/">this page</a>.</p>
</div></section>
</main>"""

CARD = ('<div class="prod"><div class="shot soon"><b>07</b><span>Buying source · 10 min</span></div><div>'
        '<div class="appname"><div><h3>What a $69 bundle of 24 games actually costs you</h3>'
        '<p class="tag">December 2026</p></div></div>'
        '<p>The per-game price of a big HTML5 bundle, the licence tier it leaves out, and five questions to ask '
        'before paying for anyone\'s games.</p>'
        '<a class="link" href="/articles/%s/">Read the article →</a></div></div>\n')


def index_card():
    path = "articles/index.html"
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if 'href="/articles/%s/"' % SLUG in text:
        return
    anchor = '<div class="prod"><div class="shot soon"><b>06</b>'
    at = text.find(anchor)
    if at == -1:
        return
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text[:at] + CARD % SLUG + text[at:])
    print("index card added")


def main():
    head = B.HEAD.format(title=TITLE + " — MD Nexa", desc=DESC, url=URL, ogtitle=TITLE,
                         image="https://mdnexa.online/assets/covers/play-launch-kit.svg",
                         schema=json.dumps([ARTICLE, B.crumbs("Field notes", URL)], ensure_ascii=False))
    page = head + BODY + "\n" + B.FOOT
    path = "articles/%s/index.html" % SLUG
    if B.write(path, page):
        print("written:", path)
    else:
        print("unchanged:", path)
    index_card()


if __name__ == "__main__":
    main()
