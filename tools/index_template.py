#!/usr/bin/env python3
"""The HTML/CSS/JS for the arcade index, kept apart from build_catalog.py.

{total}, {cat_count}, {chips}, {genres}, {sections}, {spot}, {hero_stack},
{own_total}, {hosted_total}, {css} and {ld} are filled in by build_catalog.py.
Literal braces in the inline script and CSS are doubled.
"""

TEMPLATE = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><!-- Google tag (gtag.js) --><script async src="https://www.googletagmanager.com/gtm.js?id=GTM-T6RJDZLR"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());</script>
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{total} Free Browser Games — Play Online, No Download | MD Nexa Arcade</title>
<meta name="description" content="{total} free browser games you can play right now: racing, puzzles, shooters, tower defence and more. No installs, no account, no ads inside the game.">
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
<meta property="og:image" content="https://mdnexa.online/assets/og-card-v5.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="The MD Nexa arcade — {total} free browser games"><meta name="twitter:description" content="{total} games in one tab. No installs, no account, no ads inside the game. Pick one and play."><meta name="twitter:image" content="https://mdnexa.online/assets/og-card-v5.jpg">
<style>{css}</style>
<link rel="stylesheet" href="/assets/arcade-theme.css?v={css_v}">
<script src="/play/api.js?v={js_v}"></script>
<link rel="preconnect" href="https://md-nexa-arcade-hub-cyd50b.freebuff.site" crossorigin>
<script type="application/ld+json">{ld}</script>
<script src="/assets/track.js" defer></script>
</head>
<body class="arcade arcade-index">
<main class="wrap">
<div class="top"><a class="brand" href="/"><img class="blogo" src="/assets/logo-badge.svg" alt="" width="28" height="28">MD Nexa</a><nav><a href="/ar/play/" hreflang="ar" lang="ar">العربية</a><a href="/play/leaderboard/">Leaderboard</a><a href="/products/">All products</a></nav></div>

<header class="hero">
<div class="hero-copy">
<p class="eyebrow"><i></i>Browser games · free · no install</p>
<h1>{total} games. <span>Zero installs.</span></h1>
<p class="hero-sub">{own_total} made by MD Nexa and {hosted_total} open-source games we host. One tab, nothing to install, nothing to sign up for.</p>
<div class="hero-pills"><span><b>{total}</b>games</span><span><b>{own_total}</b>ours</span><span><b>{hosted_total}</b>open source</span><span><b>{cat_count}</b>genres</span><span><b>0</b>installs</span></div>
<div class="cta"><a class="go" href="#our-games">Play something now</a><a class="alt" href="#hosted-games">Open-source games</a><a class="rand" href="#games" id="random-game">Surprise me</a><button class="alt" type="button" data-install-arcade hidden>Install arcade</button></div>
</div>
<div class="hero-stack" aria-hidden="true">{hero_stack}</div>
</header>

<section class="trend" aria-labelledby="trend-h">
<div class="rowhead"><h2 id="trend-h">The leaders</h2><span>The 10 best-rated games in the arcade right now</span></div>
{spot}
</section>

<section class="week" id="week" aria-labelledby="week-h">
<div class="week-head"><h2 id="week-h">This week's leaders</h2><a href="/play/leaderboard/">Full board →</a></div>
<div class="week-rows" id="week-rows"><p class="empty">Loading the weekly board…</p></div>
</section>

<div class="tools">
<div class="search"><input id="q" type="search" placeholder="Search {total} games — name or genre…" aria-label="Search the arcade" autocomplete="off"><span class="count" id="count" role="status" aria-live="polite">{total} games</span></div>
<div class="chips" id="chips" role="group" aria-label="Filter by genre">
<button class="chip" data-cat="all" type="button" aria-pressed="true">All<b>{total}</b></button>
<button class="chip" data-cat="own" type="button">Made by MD Nexa<b>{own_total}</b></button>
<button class="chip" data-cat="fav" type="button">♥ My list<b id="fav-count">0</b></button>
{chips}
</div>
</div>

<div id="games">{sections}</div>

<p class="empty" id="empty" hidden>Nothing matches that — try a shorter word, or “All”. <a href="mailto:mdnexa9@gmail.com?subject=Missing%20game%20in%20the%20arcade">Missing a game? Suggest it →</a></p>

<section class="genres" aria-labelledby="genres-h">
<h2 id="genres-h">Browse by genre</h2>
<div class="gl" aria-label="Browse by genre">{genres}</div>
</section>

<section class="siterate" aria-labelledby="siterate-h">
<div class="sr-copy"><h2 id="siterate-h">Rate the arcade</h2><p>One tap from you tells us what to build next. The stars on each card are live player ratings.</p></div>
<div class="rate" data-rate="mdnexa-site" data-site="1"></div>
<details class="site-rev"><summary>Write a review of the arcade</summary><div data-reviews="mdnexa-site"></div></details>
</section>

<p class="note"><b>How this arcade works.</b> Every game here is served from this site — our own studio games and open-source games, each one credited with its licence — so there is nothing to install, no account, and nothing that can lead you off the site. Each game carries an <b>MD Nexa score</b> from our own play tests, and your 1–5 star rating joins it: the leaders blend both, so a single vote cannot lift a game on its own. Best scores stay on your device and join the shared weekly board when you post them. Tap ♥ to keep a game in <b>My list</b>; games you open appear under <b>Continue playing</b>.</p>

<footer>
  Made by <a href="/">MD Nexa</a> · <a href="/play/leaderboard/">weekly leaderboard</a> · all our apps on <a href="/products/">one page</a> · free apps on <a href="https://play.google.com/store/apps/developer?id=MD+Nexa" rel="noopener">Google Play</a>.
</footer>
</main>
<script id="arcade-data" type="application/json">{data}</script>
<script src="/play/points.js?v={js_v}" defer></script>
<script src="/play/ratings.js?v={js_v}" defer></script>
<script src="/play/arcade-home.js?v={js_v}" defer></script>
<script src="/play/reviews.js?v={js_v}" defer></script>
<script src="/play/arcade-pwa.js?v={js_v}" defer></script>
<script src="/play/arcade-events.js?v={js_v}" defer></script>
<script src="/play/arcade-quests.js?v={js_v}" defer></script>
<script src="/play/arcade-plus.js?v={js_v}" defer></script>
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
function okCatOf(el){{return cat==='all'||(cat==='own'?el.getAttribute('data-own')==='1':cat==='fav'?el.getAttribute('data-fav')==='1':el.getAttribute('data-cat')===cat);}}
function render(){{
  var t=norm(q.value),words=t?t.split(' ').filter(Boolean):[],n=0,near=[];
  cards.forEach(function(el,idx){{
    var okCat=okCatOf(el);
    var ok=okCat&&(!words.length||words.every(function(w){{return HAY[idx].indexOf(w)>-1;}}));
    el.hidden=!ok; if(ok)n++;
  }});
  if(!n&&t){{
    cards.forEach(function(el,idx){{
      if(!okCatOf(el))return;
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
  }}else if(cat==='fav'&&!t){{
    empty.hidden=false;
    empty.firstChild.nodeValue='Your list is empty — tap the ♥ on any game to save it here.';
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
window.MDNIndex={{render:render}};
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
