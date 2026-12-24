/* MD Nexa arcade — install and offline support (PWA).
 *
 * Load this file on any arcade page. It does four small things:
 *   1. Registers /sw.js, so the arcade opens fast and works offline after the
 *      first visit.
 *   2. Shows a button [data-install-arcade] when the browser says the arcade
 *      can be installed (Chrome, Edge, Android). It stays hidden otherwise.
 *   3. Tells the visitor, in one small line, when the connection drops, and
 *      offers a refresh when a new version is ready.
 *   4. Reports install and offline events to the arcade measurement. An
 *      offline event is sent at most once every 30 minutes.
 *
 * No dependency. Safe on pages that do not have a service worker (http, old
 * browsers): everything is wrapped and does nothing in that case.
 */
(function () {
  'use strict';
  if (window.MDNPWA) return;
  var W = window, D = document;

  function say(name, params) {
    try {
      if (W.MDNEXA && typeof W.MDNEXA.track === 'function') W.MDNEXA.track(name, params || {});
    } catch (e) {}
  }
  function metric(name) {
    try { if (W.MDNMetrics && typeof W.MDNMetrics.count === 'function') W.MDNMetrics.count(name); } catch (e) {}
  }
  function isAr() {
    return (D.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0;
  }
  var T = {
    install: { en: 'Install arcade', ar: 'ثبّت الأركيد' },
    offline: { en: 'You are offline — saved games still work.', ar: 'أنت دون اتصال — الألعاب المحفوظة تعمل.' },
    update: { en: 'A new version is ready.', ar: 'نسخة جديدة جاهزة.' },
    refresh: { en: 'Refresh', ar: 'تحديث' }
  };
  function t(key) { return isAr() ? T[key].ar : T[key].en; }

  /* ------------------------------------------------------------ toast line */
  var toastEl = null, toastTimer = null;
  function toast(text, buttonText, onClick, ms) {
    if (!D.body) return;
    if (!toastEl) {
      toastEl = D.createElement('div');
      toastEl.setAttribute('role', 'status');
      toastEl.setAttribute('aria-live', 'polite');
      toastEl.style.cssText = 'position:fixed;top:calc(10px + env(safe-area-inset-top));left:50%;transform:translateX(-50%);' +
        'z-index:2147483600;display:flex;align-items:center;gap:9px;max-width:calc(100vw - 24px);' +
        'padding:8px 14px;border-radius:999px;border:1px solid rgba(255,255,255,.18);background:rgba(8,7,20,.92);' +
        'color:#eef1f9;font:600 12.5px/1.35 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;' +
        'box-shadow:0 12px 30px -12px #000;text-align:center';
      D.body.appendChild(toastEl);
    }
    clearTimeout(toastTimer);
    toastEl.innerHTML = '';
    toastEl.appendChild(D.createTextNode(text));
    if (buttonText && onClick) {
      var b = D.createElement('button');
      b.type = 'button';
      b.textContent = buttonText;
      b.style.cssText = 'font:inherit;font-weight:700;border:0;border-radius:999px;padding:5px 12px;cursor:pointer;' +
        'background:linear-gradient(96deg,#4ed5ff,#7b8cf8 55%,#9e6df7);color:#071021;white-space:nowrap';
      b.addEventListener('click', function () { hideToast(); onClick(); });
      toastEl.appendChild(b);
    }
    toastEl.style.display = 'flex';
    if (ms) toastTimer = setTimeout(hideToast, ms);
  }
  function hideToast() {
    clearTimeout(toastTimer);
    if (toastEl) toastEl.style.display = 'none';
  }

  /* ---------------------------------------------------------------- install */
  var deferred = null;
  function installButtons() {
    return [].slice.call(D.querySelectorAll('[data-install-arcade]'));
  }
  function paintInstall() {
    installButtons().forEach(function (b) {
      if (deferred) {
        b.hidden = false;
        b.removeAttribute('aria-hidden');
        if (!b.getAttribute('data-label')) {
          b.setAttribute('data-label', '1');
          b.textContent = t('install');
        }
      } else {
        b.hidden = true;
      }
    });
  }
  W.addEventListener('beforeinstallprompt', function (e) {
    e.preventDefault();
    deferred = e;
    paintInstall();
  });
  W.addEventListener('appinstalled', function () {
    deferred = null;
    paintInstall();
    say('arcade_install', { how: 'prompt' });
    metric('install_done');
  });
  D.addEventListener('click', function (e) {
    var b = e.target && e.target.closest ? e.target.closest('[data-install-arcade]') : null;
    if (!b || !deferred) return;
    e.preventDefault();
    var p = deferred;
    deferred = null;
    paintInstall();
    say('arcade_install', { how: 'button' });
    metric('install_click');
    try {
      p.prompt();
      if (p.userChoice && p.userChoice.then) p.userChoice.then(function (c) {
        if (c && c.outcome === 'accepted') { say('arcade_install', { how: 'accepted' }); metric('install_done'); }
      });
    } catch (err) {}
  });

  /* ------------------------------------------------------------ service worker */
  function register() {
    if (!('serviceWorker' in navigator)) return;
    var secure = location.protocol === 'https:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1';
    if (!secure) return;
    navigator.serviceWorker.register('/sw.js', { scope: '/' }).then(function (reg) {
      if (!navigator.serviceWorker.controller) return;
      function offer(worker) {
        if (!worker) return;
        toast(t('update'), t('refresh'), function () {
          var once = false;
          navigator.serviceWorker.addEventListener('controllerchange', function () {
            if (once) return;
            once = true;
            location.reload();
          });
          worker.postMessage({ type: 'SKIP_WAITING' });
        }, 0);
      }
      if (reg.waiting) offer(reg.waiting);
      reg.addEventListener('updatefound', function () {
        var nw = reg.installing;
        if (!nw) return;
        nw.addEventListener('statechange', function () {
          if (nw.state === 'installed' && navigator.serviceWorker.controller) offer(nw);
        });
      });
    }).catch(function () {});
  }

  /* --------------------------------------------------------------- offline */
  var OFFLINE_EVENT_GAP = 30 * 60 * 1000;
  var offlineEventAt = 0;
  /* One offline event per 30 minutes across tabs. A sleep/wake cycle or a
     flaky link can fire the browser event many times; the toast still shows
     on every drop, but the count stays one. The first paint is only a toast:
     it does not send an event. */
  function trackOffline() {
    var now = Date.now();
    var last = offlineEventAt;
    try { last = Math.max(last, Number(W.localStorage.getItem('mdn:offline:at')) || 0); } catch (e) {}
    if (last && now - last < OFFLINE_EVENT_GAP) return;
    offlineEventAt = now;
    try { W.localStorage.setItem('mdn:offline:at', String(now)); } catch (e) {}
    say('arcade_offline', { state: 'off' });
  }
  function netPaint(offline, initial) {
    var ar = isAr();
    if (offline) {
      toast(t('offline'), null, null, 5200);
      if (!initial) trackOffline();
    } else {
      hideToast();
    }
    try { D.documentElement.setAttribute('data-net', offline ? 'off' : 'on'); } catch (e) {}
  }
  W.addEventListener('offline', function () { netPaint(true, false); });
  W.addEventListener('online', function () { netPaint(false, false); });

  function start() {
    register();
    paintInstall();
    if (navigator.onLine === false) netPaint(true, true);
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', start);
  else start();

  W.MDNPWA = {
    installable: function () { return !!deferred; },
    install: function () {
      if (!deferred) return;
      var b = installButtons()[0];
      if (b) b.click();
    },
    register: register
  };
})();
