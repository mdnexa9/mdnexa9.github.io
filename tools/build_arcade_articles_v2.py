#!/usr/bin/env python3
"""Publish one build-notes article for each new MD Nexa arcade game
(Ink Road, Merge Lab, ECHO: Blocks, Flip Rush) and list them on
/articles/, feed.xml and sitemap-editorial.xml. Idempotent."""
import html
import json
import pathlib
import re
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATE = "2026-12-20"
BASE = "https://mdnexa.online"

ARTICLES = [
    dict(
        slug="rubber-grab-stretchy-arm-puzzle", play="rubber-grab", product="rubber-grab", name="Rubber Grab", price="7", mins=5,
        date="2026-12-21", human="21 Dec 2026", rss="Mon, 21 Dec 2026 00:00:00 +0000",
        title="Rubber Grab: a rubber arm, 100 rooms and no engine",
        desc="Rubber Grab is a 100-room stretchy-arm puzzle in one HTML file of about 190 KB. How the arm bends around walls, why each room is a small puzzle, and what the $7 source file lets you change.",
        h1='Rubber Grab: one arm,<br>100 <em>rooms</em>',
        lead="Rubber Grab gives you one silly toy: a hand on a rubber arm. Drag anywhere and the arm shoots out from the hero, bends around a wall and grabs the first thing it touches. "
             "It is free in the browser and one HTML file of about 190 KB. This is how that file works, and what $7 lets you change.",
        sections=[
            ("One file, one canvas, no engine", [
                "The whole game is <code>index.html</code>, about 190 KB: plain HTML, CSS and JavaScript on one canvas, with sound synthesised in the browser. "
                "No npm install, no bundler, no engine library, no CDN and no network call. It runs from a folder, offline, and it is built for one thumb on a phone.",
                "Nothing on screen is loaded from another server. Walls, spikes, keys, crates, the hero and the hand are all drawn by the same code that simulates them, which keeps the file small and the look consistent.",
            ]),
            ("The arm is the whole game", [
                "Press anywhere and the hand travels toward your pointer. If a wall is between the hero and your finger, the arm bends around the corner instead of passing through it. "
                "The first object the hand touches is the one it takes: a key, a lever, a switch, a crate.",
                "Let go and the arm snaps back. That pull is the second half of the idea: grab a key that hangs across a gap and the hero comes with it, or pull a crate under your feet. "
                "Some switches stay open only while the hand holds them, so a room can ask you to stretch, press and move fast before the gate closes again.",
            ]),
            ("Rooms that stay fair", [
                "There are 100 rooms across five worlds. The first ones ask you to reach a key across a gap; later worlds add moving gates, crates, blades and spikes, and one new trick at a time. "
                "Each room is a small puzzle, not a race.",
                "Sharp edges burst the hand and cost a life. A failed attempt restarts the room in about a second, so a wrong idea costs almost nothing. "
                "Every room remembers your best time and how many fails it took, and the room list lets you jump back to any room you have reached. Progress lives in the browser save.",
            ]),
            ("What the file shows you", [
                "The rooms are data, not code spread through the file. The <code>ROOMS</code> array holds each room: where the hero starts, where the walls, hazards and pickups are, and which theme it uses. "
                "The five world palettes are in <code>THEMES</code>. The best time is stored under <code>rubberGrab.best.v1</code> and the mute flag under <code>rubberGrab.mute.v1</code>.",
                "That layout makes the game easy to retheme. Change <code>THEMES</code> and the whole world changes colour. Add a room object at the end of <code>ROOMS</code> and it appears in the room list with the rest.",
            ]),
            ("What $7 buys", [
                "You get the same single <code>index.html</code> that runs on this site, a README and a commercial licence. "
                "The README points at the rooms, the palettes and the two save keys so an edit takes a minute instead of an afternoon.",
                "The licence lets you ship the game inside apps and sites of your own, for clients or for yourself, free or paid, with ads or without, and rebrand or translate it. "
                "It does not let you resell the file itself as a template or source product.",
            ]),
        ],
        closer="A stretchy arm is one rule, and one rule is enough for a hundred rooms: reach, bend, grab, snap back. The file keeps that rule in plain JavaScript and a canvas, so a buyer can read it in an evening and change it the same night.",
        related=[("Rubber Grab product page", "/products/rubber-grab/"), ("Rubber Grab in the store", "/store/#rubber-grab"),
                 ("Play Rubber Grab free", "/play/rubber-grab/"), ("Arcade source notes", "/articles/own-games-arcade-guide/")],
    ),
    dict(
        slug="ink-road-draw-physics", play="ink-road", product="ink-road", name="Ink Road", price="7", mins=6,
        title="Ink Road: a physics puzzle where you draw the road",
        desc="Ink Road is a 100-level draw-the-road physics puzzle in one HTML file of about 145 KB. How the ink ball, the ink budget and the 10 worlds work, and what the $7 source file lets you change.",
        h1='Ink Road: you draw<br>the <em>road</em>',
        lead="Ink Road is a puzzle where you never touch the ball. You draw the ink it rolls on and physics does the rest. "
             "It is free to play on this site, and it is one HTML file of about 145 KB. This is what sits inside the file "
             "a buyer downloads for $7: how the ball is simulated, why the ink budget makes levels interesting, and which numbers you can change.",
        sections=[
            ("No engine, no server, no build step", [
                "The whole game is one file, <code>index.html</code>, about 145 KB. Open it in any modern browser and it runs. "
                "No npm install, no bundler, no engine, no account and no network call, so it also works offline on a plane. "
                "It is plain HTML, CSS and JavaScript on a 2D canvas, with its own synthesised sound.",
                "The physics code sits at the top of the file as a small module called <code>IRPhysics</code>. It knows nothing about "
                "drawing or buttons: you give it a level and a stroke, it steps the ball forward. Because it is a separate block, "
                "the same code can run without a browser, which is how levels are checked before they ship.",
            ]),
            ("You control the ink, not the ball", [
                "Every level gives you a pen and a fixed ink budget. Drag from the pen and the game records a stroke: a chain of "
                "points that becomes part of the world. The ball rolls, bounces and slides on it exactly as it would on a wall. "
                "Spend less ink and you earn more stars. A messy line usually still finishes; a short clean one earns three stars.",
                "The tools around the canvas are deliberately small. Hint shows where to start, Reset returns the ball to its start "
                "and keeps your ink, and a best time sits in the corner for players who want to beat their own line.",
            ]),
            ("A small physics loop that behaves", [
                "The engine steps at a fixed 1/120 of a second, so the ball behaves the same on a slow phone as on a fast desktop. "
                "Gravity is <code>GRAV = 900</code>, the ball rolls with almost no loss and bounces on solids and ink with "
                "<code>REST = 0.14</code>. A stroke is a capsule of radius <code>STROKE_R = 4.2</code>, which is what makes thin "
                "lines forgiving to draw.",
                "The rest of the levels come from a handful of objects with one rule each: spring pads add <code>BOUNCE_BOOST = 620</code> "
                "on contact, portals move the ball across the board, key gates open with a token, and push and pull orbs and gravity "
                "flips bend the route. The ball stops when it is slower than <code>STOP_SPEED = 14</code> for <code>STOP_TIME = 0.85</code> "
                "seconds, so a stuck ball does not spin forever.",
            ]),
            ("100 levels, 10 worlds and a daily puzzle", [
                "The boards are hand-built and grouped into ten worlds that each introduce one idea: slopes first, then spring pads, "
                "portals, flips, orbs and keys. Each level stores its walls, its ink budget, its star gate and its tokens. "
                "A dotted guide shows the idea behind a level if you are stuck.",
                "The daily puzzle gives every player the same board for the day, so two people can compare stars and times. "
                "Progress and best times are saved in the browser; there is no account and no second scoreboard.",
            ]),
            ("What changes when you buy the file", [
                "The $7 ZIP contains the same <code>index.html</code> that runs on this site, a README and a commercial licence. "
                "The README points at the three places you will actually edit: the <code>LEVELS</code> and <code>WORLDS</code> arrays "
                "where every board is written, the physics constants at the top of <code>IRPhysics</code>, and the colours in "
                "<code>:root</code> at the top of the style block.",
                "The licence lets you ship the game inside apps and sites of your own, for you or for clients, free or paid, with ads "
                "or without, and rebrand or translate it. It does not let you resell the file itself as a template or source product.",
            ]),
        ],
        closer="A puzzle about drawing a line sounds simple until the ball has to respect it. That is the whole job of the file: "
               "make the ink feel solid, make the budget bite, and let the player blame only their own line.",
        related=[("Ink Road product page", "/products/ink-road/"), ("Ink Road in the store", "/store/#ink-road"),
                 ("Play Ink Road free", "/play/ink-road/"), ("Arcade source notes", "/articles/own-games-arcade-guide/")],
    ),
    dict(
        slug="merge-lab-tilt-physics", play="merge-lab", product="merge-lab", name="Merge Lab", price="7", mins=6,
        title="Merge Lab: eleven tiers in a bowl that tilts",
        desc="Merge Lab is a drop-and-merge physics puzzle in one HTML file of about 75 KB. How the tilting bowl, the eleven tiers and the merge chains work, and what the $7 source file lets you change.",
        h1='Merge Lab: eleven tiers<br>in a bowl that <em>tilts</em>',
        lead="Merge Lab drops small lab creatures into a glass bowl. Two of a kind that touch fuse into the next tier up, and the "
             "bowl leans with the weight of the pile, so every drop changes the balance. It is free in the browser and one HTML file "
             "of about 75 KB. This is how that file works, and what $7 lets you change.",
        sections=[
            ("One file, one beaker", [
                "Everything is in <code>index.html</code>, about 75 KB: plain HTML, CSS and JavaScript on a 2D canvas, no engine library, "
                "no CDN and no network call. It runs from a folder, offline, and it is built for a portrait phone screen first.",
                "The physics engine is a closed block called <code>MLEngine</code>. It holds the bowl, the circles and the merging rules, "
                "and it draws nothing. That split is why the balance could be tuned quickly: change a constant, reload, drop a few blobs.",
            ]),
            ("The tilt is the whole twist", [
                "Most drop-and-merge games give you a straight jar. Here the bowl is a cup of width <code>BOWL.w = 472</code> and height "
                "<code>BOWL.h = 552</code> that rotates up to <code>maxTilt = 12°</code> toward the heavier side. Gravity is "
                "<code>GRAV = 2200</code>, run in fixed substeps of 1/180 s with 5 constraint iterations per step so stacks stay steady.",
                "Two numbers keep it calm. Terminal fall speed is capped at <code>MAX_FALL = 1050</code> so drops land softly, and "
                "touching creatures damp each other's velocity. Without those, a bowl that tilts becomes a blender.",
            ]),
            ("Eleven tiers, two of a kind", [
                "The chain runs from Mote and Droplet through Sprout, Lemon, Amber, Coral, Gum, Violet, Indigo and Plasma to Nova. "
                "Each tier has its own radius, colour and points in the <code>TIERS</code> array. Two friends that touch merge into the "
                "next one, and quick follow-up merges inside a short window score more.",
                "When the bowl fills, a flask bomb clears a patch of the pile and can knock neighbours into a chain. The red overflow "
                "line near the lip is the end of the run; keep the pile under it for as long as you can.",
            ]),
            ("Small decisions that keep a run readable", [
                "The next creature is always shown at the top, so a drop is a choice and not a surprise. Left and right buttons tilt "
                "the bowl by hand on a phone, and the whole game reads in one glance: pile, line, next.",
                "The best score stays in the browser. There is no timer and no lives: the only way a run ends is the pile crossing the line.",
            ]),
            ("What $7 buys", [
                "You get the same single <code>index.html</code> that runs on this site, a README and a commercial licence. "
                "The README points at the <code>TIERS</code> array for names, sizes and points, the bowl and physics constants at the top "
                "of <code>MLEngine</code>, and the colours in <code>:root</code>.",
                "The licence lets you ship the game inside apps and sites of your own, for clients or for yourself, free or paid, with "
                "ads or without, and rebrand it. It does not let you resell the file itself as a template.",
            ]),
        ],
        closer="A tilting bowl turns a simple merge rule into a balance problem: the pile you build on one side is the reason the "
               "next drop rolls the other way. That is the one idea in Merge Lab, and the file keeps it in a few hundred readable lines.",
        related=[("Merge Lab product page", "/products/merge-lab/"), ("Merge Lab in the store", "/store/#merge-lab"),
                 ("Play Merge Lab free", "/play/merge-lab/"), ("Arcade source notes", "/articles/own-games-arcade-guide/")],
    ),
    dict(
        slug="echo-blocks-music-puzzle", play="echo-blocks", product="echo-blocks", name="ECHO: Blocks", price="9", mins=6,
        title="ECHO: Blocks: an 8x8 puzzle that answers in music",
        desc="ECHO: Blocks is a neon block puzzle in one HTML file of about 420 KB with its instrument samples inside. How the combos, the echo pulse and the soundtrack work, and what the $9 source file lets you change.",
        h1='ECHO: Blocks:<br>a puzzle that answers <em>in music</em>',
        lead="ECHO: Blocks puts an 8 by 8 board in front of you and answers every clear with a note. It is free in the browser, and "
             "it is still one HTML file, about 420 KB, with its instrument samples inside. This is how the file is built and what the "
             "$9 source lets you change.",
        sections=[
            ("One file with its own band inside", [
                "There is no audio to download. The soundtrack is synthesised in the browser from a table of short instrument samples "
                "stored in the file itself, so the game runs offline and makes no network call at all. That table is the reason the file "
                "is about 420 KB instead of about 60 KB.",
                "The game is plain HTML, CSS and JavaScript on a 2D canvas. No engine, no npm, no build step. Open <code>index.html</code> "
                "in any modern browser and it runs on a desktop, a tablet or a phone.",
            ]),
            ("Eight by eight, three pieces at a time", [
                "Pieces arrive in a queue of three. Drag one onto empty cells and it locks there; fill a whole row or a column and it "
                "clears. Clear several lines in a row and the combo builds: the score climbs, the board flashes and the music plays the "
                "phrase back as a reward.",
                "The pieces are in a <code>SHAPES</code> array, the palette in <code>COL</code>. Because each shape is just a list of "
                "cells, adding a new one is a one-line edit.",
            ]),
            ("Tools for when the board jams", [
                "Three tools keep a full board from being a dead end. The echo pulse clears a 3 by 3 area for a few coins, the hold slot "
                "parks a piece for later, and undo takes back the last placement. Coins also unlock new visual styles.",
                "Adventure has 80 hand-built levels with stars and gems to collect, each with a goal such as a line count or a score. "
                "There is also a 90-second sprint and a daily quest, so there is always a short session that fits a coffee break.",
            ]),
            ("Two modes, one board", [
                "Adventure levels give the board a target and a limit on moves or time, which is how the game teaches combos without a "
                "tutorial. Sprint drops the levels and asks for the highest score in 90 seconds. Daily quests give everyone the same "
                "short goal each day.",
                "Progress and coins stay in the browser, so a phone and a laptop keep their own saves. Nothing is sent anywhere.",
            ]),
            ("What $9 buys", [
                "You get the same single <code>index.html</code> that runs on this site, a README and a commercial licence. The README "
                "points at the <code>SHAPES</code> array, the <code>COL</code> palette, the level data and the <code>SB</code> sample "
                "table that feeds the music. Trim that table to shrink the file, or swap entries to change the soundtrack.",
                "The instrument samples come from the FluidR3_GM soundfont by Frank Wen under CC BY 3.0, credited in the file header; "
                "keep that credit when you reuse them. The licence lets you ship the game inside apps and sites of your own, free or "
                "paid, and rebrand it; it does not let you resell the file itself as a template.",
            ]),
        ],
        closer="Most puzzle games reward a clear with a number. ECHO: Blocks makes the clear sound like something, and that small "
               "difference is why the combos are worth chasing.",
        related=[("ECHO: Blocks product page", "/products/echo-blocks/"), ("ECHO: Blocks in the store", "/store/#echo-blocks"),
                 ("Play ECHO: Blocks free", "/play/echo-blocks/"), ("All ECHO games", "/articles/echo-one-html-file/")],
    ),
    dict(
        slug="flip-rush-gravity-runner", play="flip-rush", product="flip-rush", name="Flip Rush", price="7", mins=6,
        title="Flip Rush: one button, two floors and no finish line",
        desc="Flip Rush is an endless gravity-flip runner in one HTML file of about 75 KB. How the flip physics, the spikes and the four palettes work, and what the $7 source file lets you change.",
        h1='Flip Rush: one button,<br><em>two floors</em>',
        lead="Flip Rush asks for one thing: tap, and gravity turns over. Zip runs on his own and the floor becomes the ceiling. "
             "It is free in the browser and it is one HTML file of about 75 KB. This is how the runner works inside, and what $7 lets you change.",
        sections=[
            ("A runner with one verb", [
                "Zip never stops and never changes speed by choice. He runs forward, the track scrolls, and the only input is a flip: "
                "tap, click or Space swaps gravity so he falls to the other side of the track. It works in mid-air too, which turns a "
                "simple switch into a rhythm game.",
                "The game is built for one thumb in portrait. The same engine also takes the arrow keys, W and S, and P pauses while R "
                "restarts after a run. The file is plain HTML and JavaScript, with no engine library and no network call.",
            ]),
            ("The physics of one flip", [
                "The track lives between <code>CEIL_Y = 128</code> and <code>FLOOR_Y = 1005</code>. Gravity is <code>GRAV = 5400</code> "
                "and a flip applies a kick of <code>KICK = 700</code> toward the new floor, so a flip from rest lands with a satisfying "
                "snap. The run starts at <code>V0 = 330</code> and accelerates slowly to <code>VMAX = 640</code>.",
                "The physics is a closed module called <code>FREngine</code>, stepped in fixed substeps so it feels the same on every "
                "device. Collision is deliberately kind: the runner is drawn with radius 24 but only hits things with a radius of 17.",
            ]),
            ("Spikes on both sides, sparks in the middle", [
                "Pink spikes bite on the floor and the ceiling, so the ceiling is not a safe place, just another floor. Neon blocks can "
                "be hopped over and their top is safe to stand on. Golden sparks add ten points each and a small streak bonus builds "
                "when you collect them in a row.",
                "The track changes look every 533 metres through four neon palettes, and a banner marks every 250-metre milestone. "
                "There is no finish line and no timer: only distance, sparks and the best score saved in the browser.",
            ]),
            ("Why one button is hard to balance", [
                "A one-button runner lives or dies on fairness. A spike must be visible early enough at the top speed, and the gaps "
                "between hazards must leave room for a flip and a recovery flip. The forgiving hit radius and the capped top speed "
                "exist for that reason.",
                "The speed ramp does the rest: early seconds feel like a warm-up, and a long run turns into a steady drum of flips. "
                "That is the whole difficulty curve, and it is a handful of constants.",
            ]),
            ("What $7 buys", [
                "You get the same single <code>index.html</code> that runs on this site, a README and a commercial licence. The README "
                "points at the lane and speed constants at the top of <code>FREngine</code> and at <code>ZONE_LEN</code>, which sets "
                "how often the palette changes.",
                "The licence lets you ship the game inside apps and sites of your own, for clients or for yourself, free or paid, with "
                "ads or without, and rebrand it. It does not let you resell the file itself as a template.",
            ]),
        ],
        closer="Flip Rush fits in about 75 KB because it refuses to add a second verb. One button, two floors, and a score that "
               "keeps pulling you into one more run.",
        related=[("Flip Rush product page", "/products/flip-rush/"), ("Flip Rush in the store", "/store/#flip-rush"),
                 ("Play Flip Rush free", "/play/flip-rush/"), ("Arcade source notes", "/articles/own-games-arcade-guide/")],
    ),
]

HEAD = """<!doctype html><html lang="en"><head><meta charset="utf-8"><!-- Google tag (gtag.js) --><script async src="https://www.googletagmanager.com/gtm.js?id=GTM-T6RJDZLR"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());</script><meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@title@@</title>
<meta name="description" content="@@desc@@">
<link rel="canonical" href="https://mdnexa.online/articles/@@slug@@/">
<link rel="alternate" hreflang="en" href="https://mdnexa.online/articles/@@slug@@/">
<link rel="alternate" hreflang="x-default" href="https://mdnexa.online/articles/@@slug@@/">
<meta name="theme-color" content="#05060c">
<meta property="og:type" content="article">
<meta property="og:site_name" content="MD Nexa">
<meta property="og:url" content="https://mdnexa.online/articles/@@slug@@/">
<meta property="og:title" content="@@title@@">
<meta property="og:description" content="@@desc@@">
<meta property="og:image" content="https://mdnexa.online/assets/og/@@prod@@.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="@@alt@@">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="https://mdnexa.online/assets/og/@@prod@@.jpg">
<link rel="stylesheet" href="/assets/site.css">
<link rel="manifest" href="/site.webmanifest">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/icon-32.png">
<link rel="apple-touch-icon" sizes="180x180" href="/assets/apple-touch-icon.png">
<script type="application/ld+json">@@ld@@</script>
<script src="/assets/track.js" defer></script>
</head><body>
<header class="site"><div class="wrap bar"><a class="brand" href="/"><img src="/assets/logo.svg" alt="MD Nexa logo" decoding="async" loading="eager" width="34" height="34">MD NEXA</a><nav class="main" aria-label="Main"><a href="/products/">Products</a><a href="/play/">Browser games</a><a href="/store/">Store</a><a href="/studio/">Studio</a><a href="/contact/">Contact</a><a href="/ar/" hreflang="ar" lang="ar">العربية</a></nav></div></header>
"""

FOOT = """<footer class="site"><div class="wrap"><div class="cols">
<div><h4>Studio</h4><a href="/studio/">About</a><a href="/brand/">Brand</a><a href="/contact/">Contact</a><a href="/privacy/">Privacy</a></div>
<div><h4>Products</h4><a href="/products/">All products</a><a href="/products/@@prod@@/">@@name@@ — $@@price@@</a><a href="/store/">Store</a><a href="/play/@@prod@@/">Play @@name@@</a></div>
<div><h4>Languages</h4><a href="/">English</a><a href="/ar/">العربية</a></div>
</div><div class="social"><span style="margin:0 14px 0 0">Follow</span> <a rel="me" style="margin:0 14px 0 0" href="https://bsky.app/profile/mdnexa.bsky.social">Bluesky</a> <a rel="me" style="margin:0 14px 0 0" href="https://x.com/mdnexastudio">X</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.linkedin.com/in/md-nexa-a30631453/">LinkedIn</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.reddit.com/user/MD_NEXA/">Reddit</a> <a rel="me" style="margin:0 14px 0 0" href="https://mdnexa.hashnode.dev/">Hashnode</a> <a rel="me" style="margin:0 14px 0 0" href="https://mdnexa.itch.io/">itch.io</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.instagram.com/mdnexa.studio/">Instagram</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.facebook.com/p/MD-Nexa-61596090351733">Facebook</a> <a rel="me" style="margin:0 14px 0 0" href="https://www.youtube.com/@mdnexa.studio">YouTube</a> <a rel="me" style="margin:0 14px 0 0" href="https://mastodon.social/@mdnexa">Mastodon</a></div>
<div class="bottom"><span>© 2026 MD Nexa — independent software studio.</span><span>Free on Google Play · kits on Gumroad · games in the browser.</span></div></div></footer>
</body></html>
"""

ALT = {
    "ink-road": "Ink Road cover: a glowing ball riding a drawn ink line over a floating rock toward a gold star gate",
    "merge-lab": "Merge Lab cover: smiling lab creatures stacked in a glass beaker under a dropper",
    "echo-blocks": "ECHO: Blocks cover: colourful neon blocks on an 8x8 board",
    "flip-rush": "Flip Rush cover: a small blue runner flying upside down along a neon ceiling",
    "rubber-grab": "Rubber Grab cover: a stretchy rubber arm reaching across a puzzle room toward a key",
}


def esc(s):
    return html.escape(s, quote=True)


def fill(tpl, **kw):
    out = tpl
    for k, v in kw.items():
        out = out.replace("@@" + k + "@@", str(v))
    return out


def page(a):
    slug = a["slug"]
    buy = ("https://nexa1.gumroad.com/l/%s?utm_source=mdnexa&amp;utm_medium=article&amp;utm_campaign=%s"
           "&amp;utm_content=%s&amp;wanted=true&amp;code=LAUNCH20" % (a["product"], a["product"], slug))
    ld = json.dumps([
        {"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["desc"],
         "datePublished": a.get("date", DATE), "dateModified": a.get("date", DATE), "inLanguage": "en",
         "author": {"@type": "Organization", "name": "MD Nexa", "url": "https://mdnexa.online/"},
         "publisher": {"@type": "Organization", "name": "MD Nexa", "logo": {"@type": "ImageObject", "url": "https://mdnexa.online/assets/icon-512.png"}},
         "mainEntityOfPage": {"@type": "WebPage", "@id": f"{BASE}/articles/{slug}/"},
         "image": f"{BASE}/assets/og/{a['product']}.jpg"},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "MD Nexa", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Writing", "item": BASE + "/articles/"},
            {"@type": "ListItem", "position": 3, "name": a["title"], "item": f"{BASE}/articles/{slug}/"}]}])
    words = sum(len(re.sub(r"<[^>]+>", " ", p).split()) for _, paras in a["sections"] for p in paras)
    mins = max(a["mins"], round(words / 220))
    body = [f"""<main>
<section class="hero"><div class="wrap">
<p class="eyebrow"><i></i>Build notes · {mins} min</p>
<h1 class="display">{a['h1']}</h1>
<p class="lead">{a['lead']}</p>
<div class="cta"><a class="btn" href="/play/{a['product']}/">Play {a['name']} free</a>
<a class="btn ghost" href="{buy}">Buy the source — ${a['price']}</a></div>
<div class="trust"><span>{mins} minutes</span><span>Written by the maker</span>
<span>{a.get('human', '20 Dec 2026')}</span></div>
</div></section>"""]
    for i, (head, paras) in enumerate(a["sections"]):
        cls = ' class="blk alt"' if i % 2 else ' class="blk"'
        if i == 0:
            cls = ' class="blk" style="padding-top:0"'
        ps = "\n".join(f"<p class=\"sec\">{p}</p>" for p in paras)
        body.append(f"""<section{cls}><div class="wrap">
<h2 class="sec">{head}</h2>
{ps}
</div></section>""")
    rel = "".join(f'<li><a href="{href}">{esc(name)}</a></li>' for name, href in a["related"])
    share = urllib.parse.quote(f"{a['title']}\n{BASE}/articles/{slug}/")
    body.append(f"""<section class="blk"><div class="wrap">
<h2 class="sec">One last thing</h2>
<p class="sec">{a['closer']}</p>
<p class="sec">The game is free to play in the browser: <a class="link" href="/play/{a['product']}/">{a['name']}</a>.
If you want the file to edit and ship, the source is <a class="link" href="/products/{a['product']}/">${a['price']} on Gumroad</a> with a README and a commercial licence.</p>
<p><a class="link" href="/articles/">← All writing</a></p>
<div class="related"><b>Keep going</b><ul>{rel}</ul></div>
</div></section>
<p style="max-width:820px;margin:0 auto;padding:0 22px 30px"><a class="link" href="https://bsky.app/intent/compose?text={share}" target="_blank" rel="noopener">Share this on Bluesky &rarr;</a></p>
</main>
""")
    head = fill(HEAD, title=esc(a["title"] + " | MD Nexa"), desc=esc(a["desc"]), slug=slug,
                alt=esc(ALT[a["product"]]), prod=a["product"], ld=ld)
    foot = fill(FOOT, prod=a["product"], name=esc(a["name"]), price=a["price"])
    return head + "\n".join(body) + foot


def main():
    # 1. article pages
    for a in ARTICLES:
        d = ROOT / "articles" / a["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(page(a), encoding="utf-8")
        print("article", a["slug"])

    # 2. articles index: add cards at the top of the list
    ip = ROOT / "articles" / "index.html"
    t = ip.read_text(encoding="utf-8")
    first = t.find('<section class="blk"><div class="wrap">\n<div class="prod">')
    assert first != -1, "articles list anchor not found"
    ins = first + len('<section class="blk"><div class="wrap">\n')
    new_cards = ""
    for num, a in zip(range(29 + len(ARTICLES), 29, -1), ARTICLES):
        if f'/articles/{a["slug"]}/' in t:
            continue
        cls = "prod flip" if num % 2 == 0 else "prod"
        summary = esc(a["desc"].split(". ")[0] + ".")
        new_cards += (f'<div class="{cls}"><div class="shot soon"><b>{num}</b><span>Build notes · {a["mins"]} min</span></div>'
                      f'<div><div class="appname"><div><h3>{esc(a["title"])}</h3><p class="tag">December 2026</p></div></div>'
                      f'<p>{summary}</p><a class="link" href="/articles/{a["slug"]}/">Read the article &rarr;</a></div></div>\n')
    if new_cards:
        t = t[:ins] + new_cards + t[ins:]
        ip.write_text(t, encoding="utf-8")
    print("index cards added:", bool(new_cards))

    # 3. feed.xml
    fp = ROOT / "feed.xml"
    f = fp.read_text(encoding="utf-8")
    items = ""
    for a in reversed(ARTICLES):
        if f'/articles/{a["slug"]}/' in f:
            continue
        items += (f"    <item>\n"
                  f"      <title>{esc(a['title'])}</title>\n"
                  f"      <link>{BASE}/articles/{a['slug']}/</link>\n"
                  f"      <guid>{BASE}/articles/{a['slug']}/</guid>\n"
                  f"      <pubDate>{a.get('rss', 'Sun, 20 Dec 2026 00:00:00 +0000')}</pubDate>\n"
                  f"      <description>{esc(a['desc'])}</description>\n"
                  f"    </item>\n")
    if items:
        m = re.search(r"<item>", f)
        assert m
        f = f[:m.start()] + items + f[m.start():]
        fp.write_text(f, encoding="utf-8")
    print("feed items added:", bool(items))

    # 4. sitemap-editorial.xml
    sp = ROOT / "sitemap-editorial.xml"
    x = sp.read_text(encoding="utf-8")
    urls = ""
    for a in ARTICLES:
        loc = f"{BASE}/articles/{a['slug']}/"
        if loc in x:
            continue
        urls += (f"<url>\n      <loc>{loc}</loc>\n      <lastmod>{DATE}</lastmod>\n"
                 f"      <changefreq>monthly</changefreq>\n      <priority>0.8</priority>\n    </url>\n")
    if urls:
        x = x.replace("</urlset>", urls + "</urlset>")
        sp.write_text(x, encoding="utf-8")
    print("sitemap entries added:", bool(urls))


if __name__ == "__main__":
    main()
