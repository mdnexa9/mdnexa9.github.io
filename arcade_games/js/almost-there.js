/* Almost There - play page glue.
 *
 * The game runs from /play/almost-there/game/ in the stage frame and brings its
 * own title screen, settings, save file and touch controls, so this page
 * carries only the shared rating.
 *
 * There is no score: it is a story game, and the overlay is hidden by the stage
 * CSS in batch14.py. Nothing here invents one.
 */
(function () {
  'use strict';
  var frame = document.querySelector('.pstage iframe');
  if (!frame) return;

  // Give the frame the keyboard as soon as the page is used, so WASD and E work
  // without a click, and keep the page itself from scrolling behind the game.
  frame.addEventListener('load', function () {
    try { frame.contentWindow.focus(); } catch (e) {}
  });
})();
