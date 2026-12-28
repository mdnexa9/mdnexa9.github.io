/* MD Nexa arcade — player layer (v2).
 *
 * One shared file that upgrades every arcade page without touching any game:
 *
 *   play page   a player hub button in the play bar (profile, quests + shop,
 *               this game's top players, "play next" + "continue"), per-game
 *               install button, active play time for quests, automatic score
 *               capture for our framed games, and ?embed=1 full-page mode;
 *   landing     an "Embed game" button with a ready iframe snippet + backlink,
 *               and a per-game install button;
 *   index       a floating player hub button;
 *   every page  achievement share cards (canvas PNG) when a badge unlocks.
 *
 * Needs, in load order: api.js, points.js, ratings.js, player.js, arcade-pwa.js,
 * share-score.js, arcade-quests.js. Every feature is optional and guarded:
 * with no API or no localStorage the page still works.
 */
(function () {
  'use strict';
  var W = window, D = document;
  if (W.MDNPlus) return;

  var AR = (D.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0 ||
    /[?&]lang=ar\b/.test(location.search);
  var PATH = location.pathname;
  var PLAY = /^\/play\/([a-z0-9][a-z0-9-]*)\/play\/?$/.exec(PATH);
  var LAND = /^(?:\/ar)?\/play\/([a-z0-9][a-z0-9-]*)\/(?:index\.html)?$/.exec(PATH);
  var SLUG = PLAY ? PLAY[1] : '';
  var BODY = D.body;
  var IS_INDEX = !!(BODY && BODY.classList.contains('arcade-index'));
  var IS_LANDING = !!(LAND && BODY && BODY.classList.contains('arcade-game') &&
    !BODY.classList.contains('arcade-index') && !BODY.classList.contains('arcade-genre') &&
    ['leaderboard', 'me', 'daily', 'launch-kit', 'covers'].indexOf(LAND[1]) < 0);
  var BASE = 'https://mdnexa.online';

  var S = AR ? {
    hub: 'ملف اللاعب', coins: 'عملة', tabMe: 'ملفي', tabQuests: 'المهام والمتجر',
    tabBoard: 'المتصدرون', tabNext: 'العب بعدها', close: 'إغلاق',
    install: 'ثبّت اللعبة', installArcade: 'ثبّت الأركيد', installHint: 'العب بلا إنترنت من الشاشة الرئيسية',
    embed: 'ضمّن اللعبة', embedTitle: 'ضمّن هذه اللعبة في موقعك',
    embedSub: 'انسخ الكود وضعه في أي صفحة. الرابط أسفله يعود إلى صفحة اللعبة على MD Nexa.',
    copy: 'انسخ الكود', copied: 'نُسخ الكود ✓', copyFail: 'انسخ الكود يدويًا من الصندوق',
    changeName: 'تغيير الاسم', profile: 'ملفي الكامل', daily: 'تحدي اليوم', arcade: 'كل الألعاب',
    gamePage: 'صفحة اللعبة', continue: 'تابع اللعب', contSub: 'آخر ما فتحت',
    playNext: 'العب بعدها', playNextSub: 'اقتراحات من نفس النوع', play: 'العب',
    noRecent: 'لم تفتح أي لعبة بعد.', noSuggest: 'لا اقتراحات الآن.',
    yourBest: 'أفضل نتيجة لك', topNow: 'أفضل اللاعبين في {t}', refresh: 'تحديث',
    boardEmpty: 'لا نتائج على اللوحة بعد — كن أول اسم عليها.',
    boardErr: 'تعذّر تحميل اللوحة الآن.', you: 'أنت',
    bestLocal: 'أفضل نتيجة محفوظة على جهازك',
    weekly: 'لوحة الأسبوع', weekEmpty: 'لا نتائج هذا الأسبوع بعد.',
    level: 'المستوى', points: 'نقطة', streak: 'يوم متتالي', rounds: 'جولة',
    newBadge: 'وسام جديد', share: 'شارك', shareBadge: 'شارك وسامك',
    badgeSub: 'وسام على أركيد MD Nexa', download: 'حمّل الصورة', nativeShare: 'مشاركة',
    badgeCopied: 'نُسخ نص المشاركة ✓', badgeText: 'حصلت على وسام {b} في أركيد MD Nexa — هل تتحداني؟',
    todayQuest: 'لديك {n} مهام جاهزة للاستلام',
    hubName: 'لاعب', openProfile: 'افتح ملفك الكامل',
    later: 'لاحقًا', loading: 'جارٍ التحميل…', retry: 'إعادة المحاولة'
  } : {
    hub: 'Player hub', coins: 'coins', tabMe: 'My profile', tabQuests: 'Quests & shop',
    tabBoard: 'Top players', tabNext: 'Play next', close: 'Close',
    install: 'Install game', installArcade: 'Install arcade', installHint: 'Play offline from your home screen',
    embed: 'Embed game', embedTitle: 'Embed this game on your site',
    embedSub: 'Copy the code into any page. The link under it points back to the game page on MD Nexa.',
    copy: 'Copy code', copied: 'Code copied ✓', copyFail: 'Copy the code by hand from the box',
    changeName: 'Change name', profile: 'Full profile', daily: 'Daily challenge', arcade: 'All games',
    gamePage: 'Game page', continue: 'Continue playing', contSub: 'The last games you opened',
    playNext: 'Play next', playNextSub: 'More from the same genre', play: 'Play',
    noRecent: 'You have not opened a game yet.', noSuggest: 'No suggestions right now.',
    yourBest: 'Your best score', topNow: 'Top players in {t}', refresh: 'Refresh',
    boardEmpty: 'No runs on the board yet — be the first name on it.',
    boardErr: 'The board could not load right now.', you: 'You',
    bestLocal: 'Best score saved on this device',
    weekly: 'This week’s board', weekEmpty: 'No runs this week yet.',
    level: 'Level', points: 'points', streak: 'day streak', rounds: 'rounds',
    newBadge: 'New badge', share: 'Share', shareBadge: 'Share your badge',
    badgeSub: 'A badge on MD Nexa Arcade', download: 'Download image', nativeShare: 'Share',
    badgeCopied: 'Share text copied ✓', badgeText: 'I earned the {b} badge on MD Nexa Arcade — can you beat me?',
    todayQuest: '{n} quests ready to claim',
    hubName: 'Player', openProfile: 'Open your full profile',
    later: 'Later', loading: 'Loading…', retry: 'Try again'
  };

  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function ls(k, v) {
    try {
      if (v === undefined) return localStorage.getItem(k);
      if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v);
    } catch (e) {}
    return null;
  }
  function ss(k, v) {
    try {
      if (v === undefined) return sessionStorage.getItem(k);
      sessionStorage.setItem(k, v);
    } catch (e) {}
    return null;
  }
  function fmt(n) { return Number(n || 0).toLocaleString('en-US'); }
  function say(name, params) {
    try { if (W.MDNAnalytics && W.MDNAnalytics.event) W.MDNAnalytics.event(name, params || {}); } catch (e) {}
  }

  /* Local usage counters for the arcade features (embed, play next, rating
     prompt, install, share, daily). They stay on this device in one small
     record and are shown in /play/me/ with a copy-JSON button. */
  var MET_KEY = 'mdn:metrics:v1';
  function metricsStore() {
    try {
      var m = JSON.parse(ls(MET_KEY) || 'null');
      if (!m || typeof m !== 'object' || Array.isArray(m)) m = {};
      if (!m.c || typeof m.c !== 'object') m.c = {};
      return m;
    } catch (e) { return { c: {} }; }
  }
  function metric(name) {
    if (!name) return;
    try {
      var m = metricsStore();
      var d = new Date();
      var day = d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate();
      var r = m.c[name];
      if (!r || typeof r !== 'object') r = m.c[name] = { n: 0, t: 0, d: day };
      r.n = (Number(r.n) || 0) + 1;
      if (r.d === day) r.t = (Number(r.t) || 0) + 1; else { r.d = day; r.t = 1; }
      r.at = Date.now();
      m.v = 1;
      ls(MET_KEY, JSON.stringify(m));
    } catch (e) {}
  }
  W.MDNMetrics = {
    count: metric,
    snapshot: metricsStore,
    reset: function () { try { localStorage.removeItem(MET_KEY); } catch (e) {} },
    key: MET_KEY
  };
  function profileHref() { return (AR ? '/ar' : '') + '/play/me/'; }
  function dailyHref() { return (AR ? '/ar' : '') + '/play/daily/'; }
  function arcadeHref() { return AR ? '/ar/play/' : '/play/'; }
  function playHref(slug) { return '/play/' + slug + '/play/' + (AR ? '?lang=ar' : ''); }
  function landHref(slug) { return (AR ? '/ar/play/' : '/play/') + slug + '/'; }

  function ensureCss() {
    if (D.getElementById('mdn-plus-css')) return;
    var l = D.createElement('link');
    l.id = 'mdn-plus-css';
    l.rel = 'stylesheet';
    l.href = '/assets/arcade-plus.css?v=1';
    (D.head || D.documentElement).appendChild(l);
  }

  /* ------------------------------------------------------------------- toast */
  var toastEl = null, toastTimer = 0;
  function toast(msg) {
    if (!D.body) return;
    if (D.getElementById('mdn-share-ui')) {
      try { if (W.MDNShare && W.MDNShare.toast) { W.MDNShare.toast(esc(msg), 3400); return; } } catch (e) {}
    }
    if (!toastEl) {
      toastEl = D.createElement('div');
      toastEl.setAttribute('role', 'status');
      toastEl.setAttribute('aria-live', 'polite');
      toastEl.style.cssText = 'position:fixed;top:calc(12px + env(safe-area-inset-top));left:50%;transform:translateX(-50%);z-index:2147483600;' +
        'max-width:calc(100vw - 24px);padding:9px 15px;border-radius:999px;border:1px solid rgba(255,255,255,.18);background:rgba(8,7,20,.95);' +
        'color:#eef1f9;font:650 12.5px/1.4 -apple-system,BlinkMacSystemFont,"Segoe UI",Tahoma,Roboto,sans-serif;box-shadow:0 14px 34px -14px #000;text-align:center';
      D.body.appendChild(toastEl);
    }
    toastEl.textContent = msg;
    toastEl.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { if (toastEl) toastEl.hidden = true; }, 3400);
  }

  /* ------------------------------------------------------------------- games */
  var gamesPromise = null;
  function normGames(rows, withCover) {
    if (!Array.isArray(rows)) return [];
    return rows.map(function (g) {
      if (g && g.s) {
        return { slug: g.s, title: g.t, category: g.c, score: Number(g.r) || 0, own: !!g.o,
          url: g.u || ('/play/' + g.s + '/'), blurb: g.b || '', cover: g.i || ('/play/covers/' + g.s + '.webp') };
      }
      return { slug: g.slug, title: g.title, category: g.category, score: Number(g.score) || 0, own: !!g.own,
        url: g.url || ('/play/' + g.slug + '/'), blurb: g.blurb || '', cover: (withCover || '/play/covers/' + g.slug + '.webp') };
    }).filter(function (g) { return g.slug && g.title; });
  }
  function embedData() {
    try {
      var n = D.getElementById('arcade-data');
      if (n) return normGames(JSON.parse(n.textContent || '[]'));
    } catch (e) {}
    return null;
  }
  function loadGames() {
    if (gamesPromise) return gamesPromise;
    var local = null;
    try {
      var box = JSON.parse(ls('mdn:games:v1') || 'null');
      if (box && Array.isArray(box.g) && Date.now() - box.at < 24 * 3600 * 1000) local = normGames(box.g);
    } catch (e) {}
    if (!local || !local.length) local = embedData();
    if (local && local.length) { gamesPromise = Promise.resolve(local); return gamesPromise; }
    gamesPromise = fetch('/play/games.json', { cache: 'force-cache' }).then(function (r) {
      if (!r.ok) throw new Error('games');
      return r.json();
    }).then(function (rows) {
      var g = normGames(rows, '/play/covers/');
      g.forEach(function (x) { x.cover = '/play/covers/' + x.slug + '.webp'; });
      try { ls('mdn:games:v1', JSON.stringify({ at: Date.now(), g: g })); } catch (e) {}
      return g;
    }).catch(function () { return local || []; });
    return gamesPromise;
  }
  function myName() {
    try {
      if (W.MDN && typeof W.MDN.playerName === 'function') return W.MDN.playerName() || '';
      if (W.MDN && typeof W.MDN.autoName === 'function') return W.MDN.autoName() || '';
    } catch (e) {}
    return ls('mdn:name') || '';
  }
  function myBest(slug) {
    var best = 0;
    try {
      var xp = JSON.parse(ls('mdn:xp') || '{}');
      if (xp && xp.games && xp.games[slug]) best = Math.max(best, Number(xp.games[slug].best) || 0);
    } catch (e) {}
    best = Math.max(best, Number(ls('mdn:best:' + slug) || 0) || 0);
    return best;
  }
  function coverErr(img) {
    img.onerror = function () {
      img.onerror = null;
      if (img.src.indexOf('.webp') > -1) img.src = img.src.replace('.webp', '.jpg');
    };
  }
  function coverImg(slug, cls, alt) {
    var img = D.createElement('img');
    img.loading = 'lazy'; img.decoding = 'async'; img.alt = alt || '';
    img.src = '/play/covers/' + slug + '.webp';
    if (cls) img.className = cls;
    coverErr(img);
    return img;
  }

  /* --------------------------------------------------------------- hub drawer */
  var hub = null, hubTab = 'me', lastFocus = null;
  function hubOpen(tab) {
    if (!D.body) return;
    if (!hub) buildHub();
    lastFocus = D.activeElement;
    hub.ov.hidden = false;
    D.documentElement.style.overflow = 'hidden';
    hubPaint(tab || hubTab || 'me');
    setTimeout(function () { try { hub.close.focus(); } catch (e) {} }, 30);
  }
  function hubClose() {
    if (!hub) return;
    hub.ov.hidden = true;
    D.documentElement.style.overflow = '';
    if (lastFocus && lastFocus.focus) { try { lastFocus.focus(); } catch (e) {} }
  }
  function hubCoins() {
    var n = 0;
    try { n = W.MDNQuests ? W.MDNQuests.stats().coins : Number(ls('mdn:coins') || 0); } catch (e) {}
    return n;
  }
  function buildHub() {
    var ov = D.createElement('div');
    ov.className = 'mdn-hub-ov';
    ov.hidden = true;
    ov.innerHTML =
      '<aside class="mdn-drawer" role="dialog" aria-modal="true" aria-label="' + esc(S.hub) + '">' +
      '<div class="mdn-dhead"><b>' + esc(S.hub) + '</b><span class="mdn-coins">🪙 <i data-hub-coins>0</i></span>' +
      '<button type="button" class="mdn-x" data-hub-close aria-label="' + esc(S.close) + '">×</button></div>' +
      '<div class="mdn-tabs" role="tablist">' +
      '<button type="button" class="mdn-tab" role="tab" data-tab="me">👤 ' + esc(S.tabMe) + '</button>' +
      '<button type="button" class="mdn-tab" role="tab" data-tab="quests">🎯 ' + esc(S.tabQuests) + '</button>' +
      '<button type="button" class="mdn-tab" role="tab" data-tab="board">🏆 ' + esc(S.tabBoard) + '</button>' +
      '<button type="button" class="mdn-tab" role="tab" data-tab="next">▶ ' + esc(S.tabNext) + '</button>' +
      '</div><div class="mdn-dbody" data-hub-body></div></aside>';
    D.body.appendChild(ov);
    var drawer = ov.querySelector('.mdn-drawer');
    hub = {
      ov: ov, drawer: drawer, body: ov.querySelector('[data-hub-body]'),
      coins: ov.querySelector('[data-hub-coins]'), close: ov.querySelector('[data-hub-close]'),
      tabs: ov.querySelectorAll('.mdn-tab')
    };
    ov.addEventListener('click', function (e) { if (e.target === ov) hubClose(); });
    hub.close.addEventListener('click', hubClose);
    D.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && hub && !hub.ov.hidden) hubClose();
    });
    [].forEach.call(hub.tabs, function (t) {
      t.addEventListener('click', function () { hubPaint(t.getAttribute('data-tab')); });
    });
    D.addEventListener('mdn:quests', function () {
      if (hub && !hub.ov.hidden) {
        hub.coins.textContent = fmt(hubCoins());
        if (hubTab === 'quests' && W.MDNQuests) W.MDNQuests.render(hub.body);
        markHubDot();
      }
    });
    D.addEventListener('mdn:name', function () { if (hub && !hub.ov.hidden && hubTab === 'me') hubPaint('me'); });
  }
  function markHubDot() {
    var n = 0;
    try { n = W.MDNQuests ? W.MDNQuests.stats().ready : 0; } catch (e) {}
    [].forEach.call(D.querySelectorAll('[data-mdn-hub]'), function (b) {
      b.classList.toggle('has-dot', n > 0);
      var d = b.querySelector('.mdn-dot');
      if (d) d.textContent = n > 9 ? '9+' : String(n);
      if (n > 0 && !b.getAttribute('data-tip')) b.setAttribute('data-tip', S.todayQuest.replace('{n}', n));
    });
  }
  function hubPaint(tab) {
    hubTab = tab;
    [].forEach.call(hub.tabs, function (t) {
      t.setAttribute('aria-selected', t.getAttribute('data-tab') === tab ? 'true' : 'false');
    });
    hub.coins.textContent = fmt(hubCoins());
    hub.body.innerHTML = '';
    if (tab === 'me') paintMe(hub.body);
    else if (tab === 'quests') {
      if (W.MDNQuests) W.MDNQuests.render(hub.body);
      else hub.body.innerHTML = '<p class="mdn-empty">' + esc(S.loading) + '</p>';
    } else if (tab === 'board') paintBoard(hub.body);
    else if (tab === 'next') paintNext(hub.body);
  }
  function paintMe(box) {
    var name = myName() || (AR ? S.hubName : S.hubName);
    var st = null;
    try { st = W.MDNPoints ? W.MDNPoints.stats() : null; } catch (e) {}
    var rank = st ? (AR ? st.rank.ar : st.rank.en) : '';
    var av = W.MDNAvatar ? W.MDNAvatar.url(name) : '';
    box.innerHTML =
      '<div class="mdn-me">' + (av ? '<img src="' + esc(av) + '" alt="" width="54" height="54">' : '') +
      '<span class="mdn-me-txt"><b>' + esc(name) + '</b>' +
      '<small>' + (st ? esc(rank) + ' · ' + S.level + ' ' + st.level + ' · ' + fmt(st.total) + ' ' + S.points +
        (st.streak > 1 ? ' · 🔥 ' + st.streak : '') : '') + '</small>' +
      '<button type="button" data-mdn-rename>' + esc(S.changeName) + '</button></span></div>' +
      '<div class="mdn-xpwrap" data-hub-xp></div>' +
      '<div class="mdn-links">' +
      '<a class="mdn-link" href="' + esc(profileHref()) + '"><i>👤</i><span>' + esc(S.profile) + '<small>' + esc(S.openProfile) + '</small></span></a>' +
      '<a class="mdn-link" href="' + esc(dailyHref()) + '"><i>🎯</i><span>' + esc(S.daily) + '<small>' + esc(S.play) + ' · ' + esc(S.coins) + '</small></span></a>' +
      (SLUG ? '<a class="mdn-link" href="' + esc(landHref(SLUG)) + '"><i>ℹ️</i><span>' + esc(S.gamePage) + '<small>' + esc(S.playNextSub) + '</small></span></a>' : '') +
      '<a class="mdn-link" href="' + esc(arcadeHref()) + '"><i>🎮</i><span>' + esc(S.arcade) + '<small>' + esc(S.continue) + '</small></span></a>' +
      '</div>';
    var xpBox = box.querySelector('[data-hub-xp]');
    try { if (xpBox && W.MDNPoints) W.MDNPoints.render(xpBox); } catch (e) {}
    var ren = box.querySelector('[data-mdn-rename]');
    if (ren) ren.addEventListener('click', function () {
      if (W.MDN && typeof W.MDN.askName === 'function') W.MDN.askName(function () { hubPaint('me'); });
    });
  }
  function paintBoard(box) {
    if (SLUG) { paintGameBoard(box, SLUG); return; }
    box.innerHTML = '<h3>' + esc(S.weekly) + '</h3><div class="mdn-weeklist" data-hub-week><p class="mdn-empty">' + esc(S.loading) + '</p></div>';
    var holder = box.querySelector('[data-hub-week]');
    if (W.MDNAPI && W.MDNAPI.renderWeek) {
      W.MDNAPI.renderWeek(holder, { lang: AR ? 'ar' : 'en', limit: 10, href: (AR ? '/ar' : '') + '/play/leaderboard/' });
    } else {
      holder.innerHTML = '<p class="mdn-empty">' + esc(S.boardErr) + '</p>';
    }
  }
  function paintGameBoard(box, slug) {
    var base = (W.MDN && typeof W.MDN.api === 'string' && W.MDN.api) || (W.MDNAPI && W.MDNAPI.base) || '';
    var best = myBest(slug);
    var title = '';
    try {
      var h = D.querySelector('.ptitle');
      if (h && h.firstChild) title = String(h.firstChild.textContent || '').trim();
    } catch (e) {}
    if (!title) title = slug;
    box.innerHTML = '<h3>' + esc(S.topNow.replace('{t}', title)) + '</h3>' +
      '<p class="mdn-empty">' + esc(S.loading) + '</p>';
    function draw(rows, err) {
      var me = myName();
      var html = '<div class="mdn-board" role="list">';
      if (err) html += '<p class="mdn-empty">' + esc(S.boardErr) + '</p>';
      else if (!rows.length) html += '<p class="mdn-empty">' + esc(S.boardEmpty) + '</p>';
      else rows.slice(0, 10).forEach(function (r, i) {
        var nm = String(r.name || S.hubName);
        var mine = me && nm.toLowerCase() === me.toLowerCase();
        html += '<div class="mdn-brow' + (mine ? ' me' : '') + '" role="listitem">' +
          '<span class="mdn-br">' + (i < 3 ? ['🥇', '🥈', '🥉'][i] : '#' + (i + 1)) + '</span>' +
          (W.MDNAvatar ? '<img src="' + esc(W.MDNAvatar.url(nm)) + '" alt="" width="26" height="26">' : '') +
          '<b>' + esc(nm) + (mine ? ' · ' + esc(S.you) : '') + '</b>' +
          '<em>' + fmt(r.score) + '</em></div>';
      });
      html += '</div>';
      html += '<p class="mdn-bnote">' + esc(S.yourBest) + ': <b>' + (best > 0 ? fmt(best) : '—') + '</b>' +
        (best > 0 ? ' · ' + esc(S.bestLocal) : '') + '</p>';
      html += '<button type="button" class="mdn-mini-btn" data-board-refresh>' + esc(S.refresh) + '</button>';
      box.innerHTML = '<h3>' + esc(S.topNow.replace('{t}', title)) + '</h3>' + html;
      var rf = box.querySelector('[data-board-refresh]');
      if (rf) rf.addEventListener('click', function () { paintGameBoard(box, slug); });
    }
    var ctrl = typeof AbortController === 'function' ? new AbortController() : null;
    var timer = ctrl && setTimeout(function () { ctrl.abort(); }, 7000);
    fetch(base + '/api/scores?slug=' + encodeURIComponent(slug) + '&limit=10', ctrl ? { signal: ctrl.signal } : {})
      .then(function (r) { if (timer) clearTimeout(timer); if (!r.ok) throw new Error('http'); return r.json(); })
      .then(function (j) { draw((j && j.scores) || [], false); })
      .catch(function () { if (timer) clearTimeout(timer); draw([], true); });
  }
  function paintNext(box) {
    box.innerHTML = '<p class="mdn-empty">' + esc(S.loading) + '</p>';
    loadGames().then(function (games) {
      var bySlug = {};
      games.forEach(function (g) { bySlug[g.slug] = g; });
      var recent = [], recentGames = [];
      try {
        var rc = JSON.parse(ls('mdn:recent:v1') || '[]');
        if (Array.isArray(rc)) recent = rc.filter(function (s) { return bySlug[s] && s !== SLUG; }).slice(0, 4);
        recentGames = recent.map(function (s) { return bySlug[s]; }).filter(Boolean);
      } catch (e) {}
      var cur = bySlug[SLUG] || null;
      var recentSlugs = recentGames.map(function (g) { return g.slug; });
      var pool = games.filter(function (g) { return g.slug !== SLUG && recentSlugs.indexOf(g.slug) < 0; });
      var same = cur ? pool.filter(function (g) { return g.category === cur.category; }) : [];
      same.sort(function (a, b) { return (b.own - a.own) || (b.score - a.score); });
      var pick = same.slice(0, 4);
      if (pick.length < 4) {
        pool.slice().sort(function (a, b) { return (b.own - a.own) || (b.score - a.score); }).forEach(function (g) {
          if (pick.length < 4 && !pick.some(function (x) { return x.slug === g.slug; })) pick.push(g);
        });
      }
      function tiles(list) {
        return list.map(function (g) {
          return '<a class="mdn-game" href="' + esc(playHref(g.slug)) + '" data-play="' + esc(g.slug) + '" data-plus-next="' + esc(g.slug) + '">' +
            '<img src="/play/covers/' + esc(g.slug) + '.webp" alt="" loading="lazy" decoding="async" onerror="this.onerror=null;this.src=this.src.replace(\'.webp\',\'.jpg\')">' +
            '<b>' + esc(g.title) + '</b><small>★ ' + Number(g.score).toFixed(1) + '</small></a>';
        }).join('');
      }
      var h = '';
      h += '<div class="mdn-gtitle"><span>' + esc(S.continue) + ' · ' + esc(S.contSub) + '</span><a href="' + esc(profileHref()) + '">' + esc(S.profile) + ' →</a></div>';
      h += recentGames.length ? '<div class="mdn-next">' + tiles(recentGames) + '</div>' : '<p class="mdn-empty">' + esc(S.noRecent) + '</p>';
      h += '<div class="mdn-gtitle" style="margin-top:12px"><span>' + esc(S.playNext) + ' · ' + esc(S.playNextSub) + '</span></div>';
      h += pick.length ? '<div class="mdn-next">' + tiles(pick) + '</div>' : '<p class="mdn-empty">' + esc(S.noSuggest) + '</p>';
      box.innerHTML = h;
      box.onclick = function onNext(e) {
        var a = e.target && e.target.closest ? e.target.closest('a[data-plus-next]') : null;
        if (!a) return;
        say('play_next_click', { slug: a.getAttribute('data-plus-next'), from: SLUG || 'hub' });
        metric('play_next_click');
      };
    });
  }

  /* --------------------------------------------------- auto score (own frames) */
  var POSTERS = { 'echo-cosmos': 1, 'tiny-planet': 1, 'level-liar': 1, 'rubber-grab': 1, 'echo-survivors': 1 };
  function autoCaptureOwn(slug, hosted) {
    if (hosted || POSTERS[slug]) return;
    var frame = D.getElementById('frame') || D.querySelector('.pstage iframe');
    if (!frame) return;
    var posted = 0, best = 0, quiet = 0, activeMs = 0, lastAt = Date.now(), postedMin = 0;
    /* A score that arrived through the shared channel (MDNBridge.score, e.g.
       One Shot's own run score) counts as this run's best, so the minutes
       fallback does not post a second, weaker entry. */
    D.addEventListener('mdn:bridge-score', function (e) {
      var d = e.detail || {};
      if (d.slug !== slug) return;
      var sc = Math.round(Number(d.score) || 0);
      if (sc > 0) { if (sc > best) best = sc; if (sc > posted) posted = sc; clearTimeout(quiet); }
    });
    function num(v) {
      v = parseFloat(v);
      return isFinite(v) && v > 0 && v < 1e9 ? v : 0;
    }
    function read() {
      var v = 0, w = null, doc = null;
      try { w = frame.contentWindow; doc = frame.contentDocument; } catch (e) {}
      if (w) {
        try { v = Math.max(v, num(w.score), num(w.gameScore), num(w.points)); } catch (e) {}
      }
      if (doc) {
        try {
          /* Clear score boxes first (a value of 1 is a real score here). */
          var els = doc.querySelectorAll('#score, #hudScore, #ovScore, [id*="score" i], [class*="score" i]');
          for (var i = 0; i < els.length && i < 8; i++) {
            var el = els[i];
            if (!el) continue;
            var cs = w && w.getComputedStyle ? w.getComputedStyle(el) : null;
            if (cs && (cs.display === 'none' || cs.visibility === 'hidden')) continue;
            var txt = String(el.textContent || '').replace(/,/g, '');
            var m = /(\d+(?:\.\d+)?)/.exec(txt);
            if (m) v = Math.max(v, num(m[1]));
          }
          /* HUD-only games (level counters, score strips): the first number is
             the run value. A value of 1 is the starting level, not a run, so
             it only counts from 2 up. */
          var huds = doc.querySelectorAll('#hud, [id*="hud" i], [class*="hud" i]');
          for (var j = 0; j < huds.length && j < 6; j++) {
            var he = huds[j];
            if (!he) continue;
            var hs = w && w.getComputedStyle ? w.getComputedStyle(he) : null;
            if (hs && (hs.display === 'none' || hs.visibility === 'hidden')) continue;
            var hm = /(\d+)/.exec(String(he.textContent || ''));
            if (hm) { var hv = parseInt(hm[1], 10) || 0; if (hv >= 2) v = Math.max(v, hv); }
          }
        } catch (e) {}
      }
      return Math.round(v);
    }
    /* Games that keep their run in a closure (no score in the page) still get a
       board entry: minutes of real play, posted when the player leaves, the
       same rule hosted-auto.js uses for hosted games. */
    function postMinutes(leave) {
      if (best > 0 || activeMs < 60000) return;
      var mins = Math.floor(activeMs / 60000);
      if (!(mins > 0) || mins <= postedMin) return;
      postedMin = mins;
      var name = '';
      try { name = (W.MDN && W.MDN.autoName && W.MDN.autoName()) || ''; } catch (e) {}
      if (!name || !W.MDN) return;
      if (leave) {
        try {
          var base = (W.MDN && typeof W.MDN.api === 'string') ? W.MDN.api : '';
          if (!base || !W.MDN.voter) return;
          var body = JSON.stringify({ slug: slug, voter: W.MDN.voter(), score: mins, name: name });
          if (navigator.sendBeacon) navigator.sendBeacon(base.replace(/\/+$/, '') + '/api/score', new Blob([body], { type: 'text/plain' }));
          say('game_score', { slug: slug, score: mins });
        } catch (e) {}
        return;
      }
      if (typeof W.MDN.postScore !== 'function') return;
      W.MDN.postScore(slug, mins, name).then(function (r) {
        if (r && r.shared && W.MDNShare && W.MDNShare.auto) W.MDNShare.auto(slug, mins, name, r.rank);
      }).catch(function () {});
    }
    function recently(v) {
      try {
        var j = JSON.parse(ss('mdn:ac:' + slug) || 'null');
        return !!(j && j.v === v && Date.now() - j.at < 120000);
      } catch (e) { return false; }
    }
    function post(v, leave) {
      v = Math.round(v);
      if (!(v > 0) || v <= posted) return;
      if (recently(v)) { posted = v; return; }
      posted = v;
      try { ss('mdn:ac:' + slug, JSON.stringify({ v: v, at: Date.now() })); } catch (e) {}
      var name = '';
      try { name = (W.MDN && W.MDN.autoName && W.MDN.autoName()) || ''; } catch (e) {}
      if (!name || !W.MDN || typeof W.MDN.postScore !== 'function') return;
      if (leave) {
        try {
          var base = (W.MDN && typeof W.MDN.api === 'string') ? W.MDN.api : '';
          if (!base) return;
          var body = JSON.stringify({ slug: slug, voter: W.MDN.voter(), score: v, name: name });
          if (navigator.sendBeacon) navigator.sendBeacon(base.replace(/\/+$/, '') + '/api/score', new Blob([body], { type: 'text/plain' }));
          say('game_score', { slug: slug, score: v });
        } catch (e) {}
        return;
      }
      W.MDN.postScore(slug, v, name).then(function (r) {
        if (!r || !r.shared) return;
        if (W.MDNShare && W.MDNShare.auto) W.MDNShare.auto(slug, v, name, r.rank);
        if (W.MDNShare && W.MDNShare.promptRate) W.MDNShare.promptRate(slug, 3200);
      }).catch(function () {});
    }
    function sample() {
      if (W.MDNStartEnd && W.MDNStartEnd.gated && !W.MDNStartEnd.started) { lastAt = Date.now(); return; }
      var now = Date.now();
      if (D.visibilityState !== 'hidden') activeMs += Math.min(now - lastAt, 5000);
      lastAt = now;
      if (D.visibilityState === 'hidden') return;
      var v = 0;
      try { v = read(); } catch (e) { v = 0; }
      if (v > best) {
        best = v;
        clearTimeout(quiet);
        quiet = setTimeout(function () { if (best > posted) post(best, false); }, 5000);
      }
    }
    D.addEventListener('visibilitychange', function () {
      if (D.visibilityState === 'hidden') {
        sample(); clearTimeout(quiet);
        if (best > posted) post(best, false); else postMinutes(false);
      } else { lastAt = Date.now(); }
    });
    W.addEventListener('pagehide', function () {
      sample(); clearTimeout(quiet);
      if (best > posted) post(best, true); else postMinutes(true);
    });
    frame.addEventListener('load', function () { setTimeout(sample, 1800); });
    setTimeout(sample, 2000);
    setInterval(sample, 1600);
  }

  /* ------------------------------------------------------------- play bar UI */
  function barButtons() {
    var bar = D.querySelector('.pbar .pactions');
    if (!bar || bar.querySelector('[data-mdn-hub]')) return;
    var hubBtn = D.createElement('button');
    hubBtn.type = 'button';
    hubBtn.className = 'mdn-hub-btn';
    hubBtn.setAttribute('data-mdn-hub', '1');
    hubBtn.setAttribute('aria-label', S.hub);
    hubBtn.title = S.hub;
    hubBtn.innerHTML = '👤<span class="mdn-dot"></span>';
    hubBtn.addEventListener('click', function () { hubOpen('me'); });
    bar.insertBefore(hubBtn, bar.firstChild);

    var inst = D.createElement('button');
    inst.type = 'button';
    inst.className = 'mdn-install-btn';
    inst.setAttribute('data-install-arcade', '1');
    inst.setAttribute('data-label', '1');
    inst.textContent = '⤓ ' + S.install;
    inst.hidden = true;
    bar.insertBefore(inst, hubBtn.nextSibling);
    if (W.MDNPWA && W.MDNPWA.installable && W.MDNPWA.installable()) inst.hidden = false;
    markHubDot();
  }
  function fab() {
    if (!IS_INDEX || D.getElementById('mdn-fab')) return;
    var b = D.createElement('button');
    b.type = 'button';
    b.id = 'mdn-fab';
    b.className = 'mdn-fab';
    b.setAttribute('data-mdn-hub', '1');
    b.setAttribute('aria-label', S.hub);
    b.innerHTML = '<span class="mdn-fab-ic">👤</span><span data-fab-txt></span>';
    function paint() {
      var st = null;
      try { st = W.MDNPoints ? W.MDNPoints.stats() : null; } catch (e) {}
      var name = myName() || S.hubName;
      var t = b.querySelector('[data-fab-txt]');
      t.innerHTML = esc(name) + '<small>' + (st ? S.level + ' ' + st.level + ' · ' + fmt(W.MDNQuests ? W.MDNQuests.stats().coins : 0) + ' 🪙' : '') + '</small>';
    }
    paint();
    b.addEventListener('click', function () { hubOpen('me'); });
    D.body.appendChild(b);
    markHubDot();
    D.addEventListener('mdn:quests', paint);
    D.addEventListener('mdn:coins', paint);
    D.addEventListener('mdn:name', paint);
  }

  /* ------------------------------------------------------------- embed flow */
  function embedCode(slug, title) {
    var src = BASE + '/play/' + slug + '/play/?embed=1' + (AR ? '&lang=ar' : '');
    var page = BASE + (AR ? '/ar/play/' : '/play/') + slug + '/';
    var t = String(title || slug).replace(/"/g, '&quot;');
    var label = AR ? ('العب ' + title + ' على أركيد MD Nexa') : ('Play ' + title + ' on MD Nexa Arcade');
    return '<iframe src="' + src + '" width="960" height="600" style="border:0;max-width:100%" ' +
      'allow="fullscreen; autoplay; clipboard-write; gamepad" allowfullscreen loading="lazy" title="' + t + '"></iframe>\n' +
      '<p><a href="' + page + '" target="_blank" rel="noopener">' + label.replace(/</g, '&lt;') + '</a></p>';
  }
  var modal = null;
  function closeModal() {
    if (modal && modal.parentNode) modal.parentNode.removeChild(modal);
    modal = null;
  }
  function showModal(html) {
    closeModal();
    modal = D.createElement('div');
    modal.className = 'mdn-modal-ov';
    modal.innerHTML = '<div class="mdn-modal" role="dialog" aria-modal="true">' + html + '</div>';
    D.body.appendChild(modal);
    modal.addEventListener('click', function (e) { if (e.target === modal) closeModal(); });
    var x = modal.querySelector('[data-modal-close]');
    if (x) x.addEventListener('click', closeModal);
    D.addEventListener('keydown', function escKey(e) {
      if (e.key === 'Escape' && modal) { closeModal(); D.removeEventListener('keydown', escKey); }
    });
    return modal;
  }
  function copyText(text, done) {
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, function () { fallback(); });
        return;
      }
    } catch (e) {}
    fallback();
    function fallback() {
      try {
        var ta = D.createElement('textarea');
        ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
        D.body.appendChild(ta); ta.select(); D.execCommand('copy'); D.body.removeChild(ta);
        done();
      } catch (e) {}
    }
  }
  function showEmbed(slug, title) {
    var code = embedCode(slug, title);
    var m = showModal(
      '<h2>' + esc(S.embedTitle) + '</h2><p>' + esc(S.embedSub) + '</p>' +
      '<textarea readonly dir="ltr" spellcheck="false" aria-label="Embed code">' + esc(code) + '</textarea>' +
      '<p class="mdn-note" data-embed-note></p>' +
      '<div class="mdn-mrow"><button type="button" class="mdn-btn" data-embed-copy>' + esc(S.copy) + '</button>' +
      '<button type="button" class="mdn-x" data-modal-close aria-label="' + esc(S.close) + '">×</button></div>');
    var ta = m.querySelector('textarea'), note = m.querySelector('[data-embed-note]');
    m.querySelector('[data-embed-copy]').addEventListener('click', function () {
      copyText(code, function () { note.textContent = S.copied; });
      try { ta.select(); } catch (e) {}
      metric('embed_copy');
      say('embed_copy', { slug: slug });
    });
    say('embed_open', { slug: slug });
    metric('embed_open');
    setTimeout(function () { try { ta.focus(); ta.select(); } catch (e) {} }, 60);
  }
  function landingExtras(slug) {
    var copy = D.querySelector('.copy') || D.querySelector('.hero') || D.querySelector('main');
    if (!copy || D.querySelector('[data-mdn-embed]')) return;
    var h1 = D.querySelector('h1');
    var title = h1 ? String(h1.textContent || '').trim() : slug;
    var cta = copy.querySelector('.cta');
    var box = D.createElement('div');
    box.style.cssText = 'display:flex;flex-wrap:wrap;gap:8px;margin-top:10px';
    var eb = D.createElement('button');
    eb.type = 'button'; eb.className = 'mdn-embed-btn'; eb.setAttribute('data-mdn-embed', '1');
    eb.style.margin = '0';
    eb.innerHTML = '⧉ ' + esc(S.embed);
    eb.addEventListener('click', function () { showEmbed(slug, title); });
    box.appendChild(eb);
    var ib = D.createElement('button');
    ib.type = 'button'; ib.className = 'mdn-install-btn'; ib.setAttribute('data-install-arcade', '1'); ib.setAttribute('data-label', '1');
    ib.textContent = '⤓ ' + S.install;
    ib.hidden = true;
    box.appendChild(ib);
    if (W.MDNPWA && W.MDNPWA.installable && W.MDNPWA.installable()) ib.hidden = false;
    if (cta && cta.parentNode) cta.parentNode.insertBefore(box, cta.nextSibling);
    else copy.appendChild(box);
  }

  /* -------------------------------------------------------- embed play mode */
  function embedMode(slug) {
    D.documentElement.classList.add('mdn-embed');
    metric('embed_view');
    say('embed_view', { slug: slug });
    var a = D.createElement('a');
    a.className = 'mdn-embed-back';
    a.href = BASE + '/play/' + slug + '/';
    a.target = '_blank'; a.rel = 'noopener';
    a.textContent = AR ? 'أركيد MD Nexa ›' : 'MD Nexa Arcade ›';
    D.body.appendChild(a);
  }

  /* ------------------------------------------------------------ badge cards */
  var btEl = null, btTimer = 0;
  function badgeName(b) { return AR ? (b.ar || b.en) : (b.en || b.ar); }
  function findBadge(id) {
    var list = (W.MDNPoints && W.MDNPoints.badges) || [];
    for (var i = 0; i < list.length; i++) if (list[i].id === id) return list[i];
    return null;
  }
  function badgeToast(badges) {
    if (!badges || !badges.length || !D.body) return;
    var b = badges[0];
    if (!btEl) {
      btEl = D.createElement('div');
      btEl.className = 'mdn-badge-toast';
      btEl.hidden = true;
      D.body.appendChild(btEl);
    }
    btEl.innerHTML = '';
    var icon = D.createElement('span'); icon.textContent = b.icon || '🏅';
    var txt = D.createElement('span'); txt.innerHTML = esc(S.newBadge) + ': <b>' + esc(badgeName(b)) + '</b>';
    var sh = D.createElement('button'); sh.type = 'button'; sh.textContent = S.share;
    sh.addEventListener('click', function () { btEl.hidden = true; metric('badge_share'); shareBadge(b); });
    var x = D.createElement('button'); x.type = 'button'; x.className = 'mdn-x'; x.setAttribute('aria-label', S.close); x.textContent = '×';
    x.addEventListener('click', function () { btEl.hidden = true; });
    btEl.appendChild(icon); btEl.appendChild(txt); btEl.appendChild(sh); btEl.appendChild(x);
    btEl.hidden = false;
    clearTimeout(btTimer);
    btTimer = setTimeout(function () { if (btEl) btEl.hidden = true; }, 9000);
  }
  function roundRect(ctx, x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
  }
  function badgeCanvas(b) {
    var c = D.createElement('canvas');
    c.width = 1080; c.height = 1080;
    var ctx = c.getContext('2d');
    if (!ctx) return null;
    var g = ctx.createLinearGradient(0, 0, 1080, 1080);
    g.addColorStop(0, '#0b1022'); g.addColorStop(0.55, '#141033'); g.addColorStop(1, '#070912');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 1080, 1080);
    var rg = ctx.createRadialGradient(540, 430, 40, 540, 430, 560);
    rg.addColorStop(0, 'rgba(78,213,255,.34)'); rg.addColorStop(0.5, 'rgba(158,109,247,.14)'); rg.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = rg; ctx.fillRect(0, 0, 1080, 1080);
    ctx.strokeStyle = 'rgba(255,255,255,.16)'; ctx.lineWidth = 4;
    roundRect(ctx, 46, 46, 988, 988, 54); ctx.stroke();
    ctx.strokeStyle = 'rgba(78,213,255,.38)'; ctx.lineWidth = 2;
    roundRect(ctx, 66, 66, 948, 948, 42); ctx.stroke();
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    try { ctx.font = '230px "Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif'; } catch (e) {}
    ctx.fillText(b.icon || '🏅', 540, 372);
    var rg2 = ctx.createLinearGradient(220, 0, 860, 0);
    rg2.addColorStop(0, '#4ed5ff'); rg2.addColorStop(0.55, '#7b8cf8'); rg2.addColorStop(1, '#c084fc');
    ctx.fillStyle = rg2;
    ctx.font = '800 82px -apple-system,BlinkMacSystemFont,"Segoe UI",Tahoma,Roboto,Arial,sans-serif';
    var title = badgeName(b) || 'Badge';
    ctx.fillText(title, 540, 610);
    var nm = myName() || S.hubName;
    ctx.fillStyle = '#eef1f9';
    ctx.font = '700 50px -apple-system,BlinkMacSystemFont,"Segoe UI",Tahoma,Roboto,Arial,sans-serif';
    ctx.fillText(nm, 540, 712);
    ctx.fillStyle = '#a7b2cc';
    ctx.font = '500 34px -apple-system,BlinkMacSystemFont,"Segoe UI",Tahoma,Roboto,Arial,sans-serif';
    ctx.fillText(S.badgeSub, 540, 778);
    ctx.fillStyle = 'rgba(255,255,255,.14)';
    ctx.fillRect(300, 852, 480, 2);
    ctx.fillStyle = '#8ef0c0';
    ctx.font = '700 36px -apple-system,BlinkMacSystemFont,"Segoe UI",Tahoma,Roboto,Arial,sans-serif';
    ctx.fillText('mdnexa.online/play/me/', 540, 908);
    return c;
  }
  function shareBadge(b) {
    if (typeof b === 'string') b = findBadge(b);
    if (!b) return;
    var canvas = badgeCanvas(b);
    var dataUrl = canvas ? canvas.toDataURL('image/png') : '';
    var name = badgeName(b);
    var text = S.badgeText.replace('{b}', name) + ' ' + BASE + '/play/me/';
    var m = showModal(
      '<h2>' + esc(S.shareBadge) + '</h2>' +
      (dataUrl ? '<img class="mdn-badge-prev" src="' + dataUrl + '" alt="' + esc(name) + '">' : '') +
      '<p>' + esc(text) + '</p><p class="mdn-note" data-badge-note></p>' +
      '<div class="mdn-mrow">' +
      (dataUrl ? '<a class="mdn-btn" download="mdn-badge-' + esc(b.id) + '.png" href="' + dataUrl + '">⬇ ' + esc(S.download) + '</a>' : '') +
      (navigator.share ? '<button type="button" class="mdn-btn ghost" data-badge-share>' + esc(S.nativeShare) + '</button>' : '') +
      '<button type="button" class="mdn-btn ghost" data-badge-copy>' + esc(S.copy) + '</button>' +
      '<button type="button" class="mdn-x" data-modal-close aria-label="' + esc(S.close) + '">×</button>' +
      '</div>');
    var note = m.querySelector('[data-badge-note]');
    m.querySelector('[data-badge-copy]').addEventListener('click', function () {
      copyText(text, function () { note.textContent = S.badgeCopied; });
    });
    var sh = m.querySelector('[data-badge-share]');
    if (sh) sh.addEventListener('click', function () {
      try {
        if (canvas && canvas.toBlob && navigator.canShare) {
          canvas.toBlob(function (blob) {
            try {
              var file = new File([blob], 'mdn-badge-' + b.id + '.png', { type: 'image/png' });
              if (navigator.canShare({ files: [file] })) {
                navigator.share({ files: [file], title: S.badgeSub, text: text }).catch(function () {});
                return;
              }
            } catch (e) {}
            navigator.share({ title: S.badgeSub, text: text }).catch(function () {});
          }, 'image/png');
        } else {
          navigator.share({ title: S.badgeSub, text: text }).catch(function () {});
        }
      } catch (e) {}
    });
    metric('badge_share');
    say('badge_share', { id: b.id });
  }

  /* ---------------------------------------------------------------- play tick */
  function activeTicker() {
    if (!W.MDNQuests || !W.MDNQuests.tick) return;
    var sec = 0, last = Date.now();
    setInterval(function () {
      var now = Date.now();
      if (D.visibilityState === 'hidden') { last = now; return; }
      var d = Math.round((now - last) / 1000);
      last = now;
      if (d <= 0) return;
      if (d > 15) d = 15;
      sec += d;
      if (sec >= 5) {
        var n = sec; sec = 0;
        try { W.MDNQuests.tick(n); } catch (e) {}
      }
    }, 5000);
  }

  /* ---------------------------------------------------- Arabic-first notice */
  function arabicPrompt() {
    if (AR) return;
    var lang = String(navigator.language || navigator.userLanguage || '').toLowerCase();
    if (lang.indexOf('ar') !== 0) return;
    if (ls('mdn:arlang') === 'off') return;
    var alt = D.querySelector('link[rel="alternate"][hreflang="ar"]');
    if (!alt) return;
    var href = alt.getAttribute('href') || '';
    if (!href) return;
    try { var u = new URL(href, location.href); if (u.host === 'mdnexa.online' || u.host === location.host) href = u.pathname + u.search; } catch (e) {}
    var bar = D.createElement('div');
    bar.className = 'mdn-lang-bar';
    bar.setAttribute('role', 'region');
    bar.setAttribute('lang', 'ar');
    bar.setAttribute('dir', 'rtl');
    bar.innerHTML = '<span>هل تفضّل القراءة بالعربية؟</span><a href="' + esc(href) + '">النسخة العربية ←</a>' +
      '<button type="button" aria-label="إغلاق">×</button>';
    bar.querySelector('button').addEventListener('click', function () {
      bar.parentNode && bar.parentNode.removeChild(bar);
      D.documentElement.removeAttribute('data-mdn-langbar');
      ls('mdn:arlang', 'off');
      say('arabic_notice', { action: 'dismiss' });
    });
    bar.querySelector('a').addEventListener('click', function () { say('arabic_notice', { action: 'open' }); });
    D.body.appendChild(bar);
    D.documentElement.setAttribute('data-mdn-langbar', '1');
  }

  /* -------------------------------------------------------------------- init */
  function init() {
    ensureCss();
    if (AR && /[?&]lang=ar\b/.test(location.search)) { try { D.documentElement.lang = 'ar'; } catch (e) {} }
    if (!PLAY) arabicPrompt();
    D.addEventListener('mdn:badge', function (e) {
      var d = e.detail || {};
      badgeToast(d.badges || []);
    });
    if (PLAY && SLUG) {
      /* Arabic play pages carry ?lang=ar: pass it on to the game frame so
         games that read it (our Bolt Master, hosted games) open in Arabic.
         MD Darkflow keeps its language in localStorage; give it the Arabic
         choice when the player has not saved one yet. */
      if (AR) {
        try {
          var fr = D.getElementById('frame') || D.querySelector('.pstage iframe');
          var src = fr && (fr.getAttribute('src') || '');
          if (src && src.indexOf('http') !== 0 && !/[?&]lang=/.test(src)) {
            fr.src = src + (src.indexOf('?') > -1 ? '&' : '?') + 'lang=ar';
          }
          if (!ls('vektor:lang')) ls('vektor:lang', 'ar');
        } catch (e) {}
      }
      var embed = /[?&]embed=1\b/.test(location.search);
      if (embed) {
        embedMode(SLUG);
      } else {
        barButtons();
      }
      try { if (W.MDNQuests) W.MDNQuests.open(SLUG); } catch (e) {}
      activeTicker();
      loadGames().then(function (games) {
        var g = null;
        for (var i = 0; i < games.length; i++) if (games[i].slug === SLUG) g = games[i];
        autoCaptureOwn(SLUG, g ? !g.own : false);
      });
    } else if (IS_INDEX) {
      fab();
      D.addEventListener('mdn:quests', markHubDot);
      D.addEventListener('mdn:coins', markHubDot);
    } else if (IS_LANDING && LAND) {
      landingExtras(LAND[1]);
    }
    setTimeout(markHubDot, 900);
    D.addEventListener('mdn:quests', markHubDot);
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', init);
  else init();

  W.MDNPlus = {
    version: 2,
    openHub: hubOpen, closeHub: hubClose, toast: toast,
    shareBadge: shareBadge, badgeToast: badgeToast,
    showEmbed: showEmbed, embedCode: embedCode,
    games: loadGames, paintGameBoard: paintGameBoard,
    isAr: function () { return AR; }
  };
})();
