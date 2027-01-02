/* MD Nexa arcade — start and end cards for our own games.
 *
 * Loaded on the /play/<slug>/play/ stage pages of MD Nexa own games, right
 * before arcade-events.js. No game file is touched: the cards live in the
 * play wrapper only.
 *
 *   start card  one clear Start button over the game stage: game name, the
 *               controls hint (inline games) and the personal best. Pressing
 *               Start always gives a fresh round — an inline game runs its own
 *               "again" handler; a framed game clicks its own Start/Play
 *               control, or reloads its frame when no visible start control
 *               exists.
 *   end card    when an inline game shows its round-over overlay (#ov), a card
 *               on top shows the score, the saved best (mdn:best:<slug>),
 *               "New best", one-tap "Play again" and "Try another game"
 *               (another MD Nexa game, same genre first).
 *
 * The shared scripts ask MDNStartEnd before they count a run:
 *   MDNStartEnd.gated    true while the start card has not been answered
 *   MDNStartEnd.started  true after the player pressed Start
 *   MDNStartEnd.onStart(fn)  runs fn once the player has started
 */
(function () {
  'use strict';
  var W = window, D = document;
  if (W.MDNStartEnd) return;
  var M = /^\/play\/([a-z0-9][a-z0-9-]*)\/play\/?$/.exec(location.pathname);
  if (!M) {
    W.MDNStartEnd = { gated: false, started: true, onStart: function (cb) { try { cb(); } catch (e) {} } };
    return;
  }
  var SLUG = M[1];
  var AR = (D.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0 ||
    /[?&]lang=ar\b/.test(location.search);
  var SKIP_KEY = 'mdn:se:skip:' + SLUG;
  var BEST_KEY = 'mdn:best:' + SLUG;
  var listeners = [];
  var skip = false;
  try { if (sessionStorage.getItem(SKIP_KEY)) { sessionStorage.removeItem(SKIP_KEY); skip = true; } } catch (e) {}

  var API = W.MDNStartEnd = {
    gated: !skip,
    started: skip,
    onStart: function (cb) {
      if (!API.gated || API.started) { try { cb(); } catch (e) {} }
      else listeners.push(cb);
    }
  };
  if (!API.gated) { /* the page was reloaded after Start: no start card */ }

  var S = AR ? {
    brand: 'أركيد MD Nexa', play: '▶ العب', best: 'أفضل نتيجة', newBest: '★ رقم قياسي جديد',
    again: '▶ العب مرة أخرى', next: 'جرّب لعبة أخرى →', close: 'إغلاق',
    share: '↗ شارك نتيجتك', challenge: '⚔ تحدَّ صديقًا',
    round: 'انتهت الجولة', pts: 'نقطة', startAria: 'ابدأ اللعبة'
  } : {
    brand: 'MD Nexa Arcade', play: '▶ Play', best: 'Best', newBest: '★ New best',
    again: '▶ Play again', next: 'Try another game →', close: 'Close',
    share: '↗ Share score', challenge: '⚔ Challenge a friend',
    round: 'Round over', pts: 'score', startAria: 'Start the game'
  };

  function ls(k, v) {
    try {
      if (v === undefined) return localStorage.getItem(k);
      localStorage.setItem(k, v);
    } catch (e) {}
    return null;
  }
  function fmt(n) { return Number(n || 0).toLocaleString('en-US'); }
  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function track(name, params) {
    params = params || {};
    try {
      if (W.MDNAnalytics && typeof W.MDNAnalytics.event === 'function') { W.MDNAnalytics.event(name, params); return; }
    } catch (e) {}
    try { if (W.MDNEXA && typeof W.MDNEXA.track === 'function') W.MDNEXA.track(name, params); } catch (e) {}
  }
  function vis(el) {
    if (!el || el.hidden) return false;
    var cs = null;
    try {
      var win = (el.ownerDocument && el.ownerDocument.defaultView) || W;
      cs = win.getComputedStyle(el);
    } catch (e) {}
    if (cs && (cs.display === 'none' || cs.visibility === 'hidden')) return false;
    try {
      var r = el.getBoundingClientRect();
      return r.width > 4 && r.height > 4;
    } catch (e) { return true; }
  }

  var frame = D.getElementById('frame') || D.querySelector('.pstage iframe');
  var ovEl = frame ? null : D.getElementById('ov');
  if (!frame && !ovEl) return;
  var stage = frame ? frame.parentNode : ovEl.parentNode;
  if (!stage) return;

  function frameDoc() {
    try { return frame ? frame.contentDocument : null; } catch (e) { return null; }
  }
  function gameTitle() {
    var h = D.querySelector('.ptitle');
    if (h) {
      var c = h.cloneNode(true), s = c.querySelector('s');
      if (s && s.parentNode) s.parentNode.removeChild(s);
      var tx = String(c.textContent || '').replace(/\s+/g, ' ').trim();
      if (tx) return tx.slice(0, 40);
    }
    var t = String(D.title || '').split('—')[0].split('|')[0].trim();
    return t || SLUG;
  }
  function hintText() {
    var el = D.querySelector('.phint, p.hint');
    var tx = el ? String(el.textContent || '').replace(/\s+/g, ' ').trim() : '';
    if (tx.length > 96) tx = tx.slice(0, 96).replace(/\s+\S*$/, '') + '…';
    return tx;
  }
  function bestOf() { return parseInt(ls(BEST_KEY) || '0', 10) || 0; }
  function seedBest() {
    var be = D.getElementById('best');
    if (!be) return;
    var v = parseInt(String(be.textContent || '').replace(/[^0-9]/g, ''), 10) || 0;
    if (v > bestOf()) ls(BEST_KEY, String(v));
  }
  function findReset(doc) {
    var sels = ['#again', '#againBtn', '#restart', '#restartBtn', '#replayBtn', '#retryBtn',
      '[data-again]', '[data-restart]', '[data-replay]'];
    for (var i = 0; i < sels.length; i++) {
      var el = doc.querySelector(sels[i]);
      if (el) return el;
    }
    return null;
  }
  function findStart(doc) {
    var sels = ['#btn-start', '#startBtn', '#start-button', '#startButton', '#btnStart',
      '#playBtn', '#play-btn', '#startPlayBtn'];
    for (var i = 0; i < sels.length; i++) {
      var el = doc.querySelector(sels[i]);
      if (el && vis(el)) return el;
    }
    var cands = doc.querySelectorAll('button, a, [role="button"]');
    var re = /^(?:▶\s*)?(?:play|start|start game|tap to (?:begin|start|play)|العب|ابدأ الآن|ابدأ\s*اللعب|ابدأ|اضغط للبدء)/i;
    for (var j = 0; j < cands.length && j < 40; j++) {
      var b = cands[j];
      var tx = String(b.textContent || '').replace(/\s+/g, ' ').trim();
      if (tx.length <= 24 && re.test(tx) && vis(b)) return b;
    }
    return null;
  }
  function css() {
    if (D.getElementById('mdn-se-css')) return;
    var st = D.createElement('style');
    st.id = 'mdn-se-css';
    st.textContent =
      '.mdn-se{position:absolute;inset:0;z-index:30;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;' +
      'padding:18px 16px;text-align:center;border-radius:22px;background:rgba(5,6,12,.96);color:#eef1f9;overflow:auto;' +
      'font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Tahoma,Roboto,sans-serif;-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);box-sizing:border-box}' +
      '.mdn-se[hidden]{display:none}' +
      '.mdn-se *{box-sizing:border-box}' +
      '.mdn-se .k{font-size:11px;font-weight:750;letter-spacing:.14em;text-transform:uppercase;color:#98a3bf;line-height:1.4}' +
      '.mdn-se .t{font-size:21px;font-weight:800;line-height:1.2;color:#fff}' +
      '.mdn-se .big{font-size:clamp(38px,10vw,54px);font-weight:850;line-height:1;letter-spacing:-.02em;' +
      'background:linear-gradient(96deg,#4ed5ff,#7b8cf8 55%,#9e6df7);-webkit-background-clip:text;background-clip:text;color:transparent}' +
      '.mdn-se .n{font-size:13px;color:#98a3bf;font-weight:600;margin-top:-2px}' +
      '.mdn-se .b{font-size:12.5px;color:#aeb9d6;font-weight:650}' +
      '.mdn-se .b b{color:#8ef0c0;font-weight:750}' +
      '.mdn-se .h{font-size:12px;color:#7c87a4;line-height:1.5;max-width:290px}' +
      '.mdn-se .row{display:flex;flex-direction:column;align-items:stretch;gap:8px;width:100%;max-width:250px;margin-top:6px}' +
      '.mdn-se .btn{display:inline-flex;align-items:center;justify-content:center;gap:6px;font:800 15px/1.2 -apple-system,BlinkMacSystemFont,"Segoe UI",Tahoma,Roboto,sans-serif;' +
      'border:0;border-radius:999px;padding:13px 20px;cursor:pointer;text-decoration:none;background:linear-gradient(96deg,#4ed5ff,#7b8cf8 55%,#9e6df7);' +
      'color:#071021;box-shadow:0 10px 26px -12px #4ed5ff;white-space:nowrap}' +
      '.mdn-se .btn:focus-visible{outline:2px solid #fff;outline-offset:3px}' +
      '.mdn-se .btn.ghost{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.18);color:#eef1f9;box-shadow:none}' +
      '.mdn-se .x{position:absolute;top:6px;inset-inline-end:8px;background:none;border:0;color:#8894b3;font:400 22px/1 system-ui,sans-serif;padding:6px 8px;cursor:pointer}' +
      '.mdn-se .x:focus-visible{outline:2px solid #fff;outline-offset:2px;border-radius:8px}';
    (D.head || D.documentElement).appendChild(st);
  }

  /* ------------------------------------------------------------ next game */
  var nextPool = [], nextPos = 0, gamesP = null;
  function loadGames() {
    if (gamesP) return gamesP;
    gamesP = fetch('/play/games.json', { cache: 'force-cache' }).then(function (r) {
      return r.ok ? r.json() : null;
    }).then(function (rows) {
      if (!Array.isArray(rows)) return;
      var cur = null, same = [], other = [];
      for (var i = 0; i < rows.length; i++) if (rows[i] && rows[i].slug === SLUG) cur = rows[i];
      for (var j = 0; j < rows.length; j++) {
        var g = rows[j];
        if (!g || !g.own || !g.slug || g.slug === SLUG) continue;
        var row = { slug: g.slug, title: g.title || g.slug, score: Number(g.score) || 0, cat: g.category || '' };
        if (cur && row.cat && row.cat === cur.category) same.push(row); else other.push(row);
      }
      same.sort(function (a, b) { return b.score - a.score; });
      other.sort(function (a, b) { return b.score - a.score; });
      nextPool = same.concat(other);
    }).catch(function () {});
    return gamesP;
  }
  function nextLink() {
    if (!nextPool.length) return { href: AR ? '/ar/play/' : '/play/', slug: '' };
    var g = nextPool[nextPos % nextPool.length];
    nextPos++;
    return { href: '/play/' + g.slug + '/play/' + (AR ? '?lang=ar' : ''), slug: g.slug, title: g.title };
  }

  /* ------------------------------------------------------------ start card */
  var startCard = null;
  function hideStart() {
    if (startCard && startCard.parentNode) startCard.parentNode.removeChild(startCard);
    startCard = null;
  }
  function showStart() {
    if (!API.gated || API.started || startCard || !D.body) return;
    css();
    var c = D.createElement('div');
    c.id = 'mdn-se-start';
    c.className = 'mdn-se';
    c.setAttribute('role', 'dialog');
    c.setAttribute('aria-label', S.startAria + ': ' + gameTitle());
    if (AR) c.setAttribute('dir', 'rtl');
    var k = D.createElement('div'); k.className = 'k'; k.textContent = S.brand; c.appendChild(k);
    var t = D.createElement('div'); t.className = 't'; t.textContent = gameTitle(); c.appendChild(t);
    if (!AR) {
      var h = hintText();
      if (h) { var he = D.createElement('div'); he.className = 'h'; he.textContent = h; c.appendChild(he); }
    }
    var best = bestOf();
    if (best > 0) {
      var b = D.createElement('div'); b.className = 'b';
      b.innerHTML = esc(S.best) + ': <b>' + fmt(best) + '</b>';
      c.appendChild(b);
    }
    var row = D.createElement('div'); row.className = 'row';
    var btn = D.createElement('button');
    btn.type = 'button'; btn.id = 'mdn-se-play'; btn.className = 'btn'; btn.textContent = S.play;
    btn.addEventListener('click', pressStart);
    row.appendChild(btn); c.appendChild(row);
    stage.appendChild(c);
    startCard = c;
    setTimeout(function () { try { btn.focus({ preventScroll: true }); } catch (e) {} }, 60);
  }
  function reloadFrame() {
    try {
      var base = frame.getAttribute('data-base-src') || frame.getAttribute('src') || frame.src;
      frame.setAttribute('data-base-src', base);
      var u = new URL(base, location.href);
      u.searchParams.set('_se', String(Date.now()).slice(-6));
      frame.src = u.href;
    } catch (e) { try { frame.src = frame.src; } catch (e2) {} }
  }
  function startedNow(how) {
    API.started = true;
    hideStart();
    var cbs = listeners; listeners = [];
    for (var i = 0; i < cbs.length; i++) { try { cbs[i](); } catch (e) {} }
    track('start_click', { slug: SLUG, how: how });
    try { if (frame && frame.focus) frame.focus(); } catch (e) {}
    if (frame) { try { var fw = frame.contentWindow; if (fw && fw.focus) fw.focus(); } catch (e) {} }
    if (ovEl) setTimeout(sync, 40);
  }
  function pressStart() {
    if (API.started) return;
    if (frame) {
      var doc = frameDoc();
      var sc = doc ? findStart(doc) : null;
      if (sc) { try { sc.click(); } catch (e) {} startedNow('inner-start'); }
      else { reloadFrame(); startedNow('reload'); }
      return;
    }
    var rb = findReset(D);
    if (rb) { try { rb.click(); } catch (e) {} startedNow('reset'); return; }
    /* No reset control: reload the page once and skip the card. */
    try { sessionStorage.setItem(SKIP_KEY, '1'); } catch (e) {}
    location.reload();
  }

  /* -------------------------------------------------------------- end card */
  var endCard = null, endOpen = false, endDismissed = false, suppressUntil = 0, syncTimer = 0;
  var scEl = D.getElementById('ovScore');
  var titleEl = D.getElementById('ovTitle');
  var noteEl = D.getElementById('ovNote');
  function ovVisible() { return !!(ovEl && vis(ovEl)); }
  function ovScore() {
    return scEl ? (parseInt(String(scEl.textContent || '').replace(/[^0-9]/g, ''), 10) || 0) : 0;
  }
  function ovHeading() {
    if (AR) return S.round;
    if (titleEl && String(titleEl.textContent || '').trim()) return String(titleEl.textContent).trim().slice(0, 40);
    var h = ovEl ? ovEl.querySelector('h2') : null;
    return (h && String(h.textContent || '').trim()) ? String(h.textContent).trim().slice(0, 40) : S.round;
  }
  function ovNote() {
    if (AR) return S.pts;
    if (noteEl && String(noteEl.textContent || '').trim()) return String(noteEl.textContent).trim().slice(0, 30);
    var p = ovEl ? ovEl.querySelector('p') : null;
    return (p && String(p.textContent || '').trim()) ? String(p.textContent).trim().slice(0, 30) : S.pts;
  }
  function hideEnd() {
    if (endCard && endCard.parentNode) endCard.parentNode.removeChild(endCard);
    endCard = null;
    endOpen = false;
  }
  function openEnd() {
    if (!API.started || endOpen || endDismissed || !ovEl) return;
    endOpen = true;
    css();
    var score = ovScore();
    var best = bestOf();
    var isNew = score > 0 && score > best;
    if (isNew) { best = score; ls(BEST_KEY, String(score)); }
    if (endCard && endCard.parentNode) endCard.parentNode.removeChild(endCard);
    var c = D.createElement('div');
    c.id = 'mdn-se-end';
    c.className = 'mdn-se';
    c.setAttribute('role', 'dialog');
    if (AR) c.setAttribute('dir', 'rtl');
    var x = D.createElement('button');
    x.type = 'button'; x.className = 'x'; x.setAttribute('aria-label', S.close); x.textContent = '×';
    x.addEventListener('click', function () { endDismissed = true; hideEnd(); });
    c.appendChild(x);
    var k = D.createElement('div'); k.className = 'k'; k.textContent = ovHeading(); c.appendChild(k);
    if (score > 0) {
      var big = D.createElement('div'); big.className = 'big'; big.textContent = fmt(score); c.appendChild(big);
      var n = D.createElement('div'); n.className = 'n'; n.textContent = ovNote(); c.appendChild(n);
      var b = D.createElement('div'); b.className = 'b';
      b.innerHTML = esc(S.best) + ': <b>' + fmt(best) + '</b>' + (isNew ? ' · ' + esc(S.newBest) : '');
      c.appendChild(b);
    }
    var row = D.createElement('div'); row.className = 'row';
    var again = D.createElement('button');
    again.type = 'button'; again.id = 'mdn-se-again'; again.className = 'btn'; again.textContent = S.again;
    again.addEventListener('click', function () {
      track('again_click', { slug: SLUG, score: score });
      suppressUntil = Date.now() + 900;
      hideEnd();
      var rb = findReset(D);
      if (rb) { try { rb.click(); } catch (e) {} }
      else {
        try { sessionStorage.setItem(SKIP_KEY, '1'); } catch (e) {}
        location.reload();
      }
    });
    row.appendChild(again);
    if (score > 0 && W.MDNShare && typeof W.MDNShare.share === 'function') {
      var sh = D.createElement('button');
      sh.type = 'button'; sh.id = 'mdn-se-share'; sh.className = 'btn ghost'; sh.textContent = S.share;
      sh.addEventListener('click', function () {
        track('share_click', { slug: SLUG, score: score });
        var nm = '';
        try { nm = (W.MDN && W.MDN.autoName && W.MDN.autoName()) || ''; } catch (e) {}
        try { W.MDNShare.share(SLUG, score, nm); } catch (e) {}
      });
      row.appendChild(sh);
    }
    if (W.MDNSocial && typeof W.MDNSocial.openCreateChallenge === 'function') {
      var ch = D.createElement('button');
      ch.type = 'button'; ch.id = 'mdn-se-challenge'; ch.className = 'btn ghost'; ch.textContent = S.challenge;
      ch.addEventListener('click', function () {
        track('challenge_click', { slug: SLUG, score: score });
        try { W.MDNSocial.openCreateChallenge(SLUG, ovHeading()); } catch (e) {}
      });
      row.appendChild(ch);
    }
    var nl = nextLink();
    var next = D.createElement('a');
    next.className = 'btn ghost'; next.textContent = S.next;
    next.href = nl.href;
    next.setAttribute('data-to', nl.slug);
    if (nl.title) next.title = nl.title;
    next.addEventListener('click', function () { track('next_click', { slug: SLUG, to: nl.slug }); });
    row.appendChild(next);
    c.appendChild(row);
    stage.appendChild(c);
    endCard = c;
    track('end_view', { slug: SLUG, score: score, new_best: isNew ? 1 : 0 });
  }
  function sync() {
    if (!ovEl) return;
    var on = ovVisible();
    if (on) {
      if (!endOpen && !endDismissed && API.started && Date.now() > suppressUntil) openEnd();
    } else {
      endDismissed = false;
      if (endOpen) hideEnd();
    }
  }
  function scheduleSync() {
    clearTimeout(syncTimer);
    syncTimer = setTimeout(sync, 180);
  }

  /* ------------------------------------------------------------------ init */
  if (stage && W.getComputedStyle) {
    try { if (W.getComputedStyle(stage).position === 'static') stage.style.position = 'relative'; } catch (e) {}
  }
  loadGames();
  if (!frame) seedBest();
  if (API.gated) showStart();
  if (!frame) {
    try {
      var mo = new MutationObserver(scheduleSync);
      mo.observe(ovEl, { attributes: true, attributeFilter: ['class', 'hidden', 'style'] });
    } catch (e) { setInterval(sync, 800); }
    setTimeout(sync, 500);
  }
})();
