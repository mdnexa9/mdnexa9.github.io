/* Neon Vortex — wrapper glue for the play page.
 *
 * The game runs from /play/neon-vortex/game/ inside the stage frame and brings
 * its own HUD, menu and end screen, so this page only carries the shared rating
 * and the leaderboard.
 *
 * The stage rule in vortex3d.py turns the frame sideways on a portrait phone,
 * which is right for a wide game but wrong for a tunnel runner: this one is
 * built to read tall as well as wide, so on a phone held upright it should get
 * the whole screen the normal way round. That override is injected here, at the
 * page, so the layout rule and the game stay in one place each.
 */
(function () {
  'use strict';
  var frame = document.querySelector('.pstage iframe');

  var style = document.createElement('style');
  style.textContent =
    '@media (orientation:portrait) and (max-width:860px){' +
    '.pshell{--h:calc(100dvh - 58px)!important;gap:0!important;padding:0!important}' +
    '.pstage.vx{width:100vw!important;height:var(--h)!important;aspect-ratio:auto!important;' +
    'max-height:none!important;max-width:none!important;border-radius:0!important;box-shadow:none!important}' +
    '.vx-frame{inset:0!important;width:100%!important;height:100%!important;' +
    'transform:none!important;transform-origin:center!important}' +
    '.vx-turn,.phint{display:none!important}}';
  document.head.appendChild(style);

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
