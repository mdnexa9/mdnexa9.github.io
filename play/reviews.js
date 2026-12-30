/* MD Nexa arcade — player reviews and comments (shared server).
 *
 * A review is a 1-5 star rating, a name and a few lines of text. Reviews are
 * saved on our own Arcade Hub Worker (D1 database + R2 backup), so every
 * visitor sees them, and the author can delete their own review.
 *
 *   window.MDN_REVIEWS_API = 'https://<hub>';          (optional override)
 *   GET    <api>/api/reviews?slug=<slug>&voter=<id> -> {ok:true, reviews:[{id, name, stars, text, at, own}]}
 *   POST   <api>/api/reviews  {slug, voter, name, stars, text} -> {ok:true, review:{id, name, stars, text, at}}
 *   DELETE <api>/api/reviews?id=<id>&voter=<id> -> {ok:true, deleted}
 *
 * Reliability:
 *   - The last list seen from the server is cached in localStorage, so the
 *     page still shows reviews when the network is slow or gone.
 *   - A review written offline (or while the API is down) waits in a local
 *     queue and posts itself as soon as the connection returns.
 *   - A review is also a star vote: after it posts, MDN.postRate() records the
 *     stars in the shared rating so the game average moves with the reviews.
 *
 * Markup: <div data-reviews="<slug>"></div>   (one per page)
 */
(function () {
  'use strict';
  var D = document, W = window;
  var AR = (D.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0;
  var FALLBACK = 'https://md-nexa-arcade-hub-cyd50b.freebuff.site';
  var API = W.MDN_REVIEWS_API || (W.MDNAPI && W.MDNAPI.base) || FALLBACK;
  var CACHE = 'mdn:rv:cache:v2:';
  var QUEUE = 'mdn:rv:queue:v1';
  var DELQ = 'mdn:rv:del:v1';
  var OLD = 'mdn:reviews:v1:';
  var S = AR ? {
    intro: 'رأيك يساعد اللاعب التالي على اختيار لعبة. التعليقات تُحفظ على خادم MD Nexa وتظهر لكل الزوار.',
    empty: 'لا تعليقات بعد — كن أول من يكتب رأيه.',
    stars: 'تقييمك', name: 'اسمك', namePh: 'لاعب', change: 'تغيير',
    text: 'تعليقك', textPh: 'اكتب رأيك في اللعبة…',
    post: 'انشر التعليق', posting: 'جارٍ النشر…', done: 'شكرًا — نُشر تعليقك وظهر للجميع.',
    saved: 'حُفظ تعليقك على هذا الجهاز.', queued: 'حُفظ تعليقك على هذا الجهاز وسيُنشر تلقائيًا عند عودة الاتصال.',
    offline: 'دون اتصال: نعرض آخر تعليقات محفوظة على هذا الجهاز.',
    need: 'اختر عدد النجوم واكتب سطرًا أو سطرين أولًا.',
    nolinks: 'لا تضع روابط في التعليق.',
    del: 'احذف تعليقك', anon: 'لاعب', starsAria: '{n} من 5', waiting: 'بانتظار النشر'
  } : {
    intro: 'Your review helps the next player pick a game. Reviews are saved on the MD Nexa server and shown to every visitor.',
    empty: 'No reviews yet — be the first to write one.',
    stars: 'Your rating', name: 'Your name', namePh: 'Player', change: 'Change',
    text: 'Your review', textPh: 'Write what you think of the game…',
    post: 'Post review', posting: 'Posting…', done: 'Thanks — your review is posted for everyone.',
    saved: 'Your review is saved on this device.', queued: 'Saved on this device — it will post by itself when you are back online.',
    offline: 'Offline: showing the last reviews saved on this device.',
    need: 'Pick a star rating and write a line or two first.',
    nolinks: 'Please do not put links in a review.',
    del: 'Delete your review', anon: 'Player', starsAria: '{n} out of 5', waiting: 'waiting to post'
  };

  var CSS = [
    '.rv{font-size:13.5px;line-height:1.6;color:#b6b1d6}',
    '.rv-intro{margin:0 0 4px}',
    '.rv-flag{margin:0 0 12px;font-size:12px;color:#8ea6d8}',
    '.rv-list{display:flex;flex-direction:column;gap:8px;margin:0 0 14px}',
    '.rv-empty{margin:0 0 12px;color:#817da6;font-size:13px}',
    '.rv-item{border:1px solid #1e1c3d;border-radius:13px;background:rgba(9,8,22,.6);padding:10px 13px}',
    '.rv-item.wait{border-style:dashed}',
    '.rv-head{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap;margin-bottom:2px}',
    '.rv-head b{color:#fff;font-size:13px}',
    '.rv-stars{color:#ffd166;letter-spacing:1px;font-size:12.5px}.rv-stars i{color:#3d4560;font-style:normal}',
    '.rv-when{color:#6f6b96;font-size:11.5px;margin-inline-start:auto}',
    '.rv-wait{color:#ffd166;font-size:11px}',
    '.rv-del{background:none;border:0;color:#817da6;cursor:pointer;font:inherit;font-size:16px;line-height:1;padding:2px 4px;border-radius:6px}',
    '.rv-del:hover,.rv-del:focus-visible{color:#ff9bab;outline:none}',
    '.rv-text{margin:0;white-space:pre-wrap;overflow-wrap:anywhere}',
    '.rv-form{display:flex;flex-direction:column;gap:8px;border-top:1px solid #1e1c3d;padding-top:12px}',
    '.rv-row{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center}',
    '.rv-lab{font-size:12px;color:#9b96bf;min-width:0}',
    '.rv-pick{display:inline-flex;gap:2px}',
    '.rv-pick button{background:none;border:0;padding:0 2px;font-size:21px;line-height:1.1;color:#3d4560;cursor:pointer;font-family:inherit;transition:color .12s,transform .12s}',
    '.rv-pick button.on{color:#ffd166}',
    '.rv-pick button:hover,.rv-pick button:focus-visible{transform:scale(1.15);color:#ffd166}',
    '.rv-pick button:focus-visible{outline:2px solid #5fe3ff;outline-offset:2px;border-radius:6px}',
    '.rv input[type=text],.rv textarea{width:100%;box-sizing:border-box;background:#090818;border:1px solid #262350;color:#eef1f9;border-radius:10px;padding:9px 11px;font:inherit;font-size:13px}',
    '.rv input.rv-name[readonly]{opacity:.9;cursor:default;background:#0b0c1d}',
    '.rv-ren{background:none;border:0;color:#9fb0ff;font:inherit;font-size:12px;cursor:pointer;padding:8px 2px;text-decoration:underline;text-decoration-color:#33405e;white-space:nowrap}',
    '.rv textarea{min-height:76px;resize:vertical}',
    '.rv input:focus-visible,.rv textarea:focus-visible{outline:2px solid #5fe3ff;outline-offset:1px}',
    '.rv-actions{display:flex;align-items:center;gap:10px;flex-wrap:wrap}',
    '.rv-send{font:inherit;font-size:13px;font-weight:750;border:0;border-radius:999px;padding:9px 18px;background:linear-gradient(96deg,#4ed5ff,#7b8cf8 55%,#9e6df7);color:#08101f;cursor:pointer}',
    '.rv-send[disabled]{opacity:.6;cursor:wait}',
    '.rv-msg{font-size:12.5px;color:#8ef0c0}.rv-msg.err{color:#ff9bab}'
  ].join('\n');

  var boxes = {};

  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function ls(k, v) {
    try {
      if (v === undefined) return localStorage.getItem(k);
      if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v);
    } catch (e) {}
    return null;
  }
  function jget(k, d) {
    try { var v = JSON.parse(ls(k) || 'null'); return v == null ? d : v; } catch (e) { return d; }
  }
  function jset(k, v) { try { ls(k, JSON.stringify(v)); } catch (e) {} }
  function date(ts) {
    try { return new Date(ts).toLocaleDateString(AR ? 'ar' : 'en', { year: 'numeric', month: 'short', day: 'numeric' }); }
    catch (e) { return ''; }
  }
  function starsHtml(n) {
    var h = '';
    for (var i = 1; i <= 5; i++) h += i <= n ? '★' : '<i>★</i>';
    return h;
  }
  function say(name, params) {
    try { if (W.MDNAnalytics && W.MDNAnalytics.event) W.MDNAnalytics.event(name, params || {}); } catch (e) {}
  }
  function clean(v, max) {
    return String(v == null ? '' : v).replace(/\s+/g, ' ').trim().slice(0, max);
  }
  function voter() {
    try { if (W.MDN && W.MDN.voter) return W.MDN.voter(); } catch (e) {}
    return '';
  }
  function playerName() {
    var n = clean(ls('mdn:name') || '', 14);
    if (!n && W.MDN && typeof W.MDN.autoName === 'function') {
      try { n = clean(W.MDN.autoName() || '', 14); } catch (e) {}
    }
    if (!n) {
      var vid = ls('mdn:vid') || '';
      if (!vid && W.MDN && W.MDN.voter) { try { vid = W.MDN.voter() || ''; } catch (e) {} }
      n = clean('Player ' + (String(vid).slice(-3) || 'X').toUpperCase(), 14);
      try { ls('mdn:name', n); } catch (e) {}
    }
    return n || 'Player';
  }
  function saveLocalName(n) {
    n = clean(n, 14);
    if (!n) return;
    if (W.MDN && typeof W.MDN.confirmName === 'function') {
      try { if (W.MDN.confirmName(n)) return; } catch (e) {}
    }
    try { ls('mdn:name', n); ls('mdn:name:auto', '0'); } catch (e) {}
    try { D.dispatchEvent(new CustomEvent('mdn:name', { detail: { name: n } })); } catch (e) {}
  }
  function renameCached() {
    var n = playerName();
    if (!n) return;
    var keys = [];
    try {
      for (var i = 0; i < localStorage.length; i++) {
        var k = localStorage.key(i);
        if (k && k.indexOf(CACHE) === 0) keys.push(k);
      }
    } catch (e) {}
    keys.forEach(function (k) {
      var slug = k.slice(CACHE.length);
      var c = cache(slug), touched = false;
      var list = c.list.map(function (r) {
        if (r && r.own && r.name !== n) { touched = true; r.name = n; }
        return r;
      });
      if (touched) { saveCache(slug, list); paintBoxes(slug); }
    });
    var q = queue(), qTouched = false;
    q.forEach(function (r) { if (r && r.name !== n) { r.name = n; qTouched = true; } });
    if (qTouched) {
      saveQueue(q);
      q.forEach(function (r) { paintBoxes(r.slug); });
    }
  }
  function refreshNames() {
    [].forEach.call(D.querySelectorAll('.rv-name'), function (el) { el.value = playerName(); });
    try { renameCached(); } catch (e) {}
  }
  function rid() {
    return 'q' + Date.now().toString(36) + Math.floor(Math.random() * 1e6).toString(36);
  }
  function apiGet(path, ms) {
    var ctrl = typeof AbortController === 'function' ? new AbortController() : null;
    var timer = ctrl && setTimeout(function () { ctrl.abort(); }, ms || 6000);
    return fetch(API + path, { cache: 'no-store', signal: ctrl ? ctrl.signal : undefined })
      .then(function (r) { if (timer) clearTimeout(timer); if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (j) { if (!j || j.ok === false) throw new Error('api'); return j; })
      .catch(function (e) { if (timer) clearTimeout(timer); throw e; });
  }
  function apiPost(path, body, method, ms) {
    var ctrl = typeof AbortController === 'function' ? new AbortController() : null;
    var timer = ctrl && setTimeout(function () { ctrl.abort(); }, ms || 8000);
    return fetch(API + path, {
      method: method || 'POST',
      headers: { 'content-type': 'application/json' },
      body: body ? JSON.stringify(body) : undefined,
      keepalive: true,
      signal: ctrl ? ctrl.signal : undefined
    })
      .then(function (r) { if (timer) clearTimeout(timer); return r.json().catch(function () { return {}; }).then(function (j) { if (!r.ok || !j || j.ok === false) { var er = new Error(j && j.error || r.status); er.status = r.status; throw er; } return j; }); })
      .catch(function (e) { if (timer) clearTimeout(timer); throw e; });
  }

  /* ------------------------------------------------------------ local state */
  function queue() { var q = jget(QUEUE, []); return Array.isArray(q) ? q.filter(function (r) { return r && r.slug && r.text && r.stars; }) : []; }
  function saveQueue(q) { jset(QUEUE, q.slice(0, 40)); }
  function delQueue() { var q = jget(DELQ, []); return Array.isArray(q) ? q : []; }
  function saveDel(q) { jset(DELQ, q.slice(0, 80)); }
  function cache(slug) { var c = jget(CACHE + slug, null); return c && Array.isArray(c.list) ? c : { at: 0, list: [] }; }
  function saveCache(slug, list) { jset(CACHE + slug, { at: Date.now(), list: list.slice(0, 60) }); }

  function merge(slug) {
    var c = cache(slug), q = queue().filter(function (r) { return r.slug === slug; });
    var seen = {}, out = [];
    q.forEach(function (r) {
      out.push({ id: r.id, name: r.name || S.anon, stars: +r.stars, text: r.text, at: r.at || Date.now(), own: true, pending: true });
      seen[r.id] = 1;
    });
    c.list.forEach(function (r) {
      if (!r || !r.text || !r.stars || seen[r.id]) return;
      seen[r.id] = 1;
      out.push({ id: r.id, name: r.name || S.anon, stars: +r.stars, text: r.text, at: r.at || 0, own: !!r.own });
    });
    out.sort(function (a, b) { return (b.at || 0) - (a.at || 0); });
    return out;
  }

  function paintBoxes(slug) {
    (boxes[slug] || []).forEach(function (fn) { fn(); });
  }

  /* ---------------------------------------------------------- push pending */
  var flushing = false;
  function flush(mounted) {
    if (flushing) return Promise.resolve();
    flushing = true;
    var v = voter();
    var q = queue();
    var chain = Promise.resolve();
    q.forEach(function (row) {
      if (!v) return;
      chain = chain.then(function () {
        return apiPost('/api/reviews', { slug: row.slug, voter: v, name: row.name || S.anon, stars: +row.stars, text: row.text })
          .then(function (j) {
            var q2 = queue().filter(function (x) { return x.id !== row.id; });
            saveQueue(q2);
            var got = j.review || {};
            if (got.name) saveLocalName(got.name);
            var c = cache(row.slug);
            var list = c.list.filter(function (x) { return x.id !== got.id && x.id !== row.id; });
            list.unshift({ id: got.id || row.id, name: got.name || row.name, stars: got.stars || +row.stars, text: got.text || row.text, at: got.at || Date.now(), own: true });
            saveCache(row.slug, list);
            try { if (W.MDN && W.MDN.postRate) W.MDN.postRate(row.slug, +row.stars); } catch (e) {}
            paintBoxes(row.slug);
            say('review_post', { slug: row.slug, stars: +row.stars, shared: true, queued: true });
          })
          .catch(function () {});
      });
    });
    var dq = delQueue();
    dq.forEach(function (d) {
      if (!v || !d.id) return;
      chain = chain.then(function () {
        return apiPost('/api/reviews?id=' + encodeURIComponent(d.id) + '&voter=' + encodeURIComponent(v), null, 'DELETE')
          .then(function () {
            saveDel(delQueue().filter(function (x) { return x.id !== d.id; }));
            var c = cache(d.slug);
            saveCache(d.slug, c.list.filter(function (x) { return x.id !== d.id; }));
            paintBoxes(d.slug);
          })
          .catch(function () {});
      });
    });
    return chain.then(function () { flushing = false; }, function () { flushing = false; });
  }

  /* -------------------------------------------------------------- the widget */
  function itemHtml(r, i) {
    return '<div class="rv-item' + (r.pending ? ' wait' : '') + '" data-i="' + i + '"><div class="rv-head"><b>' + esc(r.name || S.anon) + '</b>' +
      '<span class="rv-stars" aria-label="' + esc(S.starsAria.replace('{n}', r.stars)) + '">' + starsHtml(+r.stars) + '</span>' +
      (r.pending ? '<span class="rv-wait">' + esc(S.waiting) + '</span>' : '') +
      '<span class="rv-when">' + esc(date(r.at)) + '</span>' +
      (r.own ? '<button class="rv-del" type="button" data-del="' + i + '" aria-label="' + esc(S.del) + '" title="' + esc(S.del) + '">×</button>' : '') +
      '</div><p class="rv-text">' + esc(r.text) + '</p></div>';
  }

  function mount(box) {
    var slug = box.getAttribute('data-reviews');
    if (!slug || box.getAttribute('data-ready')) return;
    /* the server-rendered copy is only for crawlers; the live list replaces it */
    var stat = document.querySelector('[data-static-reviews="' + slug + '"]');
    if (stat && stat.parentNode) stat.parentNode.removeChild(stat);
    box.setAttribute('data-ready', '1');
    box.className = (box.className ? box.className + ' ' : '') + 'rv';
    var list = merge(slug), pick = 0, flag = '';

    /* Old device-only reviews (from before the shared server) move into the queue. */
    try {
      var old = JSON.parse(ls(OLD + slug) || '[]');
      if (Array.isArray(old) && old.length) {
        var q = queue();
        old.forEach(function (r) {
          if (!r || !r.text || !r.stars) return;
          if (!q.some(function (x) { return x.slug === slug && x.text === r.text; })) {
            q.push({ id: r.id || rid(), slug: slug, name: clean(r.name, 24) || S.anon, stars: +r.stars, text: clean(r.text, 600), at: r.at || Date.now() });
          }
        });
        saveQueue(q);
        ls(OLD + slug, null);
        list = merge(slug);
      }
    } catch (e) {}

    box.innerHTML =
      '<p class="rv-intro">' + S.intro + '</p>' +
      '<p class="rv-flag" hidden></p>' +
      '<div class="rv-list" aria-live="polite"></div>' +
      '<form class="rv-form" novalidate>' +
        '<div class="rv-row"><span class="rv-lab">' + S.stars + '</span><span class="rv-pick" role="group" aria-label="' + esc(S.stars) + '">' +
          [1, 2, 3, 4, 5].map(function (n) {
            return '<button type="button" data-v="' + n + '" aria-label="' + esc(S.starsAria.replace('{n}', n)) + '" aria-pressed="false">★</button>';
          }).join('') + '</span></div>' +
        '<div class="rv-row"><label class="rv-lab" style="flex:1;min-width:150px">' + S.name +
          '<input type="text" class="rv-name" maxlength="14" readonly aria-readonly="true" placeholder="' + esc(S.namePh) + '" autocomplete="nickname"></label>' +
          '<button type="button" class="rv-ren">' + S.change + '</button></div>' +
        '<label class="rv-lab">' + S.text +
          '<textarea class="rv-textarea" maxlength="600" placeholder="' + esc(S.textPh) + '" required></textarea></label>' +
        '<div class="rv-actions"><button class="rv-send" type="submit">' + S.post + '</button><span class="rv-msg" role="status"></span></div>' +
      '</form>';

    var listEl = box.querySelector('.rv-list');
    var pickEl = box.querySelector('.rv-pick');
    var nameEl = box.querySelector('.rv-name');
    var textEl = box.querySelector('.rv-textarea');
    var sendEl = box.querySelector('.rv-send');
    var msgEl = box.querySelector('.rv-msg');
    var flagEl = box.querySelector('.rv-flag');
    var formEl = box.querySelector('.rv-form');
    var renEl = box.querySelector('.rv-ren');
    nameEl.value = playerName();
    nameEl.addEventListener('focus', function () { nameEl.value = playerName(); });
    if (!(W.MDN && typeof W.MDN.askName === 'function')) renEl.hidden = true;
    else renEl.addEventListener('click', function () {
      W.MDN.askName(function () { nameEl.value = playerName(); });
    });

    function paintList() {
      list = merge(slug);
      listEl.innerHTML = list.length ? list.map(itemHtml).join('') : '<p class="rv-empty" style="margin:0">' + S.empty + '</p>';
    }
    function paintPick() {
      [].forEach.call(pickEl.querySelectorAll('button'), function (b) {
        var on = +b.getAttribute('data-v') <= pick;
        b.classList.toggle('on', on);
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
    }
    (boxes[slug] = boxes[slug] || []).push(paintList);

    pickEl.addEventListener('click', function (e) {
      var b = e.target.closest ? e.target.closest('button[data-v]') : null;
      if (!b) return;
      pick = +b.getAttribute('data-v');
      paintPick();
    });
    listEl.addEventListener('click', function (e) {
      var b = e.target.closest ? e.target.closest('[data-del]') : null;
      if (!b) return;
      var i = +b.getAttribute('data-del');
      var gone = list[i];
      if (!gone || !gone.own) return;
      if (gone.pending) {
        saveQueue(queue().filter(function (x) { return x.id !== gone.id; }));
        paintList();
        say('review_delete', { slug: slug });
        return;
      }
      var c = cache(slug);
      saveCache(slug, c.list.filter(function (x) { return x.id !== gone.id; }));
      paintList();
      say('review_delete', { slug: slug });
      var v = voter();
      if (v && gone.id) {
        apiPost('/api/reviews?id=' + encodeURIComponent(gone.id) + '&voter=' + encodeURIComponent(v), null, 'DELETE')
          .then(function () {
            saveDel(delQueue().filter(function (x) { return x.id !== gone.id; }));
            var cc = cache(slug);
            saveCache(slug, cc.list.filter(function (x) { return x.id !== gone.id; }));
          })
          .catch(function () {
            var dq = delQueue();
            if (!dq.some(function (x) { return x.id === gone.id; })) {
              dq.push({ id: gone.id, slug: slug });
              saveDel(dq);
            }
          });
      }
    });
    formEl.addEventListener('submit', function (e) {
      e.preventDefault();
      var text = clean(textEl.value, 600);
      if (!pick || text.length < 4) {
        msgEl.className = 'rv-msg err';
        msgEl.textContent = S.need;
        (pick ? textEl : pickEl.querySelector('button')).focus();
        return;
      }
      if (/(https?:\/\/|www\.)/i.test(text)) {
        msgEl.className = 'rv-msg err';
        msgEl.textContent = S.nolinks;
        textEl.focus();
        return;
      }
      var who = playerName();
      nameEl.value = who;
      // Local display only here: the name becomes real on this device when the
      // server accepts the review (or when the queued review posts later).
      if ((ls('mdn:name') || '') !== who) { try { ls('mdn:name', who); } catch (e) {} }
      var row = { id: rid(), slug: slug, name: who || S.anon, stars: pick, text: text, at: Date.now() };
      var q = queue(); q.unshift(row); saveQueue(q);
      sendEl.disabled = true;
      msgEl.className = 'rv-msg';
      msgEl.textContent = S.posting;
      paintList();
      paintPick();
      pick = 0;
      textEl.value = '';
      var v = voter();
      function finish(shared) {
        sendEl.disabled = false;
        msgEl.className = 'rv-msg';
        msgEl.textContent = shared ? S.done : S.queued;
        say('review_post', { slug: slug, stars: row.stars, shared: shared });
      }
      if (!v) { finish(false); return; }
      apiPost('/api/reviews', { slug: slug, voter: v, name: row.name, stars: row.stars, text: row.text })
        .then(function (j) {
          saveQueue(queue().filter(function (x) { return x.id !== row.id; }));
          var got = j.review || {};
          var finalName = clean(got.name || row.name, 14) || row.name;
          if (finalName) saveLocalName(finalName);
          nameEl.value = finalName;
          var c = cache(slug);
          saveCache(slug, c.list.filter(function (x) { return x.id !== (got.id || row.id); }).concat([{
            id: got.id || row.id, name: finalName, stars: got.stars || row.stars,
            text: got.text || row.text, at: got.at || row.at, own: true
          }]));
          try { if (W.MDN && W.MDN.postRate) W.MDN.postRate(slug, +row.stars); } catch (er) {}
          paintList();
          finish(true);
        })
        .catch(function () {
          paintList();
          finish(false);
        });
    });

    paintList();
    paintPick();
    flagEl.hidden = true;

    /* Pull the shared list from the server and cache it. */
    if (API) {
      var v = voter();
      apiGet('/api/reviews?slug=' + encodeURIComponent(slug) + (v ? '&voter=' + encodeURIComponent(v) : ''))
        .then(function (j) {
          var remote = (j && j.reviews) || [];
          saveCache(slug, remote.map(function (r) {
            return { id: r.id, name: r.name || S.anon, stars: +r.stars, text: r.text, at: r.at || Date.now(), own: !!r.own };
          }));
          flagEl.hidden = true;
          paintList();
        })
        .catch(function () {
          if (cache(slug).at) {
            flagEl.textContent = S.offline;
            flagEl.hidden = false;
          }
        });
    }
  }

  function boot() {
    /* Account comments (play/social/comments.js) take over when the social
       layer is enabled. Without it, this widget keeps working as before. */
    if (W.MDNComments && W.MDNComments.takeover) return;
    if (!D.getElementById('mdn-rv-css')) {
      var s = D.createElement('style');
      s.id = 'mdn-rv-css'; s.textContent = CSS;
      (D.head || D.documentElement).appendChild(s);
    }
    D.addEventListener('mdn:name', refreshNames);
    W.addEventListener('storage', function (e) {
      if (e.key === 'mdn:name' || e.key === 'mdn:vid') refreshNames();
    });
    [].forEach.call(D.querySelectorAll('[data-reviews]'), mount);
    flush();
  }
  W.MDNReviews = { boot: boot };
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', boot);
  else boot();
  W.addEventListener('online', function () { flush(); });
})();
