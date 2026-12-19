#!/usr/bin/env python3
"""The stylesheet for the arcade index (/play/ and /ar/play/).

Both builders use this one string, so the English and Arabic indexes look the
same. __FONT__ is replaced with the font stack for each language.

Layout and theme both live here; /assets/arcade-theme.css only keeps the page
background, the game landing pages and the genre hubs.
"""

INDEX_CSS = """
:root{--ink:#05060e;--panel:#0a0d18;--line:#1b2236;--text:#eef1f9;--muted:#9aa6c4;--a:#5fe3ff;--b:#9b7bff;--c2:#ff5fd2;--mint:#8ef0c0;--gold:#ffd166;--grad:linear-gradient(100deg,#5fe3ff,#7b8cf8 50%,#c084ff)}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:#05060e;color:var(--text);font-family:__FONT__;font-size:16px;line-height:1.7;-webkit-font-smoothing:antialiased;overflow-x:clip}
a{color:inherit;text-decoration:none}
img{display:block;max-width:100%}
button,input{font:inherit}
.wrap{max-width:1240px;margin:0 auto;padding:22px 24px 72px}

/* ------------------------------------------------------------------ top bar */
.top{display:flex;align-items:center;gap:8px 14px;flex-wrap:wrap;margin:0 0 20px;padding:8px 14px;border:1px solid rgba(140,160,255,.18);border-radius:999px;background:rgba(10,14,28,.72);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);box-shadow:0 18px 40px -30px rgba(0,0,0,.9),inset 0 1px 0 rgba(255,255,255,.05);font-size:14px;color:#a3aecb}
.top .brand{display:inline-flex;align-items:center;gap:9px;font-weight:800;color:#f4f7ff;font-size:15.5px;letter-spacing:-.02em}
.top .blogo{width:28px;height:28px;border-radius:9px;box-shadow:0 0 18px rgba(95,227,255,.45)}
.top nav{margin-inline-start:auto;display:flex;gap:4px;flex-wrap:wrap}
.top nav a{padding:6px 12px;border-radius:999px;color:#b9c6ea;font-size:14px;transition:background .18s,color .18s}
.top nav a:hover{background:rgba(123,140,248,.16);color:#fff}

/* --------------------------------------------------------------------- hero */
.hero{position:relative;overflow:hidden;display:grid;grid-template-columns:minmax(0,1.08fr) minmax(0,.92fr);align-items:center;gap:28px;min-height:352px;padding:38px 40px;margin:0 0 26px;border:1px solid rgba(123,140,248,.36);border-radius:30px;background:linear-gradient(100deg,rgba(4,5,11,.97) 0%,rgba(6,9,22,.86) 48%,rgba(8,11,30,.66) 100%),radial-gradient(62% 130% at 8% 0%,rgba(78,213,255,.30),transparent 62%),radial-gradient(58% 130% at 94% 110%,rgba(158,109,247,.38),transparent 64%),#05060f;box-shadow:0 36px 90px -48px rgba(78,213,255,.55),0 28px 90px -44px rgba(158,109,247,.65),inset 0 1px 0 rgba(255,255,255,.09)}
.hero::before{content:"";position:absolute;inset:0;pointer-events:none;background:repeating-linear-gradient(90deg,rgba(255,255,255,.03) 0 1px,transparent 1px 74px),linear-gradient(180deg,transparent 62%,rgba(5,7,16,.45));-webkit-mask-image:radial-gradient(92% 85% at 50% 0,#000 20%,transparent 94%);mask-image:radial-gradient(92% 85% at 50% 0,#000 20%,transparent 94%)}
.hero::after{content:"";position:absolute;z-index:0;top:-170px;inset-inline-end:-90px;width:420px;height:420px;border-radius:50%;background:radial-gradient(circle,rgba(95,227,255,.26),transparent 66%);filter:blur(8px);pointer-events:none;animation:aq-drift 10s ease-in-out infinite alternate}
.hero-copy{position:relative;z-index:2;min-width:0}
.hero .eyebrow{display:inline-flex;align-items:center;gap:9px;margin:0 0 14px;padding:6px 14px;border:1px solid rgba(123,140,248,.32);border-radius:999px;background:linear-gradient(90deg,rgba(95,227,255,.14),rgba(192,132,255,.14));font-size:11.5px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:#d7e9ff;line-height:1.5}
.hero .eyebrow i{display:inline-block;width:18px;height:2px;border-radius:2px;background:var(--grad)}
html[dir="rtl"] .hero .eyebrow{letter-spacing:0;text-transform:none;font-size:12.5px}
h1{margin:0 0 12px;font-size:clamp(32px,4.6vw,54px);line-height:1.06;letter-spacing:-.04em;font-weight:900;color:#f7f9ff;text-shadow:0 14px 44px rgba(0,0,0,.55)}
html[dir="rtl"] h1{line-height:1.22;letter-spacing:-.01em}
h1 span{background:linear-gradient(100deg,#6be6ff,#8b9bff 45%,#d39bff 75%,#6be6ff);background-size:220% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 0 22px rgba(123,140,248,.35));animation:aq-shift 9s linear infinite}
.hero-sub{margin:0;max-width:48ch;color:#c3cfe8;font-size:15px;line-height:1.75}
.hero-pills{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 0}
.hero-pills span{display:inline-flex;align-items:center;gap:7px;padding:6px 13px;border:1px solid rgba(140,160,255,.2);border-radius:999px;background:rgba(12,16,32,.72);font-size:12.5px;color:#aebbd8;line-height:1.5}
.hero-pills b{font-size:14.5px;font-weight:800;letter-spacing:-.01em;color:#fff}
.hero-pills span:nth-child(1) b{color:#5fe3ff}
.hero-pills span:nth-child(2) b{color:#c4a8ff}
.hero-pills span:nth-child(3) b{color:#ffd166}
.hero-pills span:nth-child(4) b{color:#8ef0c0}
.hero-pills span:nth-child(5) b{color:#ff9ada}
.cta{position:relative;z-index:2;display:flex;flex-wrap:wrap;gap:10px;margin:22px 0 0}
.cta a,.cta button{display:inline-flex;align-items:center;gap:8px;font-weight:750;font-size:14px;padding:11px 20px;border-radius:999px;line-height:1.4;transition:transform .18s,box-shadow .18s,filter .18s,background .18s,border-color .18s,color .18s}
.cta .go{background:var(--grad);color:#050812;box-shadow:0 16px 36px -14px rgba(95,227,255,.85),inset 0 1px 0 rgba(255,255,255,.45)}
.cta .go:hover{transform:translateY(-2px);filter:brightness(1.08);box-shadow:0 20px 44px -14px rgba(155,123,255,.9)}
.cta .alt{border:1px solid rgba(255,255,255,.22);color:#eef3ff;background:rgba(255,255,255,.05)}
.cta .alt:hover{background:rgba(123,140,248,.18);border-color:rgba(123,140,248,.6);color:#fff;transform:translateY(-2px)}
.cta .rand{border:1px dashed rgba(95,227,255,.45);color:#d6e6ff;background:rgba(10,14,28,.72)}
.cta .rand:hover{border-color:#5fe3ff;color:#fff;background:rgba(95,227,255,.14);transform:translateY(-2px)}
.cta button[hidden]{display:none}

/* cover wall inside the hero */
.hero-stack{position:relative;z-index:2;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;align-self:center;padding:6px 4px}
.hero-stack::before{content:"";position:absolute;inset:-18%;z-index:-1;background:radial-gradient(closest-side,rgba(155,123,255,.42),transparent 72%);filter:blur(26px);pointer-events:none}
.hero-stack .hs{position:relative;aspect-ratio:1/1;border-radius:16px;overflow:hidden;border:1px solid rgba(255,255,255,.16);background:#0b1020;box-shadow:0 22px 46px -20px rgba(0,0,0,.9),0 0 0 1px rgba(255,255,255,.04)}
.hero-stack .hs img{width:100%;height:100%;object-fit:cover}
.hero-stack .hs::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 55%,rgba(5,7,16,.55));pointer-events:none}
.hero-stack .hs:nth-child(1){transform:rotate(-5deg) translateY(8px)}
.hero-stack .hs:nth-child(2){transform:translateY(-6px)}
.hero-stack .hs:nth-child(3){transform:rotate(5deg) translateY(10px)}
.hero-stack .hs:nth-child(4){transform:rotate(-3deg) translateY(-2px)}
.hero-stack .hs:nth-child(5){transform:translateY(12px)}
.hero-stack .hs:nth-child(6){transform:rotate(4deg) translateY(-4px)}

/* ------------------------------------------------------------ top rated row */
.trend{margin:0 0 22px}
.rowhead{display:flex;align-items:baseline;justify-content:space-between;flex-wrap:wrap;gap:4px 12px;margin:0 0 12px}
.rowhead h2{display:flex;align-items:center;gap:9px;margin:0;font-size:19px;font-weight:850;letter-spacing:-.02em;line-height:1.4;color:#f3f6ff}
html[dir="rtl"] .rowhead h2{letter-spacing:0}
.rowhead h2::before{content:"";width:4px;height:18px;border-radius:4px;background:var(--grad);box-shadow:0 0 16px rgba(95,227,255,.6)}
.rowhead span{font-size:12.5px;color:#8794b3}
.spot-row{display:flex;gap:12px;overflow-x:auto;padding:2px 2px 10px;scrollbar-width:none;scroll-snap-type:x proximity}
.spot-row::-webkit-scrollbar{display:none}
.spot{--c:#7b8cf8;flex:0 0 196px;scroll-snap-align:start;display:flex;flex-direction:column;gap:8px;padding:8px;border:1px solid rgba(140,160,255,.16);border-radius:18px;background:linear-gradient(180deg,rgba(16,22,44,.9),rgba(8,11,22,.9));box-shadow:inset 0 1px 0 rgba(255,255,255,.05);transition:transform .18s,border-color .18s,box-shadow .18s}
.spot:hover{transform:translateY(-3px);border-color:var(--c);box-shadow:0 18px 38px -24px var(--c)}
.spot .sp{position:relative;display:block;aspect-ratio:16/10;border-radius:12px;overflow:hidden;background:#0b1020}
.spot .sp img{width:100%;height:100%;object-fit:cover}
.spot .sn{position:absolute;top:7px;inset-inline-start:7px;display:grid;place-items:center;min-width:26px;height:26px;padding:0 7px;border-radius:999px;background:rgba(5,8,18,.82);border:1px solid rgba(255,255,255,.18);color:#fff;font-size:12.5px;font-weight:900;line-height:1;backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px)}
.spot:first-child .sn{background:var(--grad);color:#050812;border-color:transparent}
.spot .st{display:block;min-width:0;padding:0 3px 3px}
.spot .st b{display:block;font-size:14px;font-weight:750;line-height:1.5;color:#f2f6ff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.spot .st em{display:block;font-style:normal;font-size:11.5px;color:#93a1c2;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}

/* ---------------------------------------------------------- search and chips */
.tools{position:sticky;top:8px;z-index:30;display:flex;align-items:center;gap:10px;margin:0 0 6px;padding:10px;border:1px solid rgba(140,160,255,.18);border-radius:18px;background:rgba(6,9,20,.88);backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px);box-shadow:0 22px 50px -34px #000,inset 0 1px 0 rgba(255,255,255,.06)}
.search{display:flex;align-items:center;gap:10px;flex:0 0 392px;min-width:0}
.search input{flex:1;min-width:0;width:100%;height:44px;padding:0 14px;padding-inline-start:42px;border:1px solid rgba(140,160,255,.22);border-radius:13px;background:rgba(10,14,28,.92) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='18' height='18' viewBox='0 0 24 24' fill='none' stroke='%2398a6c8' stroke-width='2' stroke-linecap='round'%3E%3Ccircle cx='11' cy='11' r='7'/%3E%3Cpath d='m20 20-3.5-3.5'/%3E%3C/svg%3E") no-repeat 14px center;color:var(--text);font-size:14px;outline:none;transition:border-color .18s,box-shadow .18s}
html[dir="rtl"] .search input{background-position:calc(100% - 14px) center}
.search input::placeholder{color:#7f8cab}
.search input:focus{border-color:rgba(95,227,255,.7);box-shadow:0 0 0 4px rgba(95,227,255,.14)}
.count{flex:0 0 auto;font-size:12.5px;color:#9fb0d4;white-space:nowrap}
.chips{display:flex;gap:7px;flex:1;min-width:0;overflow-x:auto;padding:2px;scrollbar-width:none}
.chips::-webkit-scrollbar{display:none}
.chip{flex:0 0 auto;display:inline-flex;align-items:center;gap:6px;padding:8px 14px;border:1px solid rgba(140,160,255,.18);border-radius:999px;background:rgba(12,16,32,.86);color:#ccd7ef;font-size:13px;line-height:1.5;cursor:pointer;white-space:nowrap;transition:border-color .16s,background .16s,color .16s,transform .16s}
.chip:hover{border-color:rgba(95,227,255,.55);color:#fff;transform:translateY(-1px)}
.chip b{font-size:11.5px;font-weight:700;color:#8a98bb}
.chip[aria-pressed="true"]{background:var(--grad);color:#050812;border-color:transparent;font-weight:750;box-shadow:0 12px 26px -12px rgba(95,227,255,.85)}
.chip[aria-pressed="true"] b{color:rgba(5,8,18,.66)}

/* ------------------------------------------------------------------ shelves */
.part{margin:30px 0 0}
.part[hidden]{display:none}
.part-head{position:relative;display:flex;align-items:center;flex-wrap:wrap;gap:6px 12px;margin:0 0 16px;padding:2px 0 14px;padding-inline-start:18px;border-bottom:1px solid rgba(123,140,248,.2)}
.part-head::before{content:"";position:absolute;inset-inline-start:0;top:6px;bottom:16px;width:4px;border-radius:4px;background:var(--grad);box-shadow:0 0 18px rgba(95,227,255,.55)}
#hosted-games .part-head::before{background:linear-gradient(180deg,#ffb454,#ff5fd2);box-shadow:0 0 18px rgba(255,95,210,.5)}
.part-head h2{display:flex;align-items:center;flex-wrap:wrap;gap:6px 10px;margin:0;font-size:clamp(21px,2.6vw,27px);font-weight:850;letter-spacing:-.025em;line-height:1.35;color:#f5f8ff}
html[dir="rtl"] .part-head h2{letter-spacing:0}
.part-head h2 span{display:inline-flex;align-items:center;padding:4px 11px;border:1px solid rgba(95,227,255,.32);border-radius:999px;background:rgba(95,227,255,.12);color:#cfe6ff;font-size:12px;font-weight:650;letter-spacing:0;line-height:1.5}
.part-head p{margin:0 0 0 auto;max-width:52ch;font-size:13px;line-height:1.7;color:#93a1c2}
.part .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(248px,1fr));gap:18px 16px}

/* -------------------------------------------------------------------- cards */
.card{--c:#7b8cf8;position:relative;display:flex;flex-direction:column;min-width:0;overflow:hidden;border:1px solid rgba(140,160,255,.13);border-radius:20px;background:linear-gradient(180deg,rgba(15,20,42,.78),rgba(8,11,22,.86));box-shadow:0 14px 34px -26px #000,inset 0 1px 0 rgba(255,255,255,.04);transition:transform .2s ease,border-color .2s ease,box-shadow .2s ease}
.card[hidden]{display:none}
.card:hover,.card:focus-within{transform:translateY(-5px);border-color:color-mix(in srgb,var(--c) 62%,transparent);box-shadow:0 26px 50px -24px var(--c),0 0 0 1px color-mix(in srgb,var(--c) 34%,transparent)}
.card .cover{position:relative;display:block;aspect-ratio:1/1;overflow:hidden;background:linear-gradient(150deg,color-mix(in srgb,var(--c) 26%,#0a0e1c),#070a14 72%)}
.card .cover img{width:100%;height:100%;object-fit:cover;transition:transform .5s ease}
.card:hover .cover img{transform:scale(1.06)}
.card .cover::after{content:"";position:absolute;inset:0;z-index:1;pointer-events:none;background:linear-gradient(180deg,rgba(5,7,16,0) 58%,rgba(5,7,16,.5))}
.card .rate{position:absolute;z-index:3;top:9px;inset-inline-end:9px;display:inline-flex;align-items:center;gap:3px;padding:4px 9px;border:1px solid rgba(255,255,255,.16);border-radius:999px;background:rgba(5,8,18,.76);color:var(--gold);font-size:11.5px;font-weight:750;line-height:1.4;backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px)}
.card .own{position:absolute;z-index:3;top:9px;inset-inline-start:9px;padding:4px 9px;border-radius:999px;background:linear-gradient(100deg,rgba(95,227,255,.94),rgba(155,123,255,.94));color:#050812;font-size:10.5px;font-weight:800;line-height:1.4;box-shadow:0 8px 18px -8px rgba(95,227,255,.8)}
.card .go{position:absolute;z-index:3;inset-inline-end:10px;bottom:10px;display:grid;place-items:center;width:38px;height:38px;border-radius:50%;background:var(--grad);color:#050812;font-size:13px;font-weight:800;opacity:0;transform:translateY(6px);box-shadow:0 10px 24px -8px rgba(95,227,255,.9);transition:opacity .18s,transform .18s}
.card:hover .go,.card:focus-within .go{opacity:1;transform:none}
.card .body{display:flex;flex-direction:column;flex:1;gap:3px;min-width:0;padding:11px 13px 13px}
.card .kind{margin:0;font-size:11px;font-weight:750;letter-spacing:.03em;color:#7fe6ff}
html[dir="rtl"] .card .kind{letter-spacing:0;font-size:11.5px}
.card h3{margin:0;font-size:15.5px;font-weight:750;line-height:1.45;letter-spacing:-.01em;color:#f2f6ff}
html[dir="rtl"] .card h3{line-height:1.55;letter-spacing:0}
.card h3 a{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.card h3 a::after{content:"";position:absolute;inset:0;z-index:4}
.card:hover h3 a{color:color-mix(in srgb,var(--c) 50%,#fff)}
.card h3 a:focus-visible{outline:2px solid #7be7ff;outline-offset:4px;border-radius:10px}
.card .byline{display:flex;flex-wrap:wrap;align-items:center;gap:4px 6px;margin:1px 0 0;font-size:11.5px;line-height:1.55;color:#a7b3cf}
.card .byline .ba{min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.card .byline .bl{flex:0 0 auto;display:inline-block;padding:1px 8px;border:1px solid rgba(123,140,248,.36);border-radius:999px;background:rgba(123,140,248,.18);color:#d2ddf7;font-size:11px;font-weight:700;line-height:1.6;white-space:nowrap}
.card .d{margin:2px 0 0;color:#98a6c6;font-size:12.5px;line-height:1.65;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.card .playline{display:none}
@media(hover:none){
  .card .go{opacity:1;transform:none;width:34px;height:34px;font-size:12px;inset-inline-end:8px;bottom:8px}
}

/* -------------------------------------------------------------- genre links */
.genres{margin:34px 0 0;padding:16px 18px 18px;border:1px solid rgba(140,160,255,.16);border-radius:20px;background:linear-gradient(180deg,rgba(14,18,36,.82),rgba(8,11,22,.86));box-shadow:inset 0 1px 0 rgba(255,255,255,.04)}
.genres h2{margin:0 0 12px;font-size:12.5px;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:#9aa8c8;line-height:1.5}
html[dir="rtl"] .genres h2{letter-spacing:0;text-transform:none;font-size:14.5px}
.genres .gl{display:flex;flex-wrap:wrap;gap:8px}
.genres .gl a{display:inline-flex;align-items:center;gap:6px;padding:7px 13px;border:1px solid rgba(140,160,255,.16);border-radius:999px;background:rgba(10,14,28,.7);color:#bcc9e7;font-size:13px;line-height:1.5;transition:border-color .16s,color .16s,background .16s}
.genres .gl a:hover{border-color:rgba(95,227,255,.5);color:#fff;background:rgba(15,22,44,.9)}
.genres .gl b{font-size:11.5px;font-weight:700;color:#7f8cad}

/* ---------------------------------------------------------------- week board */
.week{margin:22px 0 0;padding:16px 18px;border:1px solid rgba(140,160,255,.16);border-radius:20px;background:linear-gradient(180deg,rgba(15,20,40,.86),rgba(8,11,22,.88));box-shadow:inset 0 1px 0 rgba(255,255,255,.05),0 20px 48px -36px rgba(0,0,0,.9)}
.week-head{display:flex;align-items:baseline;gap:12px;margin:0 0 10px}
.week-head h2{margin:0;font-size:12.5px;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:#9aa8c8;line-height:1.5}
html[dir="rtl"] .week-head h2{letter-spacing:0;text-transform:none;font-size:15px}
.week-head a{margin-inline-start:auto;font-size:13px;font-weight:650;color:#9fb0ff}
.week-head a:hover{color:#fff}
.week-rows{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:8px}
.wrow{display:flex;align-items:center;gap:10px;padding:8px 11px;border:1px solid rgba(140,160,255,.14);border-radius:12px;background:rgba(10,14,28,.78);font-size:13.5px;transition:border-color .16s,transform .16s,background .16s}
.wrow:hover{border-color:rgba(95,227,255,.5);background:rgba(15,22,44,.92);transform:translateY(-1px)}
.wrow .m{width:20px;text-align:center;font-size:15px;filter:drop-shadow(0 0 8px rgba(255,209,102,.35))}
.wrow .av{width:26px;height:26px;border-radius:50%;flex:0 0 auto;background:#131a2e}
.wrow .nm{font-weight:650;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.wrow .pt{margin-inline-start:auto;color:var(--mint);font-weight:750;font-variant-numeric:tabular-nums}
.week .empty{margin:0;font-size:13.5px;color:#9aa6c4}
.week-retry{font:inherit;font-size:12.5px;font-weight:750;color:#06101f;background:var(--grad);border:0;border-radius:999px;padding:5px 13px;margin-inline-start:6px;cursor:pointer}
.week-retry:hover{filter:brightness(1.08)}

/* ---------------------------------------------------------- empty, note, foot */
.empty{margin:26px 0 0;padding:16px 18px;border:1px dashed rgba(140,160,255,.3);border-radius:16px;background:rgba(10,14,28,.5);color:#a5b3d2;font-size:14px;line-height:1.8}
.empty a{color:#9fb0ff;text-decoration:underline;text-decoration-color:rgba(159,176,255,.4)}
.empty[hidden]{display:none}
.note{margin:26px 0 0;padding:16px 18px;border:1px solid rgba(140,160,255,.14);border-radius:18px;background:linear-gradient(180deg,rgba(14,18,36,.8),rgba(8,11,22,.86));color:#a9b5d1;font-size:13.5px;line-height:1.85}
.note b{color:#e6ecfa;font-weight:700}
.note a{color:#9fb0ff;text-decoration:underline;text-decoration-color:rgba(159,176,255,.4)}
footer{margin:26px 0 0;padding-top:18px;border-top:1px solid rgba(140,160,255,.16);color:#8b97b5;font-size:13.5px;line-height:1.9}
footer a{color:#a8b8ff}
footer a:hover{color:#fff}

/* ------------------------------------------------------------- small screens */
@media(max-width:1020px){
  .hero{grid-template-columns:1fr;gap:22px;min-height:0;padding:30px 28px}
  .hero-stack{grid-template-columns:repeat(6,minmax(0,1fr));gap:8px;padding:0}
  .hero-stack .hs{border-radius:12px;transform:none}
  .hero-sub{max-width:60ch}
}
@media(max-width:860px){
  .tools{flex-wrap:wrap;gap:8px;top:6px;padding:9px}
  .search{flex:1 1 100%}
  .search .count{display:none}
  .chips{flex:1 1 100%}
}
@media(max-width:760px){
  .wrap{padding:16px 14px 54px}
  .top{margin:0 0 14px;padding:7px 10px;border-radius:16px;font-size:13px;gap:4px 8px}
  .top .brand{font-size:14.5px}
  .top .blogo{width:26px;height:26px;border-radius:8px}
  .top nav{gap:2px}
  .top nav a{padding:5px 9px;font-size:13px}
  .hero{gap:18px;padding:22px 17px 20px;margin:0 0 18px;border-radius:22px}
  .hero .eyebrow{margin-bottom:10px;padding:5px 11px;font-size:10.5px}
  html[dir="rtl"] .hero .eyebrow{font-size:11.5px}
  h1{margin-bottom:8px;font-size:clamp(27px,8vw,36px)}
  html[dir="rtl"] h1{line-height:1.25}
  .hero-sub{font-size:13.5px;line-height:1.75}
  .hero-pills{gap:6px;margin-top:14px}
  .hero-pills span{gap:5px;padding:5px 10px;font-size:11.5px}
  .hero-pills span:nth-child(n+4){display:none}
  .hero-pills b{font-size:13px}
  .cta{gap:8px;margin-top:16px}
  .cta a,.cta button{padding:10px 15px;font-size:13.5px}
  .hero-stack{grid-template-columns:repeat(4,minmax(0,1fr));gap:7px}
  .hero-stack .hs:nth-child(n+5){display:none}
  .rowhead{margin-bottom:9px}
  .rowhead h2{font-size:17px}
  .rowhead span{display:none}
  .spot{flex:0 0 164px;padding:7px;border-radius:15px}
  .spot .st b{font-size:13px}
  .spot .st em{font-size:10.5px}
  .part{margin:24px 0 0}
  .part-head{gap:4px 8px;margin-bottom:13px;padding-bottom:11px;padding-inline-start:14px}
  .part-head::before{top:4px;bottom:13px;width:3px}
  .part-head h2{font-size:20px}
  .part-head h2 span{padding:3px 9px;font-size:11.5px}
  .part-head p{flex-basis:100%;max-width:none;margin:0;font-size:12.5px}
  .part .grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:12px 11px}
  .card{border-radius:16px}
  .card .body{padding:9px 10px 11px}
  .card h3{font-size:14px;line-height:1.45}
  .card .kind{font-size:10.5px}
  .card .d{display:none}
  .card .byline{font-size:10.5px;gap:3px 5px}
  .card .byline .bl{padding:1px 7px;font-size:10px}
  .card .rate{top:7px;inset-inline-end:7px;padding:3px 8px;font-size:10.5px}
  .card .own{top:7px;inset-inline-start:7px;padding:3px 8px;font-size:10px}
  .genres{margin-top:24px;padding:13px 13px 15px;border-radius:18px}
  .genres .gl{gap:6px}
  .genres .gl a{padding:6px 11px;font-size:12.5px}
  .week{margin-top:20px;padding:13px}
  .week-rows{grid-template-columns:1fr;gap:7px}
  .note{margin-top:20px;padding:14px 15px;font-size:13px}
  footer{margin-top:20px;font-size:13px}
}
@media(prefers-reduced-motion:reduce){
  html{scroll-behavior:auto}
  *,*::before,*::after{animation:none!important}
  .card,.card .cover img,.spot{transition:none}
}
@keyframes aq-drift{
  from{transform:translate3d(0,0,0) scale(1);opacity:.75}
  to{transform:translate3d(-26px,18px,0) scale(1.12);opacity:1}
}
@keyframes aq-shift{
  from{background-position:0% 50%}
  to{background-position:220% 50%}
}
"""

FONT_EN = "-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif"
FONT_AR = ("-apple-system,BlinkMacSystemFont,'Segoe UI',Tahoma,'Noto Kufi Arabic',"
           "'IBM Plex Sans Arabic',Arial,sans-serif")

# The six covers on the hero wall: our own games, picked for colour.
HERO_COVERS = ["level-liar", "echo-cosmos", "sky-isles", "neon-vortex",
               "echo-survivors", "tiny-planet"]
