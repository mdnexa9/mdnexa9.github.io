/* MD Nexa arcade — what players do, in one small file.
 *
 * Load it on the arcade index and on every play page. It sends a few named
 * events to the same counter that /assets/track.js already uses, and to the
 * GTM dataLayer when present:
 *
 *   arcade_search   a search was typed        {q_len, results}
 *   arcade_filter   a genre chip was pressed  {cat}
 *   home_play_click the hero Play now / Surprise me button on the home {placement}
 *   play_click      a game card was clicked   {slug, from}
 *   game_open       the play page was opened  {slug}
 *   game_start      the game loaded (iframe or inline page) {slug, ms}
 *   first_game_start the first game this browser ever started {slug, from}
 *                   (from = home | direct; first_game_start users / home users
 *                   is the share of visitors who reached a first game)
 *   game_exit       the player left the game  {slug, seconds, content_group: play length bucket}
 *                   The bucket goes in content_group because Analytics reports
 *                   that field without extra setup. Values: play_under_10,
 *                   play_10_29, play_30_59, play_1_2m, play_2_5m, play_5m_plus.
 *   game_score      a game sent a score       {slug, score}
 *   arcade_install  the install button        {how}
 *   arcade_offline  the connection dropped    {state}
 *
 * No personal data. No query text: only its length and how many games it
 * matched. The counter endpoint is the same worker as track.js builds.
 */
(function () {
  'use strict';
  var W = window, D = document;
  if (W.MDNAnalytics) return;

  function hitUrl() {
    if (W.MDNEXA_HIT_URL) return W.MDNEXA_HIT_URL;
    var meta = D.querySelector('meta[name="mdnexa-hit"]');
    return (meta && meta.getAttribute('content')) || 'https://md-nexa-ndryar-preview.freebuff.site/api/hit';
  }
  function event(name, params) {
    params = params || {};
    try {
      if (W.MDNEXA && typeof W.MDNEXA.track === 'function') W.MDNEXA.track(name, params);
    } catch (e) {}
    try {
      var payload = JSON.stringify({ e: name, p: location.pathname, d: params });
      if (navigator.sendBeacon) {
        navigator.sendBeacon(hitUrl(), new Blob([payload], { type: 'text/plain' }));
      } else {
        fetch(hitUrl(), { method: 'POST', body: payload, keepalive: true, headers: { 'content-type': 'text/plain' } }).catch(function () {});
      }
    } catch (e) {}
  }

  function slugOf() {
    var m = /^(?:\/ar)?\/play\/([a-z0-9][a-z0-9-]*)\/play\/?/.exec(location.pathname);
    return m ? m[1] : '';
  }

  function hookIndex() {
    var q = D.getElementById('q');
    var chips = [].slice.call(D.querySelectorAll('.chip'));
    if (!q && !chips.length) return;
    var timer = null, lastQ = '';
    function results() {
      var n = D.querySelectorAll('.card:not([hidden])').length;
      return n;
    }
    function pushSearch() {
      var v = String(q && q.value || '').trim();
      if (v === lastQ) return;
      lastQ = v;
      event('arcade_search', { q_len: v.length, results: results() });
    }
    if (q) {
      q.addEventListener('input', function () {
        clearTimeout(timer);
        timer = setTimeout(pushSearch, 900);
      });
    }
    chips.forEach(function (c) {
      c.addEventListener('click', function () {
        event('arcade_filter', { cat: String(c.getAttribute('data-cat') || c.getAttribute('data-own') || '') });
      });
    });
    /* Direct play links on the cards: tells us how many opens came from the
       index and which game, so a drop between click and game_start is visible. */
    D.addEventListener('click', function (e) {
      var a = e.target && e.target.closest ? e.target.closest('a[data-play]') : null;
      if (!a) return;
      event('play_click', { slug: String(a.getAttribute('data-play') || ''), from: 'index' });
      try { sessionStorage.setItem('mdn_play_click', '1'); } catch (err) {}
      try { if (W.MDNMetrics && W.MDNMetrics.count) W.MDNMetrics.count('play_click'); } catch (e) {}
    });
    /* The home hero buttons do not open a game right away (Play now scrolls
       to the list, Surprise me picks a game), so they get their own event. */
    D.addEventListener('click', function (e) {
      var t = e.target;
      if (!t || !t.closest) return;
      if (t.closest('.cta .go')) event('home_play_click', { placement: 'hero' });
      else if (t.closest('#random-game')) event('home_play_click', { placement: 'random' });
    });
  }

  /* First game this browser ever starts: one event, never again. */
  function firstGame(slug) {
    try {
      if (localStorage.getItem('mdn_first_game_done')) return;
      localStorage.setItem('mdn_first_game_done', '1');
      var from = 'direct';
      try { if (sessionStorage.getItem('mdn_play_click')) from = 'home'; } catch (e) {}
      event('first_game_start', { slug: slug, from: from, content_group: from });
    } catch (e) {}
  }

  var RECENT_KEY = 'mdn:recent:v1';
  function remember(slug) {
    try {
      var list = JSON.parse(localStorage.getItem(RECENT_KEY) || '[]');
      if (!Array.isArray(list)) list = [];
      list = list.filter(function (s) { return typeof s === 'string' && s && s !== slug; });
      list.unshift(slug);
      localStorage.setItem(RECENT_KEY, JSON.stringify(list.slice(0, 12)));
    } catch (e) {}
  }

  function hookPlay() {
    var slug = slugOf();
    if (!slug) return;
    var opened = Date.now(), loadAt = 0, closed = false;
    event('game_open', { slug: slug });
    remember(slug);
    var frame = D.getElementById('frame') || D.querySelector('.pstage iframe');
    var slow = 0, startSent = false;
    function sendStart(ms) {
      if (startSent) return;
      startSent = true;
      event('game_start', { slug: slug, ms: Math.max(0, Math.round(ms)) });
      firstGame(slug);
    }
    /* When the start card is up (arcade-startend.js), game_start waits for
       the Start press, so the event counts players who really began. */
    function reportStart(ms) {
      var G = W.MDNStartEnd;
      if (G && G.gated && !G.started && typeof G.onStart === 'function') {
        G.onStart(function () { sendStart(Date.now() - opened); });
      } else {
        sendStart(ms);
      }
    }
    if (frame) {
      slow = setTimeout(function () {
        if (!loadAt) event('game_slow', { slug: slug, seconds: Math.round((Date.now() - opened) / 1000) });
      }, 15000);
      frame.addEventListener('load', function () {
        if (!loadAt) loadAt = Date.now();
        clearTimeout(slow);
        reportStart(loadAt - opened);
      });
    } else {
      /* Own games draw directly in the play page and have no iframe. Their
         game script has already run when this deferred file runs, so report
         game_start here; waiting for an iframe would drop the event. */
      var ms = Math.max(0, Date.now() - opened);
      try {
        if (W.performance && typeof W.performance.now === 'function') ms = Math.max(0, Math.round(W.performance.now()));
      } catch (e) {}
      reportStart(ms);
    }
    function lengthBucket(s) {
      if (s < 10) return 'play_under_10';
      if (s < 30) return 'play_10_29';
      if (s < 60) return 'play_30_59';
      if (s < 120) return 'play_1_2m';
      if (s < 300) return 'play_2_5m';
      return 'play_5m_plus';
    }
    function bye() {
      if (closed) return;
      closed = true;
      var s = Math.round((Date.now() - opened) / 1000);
      event('game_exit', { slug: slug, seconds: s, content_group: lengthBucket(s) });
    }
    W.addEventListener('pagehide', bye);
    D.addEventListener('visibilitychange', function () {
      if (D.visibilityState === 'hidden') bye();
    });
  }

  function start() { hookIndex(); hookPlay(); }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', start);
  else start();

  W.MDNAnalytics = { event: event };
})();
