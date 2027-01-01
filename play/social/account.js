/* MD Nexa Arena — mounts the Arena account panel on /play/me/ and
 * /ar/play/me/ as the single account page: one Arena top bar, one identity
 * card, then the device-only extras (local points, badges, quests, best
 * scores) that profile.js builds in the same visual language. The old local
 * identity blocks are not built any more. When the social layer is disabled
 * this file does nothing and the page keeps only those local extras. */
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
    box.innerHTML = S.topBar('') +
      '<div id="mdn-account-mount"></div>' +
      '<div class="ar-me-next"><h2 class="ar-h2">' + S.esc(S.t('المزيد على هذا الجهاز', 'More on this device')) + '</h2>' +
      '<p class="ar-muted">' + S.esc(S.t('المفضلة وأفضل النتائج والأوسمة والمهام المحفوظة في هذا المتصفح.', 'Favourites, best scores, badges and quests saved in this browser.')) + '</p></div>';
    main.parentNode.insertBefore(box, main);
    var mount = box.querySelector('#mdn-account-mount');
    function paint() {
      try {
        S.renderAccountPanel(mount);
        if (S.paintTopAuth) S.paintTopAuth();
      } catch (e) {}
    }
    paint();
    S.readyPromise().then(paint).catch(function () {});
    D.addEventListener('mdn:auth', paint);
    D.addEventListener('mdn:me', paint);
    D.documentElement.classList.add('ar-unified');
    try { D.title = S.t('حسابي — MD Nexa Arena', 'My account — MD Nexa Arena'); } catch (e) {}
    if (S.foot && !D.getElementById('ar-me-foot')) {
      var ft = D.createElement('div');
      ft.id = 'ar-me-foot';
      ft.className = 'ar-me-foot';
      ft.innerHTML = S.foot();
      main.parentNode.insertBefore(ft, main.nextSibling);
    }
    return true;
  }
  if (!mount()) {
    if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', mount);
    else setTimeout(mount, 0);
  }
})();
