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
    recentAria: 'تابع {t}', prefetch: false
  } : {
    recent: 'Continue playing', recentSub: 'The last games you opened on this device', resume: 'Resume ▶',
    play: 'Play now ▶', players: 'Players', favAdd: 'Save to My list', favOn: 'In My list — press to remove',
    recentAria: 'Continue {t}', prefetch: true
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
    var week = D.getElementById('week');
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
    if (!list.length) { box.hidden = true; box.innerHTML = ''; return; }
    box.hidden = false;
    var items = list.map(function (s) {
      var g = BY[s];
      return '<a class="rgame" href="' + esc(g.u) + '" data-play="' + esc(g.s) + '" data-recent="' + esc(g.s) + '" aria-label="' + esc(T.recentAria.replace('{t}', g.t)) + '">' +
        '<span class="art"><img src="' + esc(g.i) + '" alt="" loading="lazy" decoding="async" width="120" height="120"></span>' +
        '<span class="meta"><b>' + esc(g.t) + '</b><em>' + T.resume + '</em></span></a>';
    }).join('');
    box.innerHTML = '<div class="rowhead"><h2 id="recent-h">' + T.recent + '</h2><span>' + T.recentSub + '</span></div><div class="recent-row">' + items + '</div>';
  }
  D.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[data-recent]') : null;
    if (a) say('continue_play', { slug: a.getAttribute('data-recent') });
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

  function start() {
    paintFavs();
    renderRecent();
    fillPl();
    if (W.MDN && W.MDN._ratings) setTimeout(rankLeaders, 400);
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', start);
  else start();

  W.MDNHome = { renderRecent: renderRecent, rankLeaders: rankLeaders, refresh: start };
})();
