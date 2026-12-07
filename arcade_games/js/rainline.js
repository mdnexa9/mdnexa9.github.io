/* Rainline - play page glue.
 *
 * The game runs from /play/rainline/game/ in the stage frame and brings its own
 * lobby, HUD and touch controls, so this page carries only the shared rating
 * and the shared board.
 *
 * Rainline draws its score into its own canvas HUD, but the frame is on the
 * same origin, so the number is readable from the game's score panel. This page
 * watches it while you drive, keeps the best value on this device and posts it
 * with the shared board. If the read ever fails, the button stays disabled
 * rather than posting a made-up number.
 */
(function () {
  'use strict';
  var SLUG = 'rainline';
  var KEY = 'mdn:' + SLUG + ':best';
  var frame = document.querySelector('.pstage iframe');
  if (!frame) return;

  var scoreEl = document.getElementById('score');
  var best = 0;
  var seen = 0;

  try { best = parseInt(localStorage.getItem(KEY), 10) || 0; } catch (e) { best = 0; }

  function read() {
    try {
      var doc = frame.contentDocument;
      if (!doc) return 0;
      var el = doc.querySelector('.score .total');
      if (!el) return 0;
      var n = parseInt(String(el.textContent || '').replace(/[^0-9]/g, ''), 10);
      return isNaN(n) ? 0 : n;
    } catch (e) {
      return 0;
    }
  }

  function name() {
    try { return localStorage.getItem('mdn:name') || ''; } catch (e) { return ''; }
  }

  var bar = document.querySelector('.pbar .pactions');
  var btn = null;
  if (bar) {
    btn = document.createElement('button');
    btn.type = 'button';
    btn.style.cssText = 'font:inherit;font-size:12.5px;font-weight:650;border:1px solid rgba(255,255,255,.22);' +
      'background:rgba(255,255,255,.08);color:#eef1f9;border-radius:999px;padding:7px 13px;cursor:pointer;' +
      'margin-inline-end:8px;white-space:nowrap';
    bar.insertBefore(btn, bar.firstChild);
  }
  var posted = false;
  var narrow = window.matchMedia('(max-width:560px)').matches;
  var label = narrow ? 'Post \u00b7 ' : 'Post score \u00b7 ';

  function fmt(n) {
    return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  }

  function paint() {
    var n = read();
    if (n > seen) seen = n;
    if (seen > best) {
      best = seen;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
    }
    if (scoreEl) scoreEl.textContent = fmt(best);
    if (!btn || posted) return;
    btn.disabled = best === 0;
    btn.style.opacity = best === 0 ? '.55' : '1';
    btn.textContent = best === 0 ? (narrow ? 'Play' : 'Play to earn points') : label + fmt(best);
  }
  paint();
  setInterval(paint, 1500);

  if (btn) {
    btn.addEventListener('click', function () {
      if (!best || btn.disabled) return;
      var who = name() || 'Wanderer';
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
