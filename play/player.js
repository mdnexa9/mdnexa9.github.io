/* MD Nexa play-page player: one remembered display name, the weekly board, an
 * exit button for fullscreen, and a way to post a run from a game that never ends.
 *
 * Loaded after /play/ratings.js on every game page. It does not replace the
 * ratings client; it wraps MDN.postScore so the first post asks for a name and
 * every later post reuses the one saved in localStorage next to the anonymous
 * device id the boards already use. Names are unique: the API refuses a name
 * another device has claimed and offers a free alternative. No account, no
 * e-mail, no password.
 */
(function () {
  'use strict';
  var MDN = window.MDN;
  if (!MDN || !MDN.postScore) return;
  if (MDN.__player) return;
  MDN.__player = true;

  var KEY = 'mdn:name';
  var AUTO_KEY = 'mdn:name:auto';
  var CSS = [
    '.mdn-modal{position:fixed;inset:0;z-index:9999;background:rgba(4,5,11,.78);backdrop-filter:blur(6px);display:flex;align-items:center;justify-content:center;padding:20px}',
    '.mdn-modal-card{width:min(100%,410px);background:#0b0f1c;border:1px solid #26304a;border-radius:18px;padding:22px 22px 18px;box-shadow:0 30px 80px -30px #000;color:#eef1f9;font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}',
    '.mdn-modal-card h2{margin:0 0 6px;font-size:19px;letter-spacing:-.01em}',
    '.mdn-modal-card p{margin:0 0 14px;color:#98a3bf;font-size:13.5px}',
    '.mdn-modal-card input{width:100%;background:#070a14;border:1px solid #26304a;color:#eef1f9;border-radius:11px;padding:11px 13px;font:inherit;font-size:15px}',
    '.mdn-modal-card input:focus{outline:none;border-color:#4d5f8c}',
    '.mdn-modal-card input.bad{border-color:#a3443a}',
    '.mdn-msg{margin:10px 0 0;font-size:12.8px;line-height:1.5;color:#ffb3a7;min-height:0}',
    '.mdn-msg.ok{color:#8ef0c0}',
    '.mdn-msg button{font:inherit;font-size:12.8px;font-weight:700;color:#08101f;background:linear-gradient(96deg,#4ed5ff,#7b8cf8 55%,#9e6df7);border:0;border-radius:999px;padding:4px 11px;margin-inline-start:6px;cursor:pointer}',
    '.mdn-modal-row{display:flex;gap:9px;margin:14px 0 0}',
    '.mdn-modal-row button{font:inherit;font-size:13.5px;font-weight:650;border-radius:999px;padding:9px 16px;cursor:pointer;border:0}',
    '.mdn-modal-row .pri{background:linear-gradient(96deg,#4ed5ff,#7b8cf8 55%,#9e6df7);color:#08101f}',
    '.mdn-modal-row .pri[disabled]{opacity:.6;cursor:default}',
    '.mdn-modal-row .gho{background:transparent;border:1px solid #2b3450;color:#c3cde4}',
    '.mdn-who{display:inline-flex;align-items:center;gap:7px;font-size:12.5px;color:#8b96b4;margin-inline-end:8px;min-width:0}',
    '.mdn-who b{color:#eef1f9;font-weight:650;max-width:9ch;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}',
    '.mdn-who button{background:none;border:0;color:#9fb0ff;font:inherit;font-size:12.5px;cursor:pointer;padding:0;text-decoration:underline;text-decoration-color:#33405e;white-space:nowrap}',
    '.mdn-fs-exit{position:fixed;top:calc(6px + env(safe-area-inset-top));left:50%;transform:translateX(-50%);z-index:2147483000;min-width:38px;height:30px;padding:0 10px;border-radius:999px;border:1px solid rgba(255,255,255,.2);background:rgba(6,5,17,.55);color:#fff;font:700 14px/1 system-ui,sans-serif;display:grid;place-items:center;cursor:pointer;box-shadow:0 6px 18px rgba(0,0,0,.35);opacity:.55;touch-action:manipulation;transition:opacity .15s,background .15s}',
    '.mdn-fs-exit:hover,.mdn-fs-exit:focus-visible,.mdn-fs-exit:active{opacity:1;background:rgba(158,109,247,.85)}',
    '.mdn-pad-btn{position:fixed;bottom:calc(14px + env(safe-area-inset-bottom));inset-inline-start:12px;z-index:2147482000;width:46px;height:46px;border-radius:15px;border:1px solid rgba(255,255,255,.22);background:rgba(6,5,17,.82);color:#eef1f9;font:700 17px/1 system-ui,sans-serif;display:grid;place-items:center;cursor:pointer;box-shadow:0 8px 22px rgba(0,0,0,.4);touch-action:manipulation}',
    '.mdn-pad{position:fixed;bottom:calc(14px + env(safe-area-inset-bottom));inset-inline-start:12px;z-index:2147482001;display:grid;grid-template-columns:repeat(3,44px) 54px;grid-template-rows:repeat(3,44px);gap:6px;padding:8px;border-radius:18px;background:rgba(6,5,17,.86);border:1px solid rgba(255,255,255,.16);touch-action:none}',
    '.mdn-pad[hidden]{display:none}',
    '.mdn-pad b{display:grid;place-items:center;border-radius:11px;background:rgba(255,255,255,.12);color:#fff;font:700 16px/1 system-ui,sans-serif;user-select:none;-webkit-user-select:none}',
    '.mdn-pad b.on{background:rgba(120,210,255,.85);color:#06121f}',
    '.mdn-pad .gap{background:none}',
    '@media(max-width:560px){.mdn-who{font-size:11.5px;gap:5px;margin-inline-end:4px}.mdn-post{padding:5px 9px!important;font-size:11.5px!important}}',
    '.pfsx{display:none!important}'
  ].join('\n');

  function ls(k, v) {
    try {
      if (v === undefined) return localStorage.getItem(k);
      localStorage.setItem(k, v);
    } catch (e) {}
    return null;
  }
  function clean(v) {
    return String(v == null ? '' : v).replace(/[<>&"'`\\]/g, '').replace(/\s+/g, ' ').trim().slice(0, 14);
  }
  function usable(v) {
    v = clean(v);
    return v && !/^(player|walker|guest|you|me|tester)$/i.test(v) ? v : '';
  }
  function current() { return clean(ls(KEY) || ''); }
  function suggest() { return 'Player ' + String(MDN.voter() || 'X').slice(-3).toUpperCase(); }
  function style() {
    if (document.getElementById('mdn-player-css')) return;
    var st = document.createElement('style');
    st.id = 'mdn-player-css'; st.textContent = CSS;
    (document.head || document.documentElement).appendChild(st);
  }

  // The API base is a string in ratings.js (MDN.api), so ask directly: the
  // status code and the body both matter here (409 = the name is taken).
  function req(path, body) {
    var base = typeof MDN.api === 'string' ? MDN.api : '';
    if (!base) return Promise.resolve({ status: 0, json: null });
    var ctrl = typeof AbortController === 'function' ? new AbortController() : null;
    var timer = ctrl && setTimeout(function () { ctrl.abort(); }, 7000);
    var init = { method: body ? 'POST' : 'GET', headers: { 'content-type': 'application/json' } };
    if (ctrl) init.signal = ctrl.signal;
    if (body) init.body = JSON.stringify(body);
    return fetch(base + path, init).then(function (r) {
      if (timer) clearTimeout(timer);
      return r.json().catch(function () { return null; }).then(function (j) {
        return { status: r.status, json: j };
      });
    }).catch(function () {
      if (timer) clearTimeout(timer);
      return { status: 0, json: null };
    });
  }

  // Ask the API to claim a name. Resolves to {ok, name} or {ok:false, taken, suggestion}.
  function claim(name) {
    return req('/api/name', { voter: MDN.voter(), name: clean(name) }).then(function (r) {
      var j = r.json || {};
      if (r.status === 409) return { ok: false, taken: true, suggestion: clean(j.suggestion || ''), name: clean(name) };
      if (r.status >= 200 && r.status < 300 && j.ok !== false) return { ok: true, name: clean(j.name || name) };
      if (r.status === 0) return { ok: true, name: clean(name), offline: true };
      return { ok: false, taken: false, suggestion: '', name: clean(name), error: String(j.error || ('HTTP ' + r.status)).slice(0, 80) };
    });
  }

  function emit(v) {
    try { document.dispatchEvent(new CustomEvent('mdn:name', { detail: { name: v || current() } })); } catch (e) {}
  }
  function isAuto(v) {
    var flag = '';
    try { flag = ls(AUTO_KEY) || ''; } catch (e) {}
    if (flag === '1') return true;
    if (flag === '0') return false;
    return /^Player [A-Z0-9]{2,4}$/.test(v || '');
  }
  function save(v, auto) {
    v = clean(v);
    if (!v) return '';
    ls(KEY, v);
    ls(AUTO_KEY, auto ? '1' : '0');
    emit(v);
    return v;
  }
  // The server accepted or returned this name (first score or review). Mark it
  // as real so it can sync, and tell every widget on the page.
  function confirmName(v) {
    v = usable(v);
    if (!v) return '';
    if (current() === v && !isAuto(v)) return v;
    return save(v, false);
  }

  var box = null;
  function ask(done) {
    if (box) return;
    style();
    var isAr = (document.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0;
    var L = isAr ? {
      label: 'اختر اسمك في لوحة الصدارة',
      title: 'اختر اسمًا للوحة الصدارة',
      hint: 'الأسماء فريدة: أول جهاز يحجز اسمًا يحتفظ به. يظهر بجانب نتائجك ويُحفظ على هذا الجهاز — بلا حساب ولا بريد إلكتروني.',
      input: 'اسم العرض، حتى 14 حرفًا',
      save: 'احفظ الاسم',
      later: 'ليس الآن',
      empty: 'اكتب اسمًا أولًا.',
      checking: 'جارٍ التحقق…',
      fail: 'تعذّر حفظ الاسم الآن. تحقق من اتصالك وحاول مرة أخرى.',
      taken: 'هذا الاسم محجوز للاعب آخر.',
      takenTry: 'هذا الاسم محجوز للاعب آخر. جرّب <b>{n}</b>.',
      use: 'استخدمه'
    } : {
      label: 'Choose your leaderboard name',
      title: 'Pick a name for the board',
      hint: 'Names are unique: the first device to take one keeps it. Shown next to your scores, remembered on this device — no account, no e-mail.',
      input: 'Display name, up to 14 characters',
      save: 'Save name',
      later: 'Not now',
      empty: 'Type a name first.',
      checking: 'Checking…',
      fail: 'Could not save the name right now. Check your connection and try again.',
      taken: 'That name is taken by another player.',
      takenTry: 'That name is taken by another player. Try <b>{n}</b>.',
      use: 'Use it'
    };
    var wrap = document.createElement('div');
    wrap.className = 'mdn-modal';
    wrap.setAttribute('role', 'dialog');
    wrap.setAttribute('aria-modal', 'true');
    wrap.setAttribute('aria-label', L.label);
    wrap.innerHTML = '<div class="mdn-modal-card"' + (isAr ? ' dir="rtl" style="text-align:right"' : '') + '><h2>' + L.title + '</h2>' +
      '<p>' + L.hint + '</p>' +
      '<input type="text" maxlength="14" autocomplete="off" spellcheck="false" aria-label="' + L.input + '">' +
      '<p class="mdn-msg"></p>' +
      '<div class="mdn-modal-row"><button type="button" class="pri">' + L.save + '</button>' +
      '<button type="button" class="gho">' + L.later + '</button></div></div>';
    (document.body || document.documentElement).appendChild(wrap);
    box = wrap;
    var input = wrap.querySelector('input');
    var msg = wrap.querySelector('.mdn-msg');
    var pri = wrap.querySelector('.pri');
    input.value = current() || suggest();
    setTimeout(function () { try { input.focus(); input.select(); } catch (e) {} }, 40);

    function close(v) {
      if (box && box.parentNode) box.parentNode.removeChild(box);
      box = null;
      done(v || '');
    }
    function note(html, ok) {
      msg.className = 'mdn-msg' + (ok ? ' ok' : '');
      msg.innerHTML = html;
    }
    function skip() {
      var cur = current();
      if (cur) return cur;
      return save(suggest(), true);
    }
    function submit() {
      var v = clean(input.value);
      if (!v) { note(L.empty); input.focus(); return; }
      pri.disabled = true;
      note(L.checking, true);
      claim(v).then(function (r) {
        pri.disabled = false;
        if (r.ok) { close(save(r.name, false)); return; }
        input.classList.add('bad');
        if (!r.taken) {
          note(L.fail);
          input.focus();
          return;
        }
        var alt = clean(r.suggestion);
        note((alt ? L.takenTry.replace('{n}', alt) : L.taken) +
          (alt ? '<button type="button" class="mdn-use">' + L.use + '</button>' : ''));
        var use = msg.querySelector('.mdn-use');
        if (use) use.addEventListener('click', function () {
          input.value = alt;
          input.classList.remove('bad');
          submit();
        });
        input.focus();
      });
    }
    pri.addEventListener('click', submit);
    wrap.querySelector('.gho').addEventListener('click', function () { close(skip()); });
    wrap.addEventListener('click', function (e) { if (e.target === wrap) close(skip()); });
    input.addEventListener('input', function () { input.classList.remove('bad'); note(''); });
    input.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') { e.preventDefault(); submit(); }
      if (e.key === 'Escape') close(skip());
    });
  }
  function ensure() {
    var cur = current();
    if (cur) return Promise.resolve(cur);
    return new Promise(function (resolve) {
      ask(function (v) { resolve(usable(v) || ''); });
    });
  }

  // Wrap the poster: name first, then the score. A name claimed by another
  // device sends the player back to the box with a free alternative.
  var post = MDN.postScore;
  MDN.postScore = function (slug, score, nameIn) {
    var given = usable(nameIn);
    return ensure().then(function (who) {
      var name = usable(who) || given;
      if (!name) name = autoName();
      if (!name) throw new Error('no name');
      return post.call(MDN, slug, score, name).then(function (res) {
        if (res && res.name) {
          var fresh = usable(res.name);
          // Offline posts wait in the queue, so the name stays a local default
          // until the queued score really reaches the server.
          if (fresh && current() === name) save(fresh, res.shared === false ? isAuto(name) : false);
        }
        return res;
      }).catch(function (err) {
        if (!/taken|409/i.test(String((err && err.message) || ''))) throw err;
        ls(KEY, '');
        return new Promise(function (resolve, reject) {
          ask(function (v) {
            var alt = usable(v);
            if (!alt) return reject(err);
            post.call(MDN, slug, score, alt).then(resolve, reject);
          });
        });
      });
    });
  };

  // The shared weekly board, when this build of ratings.js does not carry it.
  if (!MDN.getWeek) {
    MDN.getWeek = function (limit, days) {
      if (window.MDNAPI && typeof window.MDNAPI.week === 'function') return window.MDNAPI.week(limit || 25, days || 7);
      return req('/api/week?limit=' + (limit || 25) + '&days=' + (days || 7))
        .then(function (r) {
          var j = r.json || {};
          if (r.status !== 200 || !j.players) throw new Error('offline');
          return { shared: true, players: j.players, since: j.since };
        })
        .catch(function () { return { shared: false, players: [] }; });
    };
  }

  // Keep a real (player-chosen or server-confirmed) name in sync with the name
  // table on the server. Local default names ("Player XXX") are never sent:
  // they are claimed on the server by the first posted score or review only.
  var syncing = '';
  function syncName() {
    var cur = current();
    if (!cur || syncing === cur || isAuto(cur)) return;
    syncing = cur;
    claim(cur).then(function (r) {
      if (syncing === cur) syncing = '';
      if (current() !== cur) return;
      if (r.ok) {
        if (r.name && r.name !== cur) save(r.name, isAuto(cur));
        return;
      }
      if (!r.taken) return;
      var tries = 0;
      function retry(alt) {
        alt = clean(alt);
        if (!alt || tries >= 3 || current() !== cur) return;
        tries++;
        claim(alt).then(function (r2) {
          if (current() !== cur) return;
          if (r2.ok) { save(r2.name, isAuto(cur)); return; }
          if (r2.taken) retry(r2.suggestion || suggest());
        });
      }
      retry(r.suggestion || suggest());
    });
  }

  // A local default name ("Player XXX") so automatic score posts need no
  // click. It stays in localStorage only; the server hears about it when the
  // first score or review is posted. The player can still change it from the
  // play bar or the name dialog.
  function autoName() {
    var cur = current();
    if (cur) return cur;
    return save(suggest(), true);
  }

  MDN.askName = ask;
  MDN.playerName = current;
  MDN.autoName = autoName;
  MDN.syncName = syncName;
  MDN.confirmName = confirmName;

  /* ---------------------------------------------------------------- *
   * The strip in the play bar: who you are, and posting a run from a
   * game that has no end screen (a high score, not a final score).
   * ---------------------------------------------------------------- */
  function strip() {
    var bar = document.querySelector('.pbar .pactions');
    if (!bar || bar.querySelector('.mdn-who')) return;
    var who = document.createElement('span');
    who.className = 'mdn-who';
    function paint() {
      who.innerHTML = '';
      var cur = current();
      who.appendChild(document.createTextNode(cur ? 'Playing as ' : 'Name for the board '));
      if (cur) { var b = document.createElement('b'); b.textContent = cur; who.appendChild(b); }
      var edit = document.createElement('button');
      edit.type = 'button';
      edit.textContent = cur ? 'change' : 'set';
      edit.addEventListener('click', function () { ask(revision); });
      who.appendChild(edit);
      var runBtn = hasOwnPostButton(bar) ? null : postButton();
      if (runBtn) who.appendChild(runBtn);
    }
    function revision() { paint(); }
    paint();
    bar.insertBefore(who, bar.firstChild);
    document.addEventListener('mdn:name', paint);

    // A game with no end screen never shows its game-over card, so the strip
    // keeps itself up to date and offers the number on screen for posting.
    setInterval(paint, 4000);
  }

  // Some pages (the framed ones) already put their own post button in the bar.
  function hasOwnPostButton(bar) {
    var btns = bar.querySelectorAll('button');
    for (var i = 0; i < btns.length; i++) {
      if (btns[i].closest && btns[i].closest('.mdn-who')) continue;
      if (/post/i.test(btns[i].textContent || '')) return true;
    }
    return false;
  }

  function scoreNow() {
    var els = document.querySelectorAll('#score, #hud .score, .phud #score, [data-score-live]');
    for (var i = 0; i < els.length; i++) {
      var t = String(els[i].textContent || '').replace(/[^\d.,]/g, '');
      var n = parseInt(t.replace(/[.,](?=\d{3}\b)/g, '').replace(/,/g, ''), 10);
      if (n > 0) return n;
    }
    return 0;
  }

  function postButton() {
    var n = scoreNow();
    if (!n) return null;
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'mdn-post';
    b.style.cssText = 'font:inherit;font-size:12.5px;font-weight:650;border:1px solid rgba(255,255,255,.22);' +
      'background:rgba(255,255,255,.08);color:#eef1f9;border-radius:999px;padding:6px 12px;cursor:pointer;' +
      'margin-inline-start:2px;white-space:nowrap';
    b.textContent = 'Post run \u00b7 ' + n.toLocaleString('en-US');
    b.addEventListener('click', function () {
      b.disabled = true;
      b.textContent = 'Posting\u2026';
      MDN.postScore(location.pathname.split('/')[2] || 'arcade', n).then(function (r) {
        b.textContent = r && r.shared ? 'Posted \u00b7 #' + r.rank : (r && r.rejected ? 'Score not accepted' : 'Saved on this device');
      }).catch(function (e) {
        b.disabled = false;
        b.textContent = /taken/i.test(String(e && e.message)) ? 'Name taken \u2014 change it' : 'Try again';
      });
    });
    return b;
  }

  /* ---------------------------------------------------------------- *
   * Fullscreen: the play bar is outside the fullscreen element, so a
   * phone has no way out. Put one on the screen itself.
   * ---------------------------------------------------------------- */
  function exitButton() {
    var have = document.getElementById('mdn-exit');
    if (!document.fullscreenElement && !document.webkitFullscreenElement) {
      if (have && have.parentNode) have.parentNode.removeChild(have);
      return;
    }
    if (have) return;
    var b = document.createElement('button');
    b.id = 'mdn-exit'; b.type = 'button'; b.className = 'mdn-fs-exit';
    b.setAttribute('aria-label', 'Leave fullscreen');
    b.title = 'Leave fullscreen (Esc)';
    b.textContent = '\u2715';
    b.addEventListener('click', function (e) {
      e.preventDefault(); e.stopPropagation();
      try {
        if (document.exitFullscreen) document.exitFullscreen();
        else if (document.webkitExitFullscreen) document.webkitExitFullscreen();
      } catch (err) {}
    });
    (document.fullscreenElement || document.webkitFullscreenElement || document.body).appendChild(b);
  }
  ['fullscreenchange', 'webkitfullscreenchange'].forEach(function (ev) {
    document.addEventListener(ev, exitButton);
  });
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', exitButton);
  else exitButton();

  /* ---------------------------------------------------------------- *
   * Keyboard games in a frame: the frame does not have focus until it
   * is clicked, so arrow keys did nothing on arrival. Focus it and pass
   * the keys through from the page.
   */
  function frameKeys() {
    var frames = document.querySelectorAll('.pstage iframe');
    [].forEach.call(frames, function (frame) {
      var doc = null;
      function ready() {
        try { doc = frame.contentDocument; } catch (e) { doc = null; }
        if (!doc) return;
        try { frame.contentWindow.focus(); } catch (e) {}
      }
      frame.addEventListener('load', ready);
      setTimeout(ready, 600);
      setTimeout(ready, 1800);

      document.addEventListener('keydown', function (e) {
        if (!doc || box) return;
        var t = e.target;
        if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable)) return;
        if (document.activeElement === frame) return;
        try { frame.contentWindow.focus(); } catch (err) {}
        var code = e.keyCode || 0;
        [frame.contentWindow, doc].forEach(function (target) {
          try {
            var ev = new KeyboardEvent('keydown', {
              key: e.key, code: e.code, bubbles: true, cancelable: true
            });
            Object.defineProperty(ev, 'keyCode', { get: function () { return code; } });
            Object.defineProperty(ev, 'which', { get: function () { return code; } });
            target.dispatchEvent(ev);
          } catch (err) {}
        });
      }, true);
    });
  }

  /* ---------------------------------------------------------------- *
   * Phones: many hosted games were written for a keyboard. This is a
   * pad that types the keys for them, folded behind one small button.
   * ---------------------------------------------------------------- */
  function touchPad() {
    var coarse = ('ontouchstart' in window) ||
      (window.matchMedia && window.matchMedia('(pointer:coarse)').matches);
    if (!coarse) return;
    var frame = document.querySelector('.pstage iframe');
    if (!frame || document.querySelector('.mdn-pad-btn') || document.querySelector('.mdn-pad')) return;
    // A game that is played with drag or its own touch buttons keeps its screen clean.
    if (document.body && document.body.getAttribute('data-pad') === 'off') return;
    // A game that already ships its own pad keeps it: one set of controls.
    var doc0 = null;
    try { doc0 = frame.contentDocument; } catch (e) { doc0 = null; }
    if (!doc0 || !doc0.body) {
      // The frame is still loading: run again once it is there.
      frame.addEventListener('load', touchPad, { once: true });
      return;
    }
    var ownPad = false;
    try {
      ownPad = !!doc0.querySelector(
        'button[aria-label="up"], button[aria-label="ArrowUp"], button[aria-label="Space"],'
        + ' .pad-btn, [data-key], #pad, .dpad, .touch-pad, .stick');
    } catch (e) { ownPad = false; }
    if (ownPad) return;
    var KEYS = {
      up: [38, 'ArrowUp'], left: [37, 'ArrowLeft'], down: [40, 'ArrowDown'], right: [39, 'ArrowRight'],
      fire: [32, ' '], enter: [13, 'Enter'], z: [90, 'z'], x: [88, 'x']
    };

    function send(name, kind) {
      var k = KEYS[name];
      if (!k) return;
      var doc = null;
      try { doc = frame.contentDocument; } catch (e) { doc = null; }
      var targets = doc ? [frame.contentWindow, doc] : [document];
      targets.forEach(function (t) {
        try {
          var ev = new KeyboardEvent(kind, {
            key: k[1], bubbles: true, cancelable: true
          });
          Object.defineProperty(ev, 'keyCode', { get: function () { return k[0]; } });
          Object.defineProperty(ev, 'which', { get: function () { return k[0]; } });
          t.dispatchEvent(ev);
        } catch (e) {}
      });
      try { frame.contentWindow.focus(); } catch (e) {}
    }

    var toggle = document.createElement('button');
    toggle.type = 'button'; toggle.className = 'mdn-pad-btn';
    toggle.setAttribute('aria-label', 'Show game controls');
    toggle.textContent = '\u2318';

    var pad = document.createElement('div');
    pad.className = 'mdn-pad';
    pad.hidden = true;
    var cells = [
      ['gap', ''], ['up', '\u25b2'], ['gap', ''], ['x', 'X'],
      ['left', '\u25c0'], ['down', '\u25bc'], ['right', '\u25b6'], ['z', 'Z'],
      ['enter', '\u23ce'], ['fire', 'FIRE'], ['gap', ''], ['close', '\u2715']
    ];
    cells.forEach(function (c) {
      var b = document.createElement('b');
      if (c[0] === 'gap') { b.className = 'gap'; pad.appendChild(b); return; }
      b.textContent = c[1];
      b.setAttribute('role', 'button');
      b.setAttribute('aria-label', c[0]);
      if (c[0] === 'fire') b.style.gridColumn = 'span 2';
      function down(e) { e.preventDefault(); b.classList.add('on'); if (c[0] !== 'close') send(c[0], 'keydown'); }
      function up(e) {
        if (e) e.preventDefault();
        b.classList.remove('on');
        if (c[0] === 'close') { pad.hidden = true; toggle.hidden = false; return; }
        send(c[0], 'keyup');
      }
      b.addEventListener('touchstart', down, { passive: false });
      b.addEventListener('touchend', up, { passive: false });
      b.addEventListener('touchcancel', up, { passive: false });
      b.addEventListener('mousedown', down);
      b.addEventListener('mouseup', up);
      pad.appendChild(b);
    });
    toggle.addEventListener('click', function () { pad.hidden = false; toggle.hidden = true; });
    document.body.appendChild(toggle);
    document.body.appendChild(pad);

    // Some games build their pad a beat after load: step aside if one appears.
    setTimeout(function () {
      var d = null;
      try { d = frame.contentDocument; } catch (e) { d = null; }
      if (d && d.querySelector('button[aria-label="up"], button[aria-label="ArrowUp"]')) {
        if (toggle.parentNode) toggle.parentNode.removeChild(toggle);
        if (pad.parentNode) pad.parentNode.removeChild(pad);
      }
    }, 2500);
  }

  function start() { style(); strip(); frameKeys(); touchPad(); syncName(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
  window.addEventListener('online', syncName);
})();
