/* HexGL - play page glue.
 *
 * The game runs from /play/hexgl/game/ in the stage frame and brings its own
 * menus, HUD and touch controller, so this page carries only the shared rating
 * and the shared board.
 *
 * HexGL fills #time with your lap when a race ends. The board turns that time
 * into lap points (600000 / seconds), so a faster lap scores more, and it keeps
 * the best lap of the session on this device.
 */
(function () {
  'use strict';
  var SLUG = 'hexgl';
  var KEY = 'mdn:' + SLUG + ':best';
  var frame = document.querySelector('.pstage iframe');
  if (!frame) return;

  var scoreEl = document.getElementById('score');
  var altEl = document.getElementById('kills');
  var best = 0;
  try { best = parseInt(localStorage.getItem(KEY), 10) || 0; } catch (e) { best = 0; }

  function doc() { try { return frame.contentDocument; } catch (e) { return null; } }
  function num(v) { v = parseFloat(v); return isFinite(v) ? v : 0; }

  var bestLap = 0;
  function lapSeconds() {
    var d = doc();
    var el = d && d.getElementById('time');
    if (!el) return 0;
    var txt = (el.textContent || '').trim();
    var m = /^(\d+):(\d+(?:\.\d+)?)$/.exec(txt);
    var t = m ? num(m[1]) * 60 + num(m[2]) : num(txt);
    if (!(t > 1)) return 0;
    if (!bestLap || t < bestLap) bestLap = t;
    return bestLap;
  }

  function read() {
    var s = lapSeconds();
    return s ? Math.round(600000 / s) : 0;
  }

  function alt() { return bestLap ? bestLap.toFixed(2) + ' s' : '\u2014'; }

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
      var who = name() || 'Racer';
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
