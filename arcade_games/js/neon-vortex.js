/* Neon Vortex — wrapper glue for the play page.
 *
 * The game runs from /play/neon-vortex/game/ inside the stage frame and brings
 * its own HUD, menu and end screen, so this page only carries the shared rating
 * and the leaderboard. Two small things are wired here: our empty HUD is hidden
 * (the game prints its own score) and the restart button reloads the frame in
 * place instead of reloading the whole page. The game posts its own score to
 * the shared board by calling this page's arcade client.
 */
(function () {
  'use strict';
  var frame = document.querySelector('.pstage iframe');

  var snd = document.getElementById('snd');
  if (snd) snd.style.display = 'none';

  var hud = document.querySelector('.phud');
  if (hud && !hud.textContent.trim()) hud.style.display = 'none';

  var re = document.getElementById('re');
  if (re && frame) {
    re.addEventListener('click', function (e) {
      e.preventDefault();
      e.stopImmediatePropagation();
      frame.src = frame.src;
    }, true);
  }
})();
