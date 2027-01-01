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
  var WEEK_LIMIT = 3;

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
  /* Chosen profile pictures: a gallery of drawn presets, or the player's own
   * picture kept on this device as a small square JPEG. No choice saved =
   * the name-drawn face above, exactly as before. */
  var AV_KEY = 'mdn:avatar';
  function avWrap(bg, inner) {
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="32" fill="' + bg + '"/>' + inner + '</svg>';
  }
  var AV_PRESETS = [
    { id: 'planet', en: 'Planet', ar: 'كوكب', svg: avWrap('#0b1230', '<circle cx="11" cy="13" r="1.2" fill="#fff" opacity=".7"/><circle cx="53" cy="17" r="1.4" fill="#fff" opacity=".6"/><circle cx="50" cy="49" r="1.1" fill="#fff" opacity=".6"/><ellipse cx="32" cy="33" rx="27" ry="8" transform="rotate(-18 32 33)" fill="none" stroke="#8ef0c0" stroke-width="3.4" opacity=".85"/><circle cx="32" cy="33" r="17" fill="#ff9a6b"/><path d="M15 28q17-7 34 0M17 40q15 6 30 0" fill="none" stroke="#ffd166" stroke-width="2.4" opacity=".7"/><circle cx="26" cy="31" r="2.4" fill="#071021"/><circle cx="38" cy="31" r="2.4" fill="#071021"/><path d="M27 38q5 4 10 0" fill="none" stroke="#071021" stroke-width="2.2" stroke-linecap="round"/>') },
    { id: 'robot', en: 'Robot', ar: 'روبوت', svg: avWrap('#0f2230', '<path d="M32 16v-5" stroke="#4ed5ff" stroke-width="2.6" stroke-linecap="round"/><circle cx="32" cy="9" r="3" fill="#ffd166"/><rect x="12" y="30" width="5" height="10" rx="2.5" fill="#4ed5ff"/><rect x="47" y="30" width="5" height="10" rx="2.5" fill="#4ed5ff"/><rect x="16" y="16" width="32" height="30" rx="9" fill="#43587d"/><rect x="20" y="22" width="24" height="18" rx="6" fill="#8ef0c0"/><circle cx="26" cy="30" r="3" fill="#071021"/><circle cx="38" cy="30" r="3" fill="#071021"/><rect x="25" y="36" width="14" height="5" rx="2.5" fill="#071021"/><path d="M29 36v5M32 36v5M35 36v5" stroke="#8ef0c0" stroke-width="1.4"/>') },
    { id: 'cat', en: 'Cat', ar: 'قطة', svg: avWrap('#221628', '<path d="M17 24l3-13 11 8z" fill="#ffb86b"/><path d="M47 24l-3-13-11 8z" fill="#ffb86b"/><path d="M20 20l1.5-7 6 4.5z" fill="#ff9ad0"/><path d="M44 20l-1.5-7-6 4.5z" fill="#ff9ad0"/><circle cx="32" cy="35" r="18" fill="#ffb86b"/><path d="M26 31q2.5-3 5 0M33 31q2.5-3 5 0" fill="none" stroke="#071021" stroke-width="2.4" stroke-linecap="round"/><path d="M32 37l-2.2 2h4.4z" fill="#ff5f8f"/><path d="M32 39v2.5q-2.5 2.5-5 .5M32 41.5q2.5 2.5 5 .5" fill="none" stroke="#071021" stroke-width="1.8" stroke-linecap="round"/><path d="M13 34h8M13 38h8M43 34h8M43 38h8" stroke="#071021" stroke-width="1.5" stroke-linecap="round" opacity=".55"/>') },
    { id: 'alien', en: 'Alien', ar: 'فضائي', svg: avWrap('#12261f', '<path d="M24 18l-4-8M40 18l4-8" stroke="#9ef07a" stroke-width="2.4" stroke-linecap="round"/><circle cx="20" cy="9.5" r="3" fill="#ffd166"/><circle cx="44" cy="9.5" r="3" fill="#ffd166"/><ellipse cx="32" cy="35" rx="18" ry="20" fill="#9ef07a"/><ellipse cx="24" cy="32" rx="5" ry="7" transform="rotate(-18 24 32)" fill="#071021"/><ellipse cx="40" cy="32" rx="5" ry="7" transform="rotate(18 40 32)" fill="#071021"/><circle cx="23" cy="30" r="1.4" fill="#fff"/><circle cx="39" cy="30" r="1.4" fill="#fff"/><path d="M27 45q5 4 10 0" fill="none" stroke="#071021" stroke-width="2.2" stroke-linecap="round"/>') },
    { id: 'ghost', en: 'Ghost', ar: 'شبح', svg: avWrap('#1a1433', '<path d="M15 32a17 17 0 0 1 34 0v20l-5-3-5 4-5-4-5 4-5-4-4 3z" fill="#e8f0ff"/><ellipse cx="26" cy="31" rx="3.6" ry="4.4" fill="#071021"/><ellipse cx="38" cy="31" rx="3.6" ry="4.4" fill="#071021"/><circle cx="25" cy="29.5" r="1.2" fill="#fff"/><circle cx="37" cy="29.5" r="1.2" fill="#fff"/><ellipse cx="32" cy="40" rx="3.6" ry="4.4" fill="#071021"/><circle cx="19" cy="38" r="2.4" fill="#ff9ad0" opacity=".6"/><circle cx="45" cy="38" r="2.4" fill="#ff9ad0" opacity=".6"/>') },
    { id: 'star', en: 'Star', ar: 'نجمة', svg: avWrap('#2b1d0a', '<path d="M32 9l6.6 13.8 15.2 2.1-11 10.6 2.7 15.1L32 43.4 18.5 50.6 21.2 35.5l-11-10.6 15.2-2.1z" fill="#ffd166" stroke="#ff9f1c" stroke-width="2" stroke-linejoin="round"/><circle cx="26.5" cy="31" r="2.2" fill="#071021"/><circle cx="37.5" cy="31" r="2.2" fill="#071021"/><path d="M27 37q5 4.5 10 0" fill="none" stroke="#071021" stroke-width="2.2" stroke-linecap="round"/><circle cx="22" cy="35.5" r="1.8" fill="#ff8a5c" opacity=".7"/><circle cx="42" cy="35.5" r="1.8" fill="#ff8a5c" opacity=".7"/>') },
    { id: 'rocket', en: 'Rocket', ar: 'صاروخ', svg: avWrap('#0c1630', '<circle cx="14" cy="16" r="1.3" fill="#fff" opacity=".7"/><circle cx="51" cy="13" r="1.6" fill="#fff" opacity=".6"/><circle cx="48" cy="26" r="1.1" fill="#fff" opacity=".6"/><circle cx="12" cy="42" r="1.2" fill="#fff" opacity=".5"/><path d="M32 8c8 7 11 18 10 30l-4 5H26l-4-5c-1-12 2-23 10-30z" fill="#f1f5ff"/><path d="M22 32l-7 7 1 7 7-4zM42 32l7 7-1 7-7-4z" fill="#ff6b6b"/><circle cx="32" cy="26" r="5.2" fill="#4ed5ff" stroke="#071021" stroke-width="2"/><circle cx="30.4" cy="24.4" r="1.4" fill="#fff"/><path d="M28 44q4 10 4 10 0 0 4-10z" fill="#ffb020"/><path d="M30 46q2 6 2 6 0 0 2-6z" fill="#ff6b6b"/>') },
    { id: 'king', en: 'King', ar: 'ملك', svg: avWrap('#24123a', '<path d="M17 24l-2 13h34l-2-13-8 6-7-9-7 9z" fill="#ffd166" stroke="#ff9f1c" stroke-width="1.6" stroke-linejoin="round"/><circle cx="32" cy="22" r="2.2" fill="#ff6b6b"/><circle cx="19" cy="28" r="1.8" fill="#4ed5ff"/><circle cx="45" cy="28" r="1.8" fill="#4ed5ff"/><circle cx="32" cy="38" r="16" fill="#ffcf9e"/><circle cx="26" cy="37" r="2.4" fill="#071021"/><circle cx="38" cy="37" r="2.4" fill="#071021"/><path d="M27 43q5 4 10 0" fill="none" stroke="#071021" stroke-width="2.2" stroke-linecap="round"/>') },
    { id: 'ninja', en: 'Ninja', ar: 'نينجا', svg: avWrap('#161c2c', '<circle cx="32" cy="34" r="20" fill="#2b3550"/><rect x="14" y="29" width="36" height="11" rx="5" fill="#f2c9a0"/><circle cx="25" cy="34.5" r="2.3" fill="#071021"/><circle cx="39" cy="34.5" r="2.3" fill="#071021"/><path d="M12 27h40" stroke="#ff6b6b" stroke-width="4"/><path d="M50 27l8-4-2 7 5 2-9 2z" fill="#ff6b6b"/>') },
    { id: 'fox', en: 'Fox', ar: 'ثعلب', svg: avWrap('#2a1408', '<path d="M15 26l2-15 14 9z" fill="#ff8a3d"/><path d="M49 26l-2-15-14 9z" fill="#ff8a3d"/><path d="M19 22l1-8 8 5z" fill="#ffd9a0"/><path d="M45 22l-1-8-8 5z" fill="#ffd9a0"/><circle cx="32" cy="36" r="18" fill="#ff8a3d"/><path d="M19 39q5-6 10-1 3 3 3 6-8 4-13-5zM45 39q-5-6-10-1-3 3-3 6 8 4 13-5z" fill="#fff3e0"/><circle cx="25" cy="33" r="2.6" fill="#071021"/><circle cx="39" cy="33" r="2.6" fill="#071021"/><circle cx="24.2" cy="32.2" r="0.9" fill="#fff"/><circle cx="38.2" cy="32.2" r="0.9" fill="#fff"/><ellipse cx="32" cy="42" rx="3" ry="2.2" fill="#071021"/><path d="M28 46q4 3 8 0" fill="none" stroke="#071021" stroke-width="1.8" stroke-linecap="round"/>') },
    { id: 'panda', en: 'Panda', ar: 'باندا', svg: avWrap('#16201a', '<circle cx="16" cy="19" r="8" fill="#1a1a1a"/><circle cx="48" cy="19" r="8" fill="#1a1a1a"/><circle cx="32" cy="35" r="19" fill="#f4f7f2"/><ellipse cx="24" cy="32" rx="6" ry="7.5" transform="rotate(-15 24 32)" fill="#1a1a1a"/><ellipse cx="40" cy="32" rx="6" ry="7.5" transform="rotate(15 40 32)" fill="#1a1a1a"/><circle cx="25" cy="32" r="2" fill="#fff"/><circle cx="39" cy="32" r="2" fill="#fff"/><ellipse cx="32" cy="40" rx="2.6" ry="2" fill="#1a1a1a"/><path d="M28 44q4 3.5 8 0" fill="none" stroke="#1a1a1a" stroke-width="2" stroke-linecap="round"/>') },
    { id: 'knight', en: 'Knight', ar: 'فارس', svg: avWrap('#1a2030', '<path d="M32 10q10-6 13 4-6-2-9 2z" fill="#ff6b6b"/><path d="M15 34a17 17 0 0 1 34 0v13a4 4 0 0 1-4 4H19a4 4 0 0 1-4-4z" fill="#c8d2e6"/><rect x="19" y="28" width="26" height="11" rx="4" fill="#071021"/><circle cx="26" cy="33.5" r="2.2" fill="#4ed5ff"/><circle cx="38" cy="33.5" r="2.2" fill="#4ed5ff"/><path d="M32 22v22" stroke="#8b98b5" stroke-width="3"/>') }
  ];
  function avSaved() {
    try { return String(localStorage.getItem(AV_KEY) || ''); } catch (e) { return ''; }
  }
  function avPresetSvg(id) {
    for (var i = 0; i < AV_PRESETS.length; i++) if (AV_PRESETS[i].id === id) return AV_PRESETS[i].svg;
    return '';
  }
  function avIsImg(v) { return /^data:image\/(png|jpe?g|webp);base64,[A-Za-z0-9+/=]+$/.test(v); }
  /* The chosen picture belongs to this player only: other names on a board
   * keep their own name-drawn face. */
  function avMe() {
    try {
      if (W.MDN && typeof W.MDN.playerName === 'function') { var n = W.MDN.playerName(); if (n) return n; }
      if (W.MDN && typeof W.MDN.autoName === 'function') { var a = W.MDN.autoName(); if (a) return a; }
    } catch (e) {}
    try { return localStorage.getItem('mdn:name') || ''; } catch (e) { return ''; }
  }
  function avOwn(name) {
    var me = avMe();
    return !!me && String(name == null ? '' : name).trim().toLowerCase() === String(me).trim().toLowerCase();
  }
  function avOut(name) {
    if (!avOwn(name)) return avSvg(name);
    var v = avSaved();
    if (avIsImg(v)) return '';
    var p = v.indexOf('p:') === 0 ? avPresetSvg(v.slice(2)) : '';
    return p || avSvg(name);
  }
  function avUrl(name) {
    if (avOwn(name)) {
      var v = avSaved();
      if (avIsImg(v)) return v;
    }
    return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(avOut(name));
  }
  function avGet() {
    var v = avSaved();
    return ((v.indexOf('p:') === 0 && avPresetSvg(v.slice(2))) || avIsImg(v)) ? v : '';
  }
  function avSet(v) {
    v = String(v == null ? '' : v);
    if (v && !(v.indexOf('p:') === 0 && avPresetSvg(v.slice(2))) && !(avIsImg(v) && v.length <= 400000)) return false;
    try {
      if (v) localStorage.setItem(AV_KEY, v); else localStorage.removeItem(AV_KEY);
    } catch (e) { return false; }
    try { document.dispatchEvent(new CustomEvent('mdn:avatar', { detail: { value: v } })); } catch (e) {}
    return true;
  }
  W.MDNAvatar = {
    url: avUrl, svg: avOut, get: avGet, set: avSet,
    presets: AV_PRESETS.map(function (p) { return { id: p.id, en: p.en, ar: p.ar, url: 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(p.svg) }; })
  };

  var TEXT = {
    en: {
      loading: 'Loading the weekly board…',
      empty: 'No runs posted this week yet — be the first name on the board.',
      err: 'The weekly board could not load right now.',
      retry: 'Try again',
      cached: 'Showing the last saved board while we reconnect.',
      arenaEmpty: 'No confirmed Arena players on the board this week yet. Play a game to post a score, and create a permanent Arena account to appear here.',
      player: 'Player'
    },
    ar: {
      loading: 'جارٍ تحميل لوحة الأسبوع…',
      empty: 'لا توجد نتائج هذا الأسبوع بعد — كن أول اسم على اللوحة.',
      err: 'تعذّر تحميل لوحة الأسبوع الآن.',
      retry: 'إعادة المحاولة',
      cached: 'نعرض آخر لوحة محفوظة أثناء إعادة الاتصال.',
      arenaEmpty: 'لا لاعبين بحساب أرينا مؤكد على اللوحة هذا الأسبوع بعد. العب وسجّل نتيجة، وأنشئ حسابًا دائمًا لتظهر هنا.',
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

    /* When the Arena layer is on, the weekly board comes from real Arena
       accounts: confirmed public players only, best score per game added up.
       The old local /api/week board stays as the fallback when the layer is
       off. */
    function arenaOn() {
      return !!(W.MDNSocial && W.MDNSocial.enabled && typeof W.MDNSocial.weekBoard === 'function');
    }
    function paintArena(j) {
      var rows = (j && j.players) || [];
      box.removeAttribute('aria-busy');
      if (!rows.length) {
        box.innerHTML = '<p class="empty"></p>';
        box.firstChild.textContent = t.arenaEmpty;
        return;
      }
      box.innerHTML = '';
      rows.slice(0, limit).forEach(function (p, i) {
        var a = document.createElement('a');
        a.className = 'wrow';
        a.href = (lang === 'ar' ? '/ar' : '') + '/play/p/?u=' + encodeURIComponent(p.short_id || '');
        a.title = '@' + (p.handle || '') + ' · ' + (lang === 'ar' ? 'مستوى ' : 'Level ') + (p.level || 1);
        a.innerHTML = '<span class="m"></span><img class="av" alt="" width="84" height="84" loading="lazy"><span class="nm"></span><span class="pt"></span>';
        a.querySelector('.m').textContent = medals[i] || String(i + 1);
        a.querySelector('.av').src = W.MDNSocial.avatarUrl(p);
        a.querySelector('.nm').textContent = p.display_name || t.player;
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
      if (arenaOn()) W.MDNSocial.weekBoard(opts.days || 7, limit).then(paintArena, fail);
      else week(limit, opts.days || 7).then(paint, fail);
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
