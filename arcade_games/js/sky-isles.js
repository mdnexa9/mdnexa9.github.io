/* Sky Isles — play page glue.
 *
 * The game runs from /play/sky-isles/game/ inside the stage frame and brings
 * its own title screen, HUD, joystick and jump button, so this page only
 * carries the shared rating and the shared board.
 *
 * Sky Isles has no score and no end screen. It does expose its own state on
 * window.__skyisles (chimesUnlocked, portalOpen, onBonusIsland), and because
 * the frame is same-origin this page can read it. Sky points are built from
 * that real state: 100 a chime rung, 200 for opening the portal, 300 for
 * reaching the star isle. The best of the session is kept on this device, so
 * the board shows something the player actually did.
 */
(function () {
  'use strict';
  var SLUG = 'sky-isles';
  var BEST_KEY = 'mdn:sky-isles:best';
  var CHIMES = 5;

  var frame = document.querySelector('.pstage iframe');
  if (!frame) return;

  var chkEl = document.getElementById('chk');
  var scoreEl = document.getElementById('score');

  var best = 0;
  try { best = parseInt(localStorage.getItem(BEST_KEY), 10) || 0; } catch (e) { best = 0; }

  var seenPortal = false;
  var seenStar = false;

  function state() {
    try {
      var w = frame.contentWindow;
      if (!w || !w.__skyisles || typeof w.__skyisles.getState !== 'function') return null;
      return w.__skyisles.getState();
    } catch (e) {
      return null;
    }
  }

  function points(s) {
    if (!s) return best;
    if (s.portalOpen) seenPortal = true;
    if (s.onBonusIsland) seenStar = true;
    var n = (parseInt(s.chimesUnlocked, 10) || 0) * 100;
    if (seenPortal) n += 200;
    if (seenStar) n += 300;
    if (n > best) {
      best = n;
      try { localStorage.setItem(BEST_KEY, String(best)); } catch (e) {}
    }
    return best;
  }

  function name() {
    try { return localStorage.getItem('mdn:name') || ''; } catch (e) { return ''; }
  }

  var bar = document.querySelector('.pbar .pactions');
  var btn = null;
  if (bar) {
    btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'sk-post';
    btn.style.cssText = 'font:inherit;font-size:12.5px;font-weight:650;border:1px solid rgba(255,255,255,.22);' +
      'background:rgba(255,255,255,.08);color:#eef1f9;border-radius:999px;padding:7px 13px;cursor:pointer;' +
      'margin-inline-end:8px;white-space:nowrap';
    bar.insertBefore(btn, bar.firstChild);
  }

  var posted = false;
  // on a phone the top bar has no room for the long label: the button still
  // names the number, and the hint and the FAQ explain what it posts
  var narrow = window.matchMedia('(max-width:560px)').matches;
  var label = narrow ? 'Post \u00b7 ' : 'Post progress \u00b7 ';

  function paint() {
    var s = state();
    points(s);
    var chimes = s ? Math.min(CHIMES, parseInt(s.chimesUnlocked, 10) || 0) : 0;
    if (chkEl) chkEl.textContent = chimes + '/' + CHIMES;
    if (scoreEl) scoreEl.textContent = String(best);
    if (!btn) return;
    if (posted) return;
    btn.disabled = best === 0;
    btn.style.opacity = best === 0 ? '.55' : '1';
    btn.textContent = best === 0 ? (narrow ? 'Play' : 'Play to earn points') : label + best;
  }
  paint();
  setInterval(paint, 1500);

  if (btn) {
    btn.addEventListener('click', function () {
      if (!best || btn.disabled) return;
      var who = name() || 'Explorer';
      btn.disabled = true;
      btn.textContent = 'Posting\u2026';
      var mdn = window.MDN;
      if (!mdn || typeof mdn.postScore !== 'function') {
        btn.textContent = 'Saved on this device';
        posted = true;
        return;
      }
      mdn.postScore(SLUG, best, who).then(function (r) {
        btn.textContent = r && r.shared ? 'Posted \u00b7 #' + r.rank : 'Saved on this device';
        posted = true;
        var board = document.querySelector('[data-scores="' + SLUG + '"]');
        if (board && board._mdnReload && r && r.scores) board._mdnReload(r.scores);
      }).catch(function () {
        btn.textContent = 'Saved on this device';
        posted = true;
      });
    });
  }
})();
