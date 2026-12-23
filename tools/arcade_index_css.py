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
.wrap{max-width:1320px;margin:0 auto;padding:22px 24px 80px}

/* ------------------------------------------------------------------ top bar */
.top{display:flex;align-items:center;gap:8px 14px;flex-wrap:wrap;margin:0 0 22px;padding:10px 18px;border:1px solid rgba(140,160,255,.18);border-radius:999px;background:rgba(10,14,28,.72);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);box-shadow:0 18px 40px -30px rgba(0,0,0,.9),inset 0 1px 0 rgba(255,255,255,.05);font-size:15px;color:#a3aecb}
.top .brand{display:inline-flex;align-items:center;gap:10px;font-weight:800;color:#f4f7ff;font-size:17px;letter-spacing:-.02em}
.top .blogo{width:32px;height:32px;border-radius:10px;box-shadow:0 0 20px rgba(95,227,255,.5)}
.top nav{margin-inline-start:auto;display:flex;gap:4px;flex-wrap:wrap}
.top nav a{padding:7px 13px;border-radius:999px;color:#b9c6ea;font-size:15px;transition:background .18s,color .18s}
.top nav a:hover{background:rgba(123,140,248,.16);color:#fff}

/* --------------------------------------------------------------------- hero */
.hero{position:relative;overflow:hidden;display:grid;grid-template-columns:minmax(0,1.02fr) minmax(0,.98fr);align-items:center;gap:34px;min-height:460px;padding:46px 48px;margin:0 0 30px;border:1px solid rgba(123,140,248,.4);border-radius:36px;background:linear-gradient(100deg,rgba(4,5,11,.97) 0%,rgba(6,9,22,.86) 46%,rgba(8,11,30,.6) 100%),radial-gradient(64% 130% at 8% 0%,rgba(78,213,255,.34),transparent 62%),radial-gradient(60% 130% at 94% 110%,rgba(158,109,247,.44),transparent 64%),#05060f;box-shadow:0 44px 100px -48px rgba(78,213,255,.6),0 34px 100px -44px rgba(158,109,247,.75),inset 0 1px 0 rgba(255,255,255,.1)}
.hero::before{content:"";position:absolute;inset:0;pointer-events:none;background:repeating-linear-gradient(90deg,rgba(255,255,255,.03) 0 1px,transparent 1px 78px),linear-gradient(180deg,transparent 60%,rgba(5,7,16,.4));-webkit-mask-image:radial-gradient(92% 85% at 50% 0,#000 20%,transparent 94%);mask-image:radial-gradient(92% 85% at 50% 0,#000 20%,transparent 94%)}
.hero::after{content:"";position:absolute;z-index:0;top:-180px;inset-inline-end:-90px;width:460px;height:460px;border-radius:50%;background:radial-gradient(circle,rgba(95,227,255,.3),transparent 66%);filter:blur(8px);pointer-events:none;animation:aq-drift 10s ease-in-out infinite alternate}
.hero-copy{position:relative;z-index:2;min-width:0}
.hero .eyebrow{display:inline-flex;align-items:center;gap:9px;margin:0 0 16px;padding:7px 16px;border:1px solid rgba(123,140,248,.34);border-radius:999px;background:linear-gradient(90deg,rgba(95,227,255,.16),rgba(192,132,255,.16));font-size:12px;font-weight:750;letter-spacing:.1em;text-transform:uppercase;color:#d7e9ff;line-height:1.5}
.hero .eyebrow i{display:inline-block;width:20px;height:2px;border-radius:2px;background:var(--grad)}
html[dir="rtl"] .hero .eyebrow{letter-spacing:0;text-transform:none;font-size:13px}
h1{margin:0 0 14px;font-size:clamp(40px,5vw,66px);line-height:1.02;letter-spacing:-.045em;font-weight:900;color:#f7f9ff;text-shadow:0 18px 50px rgba(0,0,0,.6)}
html[dir="rtl"] h1{line-height:1.2;letter-spacing:-.015em}
h1 span{background:linear-gradient(100deg,#6be6ff,#8b9bff 45%,#d39bff 75%,#6be6ff);background-size:220% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 0 26px rgba(123,140,248,.4));animation:aq-shift 9s linear infinite}
.hero-sub{margin:0;max-width:44ch;color:#c3cfe8;font-size:17px;line-height:1.75}
.hero-pills{display:flex;flex-wrap:wrap;gap:9px;margin:22px 0 0}
.hero-pills span{display:inline-flex;align-items:center;gap:8px;padding:8px 16px;border:1px solid rgba(140,160,255,.22);border-radius:999px;background:rgba(12,16,32,.76);font-size:14px;color:#b3c0dd;line-height:1.5}
.hero-pills b{font-size:17px;font-weight:850;letter-spacing:-.01em;color:#fff}
.hero-pills span:nth-child(1) b{color:#5fe3ff}
.hero-pills span:nth-child(2) b{color:#c4a8ff}
.hero-pills span:nth-child(3) b{color:#ffd166}
.hero-pills span:nth-child(4) b{color:#8ef0c0}
.hero-pills span:nth-child(5) b{color:#ff9ada}
.cta{position:relative;z-index:2;display:flex;flex-wrap:wrap;gap:12px;margin:28px 0 0}
.cta a,.cta button{display:inline-flex;align-items:center;gap:8px;font-weight:800;font-size:15.5px;padding:14px 26px;border-radius:999px;line-height:1.4;transition:transform .18s,box-shadow .18s,filter .18s,background .18s,border-color .18s,color .18s}
.cta .go{background:var(--grad);color:#050812;box-shadow:0 20px 42px -14px rgba(95,227,255,.9),inset 0 1px 0 rgba(255,255,255,.45)}
.cta .go:hover{transform:translateY(-2px);filter:brightness(1.08);box-shadow:0 24px 50px -14px rgba(155,123,255,.9)}
.cta .alt{border:1px solid rgba(255,255,255,.24);color:#eef3ff;background:rgba(255,255,255,.06)}
.cta .alt:hover{background:rgba(123,140,248,.2);border-color:rgba(123,140,248,.62);color:#fff;transform:translateY(-2px)}
.cta .rand{border:1px dashed rgba(95,227,255,.5);color:#d6e6ff;background:rgba(10,14,28,.72)}
.cta .rand:hover{border-color:#5fe3ff;color:#fff;background:rgba(95,227,255,.14);transform:translateY(-2px)}
.cta button[hidden]{display:none}

/* cover wall inside the hero */
.hero-stack{position:relative;z-index:2;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;align-self:center;padding:8px 6px}
.hero-stack::before{content:"";position:absolute;inset:-18%;z-index:-1;background:radial-gradient(closest-side,rgba(155,123,255,.46),transparent 72%);filter:blur(28px);pointer-events:none}
.hero-stack .hs{position:relative;aspect-ratio:1/1;border-radius:22px;overflow:hidden;border:2px solid rgba(255,255,255,.18);background:#0b1020;box-shadow:0 26px 54px -20px rgba(0,0,0,.95),0 0 0 1px rgba(255,255,255,.05)}
.hero-stack .hs img{width:100%;height:100%;object-fit:cover}
.hero-stack .hs::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 58%,rgba(5,7,16,.55));pointer-events:none}
.hero-stack .hs:nth-child(1){transform:rotate(-5deg) translateY(10px)}
.hero-stack .hs:nth-child(2){transform:translateY(-8px)}
.hero-stack .hs:nth-child(3){transform:rotate(5deg) translateY(12px)}
.hero-stack .hs:nth-child(4){transform:rotate(-3deg) translateY(-2px)}
.hero-stack .hs:nth-child(5){transform:translateY(-10px)}
.hero-stack .hs:nth-child(6){transform:rotate(4deg) translateY(10px)}

/* --------------------------------------------------------- the leaders: top */
.rowhead{display:flex;align-items:baseline;justify-content:space-between;flex-wrap:wrap;gap:4px 12px;margin:0 0 16px}
.rowhead h2{display:flex;align-items:center;gap:11px;margin:0;font-size:clamp(24px,2.8vw,34px);font-weight:900;letter-spacing:-.03em;line-height:1.3;color:#f5f8ff}
html[dir="rtl"] .rowhead h2{letter-spacing:0}
.rowhead h2::before{content:"";width:5px;height:28px;border-radius:5px;background:linear-gradient(180deg,#ffd166,#ff5fd2);box-shadow:0 0 18px rgba(255,95,210,.55)}
.rowhead span{font-size:14px;color:#93a1c2}
.trend{margin:0 0 34px}

.champs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
.champ{--c:#7b8cf8;--med:#ffd166;position:relative;display:flex;flex-direction:column;overflow:hidden;border:2px solid color-mix(in srgb,var(--med) 46%,rgba(140,160,255,.18));border-radius:26px;background:linear-gradient(180deg,rgba(18,24,48,.94),rgba(8,11,22,.96));box-shadow:0 30px 66px -34px var(--c),inset 0 1px 0 rgba(255,255,255,.07);transition:transform .2s ease,box-shadow .2s ease,border-color .2s ease}
.champ:hover{transform:translateY(-7px);border-color:var(--med);box-shadow:0 40px 80px -30px var(--c)}
.champ.c1{--med:#ffd166}
.champ.c2{--med:#cbd5e1}
.champ.c3{--med:#e8a46c}
.champ .art{position:relative;display:block;aspect-ratio:16/10;overflow:hidden;background:#0b1020}
.champ .art img{width:100%;height:100%;object-fit:cover;transition:transform .55s ease}
.champ:hover .art img{transform:scale(1.06)}
.champ .art::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(5,7,16,0) 46%,rgba(5,7,16,.82));pointer-events:none}
.champ .medal{position:absolute;z-index:2;top:14px;inset-inline-start:14px;display:grid;place-items:center;width:54px;height:54px;border-radius:50%;font-size:24px;font-weight:900;line-height:1;color:#1b1300;background:linear-gradient(150deg,#fff0b8,var(--med) 55%,#f0a020);border:2px solid rgba(255,255,255,.75);box-shadow:0 14px 30px -10px var(--med),0 0 26px color-mix(in srgb,var(--med) 60%,transparent)}
.champ.c2 .medal{background:linear-gradient(150deg,#ffffff,#cbd5e1 55%,#94a3b8);color:#0f172a}
.champ.c3 .medal{background:linear-gradient(150deg,#ffe0c2,#e8a46c 55%,#b86f3a);color:#2a1505}
.champ .info{display:flex;flex-direction:column;align-items:flex-start;gap:6px;padding:15px 18px 18px}
.champ .kind{font-size:12.5px;font-weight:750;color:#8fe8ff}
.champ .info b{font-size:23px;font-weight:850;line-height:1.35;color:#f6f9ff}
html[dir="rtl"] .champ .info b{line-height:1.5}
.champ .info em{font-style:normal;font-size:14px;line-height:1.7;color:#a9b6d4;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.champ .play{display:inline-flex;align-items:center;gap:8px;margin-top:9px;padding:10px 20px;border-radius:999px;background:var(--grad);color:#050812;font-size:14px;font-weight:800;box-shadow:0 14px 28px -12px rgba(95,227,255,.85);transition:filter .18s,transform .18s}
.champ:hover .play{filter:brightness(1.08);transform:translateY(-1px)}

.challengers{display:flex;gap:14px;margin-top:16px;padding:2px 2px 10px;overflow-x:auto;scrollbar-width:none;scroll-snap-type:x proximity}
.challengers::-webkit-scrollbar{display:none}
.chall{--c:#7b8cf8;position:relative;flex:0 0 204px;scroll-snap-align:start;display:flex;flex-direction:column;gap:8px;padding:9px;border:1px solid rgba(140,160,255,.16);border-radius:20px;background:linear-gradient(180deg,rgba(16,22,44,.9),rgba(8,11,22,.92));box-shadow:inset 0 1px 0 rgba(255,255,255,.05);transition:transform .18s,border-color .18s,box-shadow .18s}
.chall:hover{transform:translateY(-4px);border-color:var(--c);box-shadow:0 22px 44px -24px var(--c)}
.chall .art{position:relative;display:block;aspect-ratio:1/1;border-radius:13px;overflow:hidden;background:#0b1020}
.chall .art img{width:100%;height:100%;object-fit:cover;transition:transform .45s ease}
.chall:hover .art img{transform:scale(1.06)}
.chall .rank{position:absolute;top:8px;inset-inline-start:8px;display:grid;place-items:center;min-width:30px;height:30px;padding:0 8px;border-radius:999px;font-size:14px;font-weight:900;line-height:1;color:#fff;background:rgba(5,8,18,.84);border:1px solid rgba(255,255,255,.22);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px)}
.chall .meta{display:block;min-width:0;padding:0 3px 3px}
.chall b{display:block;font-size:15px;font-weight:750;line-height:1.5;color:#f2f6ff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.chall em{display:block;font-style:normal;font-size:12.5px;color:#93a1c2;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}

/* --------------------------------------------------- weekly leaders podium */
.week{position:relative;margin:0 0 30px;padding:22px 24px 24px;border:1px solid rgba(140,160,255,.18);border-radius:28px;background:linear-gradient(180deg,rgba(17,23,46,.9),rgba(8,11,22,.94));box-shadow:0 30px 70px -44px #000,inset 0 1px 0 rgba(255,255,255,.06);overflow:hidden}
.week::before{content:"";position:absolute;inset:0 0 auto;height:170px;pointer-events:none;background:radial-gradient(50% 100% at 50% 0,rgba(155,123,255,.22),transparent 72%)}
.week-head{position:relative;display:flex;align-items:baseline;gap:12px;margin:0 0 16px}
.week-head h2{display:flex;align-items:center;gap:10px;margin:0;font-size:clamp(19px,2.2vw,25px);font-weight:900;letter-spacing:-.02em;color:#f5f8ff;line-height:1.4}
html[dir="rtl"] .week-head h2{letter-spacing:0}
.week-head h2::before{content:"";width:5px;height:22px;border-radius:5px;background:var(--grad);box-shadow:0 0 16px rgba(95,227,255,.6)}
.week-head a{margin-inline-start:auto;font-size:14.5px;font-weight:700;color:#9fb0ff;padding:6px 14px;border:1px solid rgba(140,160,255,.24);border-radius:999px;transition:border-color .16s,color .16s,background .16s}
.week-head a:hover{color:#fff;border-color:rgba(95,227,255,.55);background:rgba(95,227,255,.1)}
.week-rows{position:relative;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.wrow{--med:#8fa0c4;position:relative;display:flex;flex-direction:column;align-items:center;gap:6px;text-align:center;padding:20px 14px 18px;overflow:hidden;border:1px solid rgba(140,160,255,.18);border-radius:22px;background:linear-gradient(180deg,rgba(18,24,48,.92),rgba(8,11,22,.96));box-shadow:inset 0 1px 0 rgba(255,255,255,.06);transition:transform .18s,border-color .18s,box-shadow .18s}
.wrow::before{content:"";position:absolute;inset:0 0 auto;height:96px;pointer-events:none;background:radial-gradient(60% 100% at 50% 0,color-mix(in srgb,var(--med) 42%,transparent),transparent 72%)}
.wrow:hover{transform:translateY(-4px);border-color:var(--med);box-shadow:0 24px 50px -26px var(--med)}
.wrow:nth-child(1){--med:#ffd166;border-color:rgba(255,209,102,.55);box-shadow:0 24px 54px -26px rgba(255,209,102,.7),inset 0 1px 0 rgba(255,255,255,.1)}
.wrow:nth-child(2){--med:#cbd5e1;border-color:rgba(203,213,225,.45)}
.wrow:nth-child(3){--med:#e8a46c;border-color:rgba(232,164,108,.48)}
.wrow .m{position:relative;font-size:26px;line-height:1;filter:drop-shadow(0 6px 14px rgba(0,0,0,.5))}
.wrow .av{position:relative;width:84px;height:84px;border-radius:50%;object-fit:cover;background:#131a2e;border:3px solid var(--med);box-shadow:0 0 0 6px color-mix(in srgb,var(--med) 20%,transparent),0 16px 32px -14px var(--med)}
.wrow .nm{position:relative;max-width:100%;font-size:17px;font-weight:850;line-height:1.45;color:#f5f8ff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.wrow .pt{position:relative;font-size:22px;font-weight:900;line-height:1.3;color:var(--mint);font-variant-numeric:tabular-nums}
html[lang="ar"] .wrow .pt::after{content:" نقطة";font-size:12px;font-weight:650;color:#8fa0c4}
html[lang="en"] .wrow .pt::after{content:" pts";font-size:12px;font-weight:650;color:#8fa0c4}
.week .empty{position:relative;margin:0;font-size:14px;color:#9aa6c4}
.week-note{margin:10px 0 0;font-size:12.5px;color:#8f9dbe}
.week-retry{font:inherit;font-size:13px;font-weight:750;color:#06101f;background:var(--grad);border:0;border-radius:999px;padding:6px 15px;margin-inline-start:6px;cursor:pointer}
.week-retry:hover{filter:brightness(1.08)}

/* ---------------------------------------------------------- search and chips */
.tools{position:sticky;top:8px;z-index:30;display:flex;align-items:center;gap:10px;margin:0 0 6px;padding:10px;border:1px solid rgba(140,160,255,.2);border-radius:20px;background:rgba(6,9,20,.9);backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px);box-shadow:0 22px 50px -34px #000,inset 0 1px 0 rgba(255,255,255,.06)}
.search{display:flex;align-items:center;gap:10px;flex:0 0 400px;min-width:0}
.search input{flex:1;min-width:0;width:100%;height:48px;padding:0 16px;padding-inline-start:46px;border:1px solid rgba(140,160,255,.24);border-radius:14px;background:rgba(10,14,28,.94) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='19' height='19' viewBox='0 0 24 24' fill='none' stroke='%2398a6c8' stroke-width='2' stroke-linecap='round'%3E%3Ccircle cx='11' cy='11' r='7'/%3E%3Cpath d='m20 20-3.5-3.5'/%3E%3C/svg%3E") no-repeat 15px center;color:var(--text);font-size:15px;outline:none;transition:border-color .18s,box-shadow .18s}
html[dir="rtl"] .search input{background-position:calc(100% - 15px) center}
.search input::placeholder{color:#7f8cab}
.search input:focus{border-color:rgba(95,227,255,.7);box-shadow:0 0 0 4px rgba(95,227,255,.14)}
.count{flex:0 0 auto;font-size:13px;color:#9fb0d4;white-space:nowrap}
.chips{display:flex;gap:8px;flex:1;min-width:0;overflow-x:auto;padding:2px;scrollbar-width:none}
.chips::-webkit-scrollbar{display:none}
.chip{flex:0 0 auto;display:inline-flex;align-items:center;gap:7px;padding:10px 16px;border:1px solid rgba(140,160,255,.18);border-radius:999px;background:rgba(12,16,32,.86);color:#ccd7ef;font-size:14px;line-height:1.5;cursor:pointer;white-space:nowrap;transition:border-color .16s,background .16s,color .16s,transform .16s}
.chip:hover{border-color:rgba(95,227,255,.55);color:#fff;transform:translateY(-1px)}
.chip b{font-size:12.5px;font-weight:700;color:#8a98bb}
.chip[aria-pressed="true"]{background:var(--grad);color:#050812;border-color:transparent;font-weight:800;box-shadow:0 14px 28px -12px rgba(95,227,255,.85)}
.chip[aria-pressed="true"] b{color:rgba(5,8,18,.66)}

/* ------------------------------------------------------------------ shelves */
.part{margin:40px 0 0}
.part[hidden]{display:none}
.part-head{position:relative;display:flex;align-items:center;flex-wrap:wrap;gap:8px 14px;margin:0 0 20px;padding:2px 0 16px;padding-inline-start:22px;border-bottom:1px solid rgba(123,140,248,.22)}
.part-head::before{content:"";position:absolute;inset-inline-start:0;top:6px;bottom:18px;width:5px;border-radius:5px;background:var(--grad);box-shadow:0 0 20px rgba(95,227,255,.6)}
#hosted-games .part-head::before{background:linear-gradient(180deg,#ffb454,#ff5fd2);box-shadow:0 0 20px rgba(255,95,210,.55)}
.part-head h2{display:flex;align-items:center;flex-wrap:wrap;gap:8px 12px;margin:0;font-size:clamp(26px,3vw,36px);font-weight:900;letter-spacing:-.03em;line-height:1.25;color:#f5f8ff}
html[dir="rtl"] .part-head h2{letter-spacing:0}
.part-head h2 span{display:inline-flex;align-items:center;padding:5px 13px;border:1px solid rgba(95,227,255,.34);border-radius:999px;background:rgba(95,227,255,.12);color:#cfe6ff;font-size:13px;font-weight:650;letter-spacing:0;line-height:1.5}
.part-head p{margin:0 0 0 auto;max-width:48ch;font-size:14.5px;line-height:1.7;color:#93a1c2}
.part .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:24px 20px}

/* -------------------------------------------------------------------- cards */
.card{--c:#7b8cf8;position:relative;display:flex;flex-direction:column;min-width:0;overflow:hidden;border:1px solid rgba(140,160,255,.14);border-radius:24px;background:linear-gradient(180deg,rgba(15,20,42,.8),rgba(8,11,22,.88));box-shadow:0 18px 40px -30px #000,inset 0 1px 0 rgba(255,255,255,.05);transition:transform .2s ease,border-color .2s ease,box-shadow .2s ease}
.card[hidden]{display:none}
.card:hover,.card:focus-within{transform:translateY(-6px);border-color:color-mix(in srgb,var(--c) 64%,transparent);box-shadow:0 34px 60px -26px var(--c),0 0 0 1px color-mix(in srgb,var(--c) 36%,transparent)}
.card .cover{position:relative;display:block;aspect-ratio:1/1;overflow:hidden;background:linear-gradient(150deg,color-mix(in srgb,var(--c) 26%,#0a0e1c),#070a14 72%)}
.card .cover img{width:100%;height:100%;object-fit:cover;transition:transform .5s ease}
.card:hover .cover img{transform:scale(1.06)}
.card .cover::after{content:"";position:absolute;inset:0;z-index:1;pointer-events:none;background:linear-gradient(180deg,rgba(5,7,16,0) 60%,rgba(5,7,16,.5))}
.card .score{position:absolute;z-index:3;top:12px;inset-inline-end:12px;display:inline-flex;align-items:center;gap:4px;padding:6px 12px;border:1px solid rgba(255,255,255,.18);border-radius:999px;background:rgba(5,8,18,.78);color:var(--gold);font-size:13px;font-weight:800;line-height:1.4;backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px)}
.card .own{position:absolute;z-index:3;top:12px;inset-inline-start:12px;padding:6px 12px;border-radius:999px;background:linear-gradient(100deg,rgba(95,227,255,.95),rgba(155,123,255,.95));color:#050812;font-size:11.5px;font-weight:850;line-height:1.4;box-shadow:0 10px 22px -8px rgba(95,227,255,.85)}
.card .go{position:absolute;z-index:3;inset-inline-end:14px;bottom:14px;display:grid;place-items:center;width:48px;height:48px;border-radius:50%;background:var(--grad);color:#050812;font-size:16px;font-weight:800;opacity:0;transform:translateY(6px);box-shadow:0 12px 28px -8px rgba(95,227,255,.95);transition:opacity .18s,transform .18s}
.card:hover .go,.card:focus-within .go{opacity:1;transform:none}
.card .body{display:flex;flex-direction:column;flex:1;gap:5px;min-width:0;padding:15px 17px 18px}
.card .kind{margin:0;font-size:12.5px;font-weight:750;letter-spacing:.03em;color:#7fe6ff}
html[dir="rtl"] .card .kind{letter-spacing:0;font-size:13px}
.card h3{margin:0;font-size:19px;font-weight:800;line-height:1.4;letter-spacing:-.015em;color:#f3f7ff}
html[dir="rtl"] .card h3{line-height:1.5;letter-spacing:0}
.card h3 a{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.card h3 a::after{content:"";position:absolute;inset:0;z-index:4}
.card:hover h3 a{color:color-mix(in srgb,var(--c) 50%,#fff)}
.card h3 a:focus-visible{outline:2px solid #7be7ff;outline-offset:4px;border-radius:10px}
.card .byline{display:flex;flex-wrap:wrap;align-items:center;gap:5px 7px;margin:0;font-size:12.5px;line-height:1.55;color:#a7b3cf}
.card .byline .ba{min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.card .byline .bl{flex:0 0 auto;display:inline-block;padding:1px 9px;border:1px solid rgba(123,140,248,.36);border-radius:999px;background:rgba(123,140,248,.18);color:#d2ddf7;font-size:12px;font-weight:700;line-height:1.65;white-space:nowrap}
.card .d{margin:2px 0 0;color:#9dabca;font-size:14px;line-height:1.7;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.card .playline{display:none}
@media(hover:none){
  .card .go{opacity:1;transform:none;width:40px;height:40px;font-size:13px;inset-inline-end:10px;bottom:10px}
}

/* ------------------------------------------- card footer: details + my list */
.card .card-foot{position:relative;z-index:6;display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:auto;padding-top:9px;border-top:1px solid rgba(123,140,248,.16)}
.card .about{display:inline-flex;align-items:center;gap:5px;font-size:12.5px;font-weight:650;color:#9fb0ff;padding:4px 2px;border-radius:8px;transition:color .16s}
.card .about:hover{color:#fff;text-decoration:underline;text-underline-offset:3px}
.card .about:focus-visible{outline:2px solid #7be7ff;outline-offset:3px}
.card .fav{display:grid;place-items:center;width:34px;height:34px;border-radius:50%;border:1px solid rgba(140,160,255,.26);background:rgba(10,14,28,.8);color:#7c87a4;font-size:16px;line-height:1;cursor:pointer;transition:color .15s,border-color .15s,background .15s,transform .15s}
.card .fav:hover{color:#ff8fb8;border-color:rgba(255,143,184,.6);transform:scale(1.08)}
.card .fav.on{color:#ff5f93;border-color:rgba(255,95,147,.7);background:rgba(255,95,147,.14)}
.card .fav:focus-visible{outline:2px solid #7be7ff;outline-offset:2px}

/* ------------------------------------------ continue playing + live ratings */
.recent{margin:0 0 30px}
.recent .rowhead h2::before{background:linear-gradient(180deg,#8ef0c0,#5fe3ff);box-shadow:0 0 18px rgba(95,227,255,.5)}
.recent-row{display:flex;gap:12px;overflow-x:auto;padding:2px 2px 10px;scrollbar-width:none;scroll-snap-type:x proximity}
.recent-row::-webkit-scrollbar{display:none}
.rgame{flex:0 0 auto;scroll-snap-align:start;display:flex;align-items:center;gap:11px;padding:8px 16px 8px 8px;border:1px solid rgba(140,160,255,.2);border-radius:18px;background:linear-gradient(180deg,rgba(16,22,44,.9),rgba(8,11,22,.92));transition:transform .18s,border-color .18s,box-shadow .18s}
html[dir="rtl"] .rgame{padding:8px 8px 8px 16px}
.rgame:hover{transform:translateY(-3px);border-color:rgba(95,227,255,.6);box-shadow:0 20px 40px -24px rgba(95,227,255,.8)}
.rgame .art{flex:0 0 auto;width:58px;height:58px;border-radius:13px;overflow:hidden;background:#0b1020}
.rgame .art img{width:100%;height:100%;object-fit:cover}
.rgame .meta{display:flex;flex-direction:column;gap:1px;min-width:0}
.rgame b{font-size:14.5px;font-weight:800;color:#f3f7ff;white-space:nowrap;max-width:150px;overflow:hidden;text-overflow:ellipsis}
.rgame em{font-style:normal;font-size:12px;font-weight:700;color:#8ef0c0}
.rgame:focus-visible{outline:2px solid #7be7ff;outline-offset:3px}
.champ .kind .ed,.chall .ed{color:#ffd166;font-weight:650}
.champ .kind .pl,.chall .pl{color:#8ef0c0;font-weight:750}

/* ----------------------------------------------------- rate the arcade panel */
.siterate{display:flex;align-items:center;flex-wrap:wrap;gap:12px 26px;margin:30px 0 0;padding:18px 22px;border:1px solid rgba(140,160,255,.16);border-radius:24px;background:linear-gradient(180deg,rgba(14,18,36,.84),rgba(8,11,22,.9))}
.siterate .sr-copy{flex:1 1 260px;min-width:0}
.siterate h2{margin:0 0 4px;font-size:20px;font-weight:850;letter-spacing:-.01em;color:#f5f8ff;line-height:1.4}
html[dir="rtl"] .siterate h2{letter-spacing:0}
.siterate p{margin:0;font-size:13.5px;line-height:1.75;color:#93a1c2}
.siterate .rate{flex:1 1 300px;max-width:440px;min-width:0}
.site-rev{flex:1 1 100%;width:100%;border-top:1px solid rgba(123,140,248,.16);padding-top:12px}
.site-rev summary{cursor:pointer;font-size:14px;font-weight:750;color:#c3d0ec;list-style:none;display:flex;align-items:center;gap:8px;padding:4px 0}
.site-rev summary::-webkit-details-marker{display:none}
.site-rev summary::before{content:"✍";font-size:15px}
.site-rev summary:hover{color:#fff}
.site-rev[open] summary{margin-bottom:8px}
.site-rev summary:focus-visible{outline:2px solid #7be7ff;outline-offset:3px;border-radius:8px}

/* -------------------------------------------------------------- genre links */
.genres{margin:44px 0 0;padding:20px 22px 22px;border:1px solid rgba(140,160,255,.16);border-radius:26px;background:linear-gradient(180deg,rgba(14,18,36,.84),rgba(8,11,22,.9));box-shadow:inset 0 1px 0 rgba(255,255,255,.04)}
.genres h2{margin:0 0 14px;font-size:14px;font-weight:850;letter-spacing:.12em;text-transform:uppercase;color:#9aa8c8;line-height:1.5}
html[dir="rtl"] .genres h2{letter-spacing:0;text-transform:none;font-size:17px}
.genres .gl{display:flex;flex-wrap:wrap;gap:9px}
.genres .gl a{display:inline-flex;align-items:center;gap:7px;padding:9px 16px;border:1px solid rgba(140,160,255,.18);border-radius:999px;background:rgba(10,14,28,.72);color:#c3d0ec;font-size:14px;line-height:1.5;transition:border-color .16s,color .16s,background .16s}
.genres .gl a:hover{border-color:rgba(95,227,255,.55);color:#fff;background:rgba(15,22,44,.92)}
.genres .gl b{font-size:12.5px;font-weight:700;color:#7f8cad}

/* ---------------------------------------------------------- empty, note, foot */
.empty{margin:26px 0 0;padding:18px 20px;border:1px dashed rgba(140,160,255,.32);border-radius:18px;background:rgba(10,14,28,.5);color:#a5b3d2;font-size:15px;line-height:1.8}
html[lang="ar"] .empty{line-height:1.95}
.empty a{color:#9fb0ff;text-decoration:underline;text-decoration-color:rgba(159,176,255,.4)}
.empty[hidden]{display:none}
.note{margin:28px 0 0;padding:20px 22px;border:1px solid rgba(140,160,255,.14);border-radius:22px;background:linear-gradient(180deg,rgba(14,18,36,.82),rgba(8,11,22,.88));color:#a9b5d1;font-size:14.5px;line-height:1.9}
.note b{color:#e6ecfa;font-weight:750}
.note a{color:#9fb0ff;text-decoration:underline;text-decoration-color:rgba(159,176,255,.4)}
footer{margin:28px 0 0;padding-top:20px;border-top:1px solid rgba(140,160,255,.16);color:#8b97b5;font-size:14.5px;line-height:1.95}
footer a{color:#a8b8ff}
footer a:hover{color:#fff}

/* ------------------------------------------------------------- small screens */
@media(max-width:1080px){
  .hero{grid-template-columns:1fr;gap:26px;min-height:0;padding:34px 30px;border-radius:30px}
  .hero-sub{max-width:62ch}
  .hero-stack{grid-template-columns:repeat(6,minmax(0,1fr));gap:10px;padding:0}
  .hero-stack .hs{border-radius:15px;border-width:1px;transform:none}
  .champ .info b{font-size:20px}
  .champ .info em{-webkit-line-clamp:1}
  .part .grid{grid-template-columns:repeat(auto-fill,minmax(280px,1fr))}
}
@media(max-width:900px){
  .champs{display:flex;gap:14px;overflow-x:auto;margin-inline:-24px;padding:4px 24px 12px;scrollbar-width:none;scroll-snap-type:x proximity}
  .champs::-webkit-scrollbar{display:none}
  .champ{flex:0 0 min(78vw,420px);scroll-snap-align:start}
  .champ .info b{font-size:20px}
  .champ .info em{-webkit-line-clamp:2}
}
@media(max-width:860px){
  .tools{flex-wrap:wrap;gap:8px;top:6px;padding:9px}
  .search{flex:1 1 100%}
  .search .count{display:none}
  .chips{flex:1 1 100%}
}
@media(max-width:760px){
  .wrap{padding:15px 13px 58px}
  .top{margin:0 0 14px;padding:8px 11px;border-radius:16px;font-size:13px;gap:4px 8px}
  .top .brand{font-size:15px}
  .top .blogo{width:27px;height:27px;border-radius:8px}
  .top nav{gap:2px}
  .top nav a{padding:5px 10px;font-size:13.5px}
  .hero{gap:20px;padding:24px 18px 22px;margin:0 0 22px;border-radius:24px}
  .hero .eyebrow{margin-bottom:12px;padding:6px 12px;font-size:11px}
  html[dir="rtl"] .hero .eyebrow{font-size:12px}
  h1{margin-bottom:10px;font-size:clamp(31px,9.2vw,42px)}
  html[dir="rtl"] h1{line-height:1.24}
  .hero-sub{font-size:14.5px;line-height:1.8}
  .hero-pills{gap:6px;margin-top:16px}
  .hero-pills span{gap:5px;padding:6px 11px;font-size:12px}
  .hero-pills span:nth-child(n+4){display:none}
  .hero-pills b{font-size:14px}
  .cta{gap:9px;margin-top:18px}
  .cta a,.cta button{padding:11px 17px;font-size:14px}
  .hero-stack{grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}
  .hero-stack .hs:nth-child(n+5){display:none}
  .rowhead{margin-bottom:12px}
  .rowhead h2{font-size:23px;gap:9px}
  .rowhead h2::before{width:4px;height:22px}
  .rowhead span{display:none}
  .champs{margin-inline:-13px;padding:2px 13px 10px;gap:11px}
  .champ{flex:0 0 82vw;border-radius:22px}
  .champ .info{padding:12px 14px 15px}
  .champ .info b{font-size:19px}
  .champ .info em{font-size:13px}
  .champ .play{padding:9px 17px;font-size:13.5px}
  .challengers{gap:10px;margin-top:12px}
  .chall{flex:0 0 148px;padding:7px;border-radius:16px}
  .chall b{font-size:13.5px}
  .chall em{font-size:11.5px}
  .chall .rank{min-width:26px;height:26px;font-size:12px}
  .trend{margin-bottom:26px}
  .week{margin:0 0 22px;padding:15px 13px 15px;border-radius:22px}
  .week-head{margin-bottom:12px;gap:8px}
  .week-head h2{font-size:19px;gap:8px}
  .week-head h2::before{height:18px}
  .week-head a{padding:5px 11px;font-size:13px}
  .week-rows{grid-template-columns:1fr;gap:9px}
  .wrow{flex-direction:row;align-items:center;gap:11px;text-align:start;padding:11px 13px;border-radius:18px}
  .wrow::before{height:70px;background:radial-gradient(60% 120% at 0 50%,color-mix(in srgb,var(--med) 34%,transparent),transparent 72%)}
  html[dir="rtl"] .wrow::before{background:radial-gradient(60% 120% at 100% 50%,color-mix(in srgb,var(--med) 34%,transparent),transparent 72%)}
  .wrow .m{font-size:22px}
  .wrow .av{width:54px;height:54px;border-width:2px;box-shadow:0 0 0 4px color-mix(in srgb,var(--med) 18%,transparent),0 12px 24px -12px var(--med)}
  .wrow .nm{flex:1;min-width:0;font-size:15.5px}
  .wrow .pt{margin-inline-start:auto;font-size:18px}
  .part{margin:28px 0 0}
  .part-head{gap:5px 9px;margin-bottom:14px;padding-bottom:12px;padding-inline-start:14px}
  .part-head::before{top:4px;bottom:14px;width:4px}
  .part-head h2{font-size:24px}
  .part-head h2 span{padding:3px 9px;font-size:11.5px}
  .part-head p{flex-basis:100%;max-width:none;margin:0;font-size:13px}
  .part .grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:11px 10px}
  .card{border-radius:18px}
  .card .cover img{border-radius:0}
  .card .body{padding:10px 11px 12px;gap:4px}
  .card h3{font-size:15px;line-height:1.45}
  .card .kind{font-size:11px}
  .card .d{display:none}
  .card .byline{font-size:11px;gap:3px 5px}
  .card .byline .bl{padding:1px 7px;font-size:10.5px}
  .card .score{top:8px;inset-inline-end:8px;padding:4px 9px;font-size:11.5px}
  .card .fav{width:30px;height:30px;font-size:14px}
  .card .about{font-size:11.5px}
  .recent{margin-bottom:22px}
  .rgame{padding:6px 12px 6px 6px;border-radius:15px}
  html[dir="rtl"] .rgame{padding:6px 6px 6px 12px}
  .rgame .art{width:46px;height:46px;border-radius:11px}
  .rgame b{font-size:13px;max-width:118px}
  .siterate{padding:15px 14px;border-radius:20px;gap:10px 16px}
  .siterate h2{font-size:18px}
  .siterate .rate{max-width:none}
  .card .own{top:8px;inset-inline-start:8px;padding:4px 9px;font-size:10.5px}
  .genres{margin-top:28px;padding:15px 14px 17px;border-radius:20px}
  .genres h2{font-size:13px;margin-bottom:11px}
  html[dir="rtl"] .genres h2{font-size:16px}
  .genres .gl{gap:6px}
  .genres .gl a{padding:7px 12px;font-size:13px}
  .note{margin-top:22px;padding:15px 16px;font-size:13.5px}
  footer{margin-top:22px;font-size:13.5px}
}
@media(prefers-reduced-motion:reduce){
  html{scroll-behavior:auto}
  *,*::before,*::after{animation:none!important}
  .card,.card .cover img,.champ,.champ .art img,.chall,.wrow{transition:none}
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

# Bump when the index CSS changes: the link gets ?v=N, so a browser that
# saved an older copy (service worker) asks for the new one right away.
CSS_V = "5"

# Bump when a shared script in /play/ changes (ratings, events, play shell...).
# Every generated page links /play/<name>.js?v=JS_V so cached copies refresh.
JS_V = "12"

# Bump when a cover file is replaced, so browsers do not show the old one.
COVER_V = "4"
