/* MD Nexa arcade client — shared star ratings and shared leaderboards.
 *
 * Every widget talks to our own Arcade API (the Worker in arcade_api/), so a
 * rating or a run is seen by every visitor, not just the device it came from.
 * If the API cannot be reached the widget falls back to the copy kept in
 * localStorage, so the page never shows an error where a number should be.
 *
 *   <div data-rate="dodge"></div>                       five clickable stars
 *   <div data-scores="dodge" data-limit="10"></div>     shared top runs
 *   <div data-submit-score="dodge" data-over="#ov" data-score-src="#ovScore"></div>
 */
(function () {
  'use strict';
  var API = (window.MDNAPI && window.MDNAPI.base) || 'https://md-nexa-arcade-api-ogvayp-preview.freebuff.site';
  var VKEY = 'mdn:vid';

  function ls(k, v) {
    try {
      if (v === undefined) return localStorage.getItem(k);
      localStorage.setItem(k, v);
    } catch (e) {}
    return null;
  }
  function uid() {
    var s = '', a;
    try {
      a = new Uint8Array(12); crypto.getRandomValues(a);
      for (var i = 0; i < a.length; i++) s += ('0' + a[i].toString(16)).slice(-2);
      return s;
    } catch (e) { return 'x' + Date.now().toString(16) + Math.random().toString(16).slice(2, 10); }
  }
  function voter() {
    var v = ls(VKEY);
    if (v && /^[a-z0-9]{16,64}$/.test(v)) return v;
    v = uid(); ls(VKEY, v); return v;
  }
  function mine(slug) { return parseInt(ls('mdn:v:' + slug) || '0', 10) || 0; }
  function name() { return ls('mdn:name') || ''; }

  function api(path, body) {
    var ctrl = typeof AbortController === 'function' ? new AbortController() : null;
    var timer = ctrl && setTimeout(function () { ctrl.abort(); }, 6000);
    var init = { method: body ? 'POST' : 'GET', headers: { 'content-type': 'application/json' } };
    if (ctrl) init.signal = ctrl.signal;
    if (body) init.body = JSON.stringify(body);
    return fetch(API + path, init).then(function (r) {
      if (timer) clearTimeout(timer);
      if (!r.ok) throw new Error(r.status);
      return r.json();
    }).then(function (j) {
      if (!j || j.ok === false) throw new Error('api');
      return j;
    }).catch(function (e) { if (timer) clearTimeout(timer); throw e; });
  }

  function board(slug) {
    try {
      var rows = JSON.parse(ls('mdn:lb:' + slug) || '[]');
      return [].filter.call(rows, function (r) { return r && typeof r.score === 'number'; });
    } catch (e) { return []; }
  }
  function saveBoard(slug, rows) {
    rows.sort(function (a, b) { return b.score - a.score; });
    rows = rows.slice(0, 24);
    ls('mdn:lb:' + slug, JSON.stringify(rows));
    return rows;
  }

  function getScores(slug, limit) {
    limit = limit || 10;
    return api('/api/scores?slug=' + encodeURIComponent(slug) + '&limit=' + limit)
      .then(function (j) { return { shared: true, scores: j.scores || [] }; })
      .catch(function () { return { shared: false, scores: board(slug).slice(0, limit) }; });
  }
  function postScore(slug, score, nameIn) {
    var row = { name: (nameIn || '').slice(0, 14) || 'Player', score: Math.round(score) };
    /* One points currency for the whole arcade: the raw score is only ever
       compared with your own best in the same game (play/points.js). */
    try { if (window.MDNPoints) window.MDNPoints.award(slug, row.score); } catch (e) {}
    var rows = board(slug); rows.push(row); saveBoard(slug, rows);
    var local = rows.indexOf(row) + 1;
    return api('/api/score', { slug: slug, voter: voter(), score: row.score, name: row.name })
      .then(function (j) { return { shared: true, rank: j.rank || local, scores: j.scores || [] }; })
      .catch(function () { return { shared: false, rank: local, scores: rows.slice(0, 10) }; });
  }
  function getRatings(slugs) {
    if (!slugs.length) return Promise.resolve({});
    return api('/api/ratings?slugs=' + encodeURIComponent(slugs.join(',')))
      .then(function (j) { return j.ratings || {}; })
      .catch(function () {
        var out = {};
        slugs.forEach(function (s) { if (mine(s)) out[s] = { avg: mine(s), count: 1 }; });
        return out;
      });
  }
  function postRate(slug, stars) {
    ls('mdn:v:' + slug, String(stars));
    return api('/api/rate', { slug: slug, voter: voter(), stars: stars })
      .then(function (j) { return { shared: true, avg: j.avg, count: j.count }; })
      .catch(function () { return { shared: false, avg: stars, count: 1 }; });
  }

  var CSS = [
    '.rate{display:flex;align-items:center;gap:5px;flex-wrap:wrap;font-size:12px;color:#8791ad}',
    '.rate .rb{background:none;border:0;padding:0 1px;margin:0;cursor:pointer;color:#39415c;font-size:15px;line-height:1.2;font-family:inherit;transition:color .12s,transform .12s}',
    '.rate .rb.on{color:#ffd166}.rate .rb:hover,.rate .rb:focus-visible{color:#ffd166;transform:scale(1.18)}',
    '.rate .rt-avg{margin-inline-start:auto;color:#a7b2cc;white-space:nowrap}.rate .rt-avg b{color:#ffd166;font-weight:650}',
    '.rate .rt-note{flex-basis:100%;color:#7c87a4;font-size:11px}',
    '.lb{list-style:none;margin:10px 0 0;padding:0;display:flex;flex-direction:column;gap:6px;font-size:13.5px}',
    '.lb li{display:flex;gap:10px;align-items:baseline;padding:7px 11px;border:1px solid #1b2236;border-radius:10px;background:#0a0d18}',
    '.lb li b{color:#7c87a4;font-weight:600;min-width:1.4em}',
    '.lb li span{color:#eef1f9;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}',
    '.lb li em{margin-inline-start:auto;font-style:normal;color:#8ef0c0;font-variant-numeric:tabular-nums}',
    '.lb-empty{color:#7c87a4;font-size:13px;margin:10px 0 0}',
    '.lb-note{color:#7c87a4;font-size:11.5px;margin:8px 0 0}',
    '.postwrap{margin:12px 0 0}',
    '.post{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:12px 0 0}',
    '.post input{background:#0a0d18;border:1px solid #1b2236;color:#eef1f9;border-radius:9px;padding:8px 11px;font:inherit;font-size:13px;width:9.5rem}',
    '.post button{font:inherit;font-size:13px;font-weight:650;border:0;border-radius:999px;padding:9px 16px;background:linear-gradient(96deg,#4ed5ff,#7b8cf8 55%,#9e6df7);color:#08101f;cursor:pointer}',
    '.post .msg{font-size:12.5px;color:#8ef0c0}.post .msg.err{color:#ff9bab}',
    '.card .rate{padding-top:8px;margin-top:2px;border-top:1px solid rgba(27,34,54,.7);gap:3px}',
    '.card .rate .rb{font-size:14px}.card .rate .rt-avg{font-size:11.5px;color:#8b96b4}'
  ].join('\n');

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  function buildRate(box) {
    var slug = box.getAttribute('data-rate');
    if (!slug || box.getAttribute('data-ready')) return;
    box.setAttribute('data-ready', '1');
    box.classList.add('rate');
    var stars = [], mineNow = mine(slug);
    for (var i = 1; i <= 5; i++) {
      var b = el('button', 'rb', '★');
      b.type = 'button';
      b.setAttribute('data-v', String(i));
      b.setAttribute('aria-label', 'Rate ' + i + ' out of 5');
      box.appendChild(b);
      stars.push(b);
    }
    var avg = el('span', 'rt-avg'); box.appendChild(avg);
    var note = el('span', 'rt-note'); box.appendChild(note);
    function paint() {
      stars.forEach(function (b) { b.classList.toggle('on', +b.getAttribute('data-v') <= mineNow); });
    }
    paint();
    box._setAvg = function (d) {
      if (d && d.count) avg.innerHTML = '<b>' + Number(d.avg).toFixed(1) + '</b> · ' + d.count + (d.count === 1 ? ' rating' : ' ratings');
      else if (mineNow) avg.innerHTML = '<b>' + mineNow + '</b> / 5';
      else avg.innerHTML = '<span style="color:#6b7590">No ratings yet</span>';
    };
    box._setAvg(null);
    stars.forEach(function (b) {
      b.addEventListener('click', function () {
        mineNow = +b.getAttribute('data-v');
        paint();
        note.textContent = 'Saving…';
        postRate(slug, mineNow).then(function (r) {
          box._setAvg(r);
          note.textContent = r.shared ? 'Thanks — your rating is in for everyone playing this game.'
            : 'Saved on this device; it will show for everyone once you are back online.';
        });
      });
    });
  }

  function renderScores(box, res) {
    box.innerHTML = '';
    var rows = (res && res.scores) || [];
    if (!rows.length) {
      box.appendChild(el('p', 'lb-empty', 'Nobody has posted a run yet — be the first on the board.'));
    } else {
      var ol = el('ol', 'lb');
      rows.forEach(function (r, i) {
        var li = el('li');
        li.appendChild(el('b', null, (i + 1) + '.'));
        li.appendChild(el('span', null, r.name || 'Player'));
        li.appendChild(el('em', null, Number(r.score).toLocaleString('en-US')));
        ol.appendChild(li);
      });
      box.appendChild(ol);
    }
    box.appendChild(el('p', 'lb-note', res && res.shared
      ? 'Shared board — every player on MD Nexa, updated live.'
      : 'Offline: showing the runs saved on this device.'));
  }

  function buildScores(box) {
    var slug = box.getAttribute('data-scores');
    if (!slug || box.getAttribute('data-ready')) return;
    box.setAttribute('data-ready', '1');
    box.innerHTML = '';
    box.appendChild(el('p', 'lb-note', 'Loading the board…'));
    getScores(slug, parseInt(box.getAttribute('data-limit') || '10', 10) || 10)
      .then(function (res) { renderScores(box, res); });
    box._mdnReload = function (rows) { renderScores(box, { scores: rows, shared: true }); };
  }

  function buildSubmit(box) {
    var slug = box.getAttribute('data-submit-score');
    if (!slug || box.getAttribute('data-ready')) return;
    box.setAttribute('data-ready', '1');
    box.classList.add('post');
    var input = document.createElement('input');
    input.type = 'text'; input.maxLength = 14; input.placeholder = 'Your name';
    input.value = name(); input.setAttribute('aria-label', 'Name for the leaderboard');
    var btn = el('button', null, 'Post score'); btn.type = 'button';
    var msg = el('span', 'msg');
    box.appendChild(input); box.appendChild(btn); box.appendChild(msg);

    var src = document.querySelector(box.getAttribute('data-score-src') || '');
    var over = document.querySelector(box.getAttribute('data-over') || '');
    /* The form ships hidden on some pages. Show it as soon as the page has a
       score to read, or the board invites a run nobody can post. */
    if (src) box.style.display = '';
    box._mdnScore = 0;
    function score() {
      if (src) {
        var n = parseInt(src.textContent.replace(/[^0-9]/g, ''), 10) || 0;
        if (n) return n;
      }
      return Math.round(Number(box._mdnScore) || 0);
    }
    btn.addEventListener('click', function () {
      var s = score();
      if (!s) { msg.className = 'msg err'; msg.textContent = 'Play a round first.'; return; }
      var who = (input.value || '').trim().slice(0, 14);
      ls('mdn:name', who);
      msg.className = 'msg'; msg.textContent = 'Posting…';
      postScore(slug, s, who).then(function (r) {
        msg.className = 'msg';
        msg.textContent = r.shared ? 'Posted — you are #' + r.rank + ' on the shared board.'
          : 'Saved on this device — it posts when you are back online.';
        var b = document.querySelector('[data-scores="' + slug + '"]');
        if (b && b._mdnReload) b._mdnReload(r.scores);
      });
    });
    if (over && src) {
      new MutationObserver(function () {
        if (!over.classList.contains('hide')) {
          box._mdnScore = parseInt(src.textContent.replace(/[^0-9]/g, ''), 10) || 0;
          box.style.display = '';
        }
      }).observe(over, { attributes: true, attributeFilter: ['class'] });
    }
  }

  function autoCards() {
    [].forEach.call(document.querySelectorAll('.card'), function (card) {
      if (card.querySelector('.rate')) return;
      var img = card.querySelector('.cover img');
      var m = img && /\/play\/covers\/([a-z0-9][a-z0-9-]*)\.jpg/.exec(img.getAttribute('src') || '');
      if (!m) return;
      var h = card.querySelector('h3');
      var box = el('div', 'rate');
      box.setAttribute('data-rate', m[1]);
      box.setAttribute('aria-label', 'Rate ' + (h ? h.textContent.trim() : m[1]) + ' from 1 to 5');
      (card.querySelector('.body') || card).appendChild(box);
    });
  }

  function loadAvg() {
    var boxes = [].slice.call(document.querySelectorAll('[data-rate]')), slugs = [];
    boxes.forEach(function (b) {
      var s = b.getAttribute('data-rate');
      if (s && slugs.indexOf(s) < 0) slugs.push(s);
    });
    for (var i = 0; i < slugs.length; i += 60) {
      (function (batch) {
        getRatings(batch).then(function (map) {
          boxes.forEach(function (b) {
            var s = b.getAttribute('data-rate');
            if (batch.indexOf(s) > -1 && b._setAvg) b._setAvg(map[s] || null);
          });
        });
      })(slugs.slice(i, i + 60));
    }
  }

  function boot() {
    if (!document.getElementById('mdn-arcade-css')) {
      var s = document.createElement('style');
      s.id = 'mdn-arcade-css'; s.textContent = CSS;
      (document.head || document.documentElement).appendChild(s);
    }
    autoCards();
    [].forEach.call(document.querySelectorAll('[data-rate]'), buildRate);
    [].forEach.call(document.querySelectorAll('[data-scores]'), buildScores);
    [].forEach.call(document.querySelectorAll('[data-submit-score]'), buildSubmit);
    loadAvg();
  }

  window.MDN = Object.assign(window.MDN || {}, {
    shared: true, api: API, voter: voter,
    getRatings: getRatings, postRate: postRate,
    getScores: getScores, postScore: postScore
  });

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
