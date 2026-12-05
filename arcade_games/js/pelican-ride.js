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

  // The game prints its own rotate hint; the stage already says it in words.
  try {
    var doc = frame && frame.contentDocument;
    if (doc) {
      var st = doc.createElement('style');
      st.textContent = '#rotate-hint{display:none!important}';
      doc.head.appendChild(st);
    }
  } catch (e) { /* cross-origin: leave the game as it is */ }

  var re = document.getElementById('re');
  if (re && frame) {
    re.addEventListener('click', function (e) {
      e.preventDefault();
      e.stopImmediatePropagation();
      frame.src = frame.src;
    }, true);
  }
})();
