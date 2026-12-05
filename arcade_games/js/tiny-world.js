/* TinyWorld — play page glue.
 *
 * The game runs from /play/tiny-world/game/ inside the stage frame and brings
 * its own title screen, HUD, journal and touch controls, so this page only
 * carries the shared rating and the shared board.
 *
 * TinyWorld has no score and no end screen: it counts the landmarks you have
 * discovered on each island and keeps that list in localStorage under
 * tinyworld:progress:v1. Because the frame is same-origin, the page can read
 * that count and offer one button that posts it to the shared board — so the
 * board shows something real the player did, not a number we made up.
 */
(function () {
  'use strict';
  var PROGRESS_KEY = 'tinyworld:progress:v1';
  var SLUG = 'tiny-world';

  var frame = document.querySelector('.pstage iframe');
  if (!frame) return;

  var hud = document.querySelector('.phud');
  if (hud && !hud.textContent.trim()) hud.style.display = 'none';

  function finds() {
    try {
      var raw = JSON.parse(localStorage.getItem(PROGRESS_KEY) || 'null');
      if (!raw || !raw.islands) return 0;
      var total = 0;
      for (var k in raw.islands) {
        if (Object.prototype.hasOwnProperty.call(raw.islands, k) && raw.islands[k]) {
          total += raw.islands[k].length || 0;
        }
      }
      return total;
    } catch (e) { return 0; }
  }

  function name() {
    try {
      var saved = localStorage.getItem('mdn:name');
      return saved || 'Explorer';
    } catch (e) { return 'Explorer'; }
  }

  var bar = document.querySelector('.pbar .pactions');
  if (!bar) return;

  var btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'tw-post';
  btn.style.cssText = 'font:inherit;font-size:12.5px;font-weight:650;border:1px solid rgba(255,255,255,.22);' +
    'background:rgba(255,255,255,.08);color:#eef1f9;border-radius:999px;padding:7px 13px;cursor:pointer;' +
    'margin-inline-end:8px;white-space:nowrap';
  bar.insertBefore(btn, bar.firstChild);

  // The label is repainted on a timer (the count changes as you find things),
  // so the result of a post has to be remembered, or the timer would wipe it.
  var posted = '';

  function paint() {
    if (posted) {
      btn.textContent = posted;
      btn.disabled = true;
      btn.style.opacity = '1';
      return;
    }
    var n = finds();
    btn.disabled = n === 0;
    btn.style.opacity = n === 0 ? '.55' : '1';
    btn.textContent = n === 0 ? 'No finds yet' : 'Post finds \u00b7 ' + n;
  }
  paint();
  setInterval(paint, 4000);

  btn.addEventListener('click', function () {
    var n = finds();
    if (!n || btn.disabled) return;
    btn.disabled = true;
    btn.textContent = 'Posting\u2026';
    var mdn = window.MDN;
    if (!mdn || typeof mdn.postScore !== 'function') {
      posted = 'Saved on this device';
      paint();
      return;
    }
    mdn.postScore(SLUG, n, name()).then(function (r) {
      posted = r && r.shared ? 'Posted \u00b7 #' + r.rank : 'Saved on this device';
      paint();
      var board = document.querySelector('[data-scores="' + SLUG + '"]');
      if (board && board._mdnReload && r && r.scores) board._mdnReload(r.scores);
    }).catch(function () {
      posted = 'Saved on this device';
      paint();
    });
  });
})();
