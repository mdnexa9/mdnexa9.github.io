/* MD Nexa Arena — mounts the account panel at the top of /play/me/ and
 * /ar/play/me/. The panel itself lives in social.js (renderAccountPanel).
 * When the social layer is disabled this file does nothing, so the page
 * stays exactly as it was. */
(function () {
  'use strict';
  var W = window, D = document;
  var S = W.MDNSocial;
  if (!S || !S.enabled) return;
  function mount() {
    if (D.getElementById('mdn-social-account')) return true;
    var main = D.getElementById('mdn-profile');
    if (!main || !main.parentNode) return false;
    var box = D.createElement('div');
    box.id = 'mdn-social-account';
    main.parentNode.insertBefore(box, main);
    function paint() { try { S.renderAccountPanel(box); } catch (e) {} }
    paint();
    S.readyPromise().then(paint).catch(function () {});
    D.addEventListener('mdn:auth', paint);
    return true;
  }
  if (!mount()) {
    if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', mount);
    else setTimeout(mount, 0);
  }
})();
