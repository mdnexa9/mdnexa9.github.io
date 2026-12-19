#!/usr/bin/env python3
"""The HTML/CSS/JS for the arcade index, kept apart from build_catalog.py.

{total}, {cat_count}, {chips}, {sections}, {spot} and {ld} are filled in by
build_catalog.py. Literal braces in the CSS and the inline script are doubled.
"""

TEMPLATE = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><!-- Google tag (gtag.js) --><script async src="https://www.googletagmanager.com/gtm.js?id=GTM-T6RJDZLR"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());</script>
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{total} Free Browser Games — Play Online, No Download | MD Nexa Arcade</title>
<meta name="description" content="{total} free browser games you can play right now: racing, puzzles, shooters, tower defence, tycoons, runners, an Arabic word game and more. No installs, no account, no ads inside the game — on phone or desktop. Every game has its own page, guide and weekly leaderboard.">
<meta name="keywords" content="free browser games, play games online, no download games, HTML5 games, mobile browser games, arcade games, racing games, puzzle games, shooting games, tower defence, tycoon games, Arabic word game, MD Nexa">
<link rel="canonical" href="https://mdnexa.online/play/">
<link rel="alternate" hreflang="en" href="https://mdnexa.online/play/">
<link rel="alternate" hreflang="ar" href="https://mdnexa.online/ar/play/">
<link rel="alternate" hreflang="x-default" href="https://mdnexa.online/play/">
<link rel="manifest" href="/site.webmanifest">
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="any">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#05060c">
<meta property="og:type" content="website">
<meta property="og:site_name" content="MD Nexa">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="The MD Nexa arcade — {total} free browser games">
<meta property="og:description" content="{total} games in one tab. No installs, no account, no ads inside the game. Pick one and play.">
<meta property="og:url" content="https://mdnexa.online/play/">
<meta property="og:image" content="https://mdnexa.online/assets/og-card-v4.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="The MD Nexa arcade — {total} free browser games"><meta name="twitter:description" content="{total} games in one tab. No installs, no account, no ads inside the game. Pick one and play."><meta name="twitter:image" content="https://mdnexa.online/assets/og-card-v4.jpg">
<style>
:root{{--ink:#04050b;--panel:#0a0d18;--panel2:#0e1324;--line:#1b2236;--text:#eef1f9;--muted:#98a3bf;--grad:linear-gradient(96deg,#4ed5ff,#7b8cf8 55%,#9e6df7)}}
*{{box-sizing:border-box}}
html{{scroll-behavior:smooth}}
body{{margin:0;background:var(--ink);color:var(--text);font:16px/1.6 -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;-webkit-font-smoothing:antialiased}}
a{{color:inherit;text-decoration:none}}
img{{max-width:100%}}
.wrap{{max-width:1180px;margin:0 auto;padding:28px 22px 70px}}
.top{{display:flex;align-items:center;gap:14px;margin:0 0 34px;font-size:13.5px;color:#8b96b4}}
.top a.brand{{display:inline-flex;align-items:center;gap:9px;font-weight:750;color:#eef1f9;letter-spacing:-.02em;font-size:15px}}
.top .dot{{width:7px;height:7px;border-radius:50%;background:#4ed5ff;box-shadow:0 0 12px #4ed5ff}}
.top nav{{margin-inline-start:auto;display:flex;gap:18px}}
.top nav a{{color:#9fb0ff}}
.hero{{position:relative;overflow:hidden;border:1px solid var(--line);border-radius:26px;padding:34px 32px 30px;background:radial-gradient(120% 160% at 88% -30%,rgba(158,109,247,.30),transparent 58%),radial-gradient(90% 120% at 4% 120%,rgba(78,213,255,.22),transparent 60%),#070a14}}
.hero:after{{content:"";position:absolute;inset:0;background:repeating-linear-gradient(90deg,rgba(255,255,255,.035) 0 1px,transparent 1px 68px);pointer-events:none}}
.hero .eyebrow{{display:inline-flex;align-items:center;gap:9px;font-size:11.5px;letter-spacing:.2em;text-transform:uppercase;color:#a9b6d6;margin:0 0 14px}}
.hero .eyebrow i{{width:24px;height:1px;background:var(--grad);display:inline-block}}
h1{{font-size:clamp(34px,5.6vw,58px);line-height:1.02;letter-spacing:-.038em;margin:0 0 12px;font-weight:800}}
h1 span{{background:var(--grad);-webkit-background-clip:text;background-clip:text;color:transparent}}
.lead{{color:#b6c1dc;margin:0;max-width:62ch;font-size:16.5px}}
.stats{{display:flex;flex-wrap:wrap;gap:10px;margin:22px 0 0}}
.stat{{border:1px solid rgba(255,255,255,.10);background:rgba(255,255,255,.045);border-radius:14px;padding:10px 15px;min-width:104px}}
.stat b{{display:block;font-size:21px;letter-spacing:-.02em;line-height:1.15}}
.stat span{{font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:#9aa6c4}}
.hero-art{{position:absolute;z-index:1;inset-inline-end:26px;top:30px;display:flex;gap:12px;transform:rotate(-7deg);pointer-events:none}}
.hero-art img{{width:132px;height:172px;object-fit:cover;border-radius:14px;border:1px solid rgba(255,255,255,.18);box-shadow:0 26px 60px -24px #000;display:block}}
.hero-art img:nth-child(1){{transform:translateY(16px) rotate(-3deg)}}
.hero-art img:nth-child(2){{transform:translateY(-6px)}}
.hero-art img:nth-child(3){{transform:translateY(22px) rotate(3deg)}}
@media(max-width:1080px){{.hero-art{{display:none}}}}
.hero .cta{{display:flex;flex-wrap:wrap;gap:10px;margin:22px 0 0;position:relative;z-index:1}}
.hero .cta a{{font-weight:700;font-size:14px;padding:11px 20px;border-radius:999px}}
.hero .cta .go{{background:var(--grad);color:#071021}}
.hero .cta .alt{{border:1px solid rgba(255,255,255,.18);color:#e6ebfa;background:rgba(255,255,255,.03)}}
.xp{{margin:18px 0 0}}
.week{{margin:18px 0 0;border:1px solid var(--line);border-radius:20px;background:linear-gradient(180deg,#0a0e1b,#080b14);padding:16px 18px}}
.week-head{{display:flex;align-items:baseline;gap:12px;margin:0 0 10px}}
.week-head h2{{margin:0;font-size:12px;letter-spacing:.16em;text-transform:uppercase;color:#9aa6c4;font-weight:750}}
.week-head a{{margin-inline-start:auto;font-size:12.5px;color:#9fb0ff}}
.week-rows{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:8px}}
.wrow{{display:flex;align-items:center;gap:10px;border:1px solid rgba(27,34,54,.9);border-radius:12px;padding:8px 11px;background:#0b0f1c;font-size:13.5px}}
.wrow .m{{font-size:15px;width:20px;text-align:center}}
.wrow .av{{width:26px;height:26px;border-radius:50%;flex:0 0 auto;background:#131a2e}}
.wrow .nm{{font-weight:650;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
.wrow .pt{{margin-inline-start:auto;color:#8ef0c0;font-variant-numeric:tabular-nums;font-weight:650}}
.week .empty{{margin:0;color:#7c87a4;font-size:13px}}
.spot-row{{display:flex;gap:12px;overflow-x:auto;padding:14px 0 4px;scrollbar-width:none;scroll-snap-type:x proximity}}
.spot-row::-webkit-scrollbar{{display:none}}
.spot{{--c:#7b8cf8;flex:0 0 auto;width:244px;scroll-snap-align:start;display:flex;align-items:center;gap:11px;background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:9px 13px 9px 9px;transition:border-color .15s,transform .15s}}
.spot:hover{{border-color:var(--c);transform:translateY(-2px)}}
.spot .sn{{font-size:11px;font-weight:800;color:#6f7a96;width:14px;flex:0 0 14px}}
.spot .sp{{width:62px;height:46px;border-radius:9px;overflow:hidden;background:linear-gradient(150deg,color-mix(in srgb,var(--c) 30%,#0a0d18),#0a0d18);flex:0 0 auto}}
.spot img{{width:100%;height:100%;object-fit:cover;display:block}}
.spot .st{{min-width:0;flex:1;overflow:hidden}}
.spot b{{display:block;font-size:13.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.spot em{{font-style:normal;font-size:11.5px;color:#8b96b4;white-space:nowrap;display:block;overflow:hidden;text-overflow:ellipsis}}
.tools{{position:relative;z-index:1;margin:26px -22px 6px;padding:12px 22px;background:linear-gradient(to bottom,rgba(4,5,11,.97),rgba(4,5,11,.86));backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}}
.search{{display:flex;align-items:center;gap:12px}}
.search input{{flex:1;min-width:0;background:var(--panel);border:1px solid var(--line);color:var(--text);border-radius:13px;padding:12px 16px;font:inherit;font-size:15px}}
.search input::placeholder{{color:#7c87a4}}
.search input:focus{{outline:none;border-color:#3d4d78}}
.count{{color:#7c87a4;font-size:12px;white-space:nowrap;letter-spacing:.06em;text-transform:uppercase}}
.chips{{display:flex;gap:7px;overflow-x:auto;padding:10px 0 1px;scrollbar-width:none}}
.chips::-webkit-scrollbar{{display:none}}
.chip{{flex:0 0 auto;font:inherit;font-size:13px;color:#c3cde4;background:var(--panel);border:1px solid var(--line);border-radius:999px;padding:8px 14px;cursor:pointer;white-space:nowrap;display:inline-flex;gap:6px;align-items:center}}
.chip b{{color:#7c87a4;font-weight:600;font-size:11.5px}}
.chip:hover{{border-color:#33405e;color:#fff}}
.chip[aria-pressed="true"]{{background:#eef1f9;color:#05060c;border-color:#eef1f9}}
.chip[aria-pressed="true"] b{{color:#4a536b}}
.gl{{display:flex;gap:7px;flex-wrap:wrap;padding:10px 0 0;font-size:12.5px}}
.gl a{{border:1px solid var(--line);background:rgba(10,13,24,.7);border-radius:999px;padding:6px 12px;color:#b9c4dd}}
.gl a:hover{{border-color:#3d4d78;color:#fff}}
.gl b{{color:#6f7a96;font-weight:600;margin-inline-start:4px}}
.part{{margin:26px 0 0}}
.part[hidden]{{display:none}}
.part-head{{display:flex;align-items:baseline;justify-content:space-between;gap:14px;flex-wrap:wrap;margin:0 0 4px;padding:14px 18px;border:1px solid var(--line);border-radius:16px;background:linear-gradient(180deg,#0a0e1b,#080b14)}}
.part-head h2{{margin:0;font-size:clamp(18px,2.4vw,24px);letter-spacing:-.02em;font-weight:800}}
.part-head h2 span{{margin-inline-start:8px;font-size:12px;font-weight:600;letter-spacing:.04em;color:#8fa0c4}}
.part-head p{{margin:0;color:#8b96b4;font-size:12.5px;max-width:70ch}}
#hosted-games .part-head{{border-color:#243455;background:linear-gradient(180deg,#0b1122,#080b14)}}
.group{{margin:30px 0 0;content-visibility:auto;contain-intrinsic-size:auto 720px}}
.group[hidden]{{display:none}}
.group-head{{display:flex;align-items:baseline;justify-content:space-between;gap:14px;border-bottom:1px solid var(--line);padding-bottom:10px;margin:0 0 16px}}
.group-head h2{{margin:0;font-size:12.5px;letter-spacing:.16em;text-transform:uppercase;color:#9aa6c4;font-weight:750}}
.group-head span{{color:#6f7a96;font-size:12px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(236px,1fr));gap:16px}}
.card{{--c:#7b8cf8;display:flex;flex-direction:column;background:var(--panel);border:1px solid var(--line);border-radius:18px;overflow:hidden;transition:border-color .16s,transform .16s,box-shadow .16s}}
.card:hover{{border-color:var(--c);transform:translateY(-3px);box-shadow:0 24px 50px -30px var(--c)}}
.card[hidden]{{display:none}}
.cover{{position:relative;display:block;aspect-ratio:1/1;background:linear-gradient(150deg,color-mix(in srgb,var(--c) 30%,#080b14),#080b14 72%);overflow:hidden}}
.cover img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block;transition:transform .5s ease}}
.card:hover .cover img{{transform:scale(1.05)}}
.cover:after{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 45%,rgba(4,6,14,.72));opacity:.9}}
.cover .ph{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:54px;font-weight:800;color:rgba(238,241,249,.14);letter-spacing:-.04em}}
.cover img{{z-index:1}}
.cover.noimg img{{display:none}}
.badge{{position:absolute;z-index:3;top:10px;inset-inline-start:10px;font-size:11px;letter-spacing:.14em;text-transform:uppercase;padding:5px 9px;border-radius:999px;background:rgba(4,6,14,.78);border:1px solid rgba(255,255,255,.14);color:#dfe6f8}}
.pill{{position:absolute;z-index:3;top:10px;inset-inline-end:10px;font-size:10.5px;font-weight:700;padding:5px 9px;border-radius:999px;background:rgba(4,6,14,.7);border:1px solid rgba(255,255,255,.12);color:#ffd166}}
.playbtn{{position:absolute;z-index:3;bottom:10px;inset-inline-start:10px;display:inline-flex;align-items:center;gap:7px;font-size:12.5px;font-weight:750;color:#071021;background:rgba(238,241,249,.94);border-radius:999px;padding:7px 14px;opacity:0;transform:translateY(6px);transition:opacity .18s,transform .18s}}
.card:hover .playbtn,.card:focus-within .playbtn{{opacity:1;transform:none}}
.body{{padding:13px 15px 14px;display:flex;flex-direction:column;gap:5px;flex:1}}
.meta{{display:flex;align-items:center;gap:10px;margin:0;font-size:10px;letter-spacing:.1em;text-transform:uppercase;color:#7c87a4}}
.kind{{color:var(--c);font-weight:700}}
.meta .rate{{margin-inline-start:auto;color:#ffd166;letter-spacing:0;font-weight:700;font-size:11.5px}}
.card h3{{margin:0;font-size:16px;letter-spacing:-.01em;line-height:1.3;font-weight:700}}
.card h3 a:hover{{color:var(--c)}}
.card{{position:relative}}
.card h3 a::after{{content:"";position:absolute;inset:0;z-index:4}}
.card .cover,.card .body{{position:relative}}
.card .rate{{position:relative;z-index:6}}
.d{{margin:0;color:var(--muted);font-size:12.8px;line-height:1.5;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}}
.empty{{color:var(--muted);font-size:15px;margin:26px 0 0}}
.note{{margin:40px 0 0;padding:16px 18px;border:1px solid var(--line);border-radius:16px;background:var(--panel2);color:#93a0bd;font-size:13.4px;line-height:1.7}}
.note b{{color:#dfe6f8;font-weight:650}}
.empty a{{color:#9fb0ff;text-decoration:underline;text-decoration-color:#33405e}}
.note a{{color:#9fb0ff;text-decoration:underline;text-decoration-color:#33405e}}
footer{{margin-top:32px;color:#6b7183;font-size:13px;border-top:1px solid var(--line);padding-top:18px;line-height:1.9}}
footer a{{color:#9fb0ff}}
@media(max-width:760px){{.grid{{grid-template-columns:repeat(2,minmax(0,1fr));gap:11px}}.spot{{width:216px}}}}
@media(max-width:620px){{
 .wrap{{padding:18px 14px 54px}}
 .hero{{padding:24px 18px 22px;border-radius:20px}}
 .top{{margin-bottom:22px;font-size:12.5px}}
 .top nav{{gap:12px}}
 .lead{{font-size:15px}}
 .stats{{gap:7px;margin-top:16px}} .stat{{padding:8px 11px;min-width:0;flex:1}} .stat b{{font-size:17px}} .stat span{{font-size:9.5px}}
 .tools{{margin-inline:-14px;padding-inline:14px}}
 .d{{display:none}}
 .badge{{font-size:10px;padding:4px 7px;letter-spacing:.1em}}
 .pill{{font-size:10px;padding:4px 7px}}
 .playbtn{{opacity:1;transform:none;font-size:11px;padding:5px 10px;bottom:8px;inset-inline-start:8px}}
 .body{{padding:10px 11px 12px}} .card h3{{font-size:14px}}
 .meta{{font-size:9px}} .meta .rate{{font-size:10.5px}}
 .week-rows{{grid-template-columns:1fr}}
 .count{{display:none}}
 .wrap{{display:flex;flex-direction:column}}
 .top{{order:1}} .hero{{order:2}} .tools{{order:3}} #games{{order:4}} .week{{order:5}} .spot-row{{order:6}} .note{{order:7}} footer{{order:8}}
 .hero{{padding:20px 16px 18px;border-radius:18px}}
 h1{{font-size:32px!important}}
 .hero .lead{{font-size:14px;margin-top:4px}}
 .hero .xp{{display:none}}
 .hero .cta{{margin-top:14px}} .hero .cta a{{padding:10px 16px;font-size:13px}}
}}
 @media(max-width:900px){{.gl{{display:none}}.tools{{padding-top:4px}}}}

/* Arcade look: rows of big tiles, one after the other. */
.wrap{{display:flex;flex-direction:column}}
.top{{order:1}}.hero{{order:2}}.tools{{order:3}}#games{{order:4}}#list{{order:4}}
.week{{order:5}}.spot-row{{order:6}}.note{{order:7}}#empty{{order:4}}footer{{order:8}}
.hero{{padding:16px 18px;border-radius:18px}}
.hero .eyebrow{{margin:0 0 6px}}
h1{{font-size:clamp(22px,3.2vw,32px)!important;margin:0!important}}
.hero .lead,.hero .stats,.hero .xp,.hero-art{{display:none!important}}
.hero .cta{{margin:12px 0 0}}
.hero .cta a{{padding:9px 16px;font-size:13px}}
.tools{{margin-top:14px}}
.group{{margin:20px 0 0}}
.group-head{{padding-bottom:7px;margin:0 0 10px}}
.group-head h2{{font-size:12.5px;letter-spacing:.12em}}
.grid{{display:flex;flex-wrap:nowrap;overflow-x:auto;gap:11px;padding:0 0 8px;scroll-snap-type:x proximity;scrollbar-width:none}}
.grid::-webkit-scrollbar{{display:none}}
.card{{flex:0 0 176px;scroll-snap-align:start;border-radius:15px}}
.card h3{{font-size:13px;padding-top:7px}}
@media(max-width:620px){{.card{{flex:0 0 138px}}.card h3{{font-size:12px}}}}
.cover{{aspect-ratio:1/1}}
.cover .playbtn{{opacity:1;transform:none;font-size:11px;padding:5px 11px;bottom:8px}}
.spot-row .spot{{width:200px}}
@media(max-width:620px){{
 .card{{flex:0 0 150px}}
 .card h3{{font-size:12.5px}}
 .group-head h2{{font-size:11.5px}}
 .hero{{padding:14px 14px}}
 h1{{font-size:20px!important}}
}}

.gl{{font-size:11.5px;padding-top:6px;gap:10px;opacity:.72}}
.gl a{{border:0;background:none;padding:0;color:#9fb0ff}}
.gl b{{color:#6f7a96}}
.stats{{margin:26px 0 0;justify-content:center}}

/* Clean tiles: the cover is the whole card, the name sits under it. */
.card{{background:none!important;border:0!important;border-radius:0!important;box-shadow:none!important;transform:none!important;gap:0}}
.card:hover{{box-shadow:none!important;transform:none!important}}
.card .cover{{border-radius:15px;border:1px solid rgba(255,255,255,.07);box-shadow:0 10px 26px -18px #000;transition:transform .18s ease,box-shadow .18s ease,border-color .18s ease;background:#0d1220}}
.card:hover .cover,.card:focus-within .cover{{transform:translateY(-3px);border-color:color-mix(in srgb,var(--c) 55%,transparent);box-shadow:0 18px 34px -20px var(--c)}}
.card:hover .cover img{{transform:scale(1.04)}}
.cover:after{{display:none}}
.card .go{{position:absolute;z-index:3;inset-inline-end:9px;bottom:9px;width:34px;height:34px;border-radius:50%;display:grid;place-items:center;font-size:12px;color:#05060c;background:rgba(238,241,249,.94);opacity:0;transform:translateY(5px);transition:opacity .16s,transform .16s}}
.card:hover .go,.card:focus-within .go{{opacity:1;transform:none}}
.card h3{{padding:9px 2px 0;margin:0;font-size:14px;line-height:1.3;font-weight:650;letter-spacing:-.01em;color:#e9eefb;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;display:block}}
.card h3 a:hover{{color:var(--c)}}
.card .byline{{margin:3px 2px 0;font-size:11px;line-height:1.4;color:#8fa0c4;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.card .byline b{{color:#c7d4f2;font-weight:650}}
.card .body,.card .badge,.card .pill,.card .playbtn,.card .meta,.card .d{{display:none!important}}
.card .ph{{font-size:42px}}
.grid{{gap:12px}}
.group-head h2{{font-size:13px;letter-spacing:.13em}}
.group-head h2 a:hover{{color:#fff}}
.part-head{{padding:12px 14px;gap:4px 12px}}
.part-head h2{{font-size:18px}}
.part-head p{{font-size:12px}}
@media(max-width:620px){{.part-head{{padding:10px 12px}}.part-head h2{{font-size:16px}}.part-head h2 span{{display:block;margin:2px 0 0;font-size:11px}}.card .byline{{font-size:10px}}}}
@media(hover:none){{.card .go{{display:none}}}}

/* Compact layout pass: two dense sections, tight gaps, no dead air. */
body{{background:radial-gradient(1100px 520px at 50% -12%,rgba(123,140,248,.16),transparent 60%),radial-gradient(700px 380px at 100% 0,rgba(78,213,255,.08),transparent 65%),var(--ink)}}
.wrap{{display:block;max-width:1180px;margin:0 auto;padding:22px 22px 60px}}
.top{{margin:0 0 16px}}
.top a.brand .blogo{{width:28px;height:28px;border-radius:8px;border:1px solid rgba(157,180,255,.2);box-shadow:0 0 16px rgba(123,140,248,.35)}}
.hero{{position:relative;overflow:hidden;min-height:208px;display:flex;flex-direction:column;justify-content:center;padding:26px 30px;border-radius:24px;margin:0 0 18px;border:1px solid #26314f;background:linear-gradient(90deg,rgba(4,5,11,.95) 0%,rgba(4,5,11,.78) 42%,rgba(4,5,11,.38) 72%,rgba(4,5,11,.62) 100%),radial-gradient(70% 140% at 10% 100%,rgba(78,213,255,.22),transparent 58%),radial-gradient(60% 130% at 95% -10%,rgba(158,109,247,.30),transparent 62%),url('/assets/arcade-hands.jpg') center/cover no-repeat,#05060f;box-shadow:0 26px 60px -44px rgba(123,140,248,.75)}}
.hero:after{{content:"";position:absolute;inset:0;background:repeating-linear-gradient(90deg,rgba(255,255,255,.03) 0 1px,transparent 1px 74px);pointer-events:none}}
.hero-copy{{position:relative;z-index:2;max-width:720px}}
.hero .eyebrow{{font-size:10.5px;letter-spacing:.16em;margin:0 0 10px;line-height:1.6}}
.hero-row{{display:flex;align-items:center;gap:18px}}
.hero-logo{{width:76px;height:76px;border-radius:21px;flex:0 0 auto;border:1px solid rgba(157,180,255,.24);box-shadow:0 16px 36px -18px rgba(123,140,248,.9)}}
h1{{font-size:clamp(25px,4vw,42px)!important;margin:0!important;line-height:1.05}}
h1 span{{margin-inline-start:.22em}}
.hero-sub{{margin:8px 0 0;color:#9eabc9;font-size:12.5px;line-height:1.6}}
.hero .cta{{margin:16px 0 0;position:relative;z-index:2;gap:9px}}
.hero .cta a{{padding:10px 18px;font-size:13px;transition:transform .15s,filter .15s,background .15s}}
.hero .cta a:hover{{transform:translateY(-1px);filter:brightness(1.07)}}
.hero .cta .rand{{border:1px dashed rgba(157,180,255,.4);color:#c9d5f5;background:rgba(10,14,28,.6)}}
.hero .cta .rand:hover{{border-color:#8fa0ff;color:#fff;background:rgba(123,140,248,.16)}}
.hero-url{{position:absolute;z-index:2;inset-inline-end:22px;bottom:16px;font:600 11px/1 ui-monospace,SFMono-Regular,Menlo,monospace;letter-spacing:.06em;color:rgba(223,230,250,.55)}}
.week{{margin:0 0 10px;padding:11px 14px;border-radius:15px}}
.week-head{{margin:0 0 8px}}
.wrow{{padding:7px 10px;font-size:13px}}
.spot-row{{margin:0 0 2px;padding:4px 0 10px}}
.spot-row .spot{{width:174px;padding:8px 10px 8px 8px;border-radius:13px;background:linear-gradient(180deg,#0d1222,#090d19);box-shadow:inset 0 1px 0 rgba(255,255,255,.04)}}
.tools{{margin:0 -22px 2px;padding:12px 22px 10px}}
.search input{{padding:11px 15px;font-size:14.5px;border-radius:12px}}
.chips{{padding:8px 0 0}}
.chip{{padding:7px 13px;font-size:12.5px}}
.chip[aria-pressed="true"]{{background:linear-gradient(96deg,#4ed5ff,#7b8cf8 55%,#9e6df7);color:#05060c;border-color:transparent;box-shadow:0 8px 20px -10px rgba(123,140,248,.8)}}
.gl{{padding:7px 0 0}}
.part{{margin:22px 0 0}}
.part-head{{display:flex;align-items:center;gap:8px 12px;flex-wrap:wrap;padding:0 0 10px;margin:0 0 13px;border:0;border-bottom:1px solid var(--line);border-radius:0;background:none!important}}
.part-head h2{{font-size:21px;font-weight:800;letter-spacing:-.02em;line-height:1.2}}
.part-head h2 span{{margin:0;font-size:11px;font-weight:650;letter-spacing:.02em;color:#9fb4e6;background:rgba(78,213,255,.09);border:1px solid rgba(78,213,255,.24);padding:3px 9px;border-radius:999px;vertical-align:middle}}
.part-head p{{margin:0 0 0 auto;font-size:12px;line-height:1.6;color:#8590ad;text-align:end;max-width:56ch}}
.part .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(158px,1fr));gap:14px;overflow:visible;padding:0;scroll-snap-type:none}}
.part .card{{flex:none;width:auto;min-width:0;scroll-snap-align:none}}
.part .cover{{border-radius:13px}}
.part .card h3{{padding:7px 1px 0;font-size:13.5px;line-height:1.3}}
.part .card .byline{{margin:3px 1px 0;font-size:10.5px;line-height:1.4;white-space:normal;display:block;overflow:visible}}
.part .card .byline .ba{{display:-webkit-box;color:#aebbd7;white-space:normal;overflow:hidden;-webkit-line-clamp:2;-webkit-box-orient:vertical;line-height:1.45;font-size:12px}}
.part .card .byline .bl{{display:inline-block;margin-top:3px;font-size:12px;font-weight:700;letter-spacing:.02em;color:#c3d2f6;background:rgba(123,140,248,.14);border:1px solid rgba(123,140,248,.28);border-radius:999px;padding:0 6px;line-height:1.6;white-space:nowrap}}
.stats{{margin:24px 0 0;display:flex;flex-wrap:wrap;gap:8px;justify-content:center}}
.stat{{padding:8px 13px;min-width:0;flex:0 0 auto}}
.stat b{{font-size:17px}}
.stat span{{font-size:9.5px}}
.note{{margin:22px 0 0}}
footer{{margin-top:24px}}
@media(max-width:980px){{.part-head p{{margin:0;flex-basis:100%;text-align:start;max-width:none}}}}
@media(max-width:760px){{
 .wrap{{padding:15px 13px 48px}}
 .top{{margin:0 0 12px}}
 .hero{{min-height:0;padding:18px 16px 20px;border-radius:18px;margin:0 0 12px;background:linear-gradient(180deg,rgba(4,5,11,.88),rgba(4,5,11,.62)),radial-gradient(70% 120% at 10% 110%,rgba(78,213,255,.2),transparent 60%),radial-gradient(60% 120% at 95% -10%,rgba(158,109,247,.24),transparent 62%),url('/assets/arcade-hands.jpg') center/cover no-repeat,#05060f}}
 .hero .eyebrow{{font-size:9.5px;letter-spacing:.11em;margin-bottom:8px}}
 .hero-row{{gap:12px;align-items:center}}
 .hero-logo{{width:50px;height:50px;border-radius:14px}}
 h1{{font-size:25px!important}}
 .hero-sub{{font-size:10.5px;margin-top:5px}}
 .hero .cta{{margin-top:13px;gap:8px}} .hero .cta a{{padding:8px 13px;font-size:12px}}
 .hero-url{{display:none}}
 .week{{margin:0 0 8px;padding:9px 10px}}
 .week-head{{margin:0 0 6px}}
 .week-rows{{grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}}
 .wrow{{padding:6px 8px;font-size:12px;gap:6px}}
 .wrow .m{{font-size:13px;width:16px}}
 .spot-row{{display:none}}
 .tools{{margin:0 -13px 0;padding:10px 13px 8px}}
 .search input{{padding:10px 13px;font-size:14px}}
 .chip{{padding:6px 11px;font-size:12px}}
 .part{{margin:18px 0 0}}
 .part-head{{padding:0 0 8px;margin:0 0 11px;gap:6px 8px}}
 .part-head h2{{font-size:17px}}
 .part-head h2 span{{display:inline-block;margin:0;font-size:10px;padding:2px 7px}}
 .part-head p{{margin:0;font-size:11.5px;line-height:1.65;flex-basis:100%}}
 .part .grid{{grid-template-columns:repeat(3,minmax(0,1fr));gap:9px}}
 .part .card h3{{padding:6px 1px 0;font-size:12px;line-height:1.3;white-space:nowrap}}
 .part .card .byline{{margin:2px 1px 0;font-size:9.5px;line-height:1.4}}
 .part .card .byline .ba{{font-size:11.5px}}
 .part .card .byline .bl{{margin-top:2px;font-size:11.5px;padding:1px 8px}}
 .stats{{display:none}}
 .note{{margin-top:18px;padding:13px 14px;font-size:12.5px}}
 footer{{margin-top:20px}}
}}
/* Readability pass: larger type, stronger contrast, roomy cards on phones. */
body{{line-height:1.65;text-rendering:optimizeLegibility}}
.top{{flex-wrap:wrap;row-gap:8px;font-size:14px;color:#a3aecb}}
.top a.brand{{font-size:16px}}
.top nav{{gap:16px}}
.top nav a{{font-size:14.5px;padding:2px 0}}
.hero .eyebrow{{font-size:12px;letter-spacing:.15em;margin-bottom:10px;color:#bcc8e4}}
h1{{font-size:clamp(27px,4vw,44px)!important}}
.hero-sub{{font-size:14px;line-height:1.65;color:#b9c4de;margin-top:9px;max-width:58ch}}
.hero .cta a{{padding:11px 20px;font-size:14px}}
.hero-url{{font-size:12px;color:rgba(232,238,252,.72)}}
.week-head h2{{font-size:13px;letter-spacing:.12em;color:#b6c2df}}
.week-head a{{font-size:14px}}
.wrow{{font-size:14px;padding:9px 11px}}
.wrow .m{{font-size:16px;width:22px}}
.week .empty{{font-size:14px;color:#9aa6c4}}
.spot .sn{{font-size:12px}}
.spot b{{font-size:14.5px}}
.spot em{{font-size:12.5px;color:#9da9c6}}
.search input{{font-size:15.5px;padding:12px 16px}}
.count{{font-size:13px;color:#929ebc}}
.chip{{font-size:13.5px;padding:8px 15px}}
.chip b{{font-size:12px}}
.gl{{font-size:13px;opacity:.85}}
.part-head h2{{font-size:22px}}
.part-head h2 span{{font-size:12px;padding:4px 10px;color:#b3c4ea;border-color:rgba(78,213,255,.32);background:rgba(78,213,255,.12)}}
.part-head p{{font-size:13.5px;line-height:1.65;color:#a2aecb;max-width:64ch}}
.group-head h2{{font-size:14px;letter-spacing:.1em;color:#b3bfdb}}
.group-head span{{font-size:13px;color:#8f9ab7}}
.part .grid{{grid-template-columns:repeat(auto-fill,minmax(184px,1fr));gap:16px}}
.part .card h3{{padding-top:8px;font-size:15px;line-height:1.35;color:#eff3fc}}
.part .card .byline{{margin:4px 1px 0;font-size:12.5px;line-height:1.5;color:#a7b3cf}}
.part .card .byline .ba{{font-size:12.5px;color:#a7b3cf}}
.part .card .byline .bl{{margin-top:3px;font-size:12px;line-height:1.65;padding:2px 9px;color:#d2ddf7;background:rgba(123,140,248,.18);border-color:rgba(123,140,248,.38)}}
.note{{font-size:14.5px;line-height:1.75;color:#a7b2ce}}
footer{{font-size:14px;color:#8a95b1;line-height:1.85}}
footer a{{color:#a8b8ff}}
@media(max-width:760px){{
 body{{font-size:16px}}
 .wrap{{padding:16px 14px 52px}}
 .top{{margin:0 0 14px;gap:8px 14px;font-size:13px}}
 .top a.brand{{font-size:15.5px}}
 .top nav{{gap:14px}}
 .top nav a{{font-size:13.5px}}
 .hero{{padding:20px 18px 22px}}
 .hero .eyebrow{{font-size:11px;letter-spacing:.1em;margin-bottom:9px}}
 .hero-row{{gap:13px;align-items:center}}
 .hero-logo{{width:54px;height:54px;border-radius:15px}}
 h1{{font-size:28px!important;line-height:1.12}}
 .hero-sub{{font-size:13px;line-height:1.65;color:#c0cbe4;margin-top:6px}}
 .hero .cta{{margin-top:15px;gap:9px}} .hero .cta a{{padding:10px 16px;font-size:13.5px}}
 .week{{padding:11px 12px;margin:0 0 10px}}
 .week-head h2{{font-size:12.5px}}
 .week-head a{{font-size:13.5px}}
 .week-rows{{grid-template-columns:1fr;gap:7px}}
 .wrow{{padding:8px 10px;font-size:13.5px;gap:8px}}
 .wrow .m{{font-size:15px;width:19px}}
 .tools{{padding:11px 14px 9px}}
 .search input{{padding:11px 14px;font-size:15px}}
 .chip{{padding:8px 13px;font-size:13px;gap:5px}}
 .part{{margin:20px 0 0}}
 .part-head{{padding:0 0 9px;margin:0 0 13px;gap:7px 9px}}
 .part-head h2{{font-size:20px}}
 .part-head h2 span{{display:inline-block;margin:0;font-size:11.5px;padding:3px 9px}}
 .part-head p{{font-size:13px;line-height:1.65;flex-basis:100%}}
 .part .grid{{grid-template-columns:repeat(auto-fill,minmax(165px,1fr));gap:11px}}
 .part .card h3{{padding:7px 1px 0;font-size:14px;line-height:1.35}}
 .part .card .byline{{margin:3px 1px 0;font-size:12px;line-height:1.45}}
 .part .card .byline .ba{{font-size:11.5px}}
 .part .card .byline .bl{{margin-top:2px;font-size:11.5px;padding:1px 8px;line-height:1.6}}
 .note{{margin-top:20px;padding:14px 15px;font-size:14px;line-height:1.7}}
 footer{{margin-top:22px;font-size:13.5px;line-height:1.8}}
}}
/* Install button in the hero: same shape as the links next to it. */
.hero .cta button{{font:inherit;font-weight:700;font-size:14px;padding:11px 20px;border-radius:999px;cursor:pointer;border:1px solid rgba(255,255,255,.18);color:#e6ebfa;background:rgba(255,255,255,.03)}}
.hero .cta button:hover{{border-color:#8fa0ff;color:#fff}}
.hero .cta button[hidden]{{display:none}}
@media(max-width:760px){{.hero .cta button{{padding:10px 16px;font-size:13.5px}}}}
</style>
<link rel="stylesheet" href="/assets/arcade-theme.css">
<script src="/play/api.js"></script>
<script type="application/ld+json">{ld}</script>
<script src="/assets/track.js" defer></script>
</head>
<body class="arcade arcade-index">
<main class="wrap">
<div class="top"><a class="brand" href="/"><img class="blogo" src="/assets/logo-badge.svg" alt="" width="28" height="28">MD Nexa</a><nav><a href="/ar/play/" hreflang="ar" lang="ar">العربية</a><a href="/play/leaderboard/">Leaderboard</a><a href="/products/">All products</a></nav></div>

<header class="hero">
<div class="hero-copy">
<p class="eyebrow"><i></i>Browser games · free · no install</p>
<div class="hero-row">
<img class="hero-logo" src="/assets/logo-badge.svg" alt="MD Nexa" width="76" height="76">
<div>
<h1>{total} games. <span>Zero installs.</span></h1>
<p class="hero-sub">{own_total} made by MD Nexa · {hosted_total} open-source games we host · one tab, nothing to install.</p>
</div>
</div>
<div class="cta"><a class="go" href="#our-games">Play something now</a><a class="alt" href="#hosted-games">Open-source games</a><a class="rand" href="#games" id="random-game">Surprise me</a><button class="alt" type="button" data-install-arcade hidden>Install arcade</button></div>
</div>
<span class="hero-url" aria-hidden="true">mdnexa.online/play</span>
</header>

<section class="week" id="week" aria-labelledby="week-h">
<div class="week-head"><h2 id="week-h">This week's top players</h2><a href="/play/leaderboard/">Full board →</a></div>
<div class="week-rows" id="week-rows"><p class="empty">Loading the weekly board…</p></div>
</section>

<div class="spot-row" aria-label="Top rated games">{spot}</div>

<div class="tools">
<div class="search"><input id="q" type="search" placeholder="Search {total} games — name, genre, author, Arabic words…" aria-label="Search the arcade" autocomplete="off"><span class="count" id="count" role="status" aria-live="polite">{total} games</span></div>
<div class="chips" id="chips" role="group" aria-label="Filter by genre">
<button class="chip" data-cat="all" type="button" aria-pressed="true">All<b>{total}</b></button>
<button class="chip" data-cat="own" type="button">Made by MD Nexa<b>{own_total}</b></button>
{chips}
</div>
<div class="gl" aria-label="Browse by genre">{genres}</div>
</div>

<div id="games">{sections}</div>

<p class="empty" id="empty" hidden>Nothing matches that — try a shorter word, or “All”. <a href="mailto:mdnexa9@gmail.com?subject=Missing%20game%20in%20the%20arcade">Missing a game? Suggest it →</a></p>

<p class="note"><b>How this arcade works.</b> Every game here is served from this site — our own studio games and open-source games, each one credited with its licence — so there is nothing to install, no account, and nothing that can lead you off the site. Your best score is kept on your device, and when you post it, it joins a shared weekly board: a display name is asked once, must be unique, and is remembered after that.</p>

<footer>
  Made by <a href="/">MD Nexa</a> · <a href="/play/leaderboard/">weekly leaderboard</a> · all our apps on <a href="/products/">one page</a> · free apps on <a href="https://play.google.com/store/apps/developer?id=MD+Nexa">Google Play</a>.
</footer>
</main>
<script src="/play/points.js" defer></script>
<script src="/play/arcade-pwa.js" defer></script>
<script src="/play/arcade-events.js" defer></script>
<script>
(function(){{
var q=document.getElementById('q'),cards=[].slice.call(document.querySelectorAll('.card')),groups=[].slice.call(document.querySelectorAll('.group')),parts=[].slice.call(document.querySelectorAll('.part')),empty=document.getElementById('empty'),count=document.getElementById('count'),chips=[].slice.call(document.querySelectorAll('.chip')),cat='all';
function norm(s){{
  return String(s||'').toLowerCase()
    .replace(/[\u064B-\u0652\u0670\u0640\u00AD]/g,'')
    .replace(/[أإآٱ]/g,'ا').replace(/ى/g,'ي').replace(/ؤ/g,'و').replace(/ئ/g,'ي').replace(/ة/g,'ه')
    .replace(/[٠-٩]/g,function(d){{return String(d.charCodeAt(0)-1632);}})
    .replace(/[۰-۹]/g,function(d){{return String(d.charCodeAt(0)-1776);}})
    .replace(/[’'`]/g,'').replace(/\s+/g,' ').trim();
}}
function grams(s){{var o={{}},i;for(i=0;i+2<s.length;i++)o[s.substr(i,3)]=1;return o;}}
function close(t,hay){{
  if(hay.indexOf(t)>-1)return 1;
  if(t.length>=3&&hay.indexOf(t.substr(0,3))>-1)return .7;
  var g=grams(t),h=grams(hay),hit=0,k,n=0;
  for(k in g){{n++;if(h[k])hit++;}}
  return n?hit/n:0;
}}
var HAY=cards.map(function(el){{return norm(el.getAttribute('data-name')||'');}});
function render(){{
  var t=norm(q.value),words=t?t.split(' ').filter(Boolean):[],n=0,near=[];
  cards.forEach(function(el,idx){{
    var okCat=(cat==='all'||(cat==='own'?el.getAttribute('data-own')==='1':el.getAttribute('data-cat')===cat));
    var ok=okCat&&(!words.length||words.every(function(w){{return HAY[idx].indexOf(w)>-1;}}));
    el.hidden=!ok; if(ok)n++;
  }});
  if(!n&&t){{
    cards.forEach(function(el,idx){{
      if(cat!=='all'&&(cat==='own'?el.getAttribute('data-own')!=='1':el.getAttribute('data-cat')!==cat))return;
      var sc=close(t,HAY[idx]);
      if(sc>=.45)near.push([sc,el]);
    }});
    near.sort(function(a,b){{return b[0]-a[0];}});
    near.slice(0,6).forEach(function(p){{p[1].hidden=false;n++;}});
  }}
  groups.forEach(function(g){{ g.hidden=g.querySelectorAll('.card:not([hidden])').length===0; }});
  parts.forEach(function(p){{ p.hidden=p.querySelectorAll('.card:not([hidden])').length===0; }});
  if(near.length){{
    empty.hidden=false;
    empty.firstChild.nodeValue='No exact match for “'+q.value.trim()+'” — the closest games:';
  }}else{{
    empty.hidden=n>0;
    empty.firstChild.nodeValue='Nothing matches that — try a shorter word, another genre or “All”.';
  }}
  count.textContent=n+(n===1?' game':' games');
  try{{
    var u=new URL(location.href);
    if(q.value.trim())u.searchParams.set('q',q.value.trim());else u.searchParams.delete('q');
    if(cat!=='all')u.searchParams.set('cat',cat);else u.searchParams.delete('cat');
    history.replaceState(null,'',u.pathname+u.search+u.hash);
  }}catch(e){{}}
}}
q.addEventListener('input',render);
q.addEventListener('keydown',function(e){{if(e.key==='Escape'){{q.value='';render();}}}});
document.addEventListener('keydown',function(e){{
  var tag=((document.activeElement||{{}}).tagName||'');
  if(e.key==='/'&&document.activeElement!==q&&!/^(INPUT|TEXTAREA|SELECT)$/.test(tag)){{e.preventDefault();q.focus();}}
}});
chips.forEach(function(c){{c.addEventListener('click',function(){{
  cat=c.getAttribute('data-cat');
  chips.forEach(function(x){{x.setAttribute('aria-pressed',x===c?'true':'false');}});
  render();
}});}});
var rnd=document.getElementById('random-game');
if(rnd)rnd.addEventListener('click',function(e){{
  e.preventDefault();
  var vis=cards.filter(function(c){{return !c.hidden;}});
  if(!vis.length)return;
  var a=vis[Math.floor(Math.random()*vis.length)].querySelector('h3 a');
  if(a)location.href=a.href;
}});
try{{
  var sp=new URLSearchParams(location.search);
  if(sp.get('q'))q.value=sp.get('q');
  var pc=sp.get('cat');
  if(pc&&chips.some(function(x){{return x.getAttribute('data-cat')===pc;}})){{
    cat=pc;
    chips.forEach(function(x){{x.setAttribute('aria-pressed',x.getAttribute('data-cat')===pc?'true':'false');}});
  }}
}}catch(e){{}}
render();
}})();
(function(){{
var box=document.getElementById('week-rows');
if(!box)return;
if(window.MDNAPI&&MDNAPI.renderWeek){{MDNAPI.renderWeek(box,{{lang:'en',limit:3,href:'/play/leaderboard/'}});return;}}
box.innerHTML='<p class="empty">The weekly board could not load right now.</p>';
}})();
</script>
</body>
</html>
'''
