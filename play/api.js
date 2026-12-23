/* MD Nexa arcade API — one place for the origin, timeouts, cache and the
 * weekly-board widget.
 *
 * Every page that talks to the arcade API loads this file first:
 *   /play/index.html, /ar/play/index.html, /play/leaderboard/,
 *   /play/ratings.js and every game landing/play page.
 *
 * To point the whole site at a different API origin, set
 * window.MDN_API_BASE before the scripts load, or change DEFAULT_BASE here.
 * No page carries its own copy of the URL any more.
 */
(function () {
  'use strict';
  var W = window;
  var DEFAULT_BASE = 'https://md-nexa-arcade-hub-cyd50b.freebuff.site';
  var BASE = String(W.MDN_API_BASE || DEFAULT_BASE).replace(/\/+$/, '');
  var WEEK_KEY = 'mdn:week:v2:';
  var WEEK_MAX_AGE = 7 * 24 * 60 * 60 * 1000;
  var WEEK_LIMIT = 10;

  // The saved copy belongs to one board size and one period: a small cached
  // board must never stand in for the full one, and a 7-day copy must never
  // fill the 30-day tab.
  function weekKey(limit, days) {
    return WEEK_KEY + limit + ':' + days;
  }

  function readWeekCache(limit, days) {
    limit = limit || WEEK_LIMIT;
    days = days || 7;
    try {
      var raw = W.localStorage && localStorage.getItem(weekKey(limit, days));
      if (!raw) return null;
      var box = JSON.parse(raw);
      if (!box || !box.at || !box.data || !box.data.players) return null;
      if (Date.now() - box.at > WEEK_MAX_AGE) return null;
      return box;
    } catch (e) { return null; }
  }

  function writeWeekCache(limit, days, data) {
    try {
      if (!W.localStorage) return;
      localStorage.setItem(weekKey(limit, days), JSON.stringify({ at: Date.now(), data: data }));
    } catch (e) {}
  }

  function request(path, opts, timeoutMs) {
    opts = opts || {};
    timeoutMs = timeoutMs || 7000;
    var ctrl = typeof AbortController === 'function' ? new AbortController() : null;
    var timer = ctrl && setTimeout(function () { ctrl.abort(); }, timeoutMs);
    if (ctrl && !opts.signal) opts.signal = ctrl.signal;
    return fetch(BASE + path, opts).then(function (r) {
      if (timer) clearTimeout(timer);
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return r.json();
    }).then(function (j) {
      if (!j || j.ok === false) throw new Error('API');
      return j;
    }).catch(function (e) {
      if (timer) clearTimeout(timer);
      throw e;
    });
  }

  /* Weekly board. Returns the live answer when the API replies. When it is
   * slow or unreachable, returns the last saved answer (marked cached) so the
   * widget never sits empty; with no saved copy it rejects and the caller
   * shows a retry button instead of a permanent "Loading…" line. */
  function week(limit, days) {
    limit = limit || WEEK_LIMIT;
    days = days || 7;
    var q = '/api/week?limit=' + encodeURIComponent(limit) + '&days=' + encodeURIComponent(days);
    return request(q, {}, 7000).then(function (j) {
      writeWeekCache(limit, days, j);
      j.cached = false;
      return j;
    }).catch(function (err) {
      var c = readWeekCache(limit, days);
      if (c) {
        c.data.cached = true;
        c.data.cacheAt = c.at;
        return c.data;
      }
      throw err;
    });
  }


  /* ------------------------------------------------------------------ *
   * Avatars for the leaderboards: a small friendly face made from the
   * player's name. Nothing is uploaded or fetched — the same name always
   * draws the same face, on every device, offline.
   * ------------------------------------------------------------------ */
  var AV_PAL = [
    ['#ff8a5c', '#ff4d6d'], ['#4ed5ff', '#7b8cf8'], ['#9e6df7', '#ff6fb5'],
    ['#8ef0c0', '#2fbfa0'], ['#ffd166', '#ff8a4c'], ['#5be3c5', '#4ed5ff'],
    ['#ff9ad0', '#9e6df7'], ['#a9b6ff', '#4ed5ff'], ['#f0c26a', '#ff6f61'],
    ['#7ef0c0', '#3d8bff'], ['#ffb35e', '#ff5f9e'], ['#c2f56b', '#4ed5a0']
  ];
  var AV_BG = ['#131a2e', '#1a1433', '#0f2230', '#221628', '#12261f', '#1d1a3a', '#241a1a', '#10242b'];
  function avHash(s) {
    var h = 2166136261;
    s = String(s || 'Player');
    for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); }
    return h >>> 0;
  }
  function avRng(seed) {
    var x = seed || 1;
    return function () { x ^= x << 13; x ^= x >>> 17; x ^= x << 5; return (x >>> 0) / 4294967296; };
  }
  function avSvg(name) {
    var r = avRng(avHash(name));
    var pal = AV_PAL[Math.floor(r() * AV_PAL.length)];
    var bg = AV_BG[Math.floor(r() * AV_BG.length)];
    var eyes = Math.floor(r() * 4);
    var mouth = Math.floor(r() * 3);
    var acc = Math.floor(r() * 5);
    var dark = '#071021';
    var eye = '';
    if (eyes === 0) {
      eye = '<circle cx="25" cy="31" r="2.9" fill="' + dark + '"/><circle cx="39" cy="31" r="2.9" fill="' + dark + '"/>' +
            '<circle cx="25.9" cy="30" r="1" fill="#fff"/><circle cx="39.9" cy="30" r="1" fill="#fff"/>';
    } else if (eyes === 1) {
      eye = '<path d="M20.5 32q4.5-6 9 0M34.5 32q4.5-6 9 0" fill="none" stroke="' + dark + '" stroke-width="2.6" stroke-linecap="round"/>';
    } else if (eyes === 2) {
      eye = '<path d="M25 27.5l1.5 2.6 2.8.4-2 2 .5 2.8-2.8-1.4-2.8 1.4.5-2.8-2-2 2.8-.4z" fill="' + dark + '"/>' +
            '<path d="M39 27.5l1.5 2.6 2.8.4-2 2 .5 2.8-2.8-1.4-2.8 1.4.5-2.8-2-2 2.8-.4z" fill="' + dark + '"/>';
    } else {
      eye = '<rect x="19" y="25.5" width="26" height="10" rx="5" fill="' + dark + '"/>' +
            '<circle cx="26" cy="30.5" r="2.1" fill="#8ef0c0"/><circle cx="38" cy="30.5" r="2.1" fill="#8ef0c0"/>';
    }
    var m = '';
    if (mouth === 0) m = '<path d="M26 40.5q6 5.5 12 0" fill="none" stroke="' + dark + '" stroke-width="2.4" stroke-linecap="round"/>';
    else if (mouth === 1) m = '<path d="M26 40q6 6 12 0z" fill="' + dark + '"/>';
    else m = '<circle cx="32" cy="42" r="2.3" fill="' + dark + '"/>';
    var a = '';
    if (acc === 0) a = '<path d="M32 16.5v-5" stroke="' + dark + '" stroke-width="2.4" stroke-linecap="round"/><circle cx="32" cy="9.5" r="3" fill="#ffd166"/>';
    else if (acc === 1) a = '<path d="M14.5 32a17.5 17.5 0 0 1 35 0" fill="none" stroke="' + dark + '" stroke-width="3.2"/>' +
                            '<rect x="10.5" y="29.5" width="7" height="12" rx="3.5" fill="' + dark + '"/><rect x="46.5" y="29.5" width="7" height="12" rx="3.5" fill="' + dark + '"/>';
    else if (acc === 2) a = '<path d="M15 27.5a17 17 0 0 1 34 0z" fill="' + dark + '"/><rect x="15" y="26" width="41" height="4.2" rx="2.1" fill="' + dark + '"/>';
    else if (acc === 3) a = '<circle cx="20" cy="38" r="2.8" fill="#fff" opacity=".5"/><circle cx="44" cy="38" r="2.8" fill="#fff" opacity=".5"/>';
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">' +
      '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="' + pal[0] + '"/><stop offset="1" stop-color="' + pal[1] + '"/></linearGradient></defs>' +
      '<rect width="64" height="64" rx="32" fill="' + bg + '"/>' +
      '<circle cx="32" cy="33" r="18" fill="url(#g)"/>' + eye + m + a +
      '</svg>';
  }
  function avUrl(name) {
    return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(avSvg(name));
  }
  W.MDNAvatar = { url: avUrl, svg: avSvg };

  var TEXT = {
    en: {
      loading: 'Loading the weekly board…',
      empty: 'No runs posted this week yet — be the first name on the board.',
      err: 'The weekly board could not load right now.',
      retry: 'Try again',
      cached: 'Showing the last saved board while we reconnect.',
      player: 'Player'
    },
    ar: {
      loading: 'جارٍ تحميل لوحة الأسبوع…',
      empty: 'لا توجد نتائج هذا الأسبوع بعد — كن أول اسم على اللوحة.',
      err: 'تعذّر تحميل لوحة الأسبوع الآن.',
      retry: 'إعادة المحاولة',
      cached: 'نعرض آخر لوحة محفوظة أثناء إعادة الاتصال.',
      player: 'لاعب'
    }
  };

  function renderWeek(box, opts) {
    if (!box) return;
    opts = opts || {};
    var lang = opts.lang === 'ar' ? 'ar' : 'en';
    var t = TEXT[lang];
    var href = opts.href || '/play/leaderboard/';
    var medals = ['🥇', '🥈', '🥉'];
    var limit = opts.limit || WEEK_LIMIT;

    function paint(j) {
      var rows = (j && j.players) || [];
      box.removeAttribute('aria-busy');
      if (!rows.length) {
        box.innerHTML = '<p class="empty"></p>';
        box.firstChild.textContent = t.empty;
        return;
      }
      box.innerHTML = '';
      rows.slice(0, limit).forEach(function (p, i) {
        var a = document.createElement('a');
        a.className = 'wrow';
        a.href = href;
        a.innerHTML = '<span class="m"></span><img class="av" alt="" width="26" height="26" loading="lazy"><span class="nm"></span><span class="pt"></span>';
        a.querySelector('.m').textContent = medals[i] || String(i + 1);
        a.querySelector('.av').src = W.MDNAvatar ? W.MDNAvatar.url(p.name || t.player) : '';
        a.querySelector('.nm').textContent = p.name || t.player;
        a.querySelector('.pt').textContent = Number(p.total || 0).toLocaleString('en-US');
        box.appendChild(a);
      });
      if (j && j.cached) {
        var note = document.createElement('p');
        note.className = 'week-note';
        note.textContent = t.cached;
        box.appendChild(note);
      }
    }

    function fail() {
      box.removeAttribute('aria-busy');
      box.innerHTML = '<p class="empty"><span></span> <button type="button" class="week-retry"></button></p>';
      box.querySelector('.empty span').textContent = t.err;
      var b = box.querySelector('.week-retry');
      b.textContent = t.retry;
      b.addEventListener('click', load);
    }

    function load() {
      box.setAttribute('aria-busy', 'true');
      box.innerHTML = '<p class="empty"></p>';
      box.firstChild.textContent = t.loading;
      week(limit, opts.days || 7).then(paint, fail);
    }

    load();
  }

  W.MDNAPI = {
    base: BASE,
    request: request,
    week: week,
    renderWeek: renderWeek,
    readWeekCache: readWeekCache
  };
})();
