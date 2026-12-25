/* MD Nexa arcade service worker.
 *
 * Goal: the arcade opens fast and keeps working without a connection.
 *
 *   - The shell (arcade pages, shared scripts, icons) is saved on install.
 *   - Pages use "network first": the visitor gets the newest copy, and the
 *     saved copy is the fallback when the network is slow or gone.
 *   - Static files (covers, /assets, game folders, shared scripts) use
 *     "stale while revalidate": saved copy now, fresh copy in the background.
 *   - A game folder is cached the first time it is played, so the game opens
 *     offline after that.
 *
 * Bump VERSION when the caching rules change. The page can ask this worker to
 * take over with {type:'SKIP_WAITING'}.
 */
'use strict';

var VERSION = 'mdn-arcade-2026-12-25a';
var SHELL = 'mdn-shell-' + VERSION;
var RUNTIME = 'mdn-runtime-' + VERSION;
var OFFLINE_URL = '/offline/';
var RUNTIME_MAX = 420;

var CORE = [
  '/offline/',
  '/play/',
  '/ar/play/',
  '/assets/arcade-theme.css',
  '/assets/track.js',
  '/assets/logo-badge.svg',
  '/site.webmanifest',
  '/play/api.js',
  '/play/points.js',
  '/play/ratings.js',
  '/play/player.js',
  '/play/share-score.js',
  '/play/hosted-auto.js',
  '/play/reviews.js',
  '/play/arcade-home.js',
  '/play/play-shell.js',
  '/play/arcade-pwa.js',
  '/play/arcade-events.js',
  '/play/arcade-quests.js',
  '/play/arcade-plus.js',
  '/play/arcade-game-hooks.js',
  '/assets/arcade-plus.css',
  '/play/bridge.js',
  '/play/games.json',
  '/play/daily/',
  '/ar/play/daily/',
  '/play/me/',
  '/ar/play/me/',
  /* The six featured games open fast and work offline after the first visit. */
  '/play/echo-blocks/play/', '/play/echo-blocks/game/index.html',
  '/play/echo-cosmos/play/', '/play/echo-cosmos/game/index.html',
  '/play/md-darkflow/play/', '/play/md-darkflow/game/index.html',
  '/play/bolt-master/play/', '/play/bolt-master/game/index.html',
  '/play/one-shot/play/', '/play/one-shot/game/index.html',
  '/play/loop/play/', '/play/loop/game/index.html'
];

function isStatic(url) {
  var p = url.pathname;
  if (/^\/assets\//.test(p)) return true;
  if (/^\/play\/covers\//.test(p)) return true;
  if (/^\/play\/[^/]+\/game\//.test(p)) return true;
  if (/^\/play\/[^/]+\.js$/.test(p)) return true;
  if (p === '/site.webmanifest' || p === '/favicon.ico') return true;
  if (/\/manifest\.webmanifest$/.test(p)) return true;
  return false;
}

function isDocument(request) {
  return request.mode === 'navigate' || request.destination === 'document';
}

function cachePut(cacheName, request, response) {
  if (!response || !response.ok || response.type !== 'basic') return Promise.resolve();
  return caches.open(cacheName).then(function (cache) {
    return cache.put(request, response).then(function () {
      if (cacheName !== RUNTIME) return;
      return cache.keys().then(function (keys) {
        if (keys.length <= RUNTIME_MAX) return;
        var extra = keys.slice(0, keys.length - RUNTIME_MAX + 20);
        return Promise.all(extra.map(function (k) { return cache.delete(k); }));
      });
    });
  }).catch(function () {});
}

self.addEventListener('install', function (event) {
  event.waitUntil(
    caches.open(SHELL).then(function (cache) {
      return Promise.all(CORE.map(function (url) {
        return cache.add(new Request(url, { cache: 'reload' })).catch(function () {});
      }));
    })
  );
});

self.addEventListener('activate', function (event) {
  event.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.map(function (key) {
        if (key.indexOf('mdn-') !== 0) return null;
        if (key === SHELL || key === RUNTIME) return null;
        return caches.delete(key);
      }));
    }).then(function () { return self.clients.claim(); })
  );
});

self.addEventListener('message', function (event) {
  var data = event.data || {};
  if (data.type === 'SKIP_WAITING') self.skipWaiting();
});

self.addEventListener('fetch', function (event) {
  var request = event.request;
  if (request.method !== 'GET') return;

  var url;
  try { url = new URL(request.url); } catch (e) { return; }
  if (url.origin !== self.location.origin) return;
  if (/^\/api\//.test(url.pathname)) return;

  // Pages: newest copy first, saved copy as the fallback, offline page last.
  if (isDocument(request)) {
    event.respondWith(
      fetch(request).then(function (res) {
        cachePut(RUNTIME, request, res.clone());
        return res;
      }).catch(function () {
        return caches.match(request).then(function (hit) {
          return hit || caches.match(request, { ignoreSearch: true });
        }).then(function (hit) {
          return hit || caches.match(OFFLINE_URL) || caches.match('/offline/index.html');
        }).then(function (hit) {
          return hit || new Response('Offline', { status: 503, headers: { 'content-type': 'text/plain' } });
        });
      })
    );
    return;
  }

  // Shared arcade scripts: newest copy first, so a fix lands on the next
  // load instead of one visit later; saved copy when the network is gone.
  if (/^\/play\/[^/]+\.js$/.test(url.pathname)) {
    event.respondWith(
      fetch(request).then(function (res) {
        cachePut(SHELL, request, res.clone());
        return res;
      }).catch(function () {
        return caches.match(request).then(function (hit) { return hit || caches.match('/offline/'); });
      })
    );
    return;
  }

  // Static files: saved copy now, fresh copy in the background.
  if (isStatic(url)) {
    event.respondWith(
      caches.match(request).then(function (cached) {
        var net = fetch(request).then(function (res) {
          cachePut(RUNTIME, request, res.clone());
          return res;
        }).catch(function () { return cached; });
        return cached || net;
      })
    );
  }
});
