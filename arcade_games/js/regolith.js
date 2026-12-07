/* REGOLITH - play page glue.
 *
 * The game runs from /play/regolith/game/ in the stage frame and brings its own
 * title screen, mission cards, settings, save file and touch controls, so this
 * page carries only the shared rating.
 *
 * There is no score: it is a survey game with missions and a codex, and the
 * overlay is hidden by the stage CSS in batch15.py. Nothing here invents one.
 */
(function () {
  'use strict';
  var frame = document.querySelector('.pstage iframe');
  if (!frame) return;

  // Give the frame the keyboard as soon as the page is used, so W A S D and G
  // reach the rover without a click, and keep the page from scrolling behind
  // the game on a phone.
  frame.addEventListener('load', function () {
    try { frame.contentWindow.focus(); } catch (e) {}
  });
})();
