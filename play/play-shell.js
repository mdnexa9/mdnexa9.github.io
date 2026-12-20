/* MD Nexa arcade — play-page load watchdog.
 *
 * The game runs in the stage iframe of /play/<slug>/play/. Most games load in
 * a second or two, but a slow connection or a stuck frame used to leave the
 * visitor on a frozen "Loading…" screen with no way forward.
 *
 * This script stays out of the way until 14 seconds pass without a loaded
 * frame. Then it offers a one-tap retry (the frame reloads in place, so the
 * player, the timer and the ad-free stage stay as they are). At 26 seconds it
 * repeats the offer with a link back to the arcade. Both are bilingual because
 * Arabic play pages open this same stage.
 */
(function () {
  'use strict';
  var D = document;
  var AR = /[?&]lang=ar\b/.test(location.search) || (D.documentElement.getAttribute('lang') || '').indexOf('ar') === 0;
  var SLOW_MS = 14000, STUCK_MS = 26000;

  function say(name, params) {
    try { if (window.MDNAnalytics && window.MDNAnalytics.event) window.MDNAnalytics.event(name, params || {}); } catch (e) {}
    try { if (window.MDNEXA && window.MDNEXA.track) window.MDNEXA.track(name, params || {}); } catch (e) {}
  }

  function start() {
    var st = D.querySelector('.pstage');
    var f = st && st.querySelector('iframe');
    if (!f) return;
    var slug = (location.pathname.match(/^\/play\/([a-z0-9-]+)\/play\//) || [])[1] || '';
    var loaded = false, slow = 0, stuck = 0, ov = null, startedAt = Date.now(), retries = 0;

    function isReady() {
      try {
        var w = f.contentWindow, d = f.contentDocument;
        if (!w || !d) return false;
        var href = '';
        try { href = w.location.href; } catch (e) { return true; }
        if (!href || href === 'about:blank') return false;
        return d.readyState === 'complete' && !!d.body;
      } catch (e) { return true; }
    }

    function css() {
      if (D.getElementById('psh-css')) return;
      var s = D.createElement('style');
      s.id = 'psh-css';
      s.textContent =
        '.psh-ov{position:absolute;inset:0;z-index:8;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:20px;text-align:center;background:rgba(5,6,12,.88);color:#dbe2f7;font:600 13.5px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif;backdrop-filter:blur(4px)}' +
        '.psh-ov b{font-size:15px;color:#fff}' +
        '.psh-ov p{margin:0;max-width:300px;color:#a7b2cc}' +
        '.psh-ov .psh-btn{margin-top:4px;font:inherit;font-weight:750;border:0;border-radius:999px;padding:10px 20px;background:linear-gradient(96deg,#4ed5ff,#7b8cf8 55%,#9e6df7);color:#08101f;cursor:pointer}' +
        '.psh-ov .psh-btn:focus-visible{outline:2px solid #fff;outline-offset:3px}' +
        '.psh-ov a{color:#9fd8ff;font-weight:600;text-decoration:underline;text-underline-offset:3px}';
      (D.head || D.documentElement).appendChild(s);
    }

    function drop() {
      if (ov && ov.parentNode) ov.parentNode.removeChild(ov);
      ov = null;
    }

    function show(stuckNow) {
      css();
      if (!ov) {
        ov = D.createElement('div');
        ov.className = 'psh-ov';
        ov.setAttribute('role', 'status');
        ov.setAttribute('aria-live', 'polite');
        var title = D.createElement('b');
        var p = D.createElement('p');
        var btn = D.createElement('button');
        btn.type = 'button'; btn.className = 'psh-btn';
        var back = D.createElement('a');
        back.href = '/play/'; back.textContent = AR ? 'العودة إلى كل الألعاب' : 'Back to all games';
        ov.appendChild(title); ov.appendChild(p); ov.appendChild(btn); ov.appendChild(back);
        ov._t = title; ov._p = p; ov._b = btn;
        btn.addEventListener('click', retry);
        st.appendChild(ov);
      }
      if (stuckNow) {
        ov._t.textContent = AR ? 'اللعبة لم تفتح بعد' : 'The game has not opened yet';
        ov._p.textContent = AR
          ? 'قد يكون الاتصال بطيئًا أو توقف التحميل. اضغط لإعادة المحاولة.'
          : 'Your connection may be slow, or the load stopped. Tap to try again.';
        ov._b.textContent = AR ? 'إعادة المحاولة' : 'Try again';
      } else {
        ov._t.textContent = AR ? 'اللعبة ما زالت تُحمَّل…' : 'The game is still loading…';
        ov._p.textContent = AR
          ? 'بعض الألعاب تحتاج ثواني أكثر على الاتصال البطيء. إن طال الانتظار أعد المحاولة.'
          : 'Some games need a few more seconds on a slow connection. If it stays like this, try again.';
        ov._b.textContent = AR ? 'إعادة المحاولة' : 'Try again';
      }
    }

    function retry() {
      retries++;
      loaded = false;
      ov = null;
      var old = st.querySelector('.psh-ov');
      if (old && old.parentNode) old.parentNode.removeChild(old);
      clearTimeout(slow); clearTimeout(stuck);
      startedAt = Date.now();
      say('game_retry', { slug: slug, attempt: retries });
      try {
        var pl = st.querySelector('.pload');
        if (pl) pl.classList.remove('off');
      } catch (e) {}
      /* A plain f.src = f.src is ignored by some browsers while the first
         request is still pending, so the retry gets its own query value and
         always counts as a new navigation. */
      try {
        var base = f.getAttribute('data-base-src') || f.getAttribute('src') || f.src;
        f.setAttribute('data-base-src', base);
        var u = new URL(base, location.href);
        u.searchParams.set('_r', String(Date.now()).slice(-7));
        f.src = u.href;
      } catch (e) {
        try { f.src = f.src; } catch (e2) {}
      }
      arm();
    }

    function arm() {
      clearTimeout(slow); clearTimeout(stuck);
      slow = setTimeout(function () { if (!loaded) show(false); }, SLOW_MS);
      stuck = setTimeout(function () { if (!loaded) { show(true); say('game_slow_stuck', { slug: slug }); } }, STUCK_MS);
    }

    function done() {
      if (loaded) return;
      if (!isReady()) return;
      loaded = true;
      clearTimeout(slow); clearTimeout(stuck);
      drop();
      try {
        var pl = st.querySelector('.pload');
        if (pl) pl.classList.add('off');
      } catch (e) {}
      say('game_loaded', { slug: slug, ms: Math.max(0, Date.now() - startedAt) });
    }

    f.addEventListener('load', done);
    f.addEventListener('error', function () {
      if (!loaded) { clearTimeout(slow); clearTimeout(stuck); show(true); say('game_error', { slug: slug }); }
    });
    if (isReady()) { loaded = true; return; }
    arm();
  }

  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', start);
  else start();
})();
