/* Cayley - play page glue.
 *
 * The simulator runs from /play/cayley/game/ in the stage frame and brings its
 * own panel, menus and keyboard layout, so this page carries only the shared
 * rating and the shared board.
 *
 * A flight simulator has no score to read out of the canvas, so the board
 * counts minutes in the air since the page opened and says so.
 */
(function () {
  'use strict';
  var SLUG = 'cayley';
  var KEY = 'mdn:' + SLUG + ':best';
  var frame = document.querySelector('.pstage iframe');
  if (!frame) return;

  // The simulator listens for its own keys; give the frame focus straight away
  // so the arrow keys steer the aircraft instead of scrolling this page.
  frame.addEventListener('load', function () {
    try { frame.contentWindow.focus(); } catch (e) {}
  });

  var scoreEl = document.getElementById('score');
  var best = 0;
  var started = Date.now();

  try { best = parseInt(localStorage.getItem(KEY), 10) || 0; } catch (e) { best = 0; }

  function read() {
    return Math.floor((Date.now() - started) / 60000);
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
  var label = narrow ? 'Post \u00b7 ' : 'Post flight \u00b7 ';

  function paint() {
    var n = Math.max(0, Math.round(read()));
    if (n > best) {
      best = n;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
    }
    if (scoreEl) scoreEl.textContent = String(best);
    if (!btn || posted) return;
    btn.disabled = best === 0;
    btn.style.opacity = best === 0 ? '.55' : '1';
    btn.textContent = best === 0 ? (narrow ? 'Play' : 'Fly to earn points') : label + best + 'm';
  }
  paint();
  setInterval(paint, 1500);

  if (btn) {
    btn.addEventListener('click', function () {
      if (!best || btn.disabled) return;
      var who = name() || 'Pilot';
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
