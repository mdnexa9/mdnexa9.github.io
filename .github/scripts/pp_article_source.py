#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The article a buyer reads in the ten minutes before paying for source.

"html5 game source code" is searched by people who are about to pay: they want
files they can open, a licence they can rely on, and a way to tell a real kit from
a ZIP of minified bundles. The pages ranking for it are marketplace listings that
answer none of that.

This answers it without selling: what the words mean, how to inspect a listing in
five minutes, what readable code buys you, what it does not, and the licence
questions that decide whether you can ship. It links the kit, the free demo and the
refund policy, and it states our numbers plainly.

Run from the repo root: python3 .github/scripts/pp_article_source.py
Idempotent.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pp_build as B  # noqa: E402

SLUG = "html5-game-source-code"
URL = "https://mdnexa.online/articles/%s/" % SLUG

TITLE = "Buying HTML5 game source code: how to tell a kit from a ZIP"
DESC = ("What \"source code\" should mean in a game listing, how to check one in five minutes, "
        "what readable code does and does not buy you, and the licence questions to ask before paying.")

ARTICLE = {
    "@context": "https://schema.org", "@type": "Article", "headline": TITLE, "description": DESC,
    "datePublished": "2026-12-06", "dateModified": "2026-12-06", "inLanguage": "en",
    "author": {"@type": "Organization", "name": "MD Nexa", "url": "https://mdnexa.online/"},
    "publisher": {"@type": "Organization", "name": "MD Nexa",
                  "logo": {"@type": "ImageObject", "url": "https://mdnexa.online/assets/icon-512.png"}},
    "mainEntityOfPage": {"@type": "WebPage", "@id": URL},
    "image": "https://mdnexa.online/assets/covers/play-launch-kit.svg",
}

BODY = """<main>
<section class="hero"><div class="wrap">
<p class="eyebrow"><i></i>Buying source · 8 min</p>
<h1 class="display">Source code, not<br><em>a finished game</em></h1>
<p class="lead">You are about to pay for files you have never seen, from someone you have never met.
This is what the words in those listings actually mean, how to check a kit in five minutes, and the four
licence questions that decide whether you can ship what you bought.</p>
<div class="cta"><a class="btn" href="/products/game-kit/">What our kit contains</a>
<a class="btn ghost" href="/demo/">Play the free demo first</a></div>
<div class="trust"><span>Eight minutes</span><span>Written by the seller</span>
<span>Checked 6 Dec 2026</span></div>
</div></section>

<section class="blk" style="padding-top:0"><div class="wrap">
<h2 class="sec">Four things sold under one name</h2>
<p class="sec">"HTML5 game" listings on the same marketplace page can mean four different products, and
the price tells you nothing about which one you are getting.</p>
<p class="sec"><b>A template</b> is one game, built so you can reskin it: colours, sprites, text. <b>A kit</b>
is several games plus the glue that launches them. <b>An asset pack</b> is art with no game logic. <b>A
licence to publish someone else's game</b> gives you a build, not files you can edit. If the listing does
not say which, assume the least useful one and ask.</p>
</div></section>

<section class="blk alt"><div class="wrap">
<h2 class="sec">Five minutes is enough to check a kit</h2>
<p class="sec">You cannot read a thousand lines before buying, and you do not have to. Ask for these five
things, in this order, and the answer to each one narrows the field quickly.</p>
<p class="sec"><b>1. A file list.</b> Not screenshots — names. A real kit lists <code>index.html</code>,
its script and style files, and a licence. If the list is one <code>game.min.js</code>, you are buying a
black box with a pretty cover.</p>
<p class="sec"><b>2. A playable demo of the same files.</b> "Same files" is the phrase to look for. A demo
built from a different, older branch is a demo of a game you will not receive.</p>
<p class="sec"><b>3. One page of unminified code.</b> Not a repository — one screen. If the seller will not
paste twenty lines, the code is either not theirs or not meant to be changed.</p>
<p class="sec"><b>4. The licence, in the listing.</b> Not "contact us". If commercial use is allowed, the
sentence saying so belongs where you can read it before paying.</p>
<p class="sec"><b>5. Whether it needs a build step.</b> A kit that opens in a browser from
<code>index.html</code> is a kit you can edit on a phone. One that needs a bundler is fine, but it is a
different commitment, and the listing should say which.</p>
</div></section>

<section class="blk"><div class="wrap">
<h2 class="sec">What readable code actually buys you</h2>
<p class="sec">The value is not "a game". Free games are everywhere, and a paid one has to earn its price
somewhere else. It earns it in four places.</p>
<p class="sec"><b>Changing the rules.</b> Speed, difficulty, scoring, the number of lives — these are one
or two numbers in readable code and a rewrite in a minified build. <b>Fixing a bug yourself.</b> When a
level breaks on one device, the fix is yours in an hour rather than a support ticket. <b>Reskinning
without a designer.</b> Colours and sprites live in files you can open, not in a compiled bundle. <b>Using
the shell twice.</b> A launcher and a menu that already work are reusable for the next game, which is
where the real time saving sits.</p>
</div></section>

<section class="blk alt"><div class="wrap">
<h2 class="sec">What it does not buy you</h2>
<p class="sec">This is the paragraph sellers leave out. Source code is not distribution. A kit does not
bring players, does not pass a store review for you, and does not make a game good. You still write the
store listing, still answer the data-safety form, still get the first review rejection. If you want the
marketing solved, you need a different purchase; if you want the build solved, this is the one.</p>
<p class="sec">It also does not buy support. A one-person studio answers email, but it does not answer at
2am, and a kit priced at $39 cannot include a week of consulting. Read the refund line before you buy,
not after.</p>
</div></section>

<section class="blk"><div class="wrap">
<h2 class="sec">The four licence questions</h2>
<p class="sec">These decide more than the code does. Ask them in writing and keep the reply.</p>
<p class="sec"><b>Can I sell what I build with it?</b> Commercial use should be a sentence, not a feeling.
<b>Can I resell the source itself?</b> Usually no, and that is reasonable: reselling the files competes
with the seller. <b>Do I have to credit you?</b> Either answer is fine; the answer needs to be written.
<b>Can I use it in a client project?</b> A freelancer shipping to a client needs this one explicitly,
because "personal use" licences quietly forbid it.</p>
</div></section>

<section class="blk alt"><div class="wrap">
<h2 class="sec">Our numbers, so you can compare</h2>
<p class="sec">The Game Kit is five browser games — Stack Tower, Colour Sort, Arrow Out, 2048 and Nexa
Dodge — in plain JavaScript with no framework and no build step, about 1,500 lines, a launcher, and a
guide for shipping one of them to Google Play. It is $39, sold once, with a commercial licence and a
30-day refund. One game alone is $12. The five games are also playable free on this site, and the demo
runs the same files a buyer downloads — the difference is the other four games, the comments and the
licence.</p>
<p class="sec">What that does not include: our four Android apps. Their code is not for sale and is not in
any kit. If a listing ever implies otherwise, it is wrong.</p>
<div class="cta"><a class="btn" href="/products/game-kit/">The Game Kit — $39</a>
<a class="btn ghost" href="https://nexa1.gumroad.com/l/nexa-dodge">One game — $12</a>
<a class="btn ghost" href="/free/">The free tools</a></div>
</div></section>

<section class="blk"><div class="wrap">
<h2 class="sec">If you buy nothing today</h2>
<p class="sec">Take the five questions above to any listing, including ours, and use them on the next
marketplace page you open. A seller who answers all five in the listing is telling you something about how
the code was written. One who answers none has told you the same thing.</p>
<p class="sec">And if you are going to wrap whatever you buy for Google Play, read <a
href="/downloads/play-submission-checklist.html">the twelve checks</a> first — they cost nothing, and
three of them came from a build of ours that was rejected.</p>
</div></section>
</main>"""

CARD = ('<div class="prod"><div class="shot soon"><b>09</b><span>Buying source · 8 min</span></div><div>'
        '<div class="appname"><div><h3>Source code, not a finished game</h3>'
        '<p class="tag">December 2026</p></div></div>'
        '<p>How to tell a kit from a ZIP in five minutes, what readable code buys you, and the four '
        'licence questions to ask before paying.</p>'
        '<a class="link" href="/articles/%s/">Read the article &rarr;</a></div></div>\n')


def index_card():
    path = "articles/index.html"
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if 'href="/articles/%s/"' % SLUG in text:
        return
    anchor = '<div class="prod"><div class="shot soon"><b>08</b>'
    at = text.find(anchor)
    if at == -1:
        print("articles index shape changed — card not added")
        return
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text[:at] + CARD % SLUG + text[at:])
    print("index card added")


def main():
    head = B.HEAD.format(title=TITLE + " \u2014 MD Nexa", desc=DESC, url=URL, ogtitle=TITLE,
                         image="https://mdnexa.online/assets/covers/play-launch-kit.svg",
                         schema=json.dumps([ARTICLE, B.crumbs("Buying source", URL)], ensure_ascii=False))
    page = head + BODY + "\n" + B.FOOT
    path = "articles/%s/index.html" % SLUG
    if B.write(path, page):
        print("written:", path)
    else:
        print("unchanged:", path)
    index_card()


if __name__ == "__main__":
    main()
