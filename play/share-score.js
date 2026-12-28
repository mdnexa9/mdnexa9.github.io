/* MD Nexa arcade — automatic score posting, automatic sharing and rating prompt.
 *
 * Loaded on play pages and landing pages.
 *
 *   1. Play page: when the game-over overlay (#ov) shows a score (#ovScore),
 *      the score is posted to the shared leaderboard by itself. No click on
 *      "Post score" is needed. The first time a player has no name yet, a
 *      default name ("Player XXX") is saved so the post goes through; the name
 *      can still be changed from the play bar.
 *   2. Sharing: after the post, the score is shared automatically. The browser
 *      share sheet (navigator.share) is tried first; when the browser blocks
 *      it, the link is copied and a small share card opens with WhatsApp,
 *      Telegram, X, copy-link and native-share buttons.
 *   3. Rating prompt: after a round (or after three opened games) a visitor
 *      who has not rated this game yet sees a compact 1-5 star prompt. One
 *      tap sends the rating through the shared API (MDN.postRate).
 *   4. Landing page: a shared link carries ?s=<score>&n=<name>. The page then
 *      shows a "can you beat it?" banner above the game.
 */
(function () {
  'use strict';
  var W = window, D = document;
  if (W.MDNShare) return;

  var BASE = 'https://mdnexa.online';
  var path = location.pathname;
  var AR = location.pathname.indexOf('/ar/') === 0 ||
    (D.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0 ||
    /[?&]lang=ar\b/.test(location.search);
  var PLAY_RE = /^\/play\/([a-z0-9-]+)\/play\/?$/;
  var LAND_RE = /^(?:\/ar)?\/play\/([a-z0-9-]+)\/(?:index\.html)?$/;

  var S = AR ? {
    posted: 'نُشرت نتيجتك — ترتيبك #', saved: 'حُفظت نتيجتك على الجهاز',
    lead: 'أنا سجّلت {s} في {t} على أركيد MD Nexa. هل تتحداني؟',
    title: 'أركيد MD Nexa',
    copy: 'انسخ الرابط', copied: 'نُسخ الرابط ✓', native: 'مشاركة', close: 'إغلاق',
    rateQ: 'كيف كانت {t}؟', rateSub: 'قيّم اللعبة من 1 إلى 5 نجوم', thanks: 'شكرًا — تقييمك ظهر للجميع.',
    review: 'اكتب تعليقًا', challenge: '{n} سجّل {s} في {t} — هل تتحداه؟',
    challengeAnon: 'لاعب سجّل {s} في {t} — هل تتحداه؟', play: 'العب الآن ▶', star: 'نجمة {n} من 5'
  } : {
    posted: 'Score posted — you are #', saved: 'Score saved on this device',
    lead: 'I scored {s} in {t} on MD Nexa Arcade. Can you beat me?',
    title: 'MD Nexa Arcade',
    copy: 'Copy link', copied: 'Link copied ✓', native: 'Share', close: 'Close',
    rateQ: 'How was {t}?', rateSub: 'Rate it from 1 to 5 stars', thanks: 'Thanks — your rating is in for everyone.',
    review: 'Write a review', challenge: '{n} scored {s} in {t} — can you beat it?',
    challengeAnon: 'A player scored {s} in {t} — can you beat it?', play: 'Play now ▶', star: 'Rate {n} out of 5'
  };

  function ls(k, v) {
    try {
      if (v === undefined) return localStorage.getItem(k);
      localStorage.setItem(k, v);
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
  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function dayKey() {
    var d = new Date();
    return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate();
  }
  function fmt(n) { return Number(n || 0).toLocaleString('en-US'); }
  function metric(name) {
    try { if (W.MDNMetrics && typeof W.MDNMetrics.count === 'function') W.MDNMetrics.count(name); } catch (e) {}
  }

  function gameTitle(slug) {
    var h = D.querySelector('main h1, .hero h1, h1');
    if (h && h.textContent.trim()) return h.textContent.trim().slice(0, 60);
    var t = String(D.title || '').split('—')[0].split('|')[0].trim();
    return t || slug;
  }
  function pageUrl(slug) {
    return BASE + (AR ? '/ar/play/' : '/play/') + slug + '/';
  }
  function shareUrl(slug, score, name) {
    var u = pageUrl(slug) + '?s=' + encodeURIComponent(String(score));
    if (name) u += '&n=' + encodeURIComponent(String(name).slice(0, 14));
    return u;
  }
  function shareText(slug, score, name) {
    var title = gameTitle(slug);
    return S.lead.replace('{s}', fmt(score)).replace('{t}', title) + ' ' + shareUrl(slug, score, name);
  }

  /* ------------------------------------------------------------ styles + UI */
  var ui = null;
  function css() {
    if (D.getElementById('mdn-share-css')) return;
    var st = D.createElement('style');
    st.id = 'mdn-share-css';
    st.textContent =
      '#mdn-share-ui{position:fixed;inset-inline:0;bottom:calc(12px + env(safe-area-inset-bottom));z-index:2147483550;' +
      'display:flex;flex-direction:column;align-items:center;gap:8px;padding:0 10px;pointer-events:none;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Tahoma,Roboto,sans-serif}' +
      '#mdn-share-ui>*{pointer-events:auto;max-width:min(460px,100%);box-sizing:border-box}' +
      '.mdn-s-toast{padding:8px 15px;border-radius:999px;border:1px solid rgba(255,255,255,.18);background:rgba(8,7,20,.94);color:#eef1f9;font-size:12.5px;font-weight:650;line-height:1.4;text-align:center;box-shadow:0 14px 34px -14px #000}' +
      '.mdn-s-toast b{color:#8ef0c0;font-weight:750}' +
      '.mdn-s-card{width:100%;padding:12px 14px;border-radius:16px;border:1px solid rgba(123,140,248,.32);background:rgba(8,8,21,.96);color:#eef1f9;box-shadow:0 18px 44px -18px #000}' +
      '.mdn-s-card h3{margin:0 0 3px;font-size:13.5px;font-weight:750;display:flex;align-items:center;gap:8px}' +
      '.mdn-s-card h3 span{color:#8ef0c0;font-size:11.5px;font-weight:700;margin-inline-start:auto}' +
      '.mdn-s-card p{margin:0 0 9px;color:#aeb9d6;font-size:12px;line-height:1.5}' +
      '.mdn-s-row{display:flex;flex-wrap:wrap;gap:6px;align-items:center}' +
      '.mdn-s-row a,.mdn-s-row button{font:inherit;font-size:12px;font-weight:700;line-height:1.2;text-decoration:none;border-radius:999px;padding:7px 12px;cursor:pointer;border:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.06);color:#eef1f9;white-space:nowrap}' +
      '.mdn-s-row .pri{border:0;background:linear-gradient(96deg,#4ed5ff,#7b8cf8 55%,#9e6df7);color:#071021}' +
      '.mdn-s-row .x{margin-inline-start:auto;border:0;background:none;color:#8894b3;padding:4px 6px;font-size:15px}' +
      '.mdn-s-note{font-size:11px;color:#8ef0c0;margin:6px 0 0;min-height:1em}' +
      '.mdn-r-stars{display:flex;gap:2px;margin:2px 0 4px}' +
      '.mdn-r-stars button{background:none;border:0;padding:0 2px;font-size:25px;line-height:1.1;color:#3d4560;cursor:pointer;font-family:inherit;transition:color .12s,transform .12s}' +
      '.mdn-r-stars button:hover,.mdn-r-stars button:focus-visible{color:#ffd166;transform:scale(1.15);outline:none}' +
      '.mdn-challenge{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;margin:14px 0 0;padding:11px 15px;border:1px solid rgba(255,209,102,.38);border-radius:14px;background:linear-gradient(100deg,rgba(255,209,102,.14),rgba(158,109,247,.10));color:#f4eddc;font-size:13.5px;line-height:1.55}' +
      '.mdn-challenge b{color:#fff}' +
      '.mdn-challenge a{margin-inline-start:auto;font-weight:750;font-size:12.5px;border-radius:999px;padding:7px 14px;background:linear-gradient(96deg,#4ed5ff,#7b8cf8 55%,#9e6df7);color:#071021;text-decoration:none;white-space:nowrap}';
    (D.head || D.documentElement).appendChild(st);
  }
  function box() {
    css();
    if (!ui || !ui.parentNode) {
      if (!D.body) return null;
      ui = D.createElement('div');
      ui.id = 'mdn-share-ui';
      ui.setAttribute('aria-live', 'polite');
      D.body.appendChild(ui);
    }
    return ui;
  }
  function drop(el) { if (el && el.parentNode) el.parentNode.removeChild(el); }
  function toast(html, ms) {
    var b = box(); if (!b) return null;
    var n = D.createElement('div');
    n.className = 'mdn-s-toast';
    n.setAttribute('role', 'status');
    n.innerHTML = html;
    b.appendChild(n);
    setTimeout(function () { drop(n); }, ms || 3600);
    return n;
  }

  /* ------------------------------------------------------- automatic sharing */
  function fallbackShare(slug, score, name) {
    metric('share_card');
    var url = shareUrl(slug, score, name);
    var text = shareText(slug, score, name);
    var b = box(); if (!b) return;
    if (D.getElementById('mdn-share-card')) return;
    var card = D.createElement('div');
    card.id = 'mdn-share-card';
    card.className = 'mdn-s-card';
    card.innerHTML = '<h3>' + (AR ? 'شارك نتيجتك' : 'Share your score') +
      '<span>#' + esc(localStorage.getItem('mdn:lastRank') || '') + '</span></h3>' +
      '<p>' + esc(text.replace(' ' + url, '')) + '</p>' +
      '<div class="mdn-s-row">' +
      '<a href="https://wa.me/?text=' + encodeURIComponent(text) + '" target="_blank" rel="noopener nofollow">WhatsApp</a>' +
      '<a href="https://t.me/share/url?url=' + encodeURIComponent(url) + '&text=' + encodeURIComponent(text.replace(' ' + url, '')) + '" target="_blank" rel="noopener nofollow">Telegram</a>' +
      '<a href="https://twitter.com/intent/tweet?text=' + encodeURIComponent(text) + '" target="_blank" rel="noopener nofollow">X</a>' +
      '<button type="button" data-mdn-copy>' + esc(S.copy) + '</button>' +
      (navigator.share ? '<button type="button" class="pri" data-mdn-native>' + esc(S.native) + '</button>' : '') +
      '<button type="button" class="x" aria-label="' + esc(S.close) + '">×</button>' +
      '</div><p class="mdn-s-note"></p>';
    b.appendChild(card);
    var note = card.querySelector('.mdn-s-note');
    var close = card.querySelector('.x');
    if (close) close.addEventListener('click', function () { drop(card); });
    function done() { note.textContent = S.copied; }
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(done, function () {});
    } catch (e) {}
    var cp = card.querySelector('[data-mdn-copy]');
    if (cp) cp.addEventListener('click', function () {
      try {
        if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(done, function () {});
        else { note.textContent = url; }
      } catch (e) { note.textContent = url; }
    });
    var nat = card.querySelector('[data-mdn-native]');
    if (nat) nat.addEventListener('click', function () {
      try { navigator.share({ title: S.title, text: text.replace(' ' + url, ''), url: url }).then(done, function () {}); } catch (e) {}
    });
    setTimeout(function () { drop(card); }, 14000);
  }

  /* auto(slug, score, name, rank): share one score automatically, once a day
     for the same game+score. Native sheet first, copy+card as the fallback. */
  function auto(slug, score, name, rank) {
    score = Math.round(Number(score) || 0);
    if (!slug || score <= 0) return;
    if (rank) ls('mdn:lastRank', String(rank));
    var key = 'mdn:sh:' + slug + ':' + score + ':' + dayKey();
    if (ss(key)) return;
    ss(key, '1');
    metric('share_auto');
    var url = shareUrl(slug, score, name);
    var text = shareText(slug, score, name);
    if (rank) toast((AR ? 'نُشرت نتيجتك — ترتيبك #' : 'Score posted — you are #') + '<b>' + esc(rank) + '</b>', 3800);
    if (navigator.share) {
      try {
        navigator.share({ title: S.title, text: text.replace(' ' + url, ''), url: url }).then(function () {
          toast(AR ? 'تمت المشاركة ✓' : 'Shared ✓', 2200);
        }, function (err) {
          if (err && err.name === 'AbortError') return;
          fallbackShare(slug, score, name);
        });
        return;
      } catch (e) {}
    }
    fallbackShare(slug, score, name);
  }

  /* ------------------------------------------------------------ rating prompt */
  /* Ratings and reviews are asked after 60 seconds of real play: earlier than
     that the player has barely started the first round, and a prompt there
     interrupts the game instead of collecting an honest opinion. */
  var PLAY_GATE_MS = 60000, activeMs = 0, lastTick = 0, activeTimer = 0;
  function startPlayClock() {
    if (activeTimer) return;
    lastTick = Date.now();
    activeTimer = setInterval(function () {
      var now = Date.now();
      if (D.visibilityState !== 'hidden') activeMs += Math.min(now - lastTick, 5000);
      lastTick = now;
    }, 2000);
  }
  D.addEventListener('visibilitychange', function () { lastTick = Date.now(); });
  function playedMs() { return activeMs; }

  var rateTimer = 0;
  function reviewHref(slug) {
    return (AR ? '/ar/play/' : '/play/') + slug + '/#reviews';
  }
  function showRate(slug) {
    if (!slug) return;
    if (PLAY_RE.test(path) && playedMs() < PLAY_GATE_MS) { promptRate(slug, 0); return; }
    if (ls('mdn:v:' + slug)) return;            // already rated on this device
    if (ls('mdn:rp:' + slug) === dayKey()) return; // asked today already
    ls('mdn:rp:' + slug, dayKey());
    var b = box(); if (!b) return;
    var old = D.getElementById('mdn-rate-card');
    if (old) drop(old);
    var title = gameTitle(slug);
    var card = D.createElement('div');
    card.id = 'mdn-rate-card';
    card.className = 'mdn-s-card';
    card.setAttribute('role', 'dialog');
    card.setAttribute('aria-label', S.rateQ.replace('{t}', title));
    card.innerHTML = '<h3>' + esc(S.rateQ.replace('{t}', title)) + '</h3>' +
      '<p>' + esc(S.rateSub) + '</p>' +
      '<div class="mdn-r-stars" role="group">' +
      [1, 2, 3, 4, 5].map(function (n) {
        return '<button type="button" data-v="' + n + '" aria-label="' + esc(S.star.replace('{n}', n)) + '">★</button>';
      }).join('') + '</div>' +
      '<div class="mdn-s-row"><a href="' + reviewHref(slug) + '">' + esc(S.review) + ' →</a>' +
      '<button type="button" class="x" aria-label="' + esc(S.close) + '">×</button></div>';
    b.appendChild(card);
    metric('rate_prompt_shown');
    var close = card.querySelector('.x');
    if (close) close.addEventListener('click', function () { metric('rate_prompt_dismiss'); drop(card); });
    var rev = card.querySelector('.mdn-s-row a');
    if (rev) rev.addEventListener('click', function () { metric('rate_prompt_review'); });
    var stars = card.querySelectorAll('.mdn-r-stars button');
    [].forEach.call(stars, function (btn) {
      btn.addEventListener('click', function () {
        var n = +btn.getAttribute('data-v');
        [].forEach.call(stars, function (x) { x.style.color = +x.getAttribute('data-v') <= n ? '#ffd166' : '#3d4560'; });
        ls('mdn:v:' + slug, String(n));
        metric('rate_prompt_rated');
        var p = W.MDN && W.MDN.postRate ? W.MDN.postRate(slug, n) : null;
        Promise.resolve(p).then(function () {
          toast(esc(S.thanks), 2600);
          setTimeout(function () { drop(card); }, 600);
        }, function () { drop(card); });
        try {
          if (W.MDNAnalytics && W.MDNAnalytics.event) W.MDNAnalytics.event('game_rate', { slug: slug, stars: n });
        } catch (e) {}
      });
    });
  }
  function promptRate(slug, delay) {
    if (!slug) return;
    if (PLAY_RE.test(path)) startPlayClock();
    clearTimeout(rateTimer);
    var wait = delay == null ? 2600 : delay;
    if (PLAY_RE.test(path)) wait = Math.max(wait, PLAY_GATE_MS - playedMs() + 500);
    rateTimer = setTimeout(function () { showRate(slug); }, Math.max(0, wait));
  }

  /* ------------------------------------------------------------- play pages */
  function autoName() {
    try {
      if (W.MDN && typeof W.MDN.autoName === 'function') return W.MDN.autoName() || '';
      if (W.MDN && typeof W.MDN.playerName === 'function') return W.MDN.playerName() || '';
    } catch (e) {}
    return '';
  }

  function postScore(slug, score) {
    var pw = D.querySelector('#ov .postwrap');
    if (!W.MDN || typeof W.MDN.postScore !== 'function') {
      toast((AR ? 'نتيجتك ' : 'Score ') + '<b>' + fmt(score) + '</b>', 3200);
      promptRate(slug, 2200);
      return;
    }
    var name = autoName();
    try {
      W.MDN.postScore(slug, score, name).then(function (r) {
        if (pw) pw.style.display = 'none';
        if (r && r.shared) {
          auto(slug, score, name, r.rank);
        } else if (r && r.rejected) {
          toast((AR ? 'لم تُقبل النتيجة — ' : 'Score not accepted — ') + '<b>' + fmt(score) + '</b>', 3600);
        } else {
          toast((AR ? 'حُفظت نتيجتك على الجهاز ' : 'Score saved on this device ') + '<b>' + fmt(score) + '</b>', 3600);
        }
        ls('mdn:best:' + slug, String(Math.max(score, parseInt(ls('mdn:best:' + slug) || '0', 10) || 0)));
        promptRate(slug, 3000);
      }, function () {
        toast((AR ? 'حُفظت نتيجتك على الجهاز ' : 'Score saved on this device ') + '<b>' + fmt(score) + '</b>', 3600);
        promptRate(slug, 3000);
      });
    } catch (e) {
      toast((AR ? 'نتيجتك ' : 'Score ') + '<b>' + fmt(score) + '</b>', 3200);
    }
  }

  function watchOverlay(slug) {
    var ov = D.getElementById('ov');
    if (!ov) return;
    var scEl = D.getElementById('ovScore');
    if (!scEl) return;
    var lastPosted = 0, lastAt = 0, timer = 0;
    function check() {
      /* Wait for the start card: a round that ran behind it is not a real run. */
      if (W.MDNStartEnd && W.MDNStartEnd.gated && !W.MDNStartEnd.started) return;
      var on = !ov.hidden && !ov.classList.contains('hide');
      if (!on) return;
      var sc = parseInt(String(scEl.textContent || '').replace(/[^0-9]/g, ''), 10) || 0;
      // The same score shown again right after a hide/show flicker is not a
      // new run: post it once per 20 seconds. A real replay after that posts.
      if (sc <= 0 || (sc === lastPosted && Date.now() - lastAt < 20000)) return;
      lastPosted = sc;
      lastAt = Date.now();
      clearTimeout(timer);
      timer = setTimeout(function () { postScore(slug, sc); }, 260);
    }
    try {
      var mo = new MutationObserver(check);
      mo.observe(ov, { attributes: true, attributeFilter: ['class', 'hidden'] });
      mo.observe(scEl, { childList: true, characterData: true, subtree: true });
    } catch (e) {}
    check();
  }

  function watchPlay(slug) {
    startPlayClock();
    watchOverlay(slug);
    var opens = (parseInt(ls('mdn:opens') || '0', 10) || 0) + 1;
    ls('mdn:opens', String(opens));
    if (opens >= 3) setTimeout(function () { promptRate(slug, 0); }, 6500);
  }

  /* ---------------------------------------------------------- landing banner */
  function landingBanner(slug) {
    var q;
    try { q = new URLSearchParams(location.search); } catch (e) { return; }
    var s = parseInt(q.get('s') || '', 10) || 0;
    if (s <= 0) return;
    var who = String(q.get('n') || '').slice(0, 14);
    var title = gameTitle(slug);
    var msg = who ? S.challenge.replace('{n}', who).replace('{s}', fmt(s)).replace('{t}', title)
                  : S.challengeAnon.replace('{s}', fmt(s)).replace('{t}', title);
    var cta = D.querySelector('.cta .btn, .cta a');
    var href = (cta && cta.getAttribute('href')) || ('/play/' + slug + '/play/' + (AR ? '?lang=ar' : ''));
    var el = D.createElement('div');
    el.className = 'mdn-challenge';
    el.setAttribute('role', 'status');
    el.innerHTML = '<span>' + esc(msg) + '</span><a href="' + esc(href) + '">' + esc(S.play) + '</a>';
    var main = D.querySelector('main') || D.body;
    var crumbs = main.querySelector('.crumbs');
    if (crumbs && crumbs.nextSibling) main.insertBefore(el, crumbs.nextSibling);
    else main.insertBefore(el, main.firstChild);
    css();
  }

  function init() {
    var pm = PLAY_RE.exec(path);
    if (pm) { watchPlay(pm[1]); return; }
    var lm = LAND_RE.exec(path);
    if (lm && D.body && D.body.classList.contains('arcade-game') && !D.body.classList.contains('arcade-index') && !D.body.classList.contains('arcade-genre')) {
      landingBanner(lm[1]);
    }
  }

  W.MDNShare = {
    auto: auto,
    share: fallbackShare,
    promptRate: promptRate,
    showRate: showRate,
    toast: toast,
    played: playedMs,
    gateMs: PLAY_GATE_MS
  };
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', init);
  else init();
})();
