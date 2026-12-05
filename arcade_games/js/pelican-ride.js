/* Pelican Coast Ride — wrapper glue for the play page.
 *
 * The game runs unchanged in /play/pelican-ride/game/ inside the stage frame.
 * The page only owns three things here: the sound button (the game has its own,
 * so ours is hidden), the restart button (a restart reloads the frame in place
 * instead of the whole page), and leaving the score posting to the game, which
 * calls the shared arcade client in this page when a run is posted.
 */
(function () {
  'use strict';
  var frame = document.querySelector('.pstage iframe');

  var snd = document.getElementById('snd');
  if (snd) snd.style.display = 'none';

  // The game draws its own score, hearts and combo, so our empty HUD goes away.
  var hud = document.querySelector('.phud');
  if (hud && !hud.textContent.trim()) hud.style.display = 'none';

  // Two small fixes inside the frame: our pill already explains the rotation,
  // and in a short landscape frame the game's own hint chip would sit on top of
  // its score cards, so the chip goes and the cards tighten up.
  function styleFrame() {
    try {
      var doc = frame && frame.contentDocument;
      // Wait for the game's own document, not the blank one the frame starts on.
      if (!doc || !doc.head || !doc.getElementById('game')) return false;
      if (doc.getElementById('mdn-pel-fix')) return true;
      var st = doc.createElement('style');
      st.id = 'mdn-pel-fix';
      st.textContent = '#rotate-hint{display:none!important}' +
        '@media (max-height:430px){#hint{display:none!important}' +
        '.stat{min-width:0;padding:4px 10px 4px 6px;gap:6px}' +
        '.stat svg{width:24px;height:24px}.stat-value{font-size:16px}' +
        '.stat-label{font-size:9px}.hud-btns .chip{font-size:11px;padding:6px 9px}' +
        '.hud-top{gap:6px}.hearts{padding:3px 9px}.heart{font-size:15px}}';
      doc.head.appendChild(st);
      return true;
    } catch (e) { return false; /* cross-origin: leave the game as it is */ }
  }
  if (frame && !styleFrame()) {
    frame.addEventListener('load', styleFrame);
    var waits = 0;
    var poll = setInterval(function () {
      if (styleFrame() || ++waits > 14) clearInterval(poll);
    }, 400);
  }

  var re = document.getElementById('re');
  if (re && frame) {
    re.addEventListener('click', function (e) {
      e.preventDefault();
      e.stopImmediatePropagation();
      frame.src = frame.src;
    }, true);
  }
})();
