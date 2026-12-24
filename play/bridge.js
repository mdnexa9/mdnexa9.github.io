/* MD Nexa arcade — score bridge between a game and its play page.
 *
 * A game inside the play page can report its score with one line:
 *
 *   parent.postMessage({ type: 'mdn:score', score: 1234 }, '*');
 *
 * or, when it is on the same origin:
 *
 *   parent.MDNBridge.score(1234);
 *
 * This file listens on the play page, gives arcade points (points.js), posts
 * the score to the shared board when the player already has a name
 * (ratings.js + player.js), and shows one small line with the result. With no
 * saved name it keeps the score local, awards the points, and offers a button
 * to post it.
 */
(function () {
  'use strict';
  var W = window, D = document;
  if (W.MDNBridge) return;

  function slugOf() {
    var m = /^\/play\/([a-z0-9][a-z0-9-]*)\/play\/?/.exec(location.pathname);
    if (m) return m[1];
    var b = D.body && D.body.getAttribute('data-slug');
    return b || '';
  }

  var toastEl = null, timer = null;
  function css() {
    if (D.getElementById('mdn-bridge-css')) return;
    var s = D.createElement('style');
    s.id = 'mdn-bridge-css';
    s.textContent = '.mdn-btoast{position:fixed;top:calc(10px + env(safe-area-inset-top));left:50%;transform:translateX(-50%);' +
      'z-index:2147483400;display:flex;align-items:center;gap:9px;max-width:calc(100vw - 20px);padding:8px 14px;' +
      'border-radius:999px;border:1px solid rgba(255,255,255,.18);background:rgba(8,7,20,.92);color:#eef1f9;' +
      'font:600 12.5px/1.35 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;text-align:center;' +
      'box-shadow:0 14px 34px -14px #000;pointer-events:none}' +
      '.mdn-btoast b{color:#8ef0c0;font-weight:750}' +
      '.mdn-btoast button{pointer-events:auto;font:inherit;font-weight:700;border:0;border-radius:999px;' +
      'padding:5px 12px;cursor:pointer;background:linear-gradient(96deg,#4ed5ff,#7b8cf8 55%,#9e6df7);color:#071021;white-space:nowrap;flex:0 0 auto}' +
      '.mdn-btoast[hidden]{display:none}';
    (D.head || D.documentElement).appendChild(s);
  }
  function toast(parts, ok) {
    if (!D.body) return;
    css();
    if (!toastEl) {
      toastEl = D.createElement('div');
      toastEl.className = 'mdn-btoast';
      toastEl.setAttribute('role', 'status');
      toastEl.setAttribute('aria-live', 'polite');
      D.body.appendChild(toastEl);
    }
    clearTimeout(timer);
    toastEl.innerHTML = '';
    parts.forEach(function (p) {
      if (p.btn) {
        var b = D.createElement('button');
        b.type = 'button';
        b.textContent = p.btn;
        b.addEventListener('click', p.onClick);
        toastEl.appendChild(b);
      } else if (p.b) {
        var bb = D.createElement('b'); bb.textContent = p.b; toastEl.appendChild(bb);
      } else {
        toastEl.appendChild(D.createTextNode(String(p.text || '')));
      }
    });
    toastEl.hidden = false;
    timer = setTimeout(function () { if (toastEl) toastEl.hidden = true; }, parts.some(function (p) { return p.btn; }) ? 9000 : 3600);
  }
  function isAr() { return (D.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0; }

  var lastScore = 0, lastAt = 0;
  function handle(rawScore, gameSlug) {
    var slug = gameSlug || slugOf();
    var score = Math.round(Number(rawScore) || 0);
    if (!slug || score <= 0) return;
    var now = Date.now();
    if (score === lastScore && now - lastAt < 2500) return;
    lastScore = score; lastAt = now;
    /* Tell the play page's auto-capture that this run has a real score, so
       it does not add a minutes fallback entry for the same run. */
    try { D.dispatchEvent(new CustomEvent('mdn:bridge-score', { detail: { slug: slug, score: score } })); } catch (e) {}

    var xpRes = null;
    try { if (W.MDNPoints) xpRes = W.MDNPoints.award(slug, score); } catch (e) {}
    if (xpRes && xpRes.xp && W.MDNPoints && W.MDNPoints.fx) { try { W.MDNPoints.fx(xpRes); } catch (e) {} }

    var ar = isAr();
    var shown = score.toLocaleString('en-US');
    var who = '';
    try {
      if (W.MDN && typeof W.MDN.autoName === 'function') who = W.MDN.autoName() || '';
      if (!who && W.MDN && typeof W.MDN.playerName === 'function') who = W.MDN.playerName() || '';
    } catch (e) {}

    /* Always post to the shared board by itself: a default name is saved on
       the first run, so the player never has to press "Post it". */
    if (W.MDN && typeof W.MDN.postScore === 'function') {
      toast([{ text: ar ? 'نتيجتك ' : 'Score ' }, { b: shown }, { text: ar ? ' — جارٍ النشر…' : ' — posting…' }]);
      W.MDN.postScore(slug, score, who).then(function (r) {
        if (r && r.shared) {
          if (W.MDNShare && W.MDNShare.auto) W.MDNShare.auto(slug, score, who, r.rank);
          else toast([{ text: ar ? 'نُشرت النتيجة ' : 'Posted ' }, { b: shown }, { text: ar ? ' · ترتيبك #' + r.rank : ' · you are #' + r.rank }]);
        } else {
          toast([{ text: ar ? 'حُفظت على جهازك ' : 'Saved on this device ' }, { b: shown }]);
        }
        if (W.MDNShare && W.MDNShare.promptRate) W.MDNShare.promptRate(slug, 3300);
      }).catch(function () {
        toast([{ text: ar ? 'حُفظت على جهازك ' : 'Saved on this device ' }, { b: shown }]);
        if (W.MDNShare && W.MDNShare.promptRate) W.MDNShare.promptRate(slug, 3000);
      });
      return;
    }

    toast([{ text: ar ? 'نتيجتك ' : 'Score ' }, { b: shown }]);
  }

  function onMessage(e) {
    if (e.origin !== location.origin) return;
    var d = e.data;
    if (!d || d.type !== 'mdn:score') return;
    var frame = D.getElementById('frame') || D.querySelector('.pstage iframe');
    if (frame && e.source && e.source !== frame.contentWindow) return;
    handle(d.score, d.game);
  }
  W.addEventListener('message', onMessage);

  // Opening a game gives its small daily play bonus once.
  try {
    var s0 = slugOf();
    if (s0 && W.MDNPoints && typeof W.MDNPoints.play === 'function') {
      setTimeout(function () { try { W.MDNPoints.play(s0); } catch (e) {} }, 1500);
    }
  } catch (e) {}

  W.MDNBridge = { score: handle, slug: slugOf };
})();
