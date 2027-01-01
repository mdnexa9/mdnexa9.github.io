/* MD Nexa — Net Shooter score bridge.
 *
 * Net Shooter shows "Targets down" in #hud-kills while a solo or co-op run is
 * active. This small script posts the run's final count to the play page with
 * postMessage({type:'mdn:score'}) (read by /play/bridge.js) when the run ends:
 * the HUD hides (back to the menu) or the page is closed. It does not touch
 * the game code or the network code.
 */
(function () {
  'use strict';
  function init() {
    var hud = document.getElementById('hud');
    var killsEl = document.getElementById('hud-kills');
    if (!hud || !killsEl) return;
    var inRun = false, lastSent = 0;
    function cur() {
      var n = parseInt(killsEl.textContent, 10);
      return isFinite(n) && n > 0 ? n : 0;
    }
    function send() {
      var k = cur();
      if (k <= lastSent) return;
      lastSent = k;
      try {
        if (window.parent && window.parent !== window) {
          window.parent.postMessage({ type: 'mdn:score', score: k, game: 'net-shooter' }, '*');
        }
      } catch (e) {}
    }
    function onHud() {
      var visible = !hud.classList.contains('hidden');
      if (visible && !inRun) { inRun = true; lastSent = 0; }
      else if (!visible && inRun) { inRun = false; send(); }
    }
    try { new MutationObserver(onHud).observe(hud, { attributes: true, attributeFilter: ['class'] }); } catch (e) {}
    window.addEventListener('pagehide', send);
    onHud();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
