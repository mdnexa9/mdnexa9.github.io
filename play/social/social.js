/* MD Nexa Arena — shared social client (identity, profile, challenges, hooks).
 *
 * One script for every arcade page. It stays completely dormant until
 * /play/social/config.js has a Supabase URL and anon key with enabled:true.
 * Then it:
 *   - opens one permanent identity per visitor (Supabase anonymous auth) and
 *     turns it into an email account later without a new player id;
 *   - wraps MDN.postScore to save real scores and feed score challenges;
 *   - shows the "challenge a friend" panel on game landing pages;
 *   - draws the account panel on /play/me/.
 *
 * Pages and modules talk to: window.MDNSocial
 * Events: mdn:social-ready, mdn:me, mdn:social-toast
 */
(function () {
  'use strict';
  var W = window, D = document;
  var CFG = W.MDN_SOCIAL_CONFIG || {};
  var enabled = !!(CFG.enabled && CFG.url && CFG.anonKey);
  var AR = (D.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0 ||
           /[?&]lang=ar\b/.test(location.search);
  var RESERVED = ['me', 'leaderboard', 'c', 'p', 'mod', 'daily', 'kiosk', 'reviews', 'social', 'index'];
  var sb = null, state = { session: null, me: null, ready: false };
  var sessionPromise = null, readyPromise = null, readyDone = null, cssDone = false;
  var api = {};

  function t(ar, en) { return AR ? ar : en; }
  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function fmt(n) { return Number(n || 0).toLocaleString('en-US'); }
  function dateStr(iso) {
    if (!iso) return '';
    try {
      return new Date(iso).toLocaleDateString(AR ? 'ar' : 'en', { year: 'numeric', month: 'short', day: 'numeric' });
    } catch (e) { return ''; }
  }
  function dispatch(name, detail) {
    try { D.dispatchEvent(new CustomEvent(name, { detail: detail || {} })); } catch (e) {}
    try { W.dispatchEvent(new CustomEvent(name, { detail: detail || {} })); } catch (e) {}
  }
  function toast(msg, bad) {
    var box = D.getElementById('ar-toast');
    if (!box) {
      box = D.createElement('div');
      box.id = 'ar-toast';
      box.setAttribute('role', 'status');
      D.body.appendChild(box);
    }
    box.textContent = msg;
    box.className = 'show' + (bad ? ' bad' : '');
    clearTimeout(box._t);
    box._t = setTimeout(function () { box.className = ''; }, 3200);
  }
  function copy(text) {
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        return navigator.clipboard.writeText(text).then(function () { return true; }, function () { return fallbackCopy(text); });
      }
    } catch (e) {}
    return Promise.resolve(fallbackCopy(text));
  }
  function fallbackCopy(text) {
    try {
      var ta = D.createElement('textarea');
      ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
      D.body.appendChild(ta); ta.select();
      var ok = D.execCommand('copy');
      D.body.removeChild(ta);
      return ok;
    } catch (e) { return false; }
  }
  function defaultAvatar(name) {
    var ch = String(name || 'P').trim().charAt(0).toUpperCase() || 'P';
    ch = ch.replace(/[&<>"']/g, '');
    var svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#37d3ff"/><stop offset=".55" stop-color="#7b8cf8"/><stop offset="1" stop-color="#b06bff"/></linearGradient></defs><circle cx="32" cy="32" r="32" fill="url(#g)"/><text x="32" y="43" font-family="Arial,Helvetica,sans-serif" font-size="30" font-weight="700" text-anchor="middle" fill="#06101f">' + ch + '</text></svg>';
    return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
  }
  function avatarUrl(profile) {
    if (!profile) return '';
    /* Uploaded picture (Storage) wins over presets and the initial. */
    var up = String(profile.avatar_url || '');
    if (/^https:\/\/[a-z0-9-]+\.supabase\.co\/storage\/v1\/object\/public\/avatars\//.test(up)) return up;
    var id = profile.avatar_id || '';
    if (W.MDNAvatar && W.MDNAvatar.presets) {
      for (var i = 0; i < W.MDNAvatar.presets.length; i++) {
        if (W.MDNAvatar.presets[i].id === id) return W.MDNAvatar.presets[i].url;
      }
      return W.MDNAvatar.url(profile.display_name || profile.handle || profile.short_id || 'Player');
    }
    /* pages that do not ship the local avatar library still get a picture */
    return defaultAvatar(profile.display_name || profile.handle || profile.short_id || 'Player');
  }
  function arenaPath() {
    return (AR ? '/ar' : '') + '/play/c/';
  }
  function profileUrl(shortId) {
    return (AR ? '/ar' : '') + '/play/p/?u=' + encodeURIComponent(shortId || '');
  }
  function challengeUrl(code) {
    return location.origin + arenaPath() + '?c=' + encodeURIComponent(code || '');
  }
  /* Share row used on challenge, profile and community screens. Buttons carry
     data-url/data-text; one delegated listener below copies or opens the
     native share sheet. */
  function shareRow(url, text, o) {
    o = o || {};
    var wa = 'https://wa.me/?text=' + encodeURIComponent(text + ' ' + url);
    var tg = 'https://t.me/share/url?url=' + encodeURIComponent(url) + '&text=' + encodeURIComponent(text);
    var x = 'https://twitter.com/intent/tweet?text=' + encodeURIComponent(text) + '&url=' + encodeURIComponent(url);
    var cls = o.sm === false ? 'ar-btn' : 'ar-btn sm';
    return '<div class="ar-share-row">' +
      '<a class="' + cls + '" target="_blank" rel="noopener nofollow" href="' + esc(wa) + '">WhatsApp</a>' +
      '<a class="' + cls + '" target="_blank" rel="noopener nofollow" href="' + esc(tg) + '">Telegram</a>' +
      '<a class="' + cls + '" target="_blank" rel="noopener nofollow" href="' + esc(x) + '">X</a>' +
      '<button type="button" class="' + cls + (o.pri ? ' pri' : '') + '" data-share-copy data-url="' + esc(url) + '" data-msg="' + esc(o.copied || t('نُسخ الرابط ✓', 'Link copied ✓')) + '">' + esc(o.copy || t('انسخ الرابط', 'Copy link')) + '</button>' +
      '<button type="button" class="' + cls + '" data-share-native data-url="' + esc(url) + '" data-text="' + esc(text) + '">' + esc(o.share || t('شارك', 'Share')) + '</button>' +
      '</div>';
  }
  function onShareClick(e) {
    var b = e.target && e.target.closest ? e.target.closest('[data-share-copy], [data-share-native]') : null;
    if (!b) return;
    var url = b.getAttribute('data-url') || '';
    if (b.hasAttribute('data-share-native') && navigator.share) {
      try {
        navigator.share({ title: document.title, text: b.getAttribute('data-text') || '', url: url }).catch(function () {});
        return;
      } catch (err) {}
    }
    copy(url).then(function () { toast(b.getAttribute('data-msg') || t('نُسخ الرابط ✓', 'Link copied ✓')); });
  }
  D.addEventListener('click', onShareClick);
  function gameTitleFromPage() {
    var h = D.querySelector('main h1, h1');
    var tx = h ? String(h.textContent || '').replace(/\s+/g, ' ').trim() : '';
    return tx || String(D.title || '').split('—')[0].trim();
  }
  function slugFromPath() {
    var m = /^\/(?:ar\/)?play\/([a-z0-9][a-z0-9-]*)\/(play\/)?$/.exec(location.pathname);
    if (!m) return '';
    if (RESERVED.indexOf(m[1]) >= 0) return '';
    return m[1];
  }

  /* --------------------------------------------------------------- styling */
  function ensureCss() {
    if (cssDone) return;
    cssDone = true;
    var have = D.querySelector('link[href*="/play/social/social.css"]');
    if (!have) {
      var l = D.createElement('link');
      l.id = 'mdn-social-css';
      l.rel = 'stylesheet';
      l.href = '/play/social/social.css?v=11';
      (D.head || D.documentElement).appendChild(l);
    }
  }

  /* ------------------------------------------------------------------ rpc */
  function rpc(name, args) {
    return sb.rpc(name, args || {}).then(function (res) {
      if (res.error) {
        var e = new Error(res.error.message || 'rpc');
        e.code = res.error.message || 'rpc';
        throw e;
      }
      var d = res.data;
      if (d && typeof d === 'object' && d.ok === false) {
        var e2 = new Error(d.error || 'error');
        e2.code = d.error || 'error';
        e2.data = d;
        throw e2;
      }
      return d;
    });
  }

  /* Public RPC with the anon key only: for read-only boards that do not need
     a session, so a visitor can see the weekly board before (or without)
     signing in as a guest. */
  function publicRpc(name, args) {
    return fetch(CFG.url + '/rest/v1/rpc/' + name, {
      method: 'POST',
      headers: { 'apikey': CFG.anonKey, 'Authorization': 'Bearer ' + CFG.anonKey, 'Content-Type': 'application/json' },
      body: JSON.stringify(args || {})
    }).then(function (r) {
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return r.json();
    });
  }

  /* ------------------------------------------------------------ weekly board */
  /* Arena weekly board: confirmed public players, best score per game added
     up over the last 7 or 30 days. Keeps the last answer in localStorage so
     the board still shows while the network reconnects. */
  var WEEK_KEY = 'mdn:arena:week:v1:';
  function weekBoard(days, limit) {
    days = Math.max(1, Math.min(31, parseInt(days, 10) || 7));
    limit = Math.max(1, Math.min(100, parseInt(limit, 10) || 25));
    var key = WEEK_KEY + limit + ':' + days;
    function shape(list) {
      return (list || []).map(function (p) {
        return {
          short_id: p.short_id || '', handle: p.handle || '', display_name: p.display_name || 'Player',
          avatar_id: p.avatar_id || '', avatar_url: p.avatar_url || '', level: Number(p.level) || 1,
          total: Number(p.total) || 0, best: Number(p.best) || 0, games: Number(p.games) || 0,
          best_slug: p.best_slug || '', best_title: p.best_title || '', last: p.last || null,
          name: p.display_name || 'Player'
        };
      });
    }
    function fromCache() {
      try {
        var raw = localStorage.getItem(key);
        if (!raw) return null;
        var box = JSON.parse(raw);
        if (!box || !box.data || Date.now() - box.at > 7 * 24 * 60 * 60 * 1000) return null;
        box.data.cached = true;
        return box.data;
      } catch (e) { return null; }
    }
    return publicRpc('weekly_leaderboard', { p_days: days, p_limit: limit }).then(function (d) {
      var list = Array.isArray(d) ? d : ((d && d.players) || []);
      var out = { ok: true, arena: true, days: days, players: shape(list) };
      try { localStorage.setItem(key, JSON.stringify({ at: Date.now(), data: out })); } catch (e) {}
      return out;
    }).catch(function (err) {
      var c = fromCache();
      if (c) return c;
      throw err;
    });
  }

  /* ----------------------------------------------------------------- auth */
  function ensureSession() {
    if (!enabled) return Promise.reject(new Error('disabled'));
    if (sessionPromise) return sessionPromise;
    sessionPromise = sb.auth.getSession().then(function (r) {
      if (r.data && r.data.session) return r.data.session;
      return sb.auth.signInAnonymously().then(function (r2) {
        if (r2.error) throw r2.error;
        return r2.data.session;
      });
    }).then(function (s) {
      state.session = s;
      return s;
    }).catch(function (e) {
      sessionPromise = null;
      throw e;
    });
    return sessionPromise;
  }

  function refreshMe() {
    return ensureSession().then(function () { return rpc('my_profile'); }).then(function (d) {
      state.me = d;
      dispatch('mdn:me', d);
      return d;
    });
  }

  function maybeImportLegacy() {
    if (!state.me || !state.me.registered || !state.me.profile || state.me.profile.legacy_imported) return;
    var uid = state.me.profile.id;
    var flag = 'mdn:social:imported:' + uid;
    try { if (localStorage.getItem(flag)) return; } catch (e) {}
    var name = '', avatar = '', bests = [], favs = [], streak = 0;
    try {
      name = localStorage.getItem('mdn:name') || '';
      if (/^Player [A-Z0-9]{2,4}$/i.test(name)) name = '';
      var av = localStorage.getItem('mdn:avatar') || '';
      if (av.indexOf('p:') === 0) avatar = av.slice(2);
      for (var i = 0; i < localStorage.length; i++) {
        var k = localStorage.key(i);
        if (k && k.indexOf('mdn:best:') === 0) {
          var sc = parseInt(localStorage.getItem(k) || '0', 10);
          if (sc > 0) bests.push({ slug: k.slice(9), score: sc });
        }
      }
      bests = bests.slice(0, 40);
      try {
        var rawF = JSON.parse(localStorage.getItem('mdn:favs:v1') || '[]');
        if (Array.isArray(rawF)) {
          favs = rawF.map(function (x) { return typeof x === 'string' ? x : (x && x.slug) || ''; }).filter(Boolean).slice(0, 12);
        }
      } catch (e2) {}
      try {
        var rawS = JSON.parse(localStorage.getItem('mdn:daily:streak') || '0');
        if (typeof rawS === 'number') streak = rawS;
        else if (rawS && typeof rawS.count === 'number') streak = rawS.count;
        else if (rawS && typeof rawS.streak === 'number') streak = rawS.streak;
      } catch (e3) {}
    } catch (e) {}
    if (!name && !avatar && !bests.length && !favs.length && !streak) return;
    rpc('import_legacy', {
      p_name: name || null, p_avatar: avatar || null, p_streak: streak,
      p_bests: bests, p_favs: favs.length ? favs : null
    }).then(function (d) {
      try { localStorage.setItem(flag, '1'); } catch (e) {}
      if (d && d.ok) {
        toast(t('نُقل تقدّمك المحلي إلى حسابك ✓', 'Your local progress moved to your account ✓'));
        refreshMe();
      }
    }).catch(function () {});
  }

  /* ---------------------------------------------------------- uploaded picture */
  /* A chosen photo is cut to a 256x256 square JPEG in the browser, uploaded to
     the public `avatars` bucket under the player's own id, and saved on the
     profile. Every device and every card reads it from the profile. */
  function resizeImage(file) {
    return new Promise(function (resolve, reject) {
      if (!/^image\/(jpeg|png|webp)$/.test(String(file && file.type || ''))) { reject(new Error('type')); return; }
      var url = '';
      try { url = URL.createObjectURL(file); } catch (e) { reject(e); return; }
      var img = new Image();
      img.onload = function () {
        try {
          var S = 256, c = D.createElement('canvas');
          c.width = S; c.height = S;
          var ctx = c.getContext('2d');
          var w = img.naturalWidth || img.width, h = img.naturalHeight || img.height;
          var side = Math.min(w, h) || 1;
          ctx.drawImage(img, (w - side) / 2, (h - side) / 2, side, side, 0, 0, S, S);
          try { URL.revokeObjectURL(url); } catch (e) {}
          c.toBlob(function (b) { if (b) resolve(b); else reject(new Error('encode')); }, 'image/jpeg', 0.85);
        } catch (e) { try { URL.revokeObjectURL(url); } catch (e2) {} reject(e); }
      };
      img.onerror = function () { try { URL.revokeObjectURL(url); } catch (e) {} reject(new Error('read')); };
      img.src = url;
    });
  }
  function uploadAvatarBlob(blob, uid) {
    var path = uid + '/pic-' + Date.now() + '.jpg';
    if (!sb || !sb.storage) return Promise.reject(new Error('storage'));
    return sb.storage.from('avatars').upload(path, blob, { contentType: 'image/jpeg', cacheControl: '3600', upsert: false })
      .then(function (r) {
        if (r.error) throw r.error;
        return CFG.url + '/storage/v1/object/public/avatars/' + path;
      });
  }
  /* Remove an old uploaded picture from the bucket so files do not pile up.
     Only touches the signed-in player's own folder; errors are ignored. */
  function deleteAvatarUrl(url, uid) {
    var m = /\/storage\/v1\/object\/public\/avatars\/([0-9a-f-]+\/pic-[0-9]+\.(?:jpg|jpeg|png|webp))$/.exec(String(url || ''));
    if (!m || !uid || m[1].indexOf(uid + '/') !== 0) return Promise.resolve(false);
    if (!sb || !sb.storage) return Promise.resolve(false);
    return sb.storage.from('avatars').remove([m[1]]).then(function (r) {
      return !(r && r.error);
    }, function () { return false; });
  }
  function dataUrlToBlob(dataUrl) {
    var parts = String(dataUrl || '').split(',');
    var mime = (parts[0] || '').match(/^data:(image\/(?:png|jpe?g|webp));base64$/i);
    if (!mime || !parts[1]) return null;
    var bin = atob(parts[1]);
    var arr = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
    return new Blob([arr], { type: mime[1].toLowerCase() });
  }
  var localAvTried = false;
  /* A picture chosen in an older version lived only in this browser
     (localStorage mdn:avatar). Move it to the account once. */
  function maybeSyncLocalAvatar() {
    if (localAvTried || !state.me || !state.me.profile) return;
    if (state.me.profile.avatar_url) { localAvTried = true; return; }
    var av = '';
    try { av = String(localStorage.getItem('mdn:avatar') || ''); } catch (e) { return; }
    if (!/^data:image\/(png|jpe?g|webp);base64,/.test(av)) { localAvTried = true; return; }
    localAvTried = true;
    var blob = dataUrlToBlob(av);
    if (!blob || av.length > 600000) return;
    resizeImage(blob).then(function (b) {
      return uploadAvatarBlob(b, state.me.profile.id);
    }).then(function (url) {
      return rpc('update_profile', { p_avatar_url: url });
    }).then(function (d) {
      state.me = d;
      dispatch('mdn:me', d);
    }).catch(function () {});
  }

  /* ------------------------------------------------------------- auth modal */
  var authModal = null;
  function closeModal() {
    if (authModal && authModal.parentNode) authModal.parentNode.removeChild(authModal);
    authModal = null;
  }
  function modalShell(inner) {
    closeModal();
    authModal = D.createElement('div');
    authModal.className = 'ar-modal';
    authModal.innerHTML = '<div class="ar-modal-card" role="dialog" aria-modal="true">' +
      '<button type="button" class="ar-x" aria-label="' + esc(t('إغلاق', 'Close')) + '">×</button>' + inner + '</div>';
    authModal.addEventListener('click', function (e) { if (e.target === authModal) closeModal(); });
    authModal.querySelector('.ar-x').addEventListener('click', closeModal);
    D.body.appendChild(authModal);
    return authModal;
  }
  function errText(code) {
    var map = {
      'already registered': t('هذا البريد مسجّل بالفعل. سجّل الدخول بدلًا من ذلك.', 'This email already has an account. Sign in instead.'),
      'User already registered': t('هذا البريد مسجّل بالفعل. سجّل الدخول بدلًا من ذلك.', 'This email already has an account. Sign in instead.'),
      'Invalid login credentials': t('البريد أو كلمة المرور غير صحيحة.', 'Wrong email or password.'),
      'Email not confirmed': t('أكّد بريدك أولًا بالرمز الذي أرسلناه إلى بريدك (أو افتح الرابط في الرسالة).', 'Confirm your email first with the code we sent (or the link in the email).'),
      'Token has expired or is invalid': t('الرمز غير صحيح أو انتهت صلاحيته. اطلب رمزًا جديدًا.', 'That code is wrong or expired. Ask for a new code.'),
      'otp_expired': t('انتهت صلاحية الرمز. اطلب رمزًا جديدًا.', 'That code has expired. Ask for a new code.'),
      'Invalid token': t('الرمز غير صحيح. راجع البريد أو اطلب رمزًا جديدًا.', 'That code is wrong. Check the email or ask for a new code.'),
      'over_email_send_rate_limit': t('أرسلنا رسائل كثيرة الآن. انتظر دقيقة ثم أعد المحاولة.', 'Too many emails just now. Wait a minute and try again.'),
      'email rate limit exceeded': t('أرسلنا رسائل كثيرة الآن. انتظر دقيقة ثم أعد المحاولة.', 'Too many emails just now. Wait a minute and try again.'),
      'Password should be at least 6 characters': t('كلمة المرور قصيرة (6 أحرف على الأقل).', 'Password is too short (at least 6 characters).'),
      'Signups not allowed for this instance': t('التسجيل متوقف مؤقتًا.', 'Sign-ups are paused.')
    };
    if (!code) return t('تعذّر إتمام الطلب. حاول مرة أخرى.', 'Could not finish. Try again.');
    for (var k in map) if (String(code).toLowerCase().indexOf(k.toLowerCase()) >= 0) return map[k];
    return t('تعذّر إتمام الطلب. حاول مرة أخرى.', 'Could not finish. Try again.');
  }
  function openAuth(mode, onDone) {
    if (!enabled) return;
    mode = mode || 'register';
    var msg, html;
    function tabs(active) {
      return '<div class="ar-auth-tabs"><button type="button" data-tab="register" class="' + (active === 'register' ? 'on' : '') + '">' +
        esc(t('إنشاء حساب', 'Create account')) + '</button><button type="button" data-tab="login" class="' + (active === 'login' ? 'on' : '') + '">' +
        esc(t('تسجيل الدخول', 'Sign in')) + '</button></div>';
    }
    if (mode === 'login') {
      msg = t('سجّل الدخول بحسابك الدائم.', 'Sign in to your permanent account.');
      html = '<h2>' + esc(t('مرحبًا بعودتك', 'Welcome back')) + '</h2>' + tabs('login') + '<p class="ar-msg-line">' + esc(msg) + '</p>' +
        '<form class="ar-form" data-form="login" novalidate>' +
        '<label>' + esc(t('البريد الإلكتروني', 'Email')) + '<input type="email" name="email" autocomplete="email" required></label>' +
        '<label>' + esc(t('كلمة المرور', 'Password')) + '<input type="password" name="password" autocomplete="current-password" minlength="6" required></label>' +
        '<div class="ar-form-row"><button type="submit" class="ar-btn pri">' + esc(t('تسجيل الدخول', 'Sign in')) + '</button>' +
        '<button type="button" class="ar-link" data-act="forgot">' + esc(t('نسيت كلمة المرور؟', 'Forgot password?')) + '</button></div>' +
        '<p class="ar-form-msg" role="status"></p></form>';
    } else if (mode === 'reset') {
      html = '<h2>' + esc(t('استعادة كلمة المرور', 'Reset password')) + '</h2>' +
        '<p class="ar-msg-line">' + esc(t('اكتب بريدك ونرسل لك رابطًا لتعيين كلمة مرور جديدة.', 'Enter your email and we will send a link to set a new password.')) + '</p>' +
        '<form class="ar-form" data-form="reset" novalidate>' +
        '<label>' + esc(t('البريد الإلكتروني', 'Email')) + '<input type="email" name="email" autocomplete="email" required></label>' +
        '<div class="ar-form-row"><button type="submit" class="ar-btn pri">' + esc(t('أرسل الرابط', 'Send the link')) + '</button>' +
        '<button type="button" class="ar-link" data-tab="login">' + esc(t('رجوع', 'Back')) + '</button></div>' +
        '<p class="ar-form-msg" role="status"></p></form>';
    } else if (mode === 'newpass') {
      html = '<h2>' + esc(t('كلمة مرور جديدة', 'New password')) + '</h2>' +
        '<form class="ar-form" data-form="newpass" novalidate>' +
        '<label>' + esc(t('كلمة المرور الجديدة', 'New password')) + '<input type="password" name="password" autocomplete="new-password" minlength="8" required></label>' +
        '<div class="ar-form-row"><button type="submit" class="ar-btn pri">' + esc(t('احفظ كلمة المرور', 'Save password')) + '</button></div>' +
        '<p class="ar-form-msg" role="status"></p></form>';
    } else {
      mode = 'register';
      msg = t('أنشئ حسابًا دائمًا (13 عامًا أو أكثر) في نصف دقيقة: اكتب اسمك وبريدك وكلمة المرور، ثم الرمز المكوّن من 6 أرقام الذي يصلك بالبريد. لا تغادر الصفحة.',
              'Create a permanent account (13 or older) in half a minute: your name, email and password, then the 6-digit code that arrives by email. You never leave the page.');
      html = '<h2>' + esc(t('احفظ هويتك في الأرينا', 'Keep your arena identity')) + '</h2>' + tabs('register') +
        '<p class="ar-msg-line">' + esc(msg) + '</p>' +
        '<form class="ar-form" data-form="register" novalidate>' +
        '<label>' + esc(t('الاسم في الأرينا', 'Arena name')) + '<input type="text" name="display_name" autocomplete="nickname" minlength="2" maxlength="24" required placeholder="' + esc(t('الاسم الذي تريده — مثال: فهد', 'The name you want — e.g. Fahad')) + '"></label>' +
        '<label>' + esc(t('البريد الإلكتروني', 'Email')) + '<input type="email" name="email" autocomplete="email" required></label>' +
        '<label>' + esc(t('كلمة المرور (8 أحرف على الأقل)', 'Password (8+ characters)')) + '<input type="password" name="password" autocomplete="new-password" minlength="8" required></label>' +
        '<label class="ar-check"><input type="checkbox" name="age" required> ' + esc(t('عمري 13 عامًا أو أكثر', 'I am 13 or older')) + '</label>' +
        '<div class="ar-form-row"><button type="submit" class="ar-btn pri">' + esc(t('أنشئ الحساب', 'Create account')) + '</button></div>' +
        '<p class="ar-form-msg" role="status"></p></form>';
    }
    var box = modalShell(html);
    function showMsg(text, bad) {
      var m = box.querySelector('.ar-form-msg');
      if (m) { m.textContent = text; m.className = 'ar-form-msg' + (bad ? ' bad' : ''); }
    }
    box.querySelectorAll('[data-tab]').forEach(function (b) {
      b.addEventListener('click', function () {
        var tab = b.getAttribute('data-tab');
        openAuth(tab === 'register' && (state.me && state.me.registered) ? 'register' : tab, onDone);
      });
    });
    var forgot = box.querySelector('[data-act="forgot"]');
    if (forgot) forgot.addEventListener('click', function () { openAuth('reset', onDone); });
    function finishAuth() {
      closeModal();
      dispatch('mdn:auth', {});
      Promise.resolve(refreshMe()).then(function () {
        maybeImportLegacy();
        if (typeof onDone === 'function') { try { onDone(); } catch (e) {} }
      }).catch(function () {});
    }
    /* Same-page email confirmation: Supabase mails a 6-digit code (the
       "Confirm sign up" and "Change Email Address" templates carry
       {{ .Token }}). The visitor types it here and never leaves the page.
       An email that only has a link keeps working: the link is the fallback. */
    function showCode(meta) {
      var old = box.querySelector('form');
      if (!old) return;
      var wrap = D.createElement('div');
      wrap.innerHTML = '<h2>' + esc(t('أكّد بريدك برمز من 6 أرقام', 'Confirm your email with a 6-digit code')) + '</h2>' +
        '<p class="ar-msg-line">' + esc(t('أرسلنا رمزًا من 6 أرقام إلى', 'We sent a 6-digit code to')) + ' <b dir="ltr">' + esc(meta.email) + '</b>. ' +
          esc(t('اكتبه هنا وليصبح حسابك جاهزًا فورًا — من دون مغادرة الصفحة.', 'Type it here and your account is ready at once — without leaving the page.')) + '</p>' +
        '<p class="ar-msg-line" style="margin-top:-4px">' + esc(t('لا تغادر الصفحة. قد تصلك أيضًا رسالة أخرى فيها رابط تأكيد — يمكنك استخدام أي منهما. لم يصل الرمز؟ راجع الرسائل غير المرغوبة.', 'Stay on this page. A second email with a confirmation link may also arrive — either one works. No code? Check the spam folder.')) + '</p>' +
        '<form class="ar-form" data-form="code" novalidate>' +
        '<label>' + esc(t('الرمز المكوّن من 6 أرقام', 'The 6-digit code')) + '<input type="text" name="token" inputmode="numeric" autocomplete="one-time-code" maxlength="7" required placeholder="••••••" aria-label="' + esc(t('رمز التأكيد', 'Confirmation code')) + '" style="letter-spacing:.34em;text-align:center;font-size:22px;font-weight:750;direction:ltr"></label>' +
        '<div class="ar-form-row"><button type="submit" class="ar-btn pri">' + esc(t('أكّد الحساب', 'Confirm account')) + '</button>' +
        '<button type="button" class="ar-link" data-act="resend" disabled>' + esc(t('إعادة إرسال الرمز', 'Send a new code')) + '</button>' +
        '<button type="button" class="ar-link" data-act="back">' + esc(t('تغيير البريد', 'Change email')) + '</button></div>' +
        '<p class="ar-form-msg" role="status"></p></form>';
      var nf = wrap.querySelector('form');
      old.parentNode.replaceChild(nf, old);
      var tokEl = nf.querySelector('input[name=token]');
      try { if (tokEl) tokEl.focus(); } catch (e) {}
      var rs = nf.querySelector('[data-act=resend]');
      var left = 45;
      function tick() {
        if (!rs) return;
        if (left <= 0) { rs.disabled = false; rs.textContent = t('إعادة إرسال الرمز', 'Send a new code'); return; }
        rs.disabled = true;
        rs.textContent = t('إعادة الإرسال بعد ', 'Send again in ') + left + t(' ث', 's');
        left -= 1;
        setTimeout(tick, 1000);
      }
      var bk = nf.querySelector('[data-act=back]');
      if (bk) bk.addEventListener('click', function () { openAuth('register', onDone); });
      /* The Arena mails its own 6-digit code (Resend) and confirms the address
         when it is typed here. */
      function codeErr(code) {
        var map = {
          wait: t('أرسلنا رمزًا قبل قليل. انتظر ثوانٍ ثم أعد المحاولة.', 'We sent a code a moment ago. Wait a few seconds and try again.'),
          rate_limit: t('طلبت رموزًا كثيرة. حاول بعد قليل.', 'Too many codes just now. Try again later.'),
          mail: t('تعذّر إرسال البريد الآن. جرّب مرة أخرى بعد قليل.', 'The email could not be sent right now. Try again shortly.'),
          bad_code: t('الرمز غير صحيح. راجع البريد وحاول مرة أخرى.', 'That code is wrong. Check the email and try again.'),
          expired: t('انتهت صلاحية الرمز. أرسل رمزًا جديدًا.', 'That code has expired. Send a new code.'),
          too_many: t('محاولات كثيرة خاطئة. أرسل رمزًا جديدًا.', 'Too many wrong tries. Send a new code.'),
          no_code: t('لا يوجد رمز فعّال. أرسل رمزًا جديدًا.', 'No active code. Send a new code.'),
          code: t('اكتب الرمز المكوّن من 6 أرقام.', 'Enter the 6-digit code.'),
          auth: t('انتهت الجلسة. أعد تحميل الصفحة وحاول مرة أخرى.', 'Your session ended. Reload the page and try again.')
        };
        return map[code] || t('تعذّر التحقق من الرمز. حاول مرة أخرى.', 'The code could not be checked. Try again.');
      }
      function sendCode(first) {
        if (rs) { rs.disabled = true; rs.textContent = t('جارٍ الإرسال…', 'Sending…'); }
        return ensureSession().then(function () {
          return rpc('request_email_code', {});
        }).then(function (d) {
          if (d && d.ok === false) {
            var code = d.error || '';
            if (code === 'already') {
              toast(t('بريدك مؤكَّد بالفعل ✓', 'Your email is already confirmed ✓'));
              finishAuth();
              return;
            }
            if (code === 'wait') left = Math.max(5, Number(d.wait) || 30);
            else left = 20;
            showMsg(codeErr(code), true);
            tick();
            return;
          }
          showMsg(first ? t('أرسلنا الرمز إلى بريدك — قد يتأخر ثوانٍ.', 'The code is on its way — it may take a few seconds.')
                        : t('أرسلنا رمزًا جديدًا إلى بريدك.', 'A new code is on its way to your email.'), false);
          left = 45;
          tick();
        }, function (err) {
          var code = (err && (err.code || err.message)) || '';
          if (code === 'already') {
            toast(t('بريدك مؤكَّد بالفعل ✓', 'Your email is already confirmed ✓'));
            finishAuth();
            return;
          }
          left = code === 'wait' ? Math.max(5, Number(err && err.data && err.data.wait) || 30) : 20;
          showMsg(codeErr(code), true);
          tick();
        });
      }
      tick();
      setTimeout(function () { sendCode(true); }, 10);
      if (rs) rs.addEventListener('click', function () {
        if (left > 0) return;
        sendCode(false);
      });
      nf.addEventListener('submit', function (e) {
        e.preventDefault();
        var token = String(new FormData(nf).get('token') || '').replace(/\D/g, '');
        var sb2 = nf.querySelector('button[type=submit]');
        function b2(on) { if (sb2) { sb2.disabled = on; sb2.classList.toggle('busy', on); } }
        if (token.length !== 6) { showMsg(codeErr('code'), true); return; }
        b2(true);
        rpc('verify_email_code', { p_code: token }).then(function (d) {
          if (!d || !d.ok) {
            b2(false);
            var code = (d && d.error) || '';
            showMsg(codeErr(code), true);
            if (code === 'expired' || code === 'too_many' || code === 'no_code') { if (rs) { left = 0; tick(); } }
            return;
          }
          var finish = function () {
            toast(t('تم تأكيد بريدك وحسابك جاهز ✓', 'Email confirmed and your account is ready ✓'));
            /* Refresh the session so the client sees the confirmed account,
               then land on the Arena account page. */
            var go = function () {
              if (meta.registeredEmail) location.href = meta.redirect;
              else finishAuth();
            };
            try {
              sb.auth.refreshSession().then(function () {
                if (meta.name && meta.isAnon) rpc('update_profile', { p_display_name: meta.name }).then(go, go);
                else go();
              }, function () {
                if (meta.name && meta.isAnon) rpc('update_profile', { p_display_name: meta.name }).then(go, go);
                else go();
              });
            } catch (e2) {
              if (meta.name && meta.isAnon) rpc('update_profile', { p_display_name: meta.name }).then(go, go);
              else go();
            }
          };
          finish();
        }, function (err) {
          b2(false);
          var code = (err && (err.code || err.message)) || '';
          showMsg(codeErr(code), true);
          if (code === 'expired' || code === 'too_many' || code === 'no_code') { if (rs) { left = 0; tick(); } }
        });
      });
    }
    var form = box.querySelector('form');
    if (!form) return;
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var fd = new FormData(form);
      var email = String(fd.get('email') || '').trim().toLowerCase();
      var pass = String(fd.get('password') || '');
      var btn = form.querySelector('button[type=submit]');
      function busy(on) { if (btn) { btn.disabled = on; btn.classList.toggle('busy', on); } }
      function fail(err) { showMsg(errText(err && (err.code || err.message) || String(err)), true); busy(false); }
      function done() {
        busy(false);
        finishAuth();
      }
      var f = form.getAttribute('data-form');
      if (f === 'register') {
        var dn = String(fd.get('display_name') || '').replace(/\s+/g, ' ').trim();
        if (dn.length < 2) { showMsg(t('اكتب اسمًا من حرفين على الأقل.', 'Enter a name of at least 2 characters.'), true); return; }
        if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) { showMsg(t('اكتب بريدًا صحيحًا.', 'Enter a valid email.'), true); return; }
        if (pass.length < 8) { showMsg(t('كلمة المرور 8 أحرف على الأقل.', 'Password needs 8+ characters.'), true); return; }
        if (!fd.get('age')) { showMsg(t('الحساب لمن عمره 13 عامًا أو أكثر.', 'Accounts are for ages 13 and older.'), true); return; }
        busy(true);
        var redirect = location.origin + '/play/me/?welcome=1';
        var isAnon = state.me && state.me.registered === false && state.session;
        var meta = { display_name: dn, age_gate: true };
        var call = isAnon
          ? sb.auth.updateUser({ email: email, password: pass, data: meta }, { emailRedirectTo: redirect })
          : sb.auth.signUp({ email: email, password: pass, options: { emailRedirectTo: redirect, data: meta } });
        call.then(function (r) {
          if (r.error) { fail(r.error); return; }
          var u = r.data && r.data.user;
          if (!isAnon && u && Array.isArray(u.identities) && u.identities.length === 0) {
            busy(false);
            showMsg(t('هذا البريد مسجّل بالفعل. سجّل الدخول بدلًا من ذلك.', 'This email already has an account. Sign in instead.'), true);
            return;
          }
          var pending = isAnon ? !!(u && u.new_email) : !(r.data && r.data.session);
          if (pending) {
            busy(false);
            showCode({ email: email, name: dn, isAnon: !!isAnon, type: isAnon ? 'email_change' : 'email', redirect: redirect, registeredEmail: !isAnon });
            return;
          }
          var finish = function () {
            toast(t('تم إنشاء حسابك ✓', 'Your account is ready ✓'));
            done();
          };
          if (isAnon && dn && !(state.me && state.me.profile && state.me.profile.display_name === dn)) {
            rpc('update_profile', { p_display_name: dn }).then(finish, finish);
          } else finish();
        }, fail);
      } else if (f === 'login') {
        if (!email || !pass) { showMsg(t('اكتب البريد وكلمة المرور.', 'Enter email and password.'), true); return; }
        busy(true); sessionPromise = null;
        sb.auth.signInWithPassword({ email: email, password: pass }).then(function (r) {
          if (r.error) { fail(r.error); return; }
          toast(t('تم تسجيل الدخول ✓', 'Signed in ✓'));
          done();
        }, fail);
      } else if (f === 'reset') {
        if (!email) { showMsg(t('اكتب بريدك.', 'Enter your email.'), true); return; }
        busy(true);
        sb.auth.resetPasswordForEmail(email, { redirectTo: location.origin + '/play/me/?reset=1' }).then(function (r) {
          busy(false);
          if (r.error) { fail(r.error); return; }
          showMsg(t('إن كان البريد مسجّلًا فستصلك رسالة فيها رابط.', 'If that email exists, a link is on its way.'), false);
        }, fail);
      } else if (f === 'newpass') {
        if (pass.length < 8) { showMsg(t('كلمة المرور 8 أحرف على الأقل.', 'Password needs 8+ characters.'), true); return; }
        busy(true);
        sb.auth.updateUser({ password: pass }).then(function (r) {
          if (r.error) { fail(r.error); return; }
          toast(t('تم تغيير كلمة المرور ✓', 'Password changed ✓'));
          closeModal();
        }, fail);
      }
    });
  }

  /* ------------------------------------------------------ account panel (me) */
  var AVATARS = ['', 'planet', 'robot', 'cat', 'alien', 'ghost', 'star', 'rocket', 'king', 'ninja', 'fox', 'panda', 'knight'];
  function renderAccountPanel(root) {
    if (!root || !enabled) return;
    var me = state.me;
    if (!me) {
      root.innerHTML = '<section class="ar-card ar-account"><p class="ar-muted">' + esc(t('جارٍ تجهيز حسابك…', 'Setting up your account…')) + '</p></section>';
      return;
    }
    var p = me.profile;
    var html = '<section class="ar-card ar-account" id="ar-account-card">' +
      '<div class="ar-account-top">' +
        '<img class="ar-av lg" alt="" src="' + esc(avatarUrl(p)) + '">' +
        '<div class="ar-account-id"><b>' + esc(p.display_name) + '</b>' +
          '<span class="ar-handle"><bdi dir="ltr">@' + esc(p.handle) + '</bdi></span>' +
          '<span class="ar-chips"><i class="ar-chip">' + esc(t('المستوى', 'Level')) + ' ' + p.level + '</i><i class="ar-chip">' + fmt(p.xp) + ' XP</i>' +
          '<i class="ar-chip">🔥 ' + fmt(p.streak_days) + '</i></span>' +
        '</div>' +
        '<div class="ar-account-actions"><a class="ar-btn" href="' + esc(profileUrl(p.short_id)) + '">' + esc(t('ملفي العام', 'Public profile')) + '</a>' +
          '<button type="button" class="ar-btn" data-act="copy-profile">' + esc(t('انسخ رابط ملفي', 'Copy profile link')) + '</button>' +
          '<a class="ar-btn" href="' + (AR ? '/ar' : '') + '/play/c/">' + esc(t('التحديات', 'Challenges')) + '</a>' +
          (me.registered ? '<a class="ar-btn" href="#ar-notifs">' + esc(t('الإشعارات', 'Notifications')) + (state.unread > 0 ? ' 🔔 ' + state.unread : '') + '</a>' : '') +
          (me.moderator ? '<a class="ar-btn" href="' + (AR ? '/ar' : '') + '/play/mod/">' + esc(t('الإشراف', 'Moderation')) + '</a>' : '') +
          (me.registered ? '<button type="button" class="ar-btn danger" data-act="signout">' + esc(t('تسجيل الخروج', 'Sign out')) + '</button>' : '') +
        '</div>' +
      '</div>' +
      (me.registered
        ? '<p class="ar-okline">✓ ' + esc(t('حساب دائم', 'Permanent account')) + ' · ' + esc(me.email || '') + '</p>'
        : '<div class="ar-guestline"><p>' + esc(t('أنت تلعب كضيف. أنشئ حسابًا دائمًا (13 عامًا أو أكثر) لتحفظ تقدّمك وتنشر تعليقات وتشارك في التحديات. تقدّمك المحلي ينتقل تلقائيًا.',
              'You are playing as a guest. Create a permanent account (13+) to keep progress, post comments and join challenges. Local progress moves with you.')) + '</p>' +
          '<button type="button" class="ar-btn pri" data-act="register">' + esc(t('أنشئ حسابًا دائمًا', 'Create a permanent account')) + '</button></div>') +
      (me.registered
        ? '<section class="ar-card" id="ar-notifs"><div class="ar-row ar-sp"><h2 class="ar-h2" style="margin:0">' + esc(t('الإشعارات', 'Notifications')) + '</h2>' +
          '<button type="button" class="ar-btn sm" data-act="notifs-read">' + esc(t('تعليم الكل كمقروء', 'Mark all as read')) + '</button></div>' +
          '<div class="ar-list" id="ar-notifs-list"><p class="ar-muted" style="margin:0">' + esc(t('جارٍ تحميل الإشعارات…', 'Loading notifications…')) + '</p></div></section>'
        : '') +
      '<form class="ar-form ar-profile-form" novalidate>' +
        '<label>' + esc(t('الاسم الظاهر', 'Display name')) + '<input type="text" name="display_name" maxlength="24" value="' + esc(p.display_name) + '" autocomplete="nickname"></label>' +
        '<label>' + esc(t('المعرّف @ (أحرف إنجليزية وأرقام و_)', 'Handle @ (letters, numbers, _)')) + '<input type="text" name="handle" maxlength="20" value="' + esc(p.handle) + '" autocomplete="username" spellcheck="false"></label>' +
        '<div class="ar-avpick"><span>' + esc(t('الصورة', 'Picture')) + '</span>' +
          AVATARS.map(function (id) {
            var url = id ? avatarUrl({ avatar_id: id, display_name: p.display_name }) : avatarUrl({ avatar_id: '', display_name: p.display_name });
            return '<button type="button" data-av="' + esc(id) + '" class="' + (!p.avatar_url && p.avatar_id === id ? 'on' : '') + '" aria-label="' + esc(id || t('تلقائية', 'Auto')) + '"><img src="' + esc(url) + '" alt=""></button>';
          }).join('') + '</div>' +
        '<div class="ar-avup">' +
          '<label class="ar-btn sm ar-avup-btn">📷 ' + esc(p.avatar_url ? t('غيّر صورتك', 'Change your photo') : t('ارفع صورتك', 'Upload your photo')) +
            '<input type="file" accept="image/jpeg,image/png,image/webp" id="ar-av-file" hidden></label>' +
          (p.avatar_url ? '<button type="button" class="ar-link" data-act="av-remove">' + esc(t('إزالة الصورة', 'Remove photo')) + '</button>' : '') +
          '<span class="ar-muted">' + esc(t('JPG أو PNG. نُقصّها مربعة ونعرضها على كل أجهزتك وبطاقتك العامة.', 'JPG or PNG. We crop it square and show it on every device and on your public card.')) + '</span>' +
        '</div>' +
        '<label class="ar-check"><input type="checkbox" name="is_public"' + (p.is_public ? ' checked' : '') + '> ' + esc(t('ملفي عام يراه الآخرون', 'My profile is public')) + '</label>' +
        '<div class="ar-form-row"><button type="submit" class="ar-btn pri">' + esc(t('احفظ التغييرات', 'Save changes')) + '</button><span class="ar-form-msg" role="status"></span></div>' +
      '</form>' +
      (me.registered ? '<p class="ar-dangerzone"><button type="button" class="ar-link" data-act="delete-account">' + esc(t('حذف حسابي وجميع بياناتي', 'Delete my account and all my data')) + '</button></p>' : '') +
    '</section>';
    root.innerHTML = html;

    var chosen = p.avatar_id;
    root.querySelectorAll('[data-av]').forEach(function (b) {
      b.addEventListener('click', function () {
        chosen = b.getAttribute('data-av');
        root.querySelectorAll('[data-av]').forEach(function (x) { x.classList.toggle('on', x === b); });
      });
    });
    var fIn = root.querySelector('#ar-av-file');
    if (fIn) fIn.addEventListener('change', function () {
      var f = fIn.files && fIn.files[0];
      if (!f) return;
      if (!state.me || !state.me.profile) { toast(t('انتظر لحظة ثم أعد المحاولة.', 'Wait a moment and try again.'), true); return; }
      if (f.size > 12 * 1024 * 1024) { toast(t('الصورة كبيرة جدًا (الحد 12 ميغابايت).', 'That image is too big (12 MB max).'), true); return; }
      toast(t('جارٍ رفع الصورة…', 'Uploading your picture…'));
      var uid = state.me.profile.id;
      var oldUrl = state.me.profile.avatar_url || '';
      var newUrl = '';
      resizeImage(f).then(function (blob) {
        return uploadAvatarBlob(blob, uid);
      }).then(function (url) {
        newUrl = url;
        return rpc('update_profile', { p_avatar_url: url });
      }).then(function (d) {
        state.me = d;
        dispatch('mdn:me', d);
        if (oldUrl && oldUrl !== newUrl) deleteAvatarUrl(oldUrl, uid);
        toast(t('حُفظت صورتك ✓', 'Your picture is saved ✓'));
        renderAccountPanel(root);
      }).catch(function (err) {
        var code = (err && (err.code || err.message)) || '';
        toast(code === 'type' || code === 'read' ? t('اختر صورة JPG أو PNG.', 'Pick a JPG or PNG image.')
          : t('تعذّر رفع الصورة. حاول مرة أخرى.', 'Could not upload the picture. Try again.'), true);
        try { fIn.value = ''; } catch (e) {}
        /* the freshly uploaded file is not linked to the profile: drop it */
        if (newUrl) { var nu = newUrl; newUrl = ''; deleteAvatarUrl(nu, uid); }
      });
    });
    var avRm = root.querySelector('[data-act="av-remove"]');
    if (avRm) avRm.addEventListener('click', function () {
      avRm.disabled = true;
      var rmUid = state.me && state.me.profile ? state.me.profile.id : '';
      var rmUrl = state.me && state.me.profile ? (state.me.profile.avatar_url || '') : '';
      rpc('update_profile', { p_avatar_url: '' }).then(function (d) {
        state.me = d;
        dispatch('mdn:me', d);
        if (rmUrl) deleteAvatarUrl(rmUrl, rmUid);
        toast(t('أُزيلت الصورة.', 'Picture removed.'));
        renderAccountPanel(root);
      }).catch(function () {
        avRm.disabled = false;
        toast(t('تعذّر الحذف. حاول مرة أخرى.', 'Could not remove it. Try again.'), true);
      });
    });
    var cp = root.querySelector('[data-act="copy-profile"]');
    if (cp) cp.addEventListener('click', function () {
      copy(location.origin + profileUrl(p.short_id)).then(function () { toast(t('نُسخ رابط ملفك ✓', 'Profile link copied ✓')); });
    });
    var reg = root.querySelector('[data-act="register"]');
    if (reg) reg.addEventListener('click', function () { openAuth('register'); });
    var out = root.querySelector('[data-act="signout"]');
    if (out) out.addEventListener('click', function () {
      out.disabled = true;
      sb.auth.signOut().then(function () {
        sessionPromise = null; state.me = null; state.session = null;
        location.reload();
      }, function () { out.disabled = false; });
    });
    var form = root.querySelector('.ar-profile-form');
    if (form) form.addEventListener('submit', function (e) {
      e.preventDefault();
      var fd = new FormData(form);
      var msg = form.querySelector('.ar-form-msg');
      var btn = form.querySelector('button[type=submit]');
      btn.disabled = true;
      rpc('update_profile', {
        p_display_name: String(fd.get('display_name') || '').trim(),
        p_handle: String(fd.get('handle') || '').trim(),
        p_avatar_id: chosen,
        p_is_public: !!fd.get('is_public')
      }).then(function (d) {
        state.me = d;
        btn.disabled = false;
        toast(t('حُفظت التغييرات ✓', 'Saved ✓'));
        dispatch('mdn:me', d);
        renderAccountPanel(root);
      }).catch(function (err) {
        btn.disabled = false;
        var code = err.code || '';
        msg.textContent = code === 'handle_taken' ? t('هذا المعرّف محجوز. جرّب غيره.', 'That handle is taken. Try another.')
          : code === 'handle' ? t('المعرّف: 3–20 حرفًا إنجليزيًا أو رقمًا أو _، وليس كلمة محجوزة.', 'Handle: 3–20 letters, numbers or _, not a reserved word.')
          : code === 'name' ? t('الاسم قصير جدًا.', 'Name is too short.')
          : t('تعذّر الحفظ. حاول مرة أخرى.', 'Could not save. Try again.');
        msg.className = 'ar-form-msg bad';
      });
    });
    if (D.getElementById('ar-notifs-list')) loadNotifications(root);
    var readAll = root.querySelector('[data-act="notifs-read"]');
    if (readAll) readAll.addEventListener('click', function () {
      readAll.disabled = true;
      rpc('notifications_mark_read', {}).then(function () { state.unread = 0; renderAccountPanel(root); paintTopAuth(); injectNav(); }).catch(function () { readAll.disabled = false; });
    });
    var delAcc = root.querySelector('[data-act="delete-account"]');
    if (delAcc) delAcc.addEventListener('click', confirmDeleteAccount);
    if (location.hash === '#ar-notifs') {
      var nb = D.getElementById('ar-notifs');
      if (nb && nb.scrollIntoView) setTimeout(function () { nb.scrollIntoView({ behavior: 'smooth', block: 'start' }); }, 80);
    }
  }

  function loadNotifications(root) {
    var list = root && root.querySelector('#ar-notifs-list');
    if (!list) return;
    rpc('notifications_list', { p_limit: 12 }).then(function (d) {
      state.unread = (d && d.unread) || 0;
      var items = (d && d.items) || [];
      if (!items.length) {
        list.innerHTML = '<p class="ar-muted" style="margin:0">' + esc(t('لا إشعارات بعد.', 'No notifications yet.')) + '</p>';
        return;
      }
      list.innerHTML = items.map(function (n) {
        var pl = n.payload || {};
        var code = pl.code || '';
        var txt, ic = '🔔';
        if (n.type === 'challenge_turn') { ic = '⚔'; txt = t('دورك في تحدي — أكمل جولتك', 'Your turn in a challenge — play your round'); }
        else if (n.type === 'challenge_completed') {
          ic = pl.result === 'win' ? '🏆' : pl.result === 'draw' ? '🤝' : '⚔';
          txt = pl.result === 'win' ? t('فزت في تحدي', 'You won a challenge') : pl.result === 'draw' ? t('تعادل في تحدي', 'You drew a challenge') : t('خسرت في تحدي', 'You lost a challenge');
        } else if (n.type === 'challenge_accepted') {
          ic = '⚔'; txt = t('قبل لاعب تحديك المفتوح — بانتظار نتيجته', 'A player accepted your open challenge — waiting for their score');
        } else { txt = t('إشعار', 'Notification'); }
        var inner = '<span class="ar-av sm" style="display:grid;place-items:center;font-size:13px;color:#8b96b4">' + ic + '</span>' +
          '<span class="ar-nm"><b>' + esc(txt) + '</b><small>' + esc(dateStr(n.created_at)) + '</small></span>' +
          '<span class="ar-val">' + (n.read ? '' : '<i class="ar-chip" style="color:#8ef0c0;border-color:rgba(142,240,192,.3)">' + esc(t('جديد', 'New')) + '</i>') + '</span>';
        return code
          ? '<a class="ar-item" href="' + arenaPath() + '?c=' + encodeURIComponent(code) + '">' + inner + '</a>'
          : '<span class="ar-item">' + inner + '</span>';
      }).join('');
    }).catch(function () {
      list.innerHTML = '<p class="ar-muted" style="margin:0">' + esc(t('تعذّر تحميل الإشعارات الآن.', 'Notifications could not load right now.')) + '</p>';
    });
  }

  function confirmDeleteAccount() {
    var box = modalShell('<h2>' + esc(t('حذف الحساب', 'Delete account')) + '</h2>' +
      '<p class="ar-msg-line">' + esc(t('سيُحذف حسابك وملفك وتعليقاتك ونتائجك وتحدياتك نهائيًا. لا يمكن التراجع عن هذا الإجراء.', 'Your account, profile, comments, scores and challenges will be removed for good. This cannot be undone.')) + '</p>' +
      '<div class="ar-form-row"><button type="button" class="ar-btn danger" data-act="del-yes">' + esc(t('حذف حسابي نهائيًا', 'Delete my account for good')) + '</button>' +
      '<button type="button" class="ar-btn" data-act="del-no">' + esc(t('إلغاء', 'Cancel')) + '</button></div>' +
      '<p class="ar-form-msg bad" role="status"></p>');
    box.querySelector('[data-act="del-no"]').addEventListener('click', closeModal);
    var yes = box.querySelector('[data-act="del-yes"]');
    yes.addEventListener('click', function () {
      yes.disabled = true;
      rpc('delete_account', { p_confirmation: 'delete' }).then(function () {
        closeModal();
        toast(t('حُذف حسابك.', 'Your account was deleted.'));
        var home = (AR ? '/ar' : '') + '/play/';
        try {
          sb.auth.signOut().then(function () { location.href = home; }, function () { location.href = home; });
        } catch (e) { location.href = home; }
      }).catch(function () {
        yes.disabled = false;
        box.querySelector('.ar-form-msg').textContent = t('تعذّر حذف الحساب الآن. حاول مرة أخرى.', 'Could not delete the account right now. Try again.');
      });
    });
  }
  var GAMES = null;
  function loadGames() {
    if (GAMES) return Promise.resolve(GAMES);
    return fetch('/play/games.json').then(function (r) { return r.json(); }).then(function (list) {
      GAMES = Array.isArray(list) ? list : [];
      return GAMES;
    });
  }
  function openCreateChallenge(slug, title) {
    ensureSession().then(function () {
      return loadGames();
    }).then(function (games) {
      var others = games.filter(function (g) { return g.slug !== slug; });
      function optionsHtml(sel) {
        return '<option value="">' + esc(t('اختر لعبة…', 'Pick a game…')) + '</option>' + others.map(function (g) {
          return '<option value="' + esc(g.slug) + '"' + (g.slug === sel ? ' selected' : '') + '>' + esc(g.title) + '</option>';
        }).join('');
      }
      var picks = [];
      while (picks.length < 2 && others.length) {
        var cand = others[Math.floor(Math.random() * others.length)].slug;
        if (picks.indexOf(cand) < 0) picks.push(cand);
      }
      var box = modalShell('<h2>' + esc(t('تحدَّ صديقًا', 'Challenge a friend')) + '</h2>' +
        '<p class="ar-msg-line">' + esc(t('العب أولًا لتسجّل نتيجتك، ثم انسخ الرابط وأرسله لصديق. من يسجّل نتيجة أعلى يفوز.',
          'Play first to post your score, then copy the link and send it. Highest score wins.')) + '</p>' +
        '<form class="ar-form" novalidate>' +
          '<div class="ar-mode">' +
            '<label class="ar-radio"><input type="radio" name="mode" value="single" checked> <span>' + esc(t('لعبة واحدة', 'One game')) + '<small>' + esc(title || slug) + '</small></span></label>' +
            '<label class="ar-radio"><input type="radio" name="mode" value="series"> <span>' + esc(t('الأفضل من 3 ألعاب', 'Best of 3 games')) + '<small>' + esc(t('ثلاث ألعاب مختلفة', 'Three different games')) + '</small></span></label>' +
          '</div>' +
          '<div class="ar-series" hidden>' +
            '<label>' + esc(t('اللعبة الثانية', 'Game 2')) + '<select name="g2">' + optionsHtml(picks[0]) + '</select></label>' +
            '<label>' + esc(t('اللعبة الثالثة', 'Game 3')) + '<select name="g3">' + optionsHtml(picks[1]) + '</select></label>' +
          '</div>' +
          '<label>' + esc(t('صلاحية التحدي', 'Challenge expires in')) + '<select name="days"><option value="1">' + esc(t('يوم واحد', '1 day')) + '</option><option value="3">' + esc(t('3 أيام', '3 days')) + '</option><option value="7" selected>' + esc(t('7 أيام', '7 days')) + '</option></select></label>' +
          '<div class="ar-form-row"><button type="submit" class="ar-btn pri">' + esc(t('أنشئ التحدي والعب', 'Create and play')) + '</button></div>' +
          '<p class="ar-form-msg" role="status"></p>' +
        '</form>');
      var form = box.querySelector('form');
      form.querySelectorAll('input[name=mode]').forEach(function (r) {
        r.addEventListener('change', function () {
          form.querySelector('.ar-series').hidden = form.querySelector('input[name=mode]:checked').value !== 'series';
        });
      });
      form.addEventListener('submit', function (e) {
        e.preventDefault();
        var fd = new FormData(form);
        var mode = String(fd.get('mode') || 'single');
        var slugs = [slug];
        var msg = form.querySelector('.ar-form-msg');
        if (mode === 'series') {
          var g2 = String(fd.get('g2') || ''), g3 = String(fd.get('g3') || '');
          if (!g2 || !g3 || g2 === g3 || g2 === slug || g3 === slug) {
            msg.textContent = t('اختر لعبتين مختلفتين عن اللعبة الأولى.', 'Pick two different games, different from the first.'); msg.className = 'ar-form-msg bad'; return;
          }
          slugs.push(g2, g3);
        }
        var btn = form.querySelector('button[type=submit]');
        btn.disabled = true;
        rpc('create_challenge', { p_slugs: slugs, p_days: parseInt(fd.get('days') || '7', 10) }).then(function (d) {
          if (!d || !d.ok) throw new Error('create');
          var rd = d.rounds[0];
          location.href = rd.play_path + '?c=' + encodeURIComponent(d.code) + '&r=' + encodeURIComponent(rd.round_id) + (AR ? '&lang=ar' : '');
        }).catch(function () {
          btn.disabled = false;
          msg.textContent = t('تعذّر إنشاء التحدي. حاول مرة أخرى.', 'Could not create the challenge. Try again.');
          msg.className = 'ar-form-msg bad';
        });
      });
    }).catch(function () {
      toast(t('تعذّر تجهيز التحدي الآن.', 'Could not prepare the challenge now.'), true);
    });
  }

  function injectGameCta() {
    var slug = slugFromPath();
    if (!slug || /\/play\/[a-z0-9-]+\/play\/?$/.test(location.pathname)) return;
    var box = D.querySelector('[data-reviews]');
    if (!box) return;
    var sec = box.closest ? box.closest('section') : null;
    if (!sec || D.getElementById('ar-game-cta')) return;
    var title = gameTitleFromPage();
    var cta = D.createElement('section');
    cta.id = 'ar-game-cta';
    cta.className = 'ar-cta';
    cta.innerHTML = '<div><b>' + esc(t('تحدَّ صديقًا في ' + title, 'Challenge a friend in ' + title)) + '</b>' +
      '<p>' + esc(t('سجّل نتيجتك، أرسل رابطًا، ودع صديقك يحاول تجاوزها.', 'Post your score, send a link, and let a friend try to beat it.')) + '</p></div>' +
      '<button type="button" class="ar-btn pri">' + esc(t('⚔ ابدأ تحديًا', '⚔ Start a challenge')) + '</button>';
    cta.querySelector('button').addEventListener('click', function () { openCreateChallenge(slug, title); });
    sec.parentNode.insertBefore(cta, sec);
  }

  /* ------------------------------------------------------ score + challenge hook */
  var ctx = null;
  function challengeBanner(text, bad) {
    var b = D.getElementById('ar-challenge-bar');
    if (!b) {
      b = D.createElement('div');
      b.id = 'ar-challenge-bar';
      b.innerHTML = '<span class="ar-cb-text"></span><a class="ar-cb-back" href="' + arenaPath() + '?c=' + encodeURIComponent((ctx && ctx.code) || '') + '">' + esc(t('التحدي', 'Challenge')) + '</a>';
      D.body.appendChild(b);
    }
    b.querySelector('.ar-cb-text').textContent = text;
    b.className = bad ? 'bad' : '';
    b.style.display = 'flex';
  }
  function chainErrorMessage(code) {
    var map = {
      auth: t('تعذّر تجهيز الجلسة.', 'Could not set up your session.'),
      expired: t('انتهت صلاحية هذا التحدي.', 'This challenge has expired.'),
      closed: t('انتهى هذا التحدي.', 'This challenge is closed.'),
      attempts: t('استنفدت محاولاتك في هذه الجولة.', 'You used all attempts for this round.'),
      score_range: t('النتيجة غير مقبولة.', 'That score was not accepted.'),
      not_participant: t('هذا التحدي ليس لك.', 'This challenge is not yours.'),
      round_not_found: t('الجولة غير موجودة.', 'Round not found.'),
      not_found: t('لم نجد هذا التحدي.', 'Challenge not found.')
    };
    return map[code] || t('تعذّر إرسال النتيجة. حاول مرة أخرى.', 'Could not send the score. Try again.');
  }
  function submitChallengeScore(roundId, score) {
    if (!ctx || ctx.done || ctx.sending) return;
    ctx.sending = true;
    challengeBanner(t('جارٍ إرسال نتيجتك…', 'Sending your score…'));
    rpc('submit_challenge_result', { p_round: roundId, p_score: Math.max(0, Math.round(Number(score) || 0)) }).then(function (d) {
      ctx.done = true;
      challengeBanner(t('تم إرسال النتيجة ✓', 'Score sent ✓'));
      setTimeout(function () {
        location.href = arenaPath() + '?c=' + encodeURIComponent(ctx.code) + '&done=1';
      }, 700);
    }).catch(function (err) {
      ctx.sending = false;
      var code = (err && err.code) || '';
      if (code === 'score_range') { challengeBanner(chainErrorMessage(code), true); return; }
      challengeBanner(chainErrorMessage(code), true);
      setTimeout(function () {
        location.href = arenaPath() + '?c=' + encodeURIComponent(ctx.code);
      }, 1600);
    });
  }
  function setupChallengePlay(slug) {
    var q = new URLSearchParams(location.search);
    var code = q.get('c'), round = q.get('r');
    if (!code || !round) return;
    ctx = { code: code, round: round, slug: slug, sending: false, done: false };
    challengeBanner(t('تحدي: سجّل نتيجتك في هذه الجولة', 'Challenge: post your score for this round'));
    ensureSession().then(function () {
      return rpc('get_challenge', { p_code: code });
    }).then(function (d) {
      if (!d || !d.ok) throw new Error('not_found');
      var rd = null;
      (d.rounds || []).forEach(function (x) { if (x.round_id === round) rd = x; });
      if (!rd) { challengeBanner(t('هذه الجولة لا تخص هذا التحدي.', 'This round is not part of the challenge.'), true); return; }
      var title = rd.title || slug;
      var hint = d.mode === 'series'
        ? t('جولة ' + rd.round_no + ' من ' + d.rounds.length + ' — ' + title, 'Round ' + rd.round_no + ' of ' + d.rounds.length + ' — ' + title)
        : t('تحدي في ' + title, 'Challenge in ' + title);
      challengeBanner(t('تحدي: ' + hint + ' — العب وسجّل نتيجتك', 'Challenge: ' + hint + ' — play and post your score'));
    }).catch(function (err) {
      challengeBanner(chainErrorMessage((err && err.code) || (err && err.message) || ''), true);
    });
  }
  function hookScores(slug) {
    if (!W.MDN || typeof W.MDN.postScore !== 'function' || W.MDN.__socialWrapped) return;
    var orig = W.MDN.postScore;
    W.MDN.postScore = function (s, score, name) {
      var out = orig.apply(this, arguments);
      try {
        Promise.resolve(out).then(function (res) {
          if (res && res.rejected) return;
          var val = Math.max(0, Math.round(Number(score) || 0));
          if (ctx && ctx.slug === slug) submitChallengeScore(ctx.round, val);
          rpc('submit_score', { p_slug: s, p_score: val }).catch(function () {});
        });
      } catch (e) {}
      return out;
    };
    W.MDN.__socialWrapped = true;
  }

  /* --------------------------------------------------------------- nav link */
  function injectNav() {
    /* Arena-shell pages already carry the full nav, and game landing pages
       have their own small breadcrumb. Only the legacy top bar (the arcade
       hub) gets the extra links — and only links inside a <nav>, never
       leaderboard links in the page content (weekly board cards). */
    if (D.querySelector('.ar-top') || /^\/(?:ar\/)?play\/[a-z0-9-]+\/$/.test(location.pathname)) return;
    var lb = (AR ? '/ar' : '') + '/play/leaderboard/';
    var links = D.querySelectorAll('nav a[href="' + lb + '"]');
    for (var i = 0; i < links.length; i++) {
      var a = links[i];
      if (!a.parentNode || a.parentNode.querySelector('.ar-nav-link')) continue;
      var cm = D.createElement('a');
      cm.className = 'ar-nav-link';
      cm.href = (AR ? '/ar' : '') + '/play/community/';
      cm.textContent = t('المجتمع', 'Community');
      a.parentNode.insertBefore(cm, a.nextSibling);
      var l = D.createElement('a');
      l.className = 'ar-nav-link';
      l.href = arenaPath();
      l.textContent = t('⚔ التحديات', '⚔ Challenges');
      l.style.color = '#8ef0c0';
      a.parentNode.insertBefore(l, cm.nextSibling);
      if (state.me && state.me.profile && !a.parentNode.querySelector('.ar-nav-link.ar-nav-me')) {
        var pm = D.createElement('a');
        pm.className = 'ar-nav-link ar-nav-me';
        pm.href = profileUrl(state.me.profile.short_id);
        pm.textContent = t('ملفي', 'My profile');
        a.parentNode.insertBefore(pm, l.nextSibling);
      }
      if (state.me && state.me.registered && !a.parentNode.querySelector('.ar-nav-bell')) {
        var bl = D.createElement('a');
        bl.className = 'ar-nav-link ar-nav-bell';
        bl.href = (AR ? '/ar' : '') + '/play/me/#ar-notifs';
        bl.textContent = state.unread > 0 ? '🔔 ' + state.unread : '🔔';
        if (state.unread > 0) bl.style.color = '#ffd166';
        bl.title = t('الإشعارات', 'Notifications');
        var after = a.parentNode.querySelector('.ar-nav-me') || l;
        after.parentNode.insertBefore(bl, after.nextSibling);
      }
    }
  }

  /* --------------------------------------------------------------- arena hub */
  function isHubPage() {
    return /^\/(?:ar\/)?play\/$/.test(location.pathname);
  }
  function injectHubStrip() {
    if (!isHubPage()) return;
    var old = D.getElementById('ar-hub-strip');
    if (old && old.parentNode) old.parentNode.removeChild(old);
    var hero = D.querySelector('main .hero') || D.querySelector('header.hero');
    var anchor = hero || D.querySelector('main .top');
    if (!anchor || !anchor.parentNode) return;
    var me = state.me || {};
    var p = me.profile || null;
    /* Slim community banner: who you are + one clear next step. It sits after
       the weekly board and before the games list, so games stay first. */
    var copy = p
      ? '<a class="ar-hub-who" href="' + (AR ? '/ar' : '') + '/play/me/" title="' + esc(t('حسابي', 'My account')) + '"><span class="ar-ring"><img class="ar-av" alt="" src="' + esc(avatarUrl(p)) + '"></span>' +
        '<span class="ar-hub-copy"><span class="ar-eyebrow">MD NEXA ARENA</span>' +
        '<b>' + esc(p.display_name) + (me.registered ? '' : ' · ' + esc(t('ضيف', 'Guest'))) + '</b>' +
        '<span class="ar-muted">' + esc(t('المستوى ', 'Level ')) + p.level + ' · ' + fmt(p.xp) + ' XP' +
        (me.registered ? '' : ' — ' + esc(t('أنشئ حسابًا دائمًا (13+) لتحفظ تقدّمك وتشارك في التحديات.', 'create a permanent account (13+) to keep progress and join challenges.'))) + '</span></span></a>'
      : '<div class="ar-hub-who"><div class="ar-hub-copy"><p class="ar-eyebrow">MD NEXA ARENA</p>' +
        '<b>' + esc(t('تحدَّ صديقًا وارفع مستواك.', 'Challenge a friend. Level up your account.')) + '</b>' +
        '<p class="ar-muted">' + esc(t('أرسل تحديًا برابط، واجمع النقاط والأوسمة.', 'Send a challenge by link, and collect XP and badges.')) + '</p></div></div>';
    var actions = (p && me.registered
      ? '<a class="ar-btn pri" href="' + arenaPath() + '">' + esc(t('⚔ ابدأ تحديًا', '⚔ Start a challenge')) + '</a>' +
        '<a class="ar-btn" href="' + esc(profileUrl(p.short_id)) + '">' + esc(t('ملفي', 'My profile')) + '</a>'
      : (p
        ? '<button type="button" class="ar-btn pri" data-act="hub-register">' + esc(t('أنشئ حسابًا دائمًا', 'Create a permanent account')) + '</button>'
        : '<a class="ar-btn pri" href="' + arenaPath() + '">' + esc(t('⚔ ابدأ تحديًا', '⚔ Start a challenge')) + '</a>')) +
      '<a class="ar-btn" href="' + (AR ? '/ar' : '') + '/play/p/">' + esc(t('ابحث عن لاعب', 'Find a player')) + '</a>';
    var html = '<section class="ar-hub-strip" id="ar-hub-strip">' + copy + '<div class="ar-hub-actions">' + actions + '</div></section>';
    var wrap = D.createElement('div');
    wrap.innerHTML = html;
    var el = wrap.firstChild;
    var tools = D.querySelector('.tools');
    if (tools && tools.parentNode) tools.parentNode.insertBefore(el, tools);
    else anchor.parentNode.insertBefore(el, anchor.nextSibling);
    var btn = el.querySelector('[data-act="hub-register"]');
    if (btn) btn.addEventListener('click', function () { openAuth('register'); });
  }
  /* The arcade's legacy local-player pill (#mdn-fab, arcade-plus.js) is a
     second identity that overlaps content on phones. The Arena identity
     (hub strip, account chip) replaces it, so remove it when the arena is on. */
  function syncFab() {
    var fab = D.getElementById('mdn-fab');
    if (fab && fab.parentNode) fab.parentNode.removeChild(fab);
  }
  function injectHubCardStats() {
    if (!isHubPage()) return;
    var cards = [].slice.call(D.querySelectorAll('article.card[data-slug]')).filter(function (c) {
      return !c.querySelector('.ar-card-stats');
    });
    if (!cards.length) return;
    var slugs = cards.map(function (c) { return c.getAttribute('data-slug'); }).filter(Boolean);
    if (!slugs.length) return;
    rpc('game_stats', { p_slugs: slugs }).then(function (d) {
      var map = d || {};
      cards.forEach(function (card) {
        var st = map[card.getAttribute('data-slug')];
        if (!st) return;
        if (Number(st.comments) > 0 && st.stars) {
          var scEl = card.querySelector('.cover .score');
          if (scEl) {
            scEl.textContent = '★ ' + Number(st.stars).toFixed(1);
            scEl.title = t('متوسط نجوم تقييمات اللاعبين', 'Average star rating from player comments');
          }
        }
        var parts = [];
        if (Number(st.comments) > 0) parts.push('💬 ' + fmt(st.comments));
        if (Number(st.players) > 0) parts.push('🎮 ' + fmt(st.players));
        if (!parts.length) return;
        var body = card.querySelector('.body');
        if (!body) return;
        var tag = D.createElement('span');
        tag.className = 'ar-card-stats';
        tag.textContent = parts.join(' · ');
        tag.title = t('نشاط اللاعبين على هذه اللعبة: التعليقات واللاعبون أصحاب النتائج', 'Player activity on this game: comments and players with saved scores');
        var h3 = body.querySelector('h3');
        if (h3 && h3.parentNode) h3.parentNode.insertBefore(tag, h3.nextSibling);
        else body.appendChild(tag);
      });
    }).catch(function () {});
  }

  /* ---------------------------------------------------------------- bootstrap */
  function boot() {
    ensureCss();
    readyPromise = ensureSession().then(function () {
      return refreshMe();
    }).then(function () {
      maybeImportLegacy();
      maybeSyncLocalAvatar();
      if (state.me && state.me.registered) {
        return rpc('notifications_list', { p_limit: 1 }).then(function (d) {
          state.unread = (d && d.unread) || 0;
        }).catch(function () {});
      }
    }).catch(function () {
      state.me = null;
    }).then(function () {
      state.ready = true;
      injectNav();
      injectGameCta();
      injectHubStrip();
      injectHubCardStats();
      syncFab();
      paintTopAuth();
      D.addEventListener('mdn:me', syncFab);
      D.addEventListener('mdn:auth', paintTopAuth);
      D.addEventListener('mdn:me', paintTopAuth);
      if (isHubPage()) {
        D.addEventListener('mdn:auth', function () { injectNav(); injectHubStrip(); syncFab(); });
      }
      var qs = new URLSearchParams(location.search);
      if (qs.get('reset') === '1' && state.session) {
        openAuth('newpass');
        try { history.replaceState(null, '', location.pathname); } catch (e) {}
      } else if (qs.get('welcome') === '1' && state.me && state.me.registered) {
        toast(t('تم تأكيد بريدك ✓', 'Email confirmed ✓'));
        try { history.replaceState(null, '', location.pathname); } catch (e) {}
      }
      var slug = slugFromPath();
      // Only a real play page counts as a play (not the landing page).
      var playPage = /^\/(?:ar\/)?play\/[a-z0-9-]+\/play\/?$/.test(location.pathname);
      if (slug && playPage) {
        ensureSession().then(function () {
          return rpc('record_play', { p_slug: slug });
        }).catch(function () {});
        setupChallengePlay(slug);
        if (D.readyState === 'complete') hookScores(slug);
        else W.addEventListener('load', function () { hookScores(slug); });
      } else if (slug && /^\/(?:ar\/)?play\/[a-z0-9-]+\/$/.test(location.pathname)) {
        /* Landing page with the game inside: its scores go to the arena too. */
        if (D.readyState === 'complete') hookScores(slug);
        else W.addEventListener('load', function () { hookScores(slug); });
      }
      dispatch('mdn:social-ready', { enabled: true });
      if (readyDone) { var done = readyDone; readyDone = null; done(true); }
    });
  }

  /* ---------------------------------------------------------- app shell (v4) */
  var NAV = [
    { key: 'games', href: '/play/', en: 'Games', ar: 'الألعاب' },
    { key: 'community', href: '/play/community/', en: 'Community', ar: 'المجتمع' },
    { key: 'arena', href: '/play/c/', en: 'Arena', ar: 'الأرينا' },
    { key: 'board', href: '/play/leaderboard/', en: 'Leaderboard', ar: 'الصدارة' },
    { key: 'players', href: '/play/p/', en: 'Players', ar: 'اللاعبون' }
  ];
  function navPath(href) { return AR ? '/ar' + href : href; }
  function topBar(active) {
    var links = NAV.map(function (n) {
      var on = n.key === active;
      return '<a href="' + navPath(n.href) + '"' + (on ? ' class="on" aria-current="page"' : '') + '>' + esc(t(n.ar, n.en)) + '</a>';
    }).join('');
    return '<header class="ar-top">' +
      '<a class="ar-brand" href="/"><span class="ar-logo" aria-hidden="true"><svg viewBox="0 0 24 24" width="15" height="15"><path d="M13 2 4 14h6l-1 8 9-12h-6z" fill="currentColor"/></svg></span>' +
      '<span class="ar-brand-t">MD Nexa<i>Arena</i></span></a>' +
      '<nav class="ar-nav" aria-label="' + esc(t('أقسام الأرينا', 'Arena sections')) + '">' + links + '</nav>' +
      '<div class="ar-top-auth" data-ar-top-auth></div></header>';
  }
  function paintTopAuth() {
    var boxes = D.querySelectorAll('[data-ar-top-auth]');
    if (!boxes.length) return;
    var me = state.me || {};
    var p = me.profile;
    var html = '';
    if (me.registered) {
      html += '<a class="ar-bell' + (state.unread > 0 ? ' has' : '') + '" href="' + (AR ? '/ar' : '') + '/play/me/#ar-notifs" title="' + esc(t('الإشعارات', 'Notifications')) + '" aria-label="' + esc(t('الإشعارات', 'Notifications')) + '">🔔' +
        (state.unread > 0 ? '<b>' + Math.min(99, state.unread) + '</b>' : '') + '</a>';
    }
    if (p) {
      html += '<a class="ar-mechip" href="' + (AR ? '/ar' : '') + '/play/me/" title="' + esc(t('حسابي', 'My account')) + '">' +
        '<img alt="" src="' + esc(avatarUrl(p)) + '"><span><b>' + esc(p.display_name) + '</b><small>' + esc(t('مستوى ', 'Level ')) + p.level + ' · ' + fmt(p.xp) + ' XP</small></span></a>';
    } else {
      html += '<button type="button" class="ar-btn sm pri" data-ar-signin>' + esc(t('دخول', 'Sign in')) + '</button>';
    }
    for (var i = 0; i < boxes.length; i++) {
      boxes[i].innerHTML = html;
      var b = boxes[i].querySelector('[data-ar-signin]');
      if (b) b.addEventListener('click', function () { openAuth('login'); });
    }
  }
  function foot() {
    var alt = (AR ? (location.pathname.replace(/^\/ar/, '') || '/') : '/ar' + location.pathname) + location.search;
    return '<footer class="ar-foot"><span><b>MD Nexa</b> Arena</span><span class="ar-foot-l">' +
      '<a href="' + navPath('/play/') + '">' + esc(t('الألعاب', 'Games')) + '</a>' +
      '<a href="' + navPath('/play/community/') + '">' + esc(t('المجتمع', 'Community')) + '</a>' +
      '<a href="' + navPath('/play/c/') + '">' + esc(t('التحديات', 'Challenges')) + '</a>' +
      '<a href="' + navPath('/play/leaderboard/') + '">' + esc(t('الصدارة', 'Leaderboard')) + '</a>' +
      '<a href="' + navPath('/play/p/') + '">' + esc(t('اللاعبون', 'Players')) + '</a>' +
      '<a href="' + navPath('/play/help/') + '">' + esc(t('المساعدة', 'Help')) + '</a>' +
      '<a href="' + navPath('/contact/') + '">' + esc(t('تواصل', 'Contact')) + '</a>' +
      '<a href="' + (AR ? '/ar/play/me/' : '/play/me/') + '">' + esc(t('حسابي', 'My account')) + '</a>' +
      '<a href="' + esc(alt) + '" hreflang="' + (AR ? 'en' : 'ar') + '" lang="' + (AR ? 'en' : 'ar') + '">' + (AR ? 'English' : 'العربية') + '</a>' +
      '</span></footer>';
  }

  api = {
    enabled: enabled, ar: AR, t: t, esc: esc, fmt: fmt, dateStr: dateStr,
    rpc: rpc, publicRpc: publicRpc, weekBoard: weekBoard, client: null, ensureSession: ensureSession, refreshMe: refreshMe,
    me: function () { return state.me; }, state: state,
    openAuth: openAuth, closeModal: closeModal, errText: errText,
    avatarUrl: avatarUrl, profileUrl: profileUrl, challengeUrl: challengeUrl, arenaPath: arenaPath,
    shareRow: shareRow,
    copy: copy, toast: toast, renderAccountPanel: renderAccountPanel,
    topBar: topBar, foot: foot, paintTopAuth: paintTopAuth,
    openCreateChallenge: openCreateChallenge, readyPromise: function () { return readyPromise; }
  };
  W.MDNSocial = api;

  if (!enabled) {
    W.MDNComments = W.MDNComments || { takeover: false, enabled: false };
    return;
  }

  /* The Supabase client library (223 KB) loads only when the layer is enabled,
     so the public site pays nothing while config.js is still empty. */
  function loadVendor() {
    if (W.supabase && typeof W.supabase.createClient === 'function') return Promise.resolve();
    return new Promise(function (resolve, reject) {
      var s = D.createElement('script');
      s.src = '/play/social/vendor/supabase.js?v=2.121.0';
      s.async = true;
      s.onload = function () {
        if (W.supabase && typeof W.supabase.createClient === 'function') resolve();
        else reject(new Error('vendor'));
      };
      s.onerror = function () { reject(new Error('vendor')); };
      (D.head || D.documentElement).appendChild(s);
    });
  }
  function failStart() {
    enabled = false; api.enabled = false;
    try { if (W.MDNComments) { W.MDNComments.takeover = false; W.MDNComments.enabled = false; } } catch (e) {}
    dispatch('mdn:social-failed', {});
    if (readyDone) { var done = readyDone; readyDone = null; done(false); }
  }
  /* Landing pages: the old local "Rate this game" stars give way to the
     player comment stars when the arena is on. Works without the library. */
  function harmonizeRating() {
    if (!/^\/(?:ar\/)?play\/[a-z0-9-]+\/$/.test(location.pathname)) return;
    var rate = D.querySelector('[data-rate]');
    if (!rate) return;
    var card = rate.closest ? rate.closest('.card') : null;
    if (!card) return;
    card.innerHTML = '<h2>' + esc(t('قيّم اللعبة', 'Rate this game')) + '</h2>' +
      '<p class="ar-muted" style="margin:0">' + esc(t('التقييم بالنجوم صار جزءًا من تعليقات اللاعبين: اختر نجومك واكتب رأيك في قسم «آراء اللاعبين» أسفل الصفحة، والمتوسط يظهر على بطاقة اللعبة.', 'Star ratings now live in the player comments: pick your stars and write your view in the “Player reviews & comments” section below. The average shows on the game card.')) + '</p>' +
      '<p style="margin:10px 0 0"><button type="button" class="ar-btn sm" data-act="go-reviews">' + esc(t('اذهب إلى التعليقات ↓', 'Go to comments ↓')) + '</button></p>';
    var b = card.querySelector('[data-act="go-reviews"]');
    if (b) b.addEventListener('click', function () {
      var sec = D.getElementById('reviews') || D.querySelector('[data-reviews]');
      if (sec && sec.scrollIntoView) sec.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  }
  /* Landing pages used to end with the reviews panel, after scores, FAQ,
     related links and more games. Move it right under the "Rate this game"
     card so the comments are easy to find and the chat stays active. */
  function moveReviews() {
    if (!/^\/(?:ar\/)?play\/[a-z0-9-]+\/$/.test(location.pathname)) return;
    var rev = D.getElementById('reviews');
    if (!rev) return;
    var rate = D.querySelector('[data-rate]');
    var card = rate && rate.closest ? rate.closest('.card') : null;
    if (card && card.parentNode && rev.previousElementSibling !== card) {
      card.parentNode.insertBefore(rev, card.nextSibling);
    }
  }
  function initLanding() {
    /* game-view.js builds the tabbed layout on game pages; leave it alone */
    if (W.MDNGameView && W.MDNGameView.enabled) return;
    moveReviews(); harmonizeRating();
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', initLanding);
  else initLanding();
  W.addEventListener('load', initLanding);

  function start() {
    readyPromise = new Promise(function (resolve) { readyDone = resolve; });
    function begin() {
      loadVendor().then(function () {
        try {
          sb = W.supabase.createClient(CFG.url, CFG.anonKey, {
            auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true }
          });
          api.client = sb;
          sb.auth.onAuthStateChange(function (evt) {
            if (evt === 'SIGNED_OUT') { sessionPromise = null; state.session = null; state.me = null; }
            if (evt === 'SIGNED_IN' || evt === 'USER_UPDATED' || evt === 'TOKEN_REFRESHED') {
              setTimeout(function () {
                if (sessionPromise) refreshMe().then(maybeImportLegacy).then(maybeSyncLocalAvatar).catch(function () {});
              }, 0);
            }
          });
        } catch (e) { failStart(); return; }
        if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', boot);
        else boot();
      }).catch(failStart);
    }
    /* Landing pages load the 223 KB client library only when the visitor gets
       near the comments section (or after 10 seconds). Every other page loads
       it at once. */
    var landing = /^\/(?:ar\/)?play\/[a-z0-9-]+\/$/.test(location.pathname);
    var target = D.getElementById('reviews') || D.querySelector('[data-reviews]');
    if (landing && target && 'IntersectionObserver' in W) {
      var begun = false;
      var io = null;
      var once = function () {
        if (begun) return;
        begun = true;
        try { if (io) io.disconnect(); } catch (e) {}
        begin();
      };
      io = new W.IntersectionObserver(function (entries) {
        for (var i = 0; i < entries.length; i++) { if (entries[i].isIntersecting) { once(); return; } }
      }, { rootMargin: '900px 0px' });
      io.observe(target);
      setTimeout(once, 10000);
    } else {
      begin();
    }
  }
  start();
})();
