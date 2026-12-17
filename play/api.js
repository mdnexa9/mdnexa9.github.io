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
  var DEFAULT_BASE = 'https://md-nexa-arcade-api-ogvayp-preview.freebuff.site';
  var BASE = String(W.MDN_API_BASE || DEFAULT_BASE).replace(/\/+$/, '');
  var WEEK_KEY = 'mdn:week:v1';
  var WEEK_MAX_AGE = 7 * 24 * 60 * 60 * 1000;

  function readWeekCache() {
    try {
      var raw = W.localStorage && localStorage.getItem(WEEK_KEY);
      if (!raw) return null;
      var box = JSON.parse(raw);
      if (!box || !box.at || !box.data || !box.data.players) return null;
      if (Date.now() - box.at > WEEK_MAX_AGE) return null;
      return box;
    } catch (e) { return null; }
  }

  function writeWeekCache(data) {
    try {
      if (!W.localStorage) return;
      localStorage.setItem(WEEK_KEY, JSON.stringify({ at: Date.now(), data: data }));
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
    var q = '/api/week?limit=' + encodeURIComponent(limit || 3);
    if (days) q += '&days=' + encodeURIComponent(days);
    return request(q, {}, 7000).then(function (j) {
      writeWeekCache(j);
      j.cached = false;
      return j;
    }).catch(function (err) {
      var c = readWeekCache();
      if (c) {
        c.data.cached = true;
        c.data.cacheAt = c.at;
        return c.data;
      }
      throw err;
    });
  }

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
    var limit = opts.limit || 3;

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
        a.innerHTML = '<span class="m"></span><span class="nm"></span><span class="pt"></span>';
        a.querySelector('.m').textContent = medals[i] || String(i + 1);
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
