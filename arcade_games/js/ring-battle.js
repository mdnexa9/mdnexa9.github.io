/* Ring Battle - play page glue.
 *
 * The game runs from /play/ring-battle/game/ in the stage frame and brings its
 * own menus, HUD and touch layout, so this page carries only the shared rating
 * and the shared board.
 *
 * A match ends with a scoreboard, and the game exposes it on window.__game:
 * getState() returns scores.blue and scores.red. You fight with the blue side,
 * so the board counts your team's kills out of the fifty that win a match - the
 * same number the game shows you.
 */
(function () {
  'use strict';
  var SLUG = 'ring-battle';
  var KEY = 'mdn:' + SLUG + ':best';
  var frame = document.querySelector('.pstage iframe');
  if (!frame) return;

  var scoreEl = document.getElementById('score');
  var altEl = document.getElementById('kills');
  var best = 0;
  try { best = parseInt(localStorage.getItem(KEY), 10) || 0; } catch (e) { best = 0; }

  function win() { try { return frame.contentWindow; } catch (e) { return null; } }
  function hook() { var w = win(); return w && w.__game; }
  function num(v) { v = parseFloat(v); return isFinite(v) ? v : 0; }

  function read() {
    var h = hook();
    if (!h || typeof h.getState !== 'function') return 0;
    var s = h.getState();
    if (!s || !s.scores) return 0;
    return num(s.scores.blue);
  }

  function alt() {
    var h = hook();
    if (!h || typeof h.getState !== 'function') return '\u2014';
    var s = h.getState();
    return s && s.scores ? s.scores.blue + ' / ' + s.scores.target : '\u2014';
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
  var label = narrow ? 'Post \u00b7 ' : 'Post progress \u00b7 ';

  function paint() {
    var n = Math.max(0, Math.round(read()));
    if (n > best) {
      best = n;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
    }
    if (scoreEl) scoreEl.textContent = String(best);
    if (altEl) altEl.textContent = alt();
    if (!btn || posted) return;
    btn.disabled = best === 0;
    btn.style.opacity = best === 0 ? '.55' : '1';
    btn.textContent = best === 0 ? (narrow ? 'Play' : 'Play to earn points') : label + best;
  }
  paint();
  setInterval(paint, 1500);

  if (btn) {
    btn.addEventListener('click', function () {
      if (!best || btn.disabled) return;
      var who = name() || 'Blue';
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
