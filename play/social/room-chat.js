/* MD Nexa Arena — small room chat for Futtobe and Net Shooter rooms.
 *
 * Stage 4, option A of the redesign plan:
 *   - one public chat inside each game room only (no public lobby, no DMs,
 *     no pictures); the room id comes from the game itself (Futtobe room code,
 *     Net Shooter host id);
 *   - last 5 messages, four quick messages and a short free line (60 chars);
 *   - limits, blocked words and reports run on the server (migration 017,
 *     room_chat_send / room_chat_recent / room_chat_report);
 *   - new messages arrive through Supabase Realtime (room_messages INSERT);
 *   - a moderator deletes or restores a message from /play/mod/.
 *
 * The widget sits in the play page (.pshell) above the game iframe, so it
 * stays visible in fullscreen and never touches the game code.
 */
(function () {
  'use strict';
  var W = window, D = document;
  var m = /^\/(?:ar\/)?play\/(futtobe|net-shooter)\/play\/?$/.exec(location.pathname);
  if (!m) return;
  var GAME = m[1];
  var S = W.MDNSocial;
  var AR = (D.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0 || /[?&]lang=ar\b/.test(location.search);
  function t(ar, en) { return AR ? ar : en; }

  var CODE_FUTTOBE = /^[A-HJ-NP-Z2-9]{16}$/;
  var CODE_NET = /^[a-f0-9]{8,64}$/;
  var st = {
    room: '', msgs: [], own: {}, reported: {}, badge: 0, open: false, busy: false,
    ch: null, chRoom: '', ready: null, readyDone: false, root: null, els: {}
  };

  function el(tag, cls, text) {
    var e = D.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function clientId() {
    var k = 'mdn_roomchat_client', v = '';
    try { v = localStorage.getItem(k) || ''; } catch (e) {}
    if (!/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(v)) {
      try { v = crypto.randomUUID(); } catch (e) {}
      if (!v || v.length < 32) {
        v = 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function (c) {
          var r = Math.random() * 16 | 0;
          return (c === 'x' ? r : (r & 3 | 8)).toString(16);
        });
      }
      try { localStorage.setItem(k, v); } catch (e) {}
    }
    return v.toLowerCase();
  }
  function saved(json, key) {
    try { var o = JSON.parse(localStorage.getItem(json) || '{}'); return o && o[key]; } catch (e) { return ''; }
  }
  function nickname() {
    var n = GAME === 'futtobe' ? saved('futtobe', 'name') : saved('net-shooter-settings', 'playerName');
    if (!n && S && S.me) { try { var me = S.me(); if (me) n = me.display_name || me.handle || ''; } catch (e) {} }
    n = String(n || '').replace(/[\u0000-\u001f<>]/g, '').replace(/\s+/g, ' ').trim().slice(0, 16);
    return n || t('لاعب', 'Player');
  }
  function hhmm(iso) {
    try {
      var d = new Date(iso);
      if (isNaN(d.getTime())) return '';
      return d.toLocaleTimeString(AR ? 'ar' : 'en', { hour: '2-digit', minute: '2-digit' });
    } catch (e) { return ''; }
  }
  function errText(code) {
    switch (code) {
      case 'empty': return t('اكتب رسالة أولًا.', 'Type a message first.');
      case 'long': return t('الرسالة طويلة: 60 حرفًا كحد أقصى.', 'Too long: 60 characters at most.');
      case 'blocked': return t('الرسالة فيها كلمة أو رابط غير مسموح.', 'That message has a blocked word or link.');
      case 'rate_5': return t('تمهل قليلًا: رسالة واحدة كل 5 ثوانٍ.', 'Slow down: one message every 5 seconds.');
      case 'rate_hour': return t('وصلت الحد: 30 رسالة في الساعة.', 'Limit reached: 30 messages an hour.');
      case 'rate_room': return t('الغرفة مزدحمة الآن. جرّب بعد قليل.', 'This room is busy right now. Try again soon.');
      case 'rate': return t('بلاغات كثيرة خلال ساعة. جرّب لاحقًا.', 'Too many reports this hour. Try later.');
      case 'no_session': return t('تعذّر التحقق من الجلسة. أعد تحميل الصفحة.', 'Could not check your session. Reload the page.');
      case 'not_found': return t('الرسالة لم تعد موجودة.', 'That message is gone.');
      default: return t('تعذّر الإرسال. حاول مرة أخرى.', 'Could not send. Try again.');
    }
  }

  function ensureCss() {
    if (D.getElementById('mdn-roomchat-css')) return;
    var l = D.createElement('link');
    l.id = 'mdn-roomchat-css';
    l.rel = 'stylesheet';
    l.href = '/play/social/room-chat.css?v=1';
    (D.head || D.documentElement).appendChild(l);
  }
  function ensureReady() {
    if (!S || !S.enabled || typeof S.rpc !== 'function') return Promise.reject(new Error('social'));
    if (!st.ready) {
      st.ready = S.readyPromise().then(function () {
        if (!S.client) throw new Error('client');
        return S.ensureSession ? S.ensureSession().catch(function () {}) : null;
      }).then(function () { st.readyDone = true; });
    }
    return st.ready;
  }

  /* ------------------------------------------------------------ build UI */
  function build() {
    ensureCss();
    var root = el('div');
    root.id = 'mdn-roomchat';
    root.hidden = true;
    root.setAttribute('dir', AR ? 'rtl' : 'ltr');
    root.setAttribute('lang', AR ? 'ar' : 'en');

    var pill = el('button', 'rc-pill');
    pill.type = 'button';
    pill.id = 'rc-pill';
    pill.setAttribute('aria-expanded', 'false');
    pill.appendChild(el('span', null, '💬'));
    pill.appendChild(el('span', 'rc-pill-t', t('دردشة الغرفة', 'Room chat')));
    var badge = el('b', 'rc-badge');
    badge.hidden = true;
    pill.appendChild(badge);

    var box = el('section', 'rc-box');
    box.hidden = true;
    box.setAttribute('aria-label', t('دردشة الغرفة', 'Room chat'));
    var head = el('header', 'rc-head');
    head.appendChild(el('b', null, '💬 ' + t('دردشة الغرفة', 'Room chat')));
    head.appendChild(el('span', 'rc-pub', t('عامة · بلا رسائل خاصة', 'Public · no private messages')));
    var x = el('button', 'rc-x', '–');
    x.type = 'button';
    x.setAttribute('aria-label', t('تصغير الدردشة', 'Minimize chat'));
    x.title = t('تصغير', 'Minimize');
    head.appendChild(x);

    var list = el('ol', 'rc-list');
    list.setAttribute('role', 'log');
    list.setAttribute('aria-live', 'polite');
    list.setAttribute('aria-relevant', 'additions');
    var empty = el('p', 'rc-empty', t('لا رسائل بعد. قل GG!', 'No messages yet. Say GG!'));
    var quick = el('div', 'rc-quick');
    var qs = AR
      ? ['👍', 'لعبة جيدة', 'GG', 'انتظرني']
      : ['👍', 'Good game', 'GG', 'Wait for me'];
    qs.forEach(function (q) {
      var b = el('button', 'rc-q', q);
      b.type = 'button';
      b.setAttribute('data-q', q);
      quick.appendChild(b);
    });
    var form = el('form', 'rc-form');
    form.setAttribute('autocomplete', 'off');
    var input = el('input');
    input.id = 'rc-input';
    input.type = 'text';
    input.maxLength = 60;
    input.placeholder = t('رسالة قصيرة (60 حرفًا)', 'Short message (60 chars)');
    input.setAttribute('aria-label', t('رسالة الدردشة', 'Chat message'));
    input.setAttribute('autocomplete', 'off');
    input.setAttribute('enterkeyhint', 'send');
    var send = el('button', 'rc-send', t('إرسال', 'Send'));
    send.type = 'submit';
    form.appendChild(input);
    form.appendChild(send);
    var note = el('p', 'rc-note');
    note.id = 'rc-note';
    note.setAttribute('role', 'status');

    box.appendChild(head);
    box.appendChild(list);
    box.appendChild(empty);
    box.appendChild(quick);
    box.appendChild(form);
    box.appendChild(note);
    root.appendChild(pill);
    root.appendChild(box);

    var host = D.querySelector('.pshell');
    if (!host) { host = D.body; root.className = 'rc-fixed'; }
    host.appendChild(root);

    st.root = root;
    st.els = { pill: pill, badge: badge, box: box, list: list, empty: empty, input: input, send: send, note: note, x: x };

    pill.addEventListener('click', function () { setOpen(true); });
    x.addEventListener('click', function () { setOpen(false); });
    quick.addEventListener('click', function (e) {
      var b = e.target && e.target.closest ? e.target.closest('[data-q]') : null;
      if (b) sendText(b.getAttribute('data-q'));
    });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var v = input.value;
      sendText(v).then(function (ok) { if (ok && input.value.trim() === v.replace(/\s+/g, ' ').trim()) input.value = ''; });
    });
    list.addEventListener('click', function (e) {
      var b = e.target && e.target.closest ? e.target.closest('.rc-rep') : null;
      if (!b || b.disabled) return;
      reportMsg(+b.getAttribute('data-id'), b);
    });
  }

  function note(text, bad) {
    if (!st.els.note) return;
    st.els.note.textContent = text || '';
    st.els.note.className = 'rc-note' + (bad ? ' bad' : '');
  }
  function paintBadge() {
    var b = st.els.badge;
    if (!b) return;
    b.hidden = !st.badge;
    b.textContent = st.badge > 9 ? '9+' : String(st.badge);
  }
  function setOpen(open) {
    st.open = !!open;
    if (!st.els.box) return;
    st.els.box.hidden = !st.open;
    st.els.pill.hidden = st.open;
    st.els.pill.setAttribute('aria-expanded', st.open ? 'true' : 'false');
    if (st.open) {
      st.badge = 0;
      paintBadge();
      note('');
      loadRecent();
      if (st.room && (!st.ch || st.chRoom !== st.room)) subscribe();
    }
  }
  function setDisabled(dis) {
    if (st.els.send) st.els.send.disabled = !!dis;
    if (st.els.input) st.els.input.readOnly = !!dis;
  }

  /* ---------------------------------------------------------- list render */
  function renderList() {
    var list = st.els.list, empty = st.els.empty;
    if (!list) return;
    list.textContent = '';
    st.msgs.forEach(function (msg) {
      var li = el('li', 'rc-item' + (msg.mine ? ' mine' : ''));
      li.setAttribute('data-id', String(msg.id));
      var nick = el('b', 'rc-nick', msg.nickname + (msg.mine ? t(' (أنت)', ' (you)') : ''));
      var body = el('span', 'rc-body', msg.body);
      li.appendChild(nick);
      li.appendChild(body);
      var hm = hhmm(msg.created_at);
      if (hm) {
        var tm = el('time', null, hm);
        tm.dateTime = msg.created_at;
        li.appendChild(tm);
      }
      if (!msg.mine) {
        var done = !!st.reported[msg.id];
        var r = el('button', 'rc-rep' + (done ? ' done' : ''), done ? '✓' : '⚑');
        r.type = 'button';
        r.setAttribute('data-id', String(msg.id));
        r.disabled = done;
        r.title = done ? t('أُرسل البلاغ', 'Reported') : t('إبلاغ عن الرسالة', 'Report this message');
        r.setAttribute('aria-label', r.title);
        li.appendChild(r);
      }
      list.appendChild(li);
    });
    if (empty) empty.hidden = st.msgs.length > 0;
  }
  function sortMsgs(list) {
    return list.sort(function (a, b) {
      var x = String(a.created_at || ''), y = String(b.created_at || '');
      if (x !== y) return x < y ? -1 : 1;
      return (a.id || 0) - (b.id || 0);
    });
  }
  function addMsg(msg, live) {
    if (!msg || msg.id == null) return;
    var id = +msg.id;
    for (var i = 0; i < st.msgs.length; i++) {
      if (st.msgs[i].id === id) {
        if (msg.mine && !st.msgs[i].mine) { st.msgs[i].mine = true; st.own[id] = true; renderList(); }
        return;
      }
    }
    if (msg.mine) st.own[id] = true;
    st.msgs.push({
      id: id, nickname: String(msg.nickname || t('لاعب', 'Player')).slice(0, 16),
      body: String(msg.body || '').slice(0, 60),
      created_at: msg.created_at || new Date().toISOString(),
      mine: !!msg.mine || !!st.own[id]
    });
    sortMsgs(st.msgs);
    if (st.msgs.length > 5) st.msgs = st.msgs.slice(-5);
    renderList();
    if (live && !st.msgs[st.msgs.length - 1].mine && !st.open) {
      st.badge = Math.min(10, st.badge + 1);
      paintBadge();
    }
  }
  function removeMsg(id) {
    id = +id;
    var before = st.msgs.length;
    st.msgs = st.msgs.filter(function (x) { return x.id !== id; });
    if (st.msgs.length !== before) renderList();
  }
  function hydrate(items, room) {
    if (room !== st.room || !items) return;
    var base = items.map(function (x) {
      if (x.mine) st.own[+x.id] = true;
      return { id: +x.id, nickname: x.nickname || t('لاعب', 'Player'), body: x.body || '', created_at: x.created_at, mine: !!x.mine || !!st.own[+x.id] };
    });
    var seen = {};
    base.forEach(function (x) { seen[x.id] = true; });
    st.msgs.forEach(function (x) { if (!seen[x.id]) base.push(x); });
    sortMsgs(base);
    st.msgs = base.slice(-5);
    renderList();
  }

  /* ------------------------------------------------------------ data calls */
  function loadRecent() {
    var room = st.room;
    if (!room) return;
    ensureReady().then(function () {
      return S.rpc('room_chat_recent', { p_game: GAME, p_room: room, p_client: clientId() });
    }).then(function (d) {
      if (d && d.items) hydrate(d.items, room);
    }).catch(function () {});
  }
  function sendText(raw) {
    var text = String(raw == null ? '' : raw).replace(/\s+/g, ' ').trim();
    if (!st.room) return Promise.resolve(false);
    if (!text) { note(errText('empty'), true); return Promise.resolve(false); }
    if (text.length > 60) { note(errText('long'), true); return Promise.resolve(false); }
    if (st.busy) return Promise.resolve(false);
    st.busy = true;
    setDisabled(true);
    note('');
    var room = st.room;
    return ensureReady().then(function () {
      return S.rpc('room_chat_send', {
        p_game: GAME, p_room: room, p_body: text, p_nickname: nickname(), p_client: clientId()
      });
    }).then(function (d) {
      if (room === st.room && d && d.message) addMsg(d.message, false);
      st.busy = false;
      setDisabled(false);
      return true;
    }).catch(function (e) {
      st.busy = false;
      setDisabled(false);
      note(errText((e && e.code) || ''), true);
      return false;
    });
  }
  function reportMsg(id, btn) {
    if (!id || st.reported[id]) return;
    btn.disabled = true;
    ensureReady().then(function () {
      return S.rpc('room_chat_report', { p_id: id, p_client: clientId() });
    }).then(function () {
      st.reported[id] = true;
      btn.textContent = '✓';
      btn.className = 'rc-rep done';
      btn.title = t('أُرسل البلاغ', 'Reported');
      note(t('تم إرسال البلاغ. شكرًا لك.', 'Report sent. Thank you.'), false);
    }).catch(function (e) {
      btn.disabled = false;
      note(errText((e && e.code) || ''), true);
    });
  }
  function subscribe() {
    if (!S || !S.client || !st.room) return;
    if (st.ch) { try { S.client.removeChannel(st.ch); } catch (e) {} st.ch = null; }
    var room = st.room;
    var ch = S.client.channel('mdn-roomchat:' + GAME + ':' + room);
    var filter = 'room_key=eq.' + GAME + ':' + room;
    ch.on('postgres_changes', { event: 'INSERT', schema: 'public', table: 'room_messages', filter: filter }, function (p) {
      if (room !== st.room || !p || !p.new) return;
      if (p.new.game !== GAME || String(p.new.room).toLowerCase() !== room.toLowerCase()) return;
      addMsg({ id: p.new.id, nickname: p.new.nickname, body: p.new.body, created_at: p.new.created_at, mine: !!st.own[+p.new.id] }, true);
    });
    ch.on('postgres_changes', { event: 'UPDATE', schema: 'public', table: 'room_messages', filter: filter }, function (p) {
      if (room !== st.room || !p || !p.new) return;
      if (p.new.deleted_at) removeMsg(p.new.id);
    });
    ch.subscribe(function (status) {
      if ((status === 'CHANNEL_ERROR' || status === 'TIMED_OUT') && room === st.room && st.ch === ch) {
        setTimeout(function () {
          if (room === st.room && st.ch === ch && S.client) {
            try { S.client.removeChannel(ch); } catch (e) {}
            st.ch = null;
            subscribe();
          }
        }, 6000);
      }
    });
    st.ch = ch;
    st.chRoom = room;
  }

  /* --------------------------------------------------------- room tracking */
  function currentRoom() {
    var f = D.querySelector('.pstage iframe');
    if (!f) return '';
    try {
      if (GAME === 'futtobe') {
        var d = f.contentDocument;
        if (!d) return '';
        var p = d.getElementById('panel');
        if (p && p.open) {
          var c = p.querySelector('.roomCode');
          if (c) {
            var code = String(c.textContent || '').trim().toUpperCase();
            if (CODE_FUTTOBE.test(code)) return code;
          }
        }
        return '';
      }
      var w = f.contentWindow;
      var r = w && w.__mdnsNetRoom;
      if (r && r.game === 'net-shooter') {
        var id = String(r.room || '').toLowerCase();
        if (CODE_NET.test(id)) return id;
      }
    } catch (e) {}
    return '';
  }
  function leaveRoom() {
    st.room = '';
    st.msgs = [];
    st.own = {};
    st.reported = {};
    st.badge = 0;
    st.chRoom = '';
    if (st.ch && S && S.client) { try { S.client.removeChannel(st.ch); } catch (e) {} }
    st.ch = null;
    if (st.els.box) {
      st.open = false;
      st.els.box.hidden = true;
      st.els.pill.hidden = false;
      st.els.pill.setAttribute('aria-expanded', 'false');
      note('');
      renderList();
      paintBadge();
    }
  }
  function setRoom(room) {
    if (room === st.room) return;
    leaveRoom();
    if (!room) { if (st.root) st.root.hidden = true; return; }
    st.room = room;
    if (st.root) st.root.hidden = false;
    renderList();
    paintBadge();
    loadRecent();
    subscribe();
  }
  function tick() {
    if (!st.root) return;
    var room = currentRoom();
    if (room !== st.room) setRoom(room);
  }

  function start() {
    build();
    setInterval(tick, 700);
    tick();
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', start);
  else start();
})();
