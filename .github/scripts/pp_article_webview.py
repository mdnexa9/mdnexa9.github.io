#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The article that goes after the search our buyer types before buying.

"publish html5 game on google play" and "html5 game webview" are what someone
searches two days before they need us. The pages that answer them are mostly
courses and 2021 Stack Overflow answers, some of them now wrong (file:// is
blocked on API 30+). This answers it in the order the work happens, says which
mistake cost us a rejected build, and links the free checklist and the kit.

Run from the repo root: python3 .github/scripts/pp_article_webview.py
Idempotent.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pp_build as B  # noqa: E402

SLUG = "wrap-html5-game-for-google-play"
URL = "https://mdnexa.online/articles/%s/" % SLUG

TITLE = "Wrapping an HTML5 game for Google Play: what decides whether it ships"
DESC = ("Assets instead of file://, the WebView settings that stop a broken canvas, the back button, "
        "the cutout, and the one file that decides whether AdMob pays you. The order the work happens in.")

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
<p class="eyebrow"><i></i>Build notes · Android</p>
<h1 class="display">A WebView is not<br><em>a website</em></h1>
<p class="lead">Every guide to wrapping a browser game for Google Play says the same first line: put the
files in <code>assets/</code>, load them in a WebView, publish. That sentence is true and useless. What
decides whether the app ships is the eleven settings underneath it — three of which cost us a rejected
build.</p>
<div class="cta"><a class="btn" href="/downloads/play-submission-checklist.html">The printable checklist</a>
<a class="btn ghost" href="/products/game-kit/">The game source we wrap</a></div>
<div class="trust"><span>Nine minutes</span><span>Written from a rejected build</span>
<span>Checked 5 Dec 2026</span></div>
</div></section>

<section class="blk" style="padding-top:0"><div class="wrap">
<h2 class="sec">First, the part nobody puts in the tutorial</h2>
<p class="sec">Play's minimum-functionality policy rejects an app that only loads a URL. A wrapper has to
behave like an app: run from files inside the package, work with the network off, no address bar, no
pinch-zoom, no browser chrome. If your plan is "point a WebView at my site", the plan is a rejection, and
no amount of icon polish changes that. The rest of this article assumes the game really is inside the APK.</p>
</div></section>

<section class="blk alt"><div class="wrap">
<h2 class="sec">The loader, which is where the white screen comes from</h2>
<p class="sec">This is the single most common failure, and it became common in 2020 when <code>file://</code>
URLs stopped being allowed inside WebView on API 30 and above. The old answer — <code>loadUrl("file:///android_asset/index.html")</code>
— now gives you a blank screen with nothing useful in logcat.</p>
<p class="sec">The current answer is <code>WebViewAssetLoader</code>. You register an assets handler, and you
load from a synthetic origin, <code>https://appassets.androidplatform.net/assets/index.html</code>. Two
consequences, both good: the game runs on a real <code>https</code> origin, so <code>localStorage</code> and
<code>AudioContext</code> behave the way they do in a browser; and relative paths keep working, so you do not
have to rewrite your game to ship it.</p>
</div></section>

<section class="blk"><div class="wrap">
<h2 class="sec">Six settings that separate a game from a broken page</h2>
<ol class="specs">
<li><b>Zoom off.</b><span><code>setSupportZoom(false)</code>, <code>setBuiltInZoomControls(false)</code>,
<code>setDisplayZoomControls(false)</code>, and a viewport meta with <code>user-scalable=no</code>. Without
these, a two-finger tap zooms the canvas and the game is unplayable on every phone — and it looks like a bug
in your game, not in the wrapper.</span></li>
<li><b>Back button handled.</b><span>An <code>OnBackPressedCallback</code> that pauses or asks before exiting.
Reviewers press back within the first minute; an app that dies mid-run reads as unfinished.</span></li>
<li><b>Audio unlocked by a gesture.</b><span>Mobile WebView will not start an <code>AudioContext</code> without
a user gesture. Create or resume it on the first <code>touchstart</code> — otherwise you ship a silent game and
nobody files a bug, they just leave.</span></li>
<li><b>Screen kept awake.</b><span><code>FLAG_KEEP_SCREEN_ON</code>. A reaction game that dims at thirty
seconds earns one star, not a bug report.</span></li>
<li><b>Cutout and gesture bar respected.</b><span><code>layoutInDisplayCutoutMode = shortEdges</code> and
padding for the navigation bar, or the bottom row sits under the home indicator and cannot be tapped.</span></li>
<li><b>Render loop paused on focus loss.</b><span><code>onPause</code> and <code>onResume</code> stop and
restart the loop. A game that keeps drawing in the background shows up in Android vitals as battery
drain.</span></li>
</ol>
</div></section>

<section class="blk alt"><div class="wrap">
<h2 class="sec">The listing is part of the build</h2>
<p class="sec">Four images and one text file decide whether the release goes through and whether it earns
anything: the <strong>512×512</strong> store icon (32-bit PNG, under 1 MB, no rounded corners drawn in — Play
masks it again), the <strong>1024×500</strong> feature graphic with no alpha, at least two screenshots whose
sides are between 320 and 3840 pixels, a privacy policy URL, and <code>app-ads.txt</code> on the website
listed in your developer contact.</p>
<p class="sec">That last one is the quiet one. AdMob reads <code>app-ads.txt</code> from the domain in your
Play listing, not from wherever you think you published it. If the listing says <code>yourname.github.io</code>
and the file lives on your custom domain, the crawler gets a redirect to another domain and gives up —
monetization stays off and the email says only "could not be verified".</p>
<p class="sec">We put the sizes, the empty templates and the rejection list in a free ZIP, and the twelve
checks in a printable page: <a class="link" href="/downloads/play-upload-kit.zip">the templates</a> and
<a class="link" href="/downloads/play-submission-checklist.html">the checklist</a>. No email, no account.</p>
</div></section>

<section class="blk"><div class="wrap">
<h2 class="sec">What this costs, honestly</h2>
<p class="sec">A wrapper is a weekend, not a product. The settings above take an afternoon once you know them;
the game is the part that takes longer, which is why the kit exists at $39 for five games and $12 for one. If
you already have a game running in a browser and it holds up on a phone, the Android side is the easy half.</p>
<p class="sec">If it does not hold up on a phone — if the canvas is built for a mouse, if the buttons are
twelve pixels wide — no wrapper saves it. Play the game on your own phone with the wifi off before you write a
line of Kotlin. That is the check nobody puts in the tutorial either.</p>
<p class="sec">Play it now, free: <a class="link" href="/play/dodge/">Nexa Dodge</a> and
<a class="link" href="/play/2048/">2048</a> are the same files we ship inside the kit, wrapped exactly this
way.</p>
</div></section>
</main>"""

CARD = ('<div class="prod"><div class="shot soon"><b>08</b><span>Build notes · 9 min</span></div><div>'
        '<div class="appname"><div><h3>A WebView is not a website</h3>'
        '<p class="tag">December 2026</p></div></div>'
        '<p>The loader that stops the white screen, six WebView settings that decide whether the game is '
        'playable, and the file that decides whether AdMob pays you.</p>'
        '<a class="link" href="/articles/%s/">Read the article \u2192</a></div></div>\n')


def index_card():
    path = "articles/index.html"
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if 'href="/articles/%s/"' % SLUG in text:
        return
    anchor = '<div class="prod"><div class="shot soon"><b>07</b>'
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
                         schema=json.dumps([ARTICLE, B.crumbs("Build notes", URL)], ensure_ascii=False))
    page = head + BODY + "\n" + B.FOOT
    path = "articles/%s/index.html" % SLUG
    if B.write(path, page):
        print("written:", path)
    else:
        print("unchanged:", path)
    index_card()


if __name__ == "__main__":
    main()
