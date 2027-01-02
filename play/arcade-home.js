/* MD Nexa arcade — index extras: "Continue playing", My list (favourites),
 * live player ratings on the Leaders cards, and instant prefetch of play pages.
 *
 * Loaded after /play/ratings.js on /play/ and /ar/play/. The page carries a
 * JSON block <script id="arcade-data" type="application/json"> with one row
 * per game: {s: slug, t: title, c: genre, b: blurb, r: MD Nexa score,
 * o: 1 if ours, u: play url, v: colour, i: cover url}.
 *
 * Storage keys (local to the device, never leave it):
 *   mdn:recent:v1   last games opened on a play page (arcade-events.js writes it)
 *   mdn:favs:v1     games the visitor saved with the heart button
 */
(function () {
  'use strict';
  var W = window, D = document;
  var AR = (D.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0;
  var RECENT_KEY = 'mdn:recent:v1';
  var FAV_KEY = 'mdn:favs:v1';
  var T = AR ? {
    recent: 'تابع اللعب', recentSub: 'آخر ألعاب فتحتها على هذا الجهاز', resume: 'تابع ▶',
    play: 'العب الآن ◀', players: 'اللاعبون', favAdd: 'أضف إلى قائمتي', favOn: 'في قائمتي — اضغط للإزالة',
    recentAria: 'تابع {t}', prefetch: false,
    dailyKicker: 'لعبة اليوم', dailyPlay: 'العب ▶', streak0: 'ابدأ سلسلة أيامك اليوم',
    streakN: '🔥 {n} أيام متتالية', todayXp: '+{n} نقطة اليوم',
    levelLine: 'المستوى {l} · {t} نقطة', dailyAria: 'لعبة اليوم: {t}',
    challenge: 'تحدّي اليوم اليومي — 5 أسئلة سريعة', challengeGo: 'العب ▶', best: 'أفضل نتيجة'
  } : {
    recent: 'Continue playing', recentSub: 'The last games you opened on this device', resume: 'Resume ▶',
    play: 'Play now ▶', players: 'Players', favAdd: 'Save to My list', favOn: 'In My list — press to remove',
    recentAria: 'Continue {t}', prefetch: true,
    dailyKicker: "Today's game", dailyPlay: 'Play ▶', streak0: 'Play today to start a streak',
    streakN: '🔥 {n}-day streak', todayXp: '+{n} points today',
    levelLine: 'Level {l} · {t} points', dailyAria: "Today's game: {t}",
    challenge: 'Daily challenge — 5 quick rounds', challengeGo: 'Play ▶', best: 'Best'
  };

  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function readList(key) {
    try {
      var v = JSON.parse(localStorage.getItem(key) || '[]');
      return Array.isArray(v) ? v.filter(function (x) { return typeof x === 'string' && x; }) : [];
    } catch (e) { return []; }
  }
  function writeList(key, arr) {
    try { localStorage.setItem(key, JSON.stringify(arr)); } catch (e) {}
  }
  function say(name, params) {
    try { if (W.MDNAnalytics && W.MDNAnalytics.event) W.MDNAnalytics.event(name, params || {}); } catch (e) {}
  }
  function metric(name) {
    try { if (W.MDNMetrics && typeof W.MDNMetrics.count === 'function') W.MDNMetrics.count(name); } catch (e) {}
  }

  var DATA = [];
  try {
    var node = D.getElementById('arcade-data');
    if (node) DATA = JSON.parse(node.textContent || '[]') || [];
  } catch (e) { DATA = []; }
  var BY = {};
  DATA.forEach(function (g, i) { g._i = i; BY[g.s] = g; });

  /* ------------------------------------------------------------- live ratings */
  function ratingOf(slug) {
    var live = W.MDN && W.MDN._ratings;
    return live && live[slug] && live[slug].count ? live[slug] : null;
  }
  function plText(g) {
    var r = ratingOf(g.s);
    if (!r) return '';
    return ' · ' + T.players + ' ★ ' + Number(r.avg).toFixed(1) + ' (' + Number(r.count).toLocaleString('en-US') + ')';
  }
  function fillPl() {
    [].forEach.call(D.querySelectorAll('.champ[data-slug], .chall[data-slug]'), function (el) {
      var g = BY[el.getAttribute('data-slug')];
      var span = el.querySelector('.pl');
      if (span) span.textContent = g ? plText(g) : '';
    });
  }
  function combined(g) {
    var r = ratingOf(g.s);
    if (W.MDN && W.MDN.weighted) return W.MDN.weighted(g.r, r || null);
    return g.r;
  }

  function champHtml(g, i) {
    return '<a class="champ c' + (i + 1) + '" href="' + esc(g.u) + '" style="--c:' + esc(g.v) + '" data-slug="' + esc(g.s) + '" data-base="' + Number(g.r).toFixed(1) + '" data-play="' + esc(g.s) + '">' +
      '<span class="art"><img src="' + esc(g.i) + '" alt="" loading="lazy" decoding="async" width="512" height="512"><span class="medal">' + (i + 1) + '</span></span>' +
      '<span class="info"><span class="kind">' + esc(g.c) + ' · <span class="ed">MD Nexa ★ ' + Number(g.r).toFixed(1) + '</span><span class="pl">' + esc(plText(g)) + '</span></span>' +
      '<b>' + esc(g.t) + '</b><em>' + esc(g.b) + '</em><span class="play">' + T.play + '</span></span></a>';
  }
  function challHtml(g, i) {
    return '<a class="chall" href="' + esc(g.u) + '" style="--c:' + esc(g.v) + '" data-slug="' + esc(g.s) + '" data-base="' + Number(g.r).toFixed(1) + '" data-play="' + esc(g.s) + '">' +
      '<span class="art"><img src="' + esc(g.i) + '" alt="" loading="lazy" decoding="async" width="256" height="256"><span class="rank">' + (i + 4) + '</span></span>' +
      '<span class="meta"><b>' + esc(g.t) + '</b><em>' + esc(g.c) + ' · <span class="ed">MD Nexa ★ ' + Number(g.r).toFixed(1) + '</span><span class="pl">' + esc(plText(g)) + '</span></em></span></a>';
  }

  var ranking = false;
  function rankLeaders() {
    if (ranking || !DATA.length) return;
    var champs = D.querySelector('.champs'), challs = D.querySelector('.challengers');
    if (!champs || !challs) return;
    var anyVotes = DATA.some(function (g) { return !!ratingOf(g.s); });
    var top = DATA.slice().sort(function (a, b) {
      var d = combined(b) - combined(a);
      if (Math.abs(d) > 1e-9) return d;
      d = b.r - a.r;
      if (d) return d;
      return a._i - b._i;
    }).slice(0, 10);
    var have = [].slice.call(D.querySelectorAll('.champ[data-slug], .chall[data-slug]')).map(function (el) { return el.getAttribute('data-slug'); });
    var want = top.map(function (g) { return g.s; });
    if (!anyVotes || have.join(',') === want.join(',')) { fillPl(); return; }
    ranking = true;
    try {
      champs.innerHTML = top.slice(0, 3).map(champHtml).join('\n');
      challs.innerHTML = top.slice(3, 10).map(function (g, i) { return challHtml(g, i + 3); }).join('\n');
    } catch (e) {} finally { ranking = false; }
  }
  var rankTimer = 0;
  function onRatings() {
    fillPl();
    clearTimeout(rankTimer);
    rankTimer = setTimeout(rankLeaders, 120);
  }
  D.addEventListener('mdn:ratings', onRatings);

  /* ----------------------------------------------------- continue playing row */
  function renderRecent() {
    var week = D.getElementById('week') || D.getElementById('daily') || D.getElementById('most-played');
    if (!week || !DATA.length) return;
    var box = D.getElementById('recent');
    if (!box) {
      box = D.createElement('section');
      box.id = 'recent';
      box.className = 'recent';
      box.setAttribute('aria-labelledby', 'recent-h');
      box.hidden = true;
      week.parentNode.insertBefore(box, week.nextSibling);
    }
    var list = readList(RECENT_KEY).filter(function (s) { return !!BY[s]; }).slice(0, 8);
    function bestOf(slug) {
      var b = parseInt(localStorage.getItem('mdn:best:' + slug) || '0', 10) || 0;
      try {
        var xp = JSON.parse(localStorage.getItem('mdn:xp') || '{}');
        if (xp && xp.games && xp.games[slug]) b = Math.max(b, Number(xp.games[slug].best) || 0);
      } catch (e) {}
      return b;
    }
    if (!list.length) { box.hidden = true; box.innerHTML = ''; return; }
    box.hidden = false;
    var items = list.map(function (s) {
      var g = BY[s];
      return '<a class="rgame" href="' + esc(g.u) + '" data-play="' + esc(g.s) + '" data-recent="' + esc(g.s) + '" aria-label="' + esc(T.recentAria.replace('{t}', g.t)) + '">' +
        '<span class="art"><img src="' + esc(g.i) + '" alt="" loading="lazy" decoding="async" width="120" height="120"></span>' +
        '<span class="meta"><b>' + esc(g.t) + '</b><em>' + T.resume + (bestOf(g.s) > 0 ? ' · ★ ' + bestOf(g.s).toLocaleString('en-US') : '') + '</em></span></a>';
    }).join('');
    box.innerHTML = '<div class="rowhead"><h2 id="recent-h">' + T.recent + '</h2><span>' + T.recentSub + '</span></div><div class="recent-row">' + items + '</div>';
  }
  D.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[data-recent]') : null;
    if (a) { say('continue_play', { slug: a.getAttribute('data-recent') }); metric('continue_play'); }
  });

  /* --------------------------------------------------------------- my list */
  function favs() { return readList(FAV_KEY); }
  function paintFavs() {
    var list = favs();
    [].forEach.call(D.querySelectorAll('[data-favbtn]'), function (b) {
      var slug = b.getAttribute('data-favbtn');
      var on = list.indexOf(slug) > -1;
      b.classList.toggle('on', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      b.setAttribute('aria-label', on ? T.favOn : T.favAdd);
      b.title = on ? T.favOn : T.favAdd;
      var card = b.closest('.card');
      if (card) card.setAttribute('data-fav', on ? '1' : '0');
    });
    var count = D.getElementById('fav-count');
    if (count) count.textContent = String(list.length);
  }
  D.addEventListener('click', function (e) {
    var b = e.target && e.target.closest ? e.target.closest('[data-favbtn]') : null;
    if (!b) return;
    e.preventDefault();
    e.stopPropagation();
    var slug = b.getAttribute('data-favbtn');
    var list = favs(), at = list.indexOf(slug), on = at < 0;
    if (on) list.unshift(slug); else list.splice(at, 1);
    writeList(FAV_KEY, list.slice(0, 40));
    paintFavs();
    say('favorite', { slug: slug, on: on });
    metric('favorite');
    if (W.MDNIndex && typeof W.MDNIndex.render === 'function') {
      var chip = D.querySelector('.chip[data-cat="fav"]');
      if (chip && chip.getAttribute('aria-pressed') === 'true') W.MDNIndex.render();
    }
  });

  /* ------------------------------------------------- instant play-page prefetch */
  var fetched = {};
  function prefetch(href) {
    if (!href || fetched[href]) return;
    var n = Object.keys(fetched).length;
    if (n >= 8) return;
    fetched[href] = 1;
    try {
      var l = D.createElement('link');
      l.rel = 'prefetch';
      l.href = href;
      l.as = 'document';
      (D.head || D.documentElement).appendChild(l);
    } catch (e) {}
  }
  D.addEventListener('pointerover', function (e) {
    if (e.pointerType === 'touch') return;
    var a = e.target && e.target.closest ? e.target.closest('a[data-play]') : null;
    if (a) prefetch(a.getAttribute('href'));
  }, true);
  D.addEventListener('focusin', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[data-play]') : null;
    if (a) prefetch(a.getAttribute('href'));
  });
  /* Touch screens have no hover: start the play-page fetch on the first tap. */
  D.addEventListener('pointerdown', function (e) {
    if (e.pointerType !== 'touch' && e.pointerType !== 'pen') return;
    var a = e.target && e.target.closest ? e.target.closest('a[data-play]') : null;
    if (a) prefetch(a.getAttribute('href'));
  }, true);

  /* ------------------------------------------------------- daily pick + streak */
  function dayKey() {
    var d = new Date();
    return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate();
  }
  function hashStr(s) {
    var h = 2166136261;
    for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); }
    return h >>> 0;
  }
  function dailyPick() {
    if (!DATA.length) return null;
    var own = DATA.filter(function (g) { return g.o; });
    var pool = own.length >= 5 ? own : DATA;
    return pool[hashStr('daily:' + dayKey()) % pool.length];
  }
  function dailyCss() {
    if (D.getElementById('mdn-daily-css')) return;
    var st = D.createElement('style');
    st.id = 'mdn-daily-css';
    st.textContent =
      '.daily{display:grid;grid-template-columns:minmax(0,1.55fr) minmax(0,1fr);gap:10px;margin:16px 0 6px;font-family:inherit}' +
      '.daily-pick{display:flex;align-items:center;gap:13px;padding:11px 13px;border:1px solid rgba(123,140,248,.3);border-radius:18px;' +
      'background:radial-gradient(120% 160% at 0% 0%,rgba(78,213,255,.16),transparent 55%),linear-gradient(180deg,#0a0e1b,#080b14);color:#eef1f9;text-decoration:none;min-width:0}' +
      '.daily-pick:hover,.daily-pick:focus-visible{border-color:#5fe3ff}' +
      '.daily-pick img{width:84px;height:84px;border-radius:14px;object-fit:cover;flex:0 0 auto;background:#0d0b22}' +
      '.daily-pick .dp-copy{display:flex;flex-direction:column;min-width:0;gap:2px}' +
      '.daily-pick em{font-style:normal;font-size:10.5px;letter-spacing:.14em;text-transform:uppercase;color:#8ef0c0;font-weight:750}' +
      '.daily-pick b{font-size:17px;font-weight:800;letter-spacing:-.01em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
      '.daily-pick small{color:#a7b2cc;font-size:12px;line-height:1.5;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}' +
      '.daily-pick .dp-go{margin-inline-start:auto;flex:0 0 auto;font-size:12px;font-weight:750;border-radius:999px;padding:8px 13px;background:linear-gradient(96deg,#4ed5ff,#7b8cf8 55%,#9e6df7);color:#071021;white-space:nowrap}' +
      '.daily-me{display:flex;flex-direction:column;justify-content:center;gap:3px;padding:11px 15px;border:1px solid var(--line,#1b2236);border-radius:18px;background:#0a0d18;min-width:0}' +
      '.daily-me b{font-size:14px;font-weight:750;color:#fff}' +
      '.daily-me span{font-size:12px;color:#8ef0c0;font-weight:650}' +
      '.daily-me small{font-size:11.5px;color:#8791ad}' +
      '.daily-me .mdn-daily-cta{display:inline-flex;align-items:center;gap:5px;margin-top:6px;padding:6px 11px;border-radius:999px;background:linear-gradient(96deg,#4ed5ff,#7b8cf8 55%,#9e6df7);color:#071021;font-size:11.5px;font-weight:750;text-decoration:none;white-space:nowrap;align-self:flex-start}' +
      '.daily-me .mdn-daily-cta:hover{filter:brightness(1.08)}' +
      '@media(max-width:640px){.daily{grid-template-columns:1fr}.daily-pick img{width:64px;height:64px}.daily-pick b{font-size:15px}.daily-pick small{display:none}.daily-me{padding:9px 13px}}';
    (D.head || D.documentElement).appendChild(st);
  }
  function renderDaily() {
    if (!DATA.length) return;
    var week = D.getElementById('week') || D.getElementById('daily') || D.getElementById('most-played');
    if (!week || !week.parentNode) return;
    var box = D.getElementById('daily');
    dailyCss();
    if (!box) {
      box = D.createElement('section');
      box.id = 'daily';
      box.setAttribute('aria-label', T.dailyKicker);
      week.parentNode.insertBefore(box, week);
    }
    /* The page ships a static #daily section (class "genres" or no class).
       Always give it the daily layout class and drop the stale heading ref. */
    box.className = 'daily';
    box.removeAttribute('aria-labelledby');
    var g = dailyPick();
    if (!g) return;
    var st = null;
    try { st = W.MDNPoints ? W.MDNPoints.stats() : null; } catch (e) { st = null; }
    var streak = st ? (Number(st.streak) || 0) : 0;
    var todayXp = st ? (Number(st.todayXp) || 0) : 0;
    var streakTxt = streak > 1 ? T.streakN.replace('{n}', streak) : T.streak0;
    var xpTxt = todayXp > 0 ? T.todayXp.replace('{n}', todayXp) : '';
    var lvl = st ? T.levelLine.replace('{l}', st.level).replace('{t}', Number(st.total || 0).toLocaleString('en-US')) : '';
    box.innerHTML =
      '<a class="daily-pick" href="' + esc(g.u) + '" data-play="' + esc(g.s) + '" aria-label="' + esc(T.dailyAria.replace('{t}', g.t)) + '">' +
      '<img src="' + esc(g.i) + '" alt="" width="84" height="84" loading="lazy" decoding="async" onerror="this.onerror=null;this.src=this.src.replace(\'.webp\',\'.jpg\')">' +
      '<span class="dp-copy"><em>' + esc(T.dailyKicker) + '</em><b>' + esc(g.t) + '</b><small>' + esc(g.b) + '</small></span>' +
      '<span class="dp-go">' + T.dailyPlay + '</span></a>' +
      '<div class="daily-me"><b>' + esc(streakTxt) + '</b>' + (xpTxt ? '<span>' + esc(xpTxt) + '</span>' : '') +
      (lvl ? '<small>' + esc(lvl) + '</small>' : '') +
      '<a class="mdn-daily-cta" href="' + (AR ? '/ar/play/daily/' : '/play/daily/') + '">🎯 ' + esc(T.challenge) + ' · ' + esc(T.challengeGo) + '</a></div>';
  }

  function start() {
    paintFavs();
    renderRecent();
    renderDaily();
    fillPl();
    if (W.MDN && W.MDN._ratings) setTimeout(rankLeaders, 400);
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', start);
  else start();

  W.MDNHome = { renderRecent: renderRecent, rankLeaders: rankLeaders, refresh: start };
})();
