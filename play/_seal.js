/* Keeps players on mdnexa.online.
 *
 * Some games ship a menu with the upstream studio's Discord / GitHub / Steam
 * links. Our licences let us change the code, so this file neutralises every
 * link that leaves the site: icon-only buttons are removed, text links stop
 * working, and the promo boxes of the upstream shop are hidden.
 * Loaded by tools/seal_outbound.py into each hosted game entry page.
 */
(function () {
  'use strict';

  var KEEP = /(^|\.)mdnexa\.online$/i;
  var PROMO = [
    '.socialLinks', '.social-links', '.socialLink', '.social',
    '.discordLink', '.githubLink', '.redditLink', '.twitterLink', '.mastodonLink',
    '.steamLink', '.steamLinkButton', '.steamLinkSocial', '.steamLogo', '.thirdpartyLogo',
    '.shapez2', '.puzzlez', '.itchLink', '.patreonLink', '.kofiLink', '.storeLink',
    '#socialLinks', '#steamLink', '#steam'
  ];

  var css = document.createElement('style');
  css.textContent =
    PROMO.join(',') + '{display:none !important}' +
    'a[href^="https://discord"],a[href^="https://www.discord"],' +
    'a[href^="https://github.com"],a[href^="https://www.reddit"],' +
    'a[href^="https://twitter"],a[href^="https://x.com"],' +
    'a[href^="https://store.steampowered"],a[href^="https://steamcommunity"],' +
    'a[href^="https://tobspr"],a[href^="https://www.youtube"],' +
    'a[href^="https://www.facebook"],a[href^="https://www.instagram"],' +
    'a[href^="https://t.me/"],a[href^="https://ko-fi"],a[href^="https://patreon"],' +
    'a[href^="https://buymeacoffee"],a[href^="https://itch.io"],a[href^="https://www.itch.io"]' +
    '{display:none !important}';
  (document.head || document.documentElement).appendChild(css);

  function leaves(href) {
    if (!href) return false;
    if (href.charAt(0) === '#' || href.indexOf('javascript:') === 0) return false;
    if (href.charAt(0) === '/' && href.charAt(1) !== '/') return false;
    try {
      var u = new URL(href, location.href);
      return !(u.host === location.host || KEEP.test(u.hostname));
    } catch (e) {
      return false;
    }
  }

  function seal() {
    var links = document.querySelectorAll('a[href]');
    for (var i = 0; i < links.length; i++) {
      var a = links[i];
      if (!leaves(a.getAttribute('href'))) continue;
      var text = (a.textContent || '').replace(/[\s\u00a0]+/g, '');
      var empty = text.length === 0;
      a.removeAttribute('target');
      a.setAttribute('rel', 'nofollow noopener');
      if (empty) {
        a.parentNode && a.parentNode.removeChild(a);
      } else {
        a.setAttribute('href', '#');
        a.style.cursor = 'default';
      }
    }
  }

  var open = window.open;
  window.open = function (url, name, features) {
    if (url && leaves(String(url))) {
      seal();
      return null;
    }
    return open.call(window, url, name, features);
  };

  seal();
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', seal);
  }
  try {
    new MutationObserver(seal).observe(document.documentElement, { childList: true, subtree: true });
  } catch (e) { /* older engines: the load pass is enough */ }
  window.addEventListener('load', seal);
})();
