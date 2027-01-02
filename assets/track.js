/* MD Nexa — measurement in one file, no dependencies, no network calls that can block a page.
 *
 * What it does, in order:
 *   1. Captures first-touch attribution (utm_*, gclid, fbclid, referrer) in localStorage.
 *   2. Stamps every Gumroad link with utm_* so a click is attributable end to end.
 *   3. Pushes `buy_click` and `outbound_click` into the GTM dataLayer (and to gtag when present).
 *   4. Sends one page hit to the first-party counter.
 *   5. Fires `home_play_click` (Play links from the official home to the arcade),
 *      `return_visit` (coming back on a later day) and `d7_return` (coming back
 *      7+ days after the first visit, once per browser) in the top window.
 *
 * The counter endpoint is resolved in this order:
 *   window.MDNEXA_HIT_URL  ->  <meta name="mdnexa-hit" content="...">  ->  DEFAULT_HIT_URL
 * Point it at your own Worker (see worker/analytics/README.md) by adding the meta tag to a page.
 */
(function () {
  'use strict';

  var W = window, D = document;
  var DEFAULT_HIT_URL = 'https://md-nexa-ndryar-preview.freebuff.site/api/hit';
  var ATTR_KEY = 'mdn_attr';
  var HIT_KEY = 'mdn_hit_sent';
  var UTM_KEYS = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term'];

  // ---------------------------------------------------------------- dataLayer

  var dl = (W.dataLayer = W.dataLayer || []);

  function track(name, params) {
    var payload = { event: name };
    for (var k in params) {
      if (Object.prototype.hasOwnProperty.call(params, k)) payload[k] = params[k];
    }
    dl.push(payload);
    if (typeof W.gtag === 'function') {
      W.gtag('event', name, params);
    }
  }

  // ------------------------------------------------------------ page context

  function hitUrl() {
    if (W.MDNEXA_HIT_URL) return W.MDNEXA_HIT_URL;
    var meta = D.querySelector('meta[name="mdnexa-hit"]');
    return (meta && meta.getAttribute('content')) || DEFAULT_HIT_URL;
  }

  // "store", "product", "arcade", "article" — used as utm_medium and event context.
  function pageKind() {
    var p = location.pathname.replace(/^\/ar\//, '/');
    if (/^\/store\//.test(p)) return 'store';
    if (/^\/products\//.test(p)) return 'product';
    if (/^\/play\//.test(p)) return 'arcade';
    if (/^\/articles\//.test(p)) return 'article';
    if (/^\/(services|en\/services)\//.test(p)) return 'services';
    return 'site';
  }

  function pageSlug() {
    var parts = location.pathname.split('/').filter(Boolean);
    return parts.length ? parts[parts.length - 1] : 'home';
  }

  // --------------------------------------------------------------- attribution

  function read() {
    try {
      return JSON.parse(W.localStorage.getItem(ATTR_KEY) || 'null');
    } catch (e) {
      return null;
    }
  }

  function write(data) {
    try {
      W.localStorage.setItem(ATTR_KEY, JSON.stringify(data));
    } catch (e) {
      /* private mode, quota, cookies off — measurement is not worth breaking a page over */
    }
  }

  function captureAttribution() {
    var now = {};
    var q = location.search.replace(/^\?/, '');
    if (q) {
      var pairs = q.split('&');
      for (var i = 0; i < pairs.length; i++) {
        var kv = pairs[i].split('=');
        var key = decodeURIComponent(kv[0] || '');
        if (UTM_KEYS.indexOf(key) > -1 || key === 'gclid' || key === 'fbclid') {
          now[key] = decodeURIComponent((kv[1] || '').replace(/\+/g, ' '));
        }
      }
    }
    var hasSignal = false;
    for (var k in now) {
      if (Object.prototype.hasOwnProperty.call(now, k)) hasSignal = true;
    }
    var stored = read() || {};
    if (hasSignal) {
      // The current campaign wins for this session; the first one ever seen is kept as `first`.
      var record = {
        first: stored.first || now,
        landing: location.pathname,
        at: Date.now()
      };
      for (var key in now) {
        if (Object.prototype.hasOwnProperty.call(now, key)) record[key] = now[key];
      }
      write(record);
      return record;
    }
    if (stored.at) return stored;
    var docRef = D.referrer || '';
    var external = docRef && docRef.indexOf(location.host) === -1 ? docRef : '';
    var seed = { landing: location.pathname, at: Date.now(), referrer: external };
    write(seed);
    return seed;
  }

  var attr = captureAttribution();

  function attributionParams() {
    var out = {};
    for (var i = 0; i < UTM_KEYS.length; i++) {
      var k = UTM_KEYS[i];
      if (attr && attr[k]) out[k] = attr[k];
    }
    if (attr && attr.referrer) out.referrer = attr.referrer;
    if (attr && attr.landing) out.landing_page = attr.landing;
    return out;
  }

  // ------------------------------------------------------------ link stamping

  // Adds utm_* to a Gumroad href without touching its path (so /l/game-kit/LAUNCH20 keeps working).
  function stamped(href, sku) {
    if (!href || href.indexOf('gumroad.com') === -1) return href;
    try {
      var url = new URL(href, location.href);
      if (url.searchParams.get('utm_source')) return href; // already stamped, leave it alone
      url.searchParams.set('utm_source', (attr && attr.utm_source) || 'mdnexa');
      url.searchParams.set('utm_medium', (attr && attr.utm_medium) || pageKind());
      url.searchParams.set('utm_campaign', (attr && attr.utm_campaign) || sku || 'storefront');
      url.searchParams.set('utm_content', pageSlug());
      return url.toString();
    } catch (e) {
      return href;
    }
  }

  function skuOf(a) {
    if (a.getAttribute('data-sku')) return a.getAttribute('data-sku');
    var m = /gumroad\.com\/l\/([^/?#]+)/.exec(a.getAttribute('href') || '');
    return m ? m[1] : 'storefront';
  }

  function stampAll() {
    var links = D.querySelectorAll('a[href*="gumroad.com"]');
    for (var i = 0; i < links.length; i++) {
      var a = links[i];
      a.setAttribute('href', stamped(a.getAttribute('href'), skuOf(a)));
    }
  }

  // ------------------------------------------------------------------- events

  var OUTBOUND = ['play.google.com', 'itch.io', 'wa.me', 'youtube.com', 'tiktok.com', 'facebook.com'];

  function onClick(e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (!a) return;
    var href = a.getAttribute('href') || '';

    // Play links that leave the official home page for the arcade.
    if (/^\/(ar\/)?$/.test(location.pathname) && /^\/(ar\/)?play\//.test(href)) {
      track('home_play_click', { placement: 'site_home', link_url: href, page_path: location.pathname });
      return;
    }

    if (href.indexOf('gumroad.com') > -1) {
      var sku = skuOf(a);
      var price = a.getAttribute('data-price') || '';
      var section = a.closest('section[id],div[id]');
      var params = {
        sku: sku,
        product: a.getAttribute('data-product') || sku,
        price: price,
        currency: 'USD',
        placement: section ? section.id : 'unknown',
        page_path: location.pathname
      };
      var extra = attributionParams();
      for (var k in extra) {
        if (Object.prototype.hasOwnProperty.call(extra, k)) params[k] = extra[k];
      }
      track('buy_click', params);
      beacon({ p: location.pathname, e: 'buy_click', sku: sku, price: price });
      return;
    }

    for (var i = 0; i < OUTBOUND.length; i++) {
      if (href.indexOf(OUTBOUND[i]) > -1) {
        track('outbound_click', {
          link_domain: OUTBOUND[i],
          link_url: href,
          page_path: location.pathname
        });
        return;
      }
    }

    // A quote request that actually leaves the page (mailto / WhatsApp) is a lead, not a visit.
    if (/^mailto:|wa\.me/.test(href)) {
      track('quote_request', {
        channel: /^mailto:/.test(href) ? 'email' : 'whatsapp',
        page_path: location.pathname
      });
    }
  }

  // ------------------------------------------------------------------ counter

  function beacon(payload) {
    try {
      var url = hitUrl();
      var body = JSON.stringify(payload);
      if (W.navigator.sendBeacon) {
        W.navigator.sendBeacon(url, new Blob([body], { type: 'text/plain' }));
      } else {
        fetch(url, { method: 'POST', body: body, keepalive: true, headers: { 'content-type': 'text/plain' } })
          .catch(function () {});
      }
    } catch (e) {
      /* the counter is a convenience, never a dependency */
    }
  }

  function inFrame() {
    try {
      return W.top !== W.self; // a game stage counts once, on the page that embeds it
    } catch (e) {
      return true; // cross-origin parent: that page did the counting
    }
  }

  function pageHit() {
    if (W[HIT_KEY]) return; // one hit per page load, however many copies ask for it
    W[HIT_KEY] = 1;
    if (inFrame()) return;
    beacon({ p: location.pathname, r: D.referrer || '' });
  }

  // --------------------------------------------------- return visits (D7)
  // First visit is remembered per browser. A later day fires return_visit
  // once that day; 7+ days after the first visit fires d7_return once ever.
  // content_group carries the day bucket (Analytics shows it with no setup).
  function returnVisit() {
    if (inFrame()) return;
    try {
      if (!/^https?:$/.test(location.protocol)) return;
      var now = Date.now();
      var first = +(W.localStorage.getItem('mdn_first_seen') || 0);
      if (!first) {
        W.localStorage.setItem('mdn_first_seen', String(now));
        return;
      }
      var days = Math.floor((now - first) / 86400000);
      if (days < 1) return;
      var bucket = days >= 31 ? 'd31_plus' : days >= 15 ? 'd15_30' : days >= 7 ? 'd7_14' : days >= 2 ? 'd2_6' : 'd1';
      var today = new Date().toISOString().slice(0, 10);
      if (W.localStorage.getItem('mdn_return_day') !== today) {
        W.localStorage.setItem('mdn_return_day', today);
        track('return_visit', { content_group: bucket, days_since_first: days, page_path: location.pathname });
      }
      if (days >= 7 && W.localStorage.getItem('mdn_d7_sent') !== '1') {
        W.localStorage.setItem('mdn_d7_sent', '1');
        track('d7_return', { content_group: bucket, days_since_first: days, page_path: location.pathname });
      }
    } catch (e) {}
  }

  // -------------------------------------------------------------------- start

  function start() {
    stampAll();
    pageHit();
    returnVisit();
    D.addEventListener('click', onClick, true);
  }

  if (D.readyState === 'loading') {
    D.addEventListener('DOMContentLoaded', start);
  } else {
    start();
  }

  W.MDNEXA = {
    track: track,
    attribution: function () {
      return attributionParams();
    },
    stampAll: stampAll
  };
})();
