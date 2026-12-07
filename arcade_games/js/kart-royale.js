/* Kart Royale - play page glue.
 *
 * The game runs from /play/kart-royale/game/ in the stage frame and brings its
 * own title screen, menus, pause screen, results and touch controls, so this
 * page carries only the shared rating.
 *
 * There is no score: a race ends with a classification and the game keeps
 * nothing outside the tab, and the overlay is hidden by the stage CSS in
 * batch16.py. Nothing here invents one.
 */
(function () {
  'use strict';
  var frame = document.querySelector('.pstage iframe');
  if (!frame) return;

  // Give the frame the keyboard as soon as the page is used, so the arrow keys
  // and WASD reach the kart without a click, and keep the page from scrolling
  // behind the game on a phone.
  frame.addEventListener('load', function () {
    try { frame.contentWindow.focus(); } catch (e) {}
  });
})();
