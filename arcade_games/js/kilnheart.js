/* Kilnheart — play page glue.
 *
 * The game runs from /play/kilnheart/game/ inside the stage frame and brings
 * its own title screen, vitals, skill bar, pause and game-over screens, plus
 * the touch stick and HIT / DASH / BURST buttons, so this page only carries the
 * shared rating and the shared board.
 *
 * Kilnheart has its own score in the game over text but does not expose it, so
 * this page builds clay points from the state the game does expose on
 * window.KILNHEART.state(): 10 a husk smashed, plus 250 for every zone reached
 * (the deepest one counts). The deepest zone and the best run are kept for the
 * session and on this device, so the board shows something the player did.
 */
(function () {
  'use strict';
  var SLUG = 'kilnheart';
  var BEST_KEY = 'mdn:kilnheart:best';
  var PER_HUSK = 10;
  var PER_ZONE = 250;

  var frame = document.querySelector('.pstage iframe');
  if (!frame) return;

  var scoreEl = document.getElementById('score');

  var best = 0;
  try { best = parseInt(localStorage.getItem(BEST_KEY), 10) || 0; } catch (e) { best = 0; }

  var deepest = 0;

  function state() {
    try {
      var w = frame.contentWindow;
      if (!w || !w.KILNHEART || typeof w.KILNHEART.state !== 'function') return null;
      return w.KILNHEART.state();
    } catch (e) {
      return null;
    }
  }

  function points(s) {
    if (!s) return best;
    var zone = parseInt(s.zone, 10);
    if (zone > deepest && zone >= 0) deepest = zone;
    var n = (parseInt(s.kills, 10) || 0) * PER_HUSK + deepest * PER_ZONE;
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
    btn.className = 'kh-post';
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
      var who = name() || 'Potter';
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
