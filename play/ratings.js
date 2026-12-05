/* MD Nexa arcade client — star ratings and score boards that always work.
 *
 * The old version talked to a hosted API that no longer answers, so every
 * "Post score" ended in "The server is unreachable". These widgets now store
 * the data on the device itself: a run you post appears on the board at once,
 * stays after a reload, and the ratings show what you gave the game.
 *
 *   <div data-rate="dodge"></div>                       five clickable stars
 *   <div data-scores="dodge" data-limit="10"></div>     top runs on this device
 *   <div data-submit-score="dodge" data-over="#ov" data-score-src="#ovScore"></div>
 *
 * window.MDN.getScores/postScore/getRatings/postRate still return promises, so
 * anything written against the old API keeps working.
 */
(function () {
  'use strict';

  var LB = 'mdn:lb:';
  var MAX = 24;                  // runs kept per game
  var VKEY = 'mdn:vid';

  function store(key, value) {
    try { localStorage.setItem(key, value); } catch (e) {}
  }
  function read(key) {
    try { return localStorage.getItem(key); } catch (e) { return null; }
  }
  function uid() {
    var s = '';
    try {
      var a = new Uint8Array(12);
      crypto.getRandomValues(a);
      for (var i = 0; i < a.length; i++) s += ('0' + a[i].toString(16)).slice(-2);
      return s;
    } catch (e) {}
    return 'x' + Date.now().toString(16) + Math.random().toString(16).slice(2, 10);
  }
  function voter() {
    var v = read(VKEY);
    if (v && /^[a-z0-9]{16,64}$/.test(v)) return v;
    v = uid();
    store(VKEY, v);
    return v;
  }
  function myVote(slug) {
    return parseInt(read('mdn:v:' + slug) || '0', 10) || 0;
  }
  function setMyVote(slug, n) { store('mdn:v:' + slug, String(n)); }
  function playerName() { return read('mdn:name') || ''; }
  function saveName(n) { store('mdn:name', n); }

  /* ---------- local board ---------- */
  function loadBoard(slug) {
    var raw = read(LB + slug);
    if (!raw) return [];
    try {
      var rows = JSON.parse(raw);
      return Array.isArray(rows) ? rows.filter(function (r) {
        return r && typeof r.score === 'number';
      }) : [];
    } catch (e) { return []; }
  }
  function saveBoard(slug, rows) {
    rows.sort(function (a, b) { return b.score - a.score; });
    rows = rows.slice(0, MAX);
    store(LB + slug, JSON.stringify(rows));
    return rows;
  }
  function getScores(slug, limit) {
    var rows = loadBoard(slug).slice(0, limit || 10);
    return Promise.resolve({ ok: true, local: true, scores: rows });
  }
  function postScore(slug, score, name) {
    var rows = loadBoard(slug);
    var row = { name: (name || '').slice(0, 14) || 'Player', score: Math.round(score), t: Date.now() };
    rows.push(row);
    rows = saveBoard(slug, rows);
    var rank = rows.indexOf(row) + 1;
    return Promise.resolve({ ok: true, local: true, rank: rank || rows.length, scores: rows.slice(0, 10) });
  }

  /* ---------- local ratings ---------- */
  function getRatings(slugs) {
    var out = {};
    slugs.forEach(function (s) {
      var v = myVote(s);
      if (v) out[s] = { mine: v, count: 1, avg: v };
    });
    return Promise.resolve(out);
  }
  function postRate(slug, stars) {
    setMyVote(slug, stars);
    return Promise.resolve({ ok: true, local: true, mine: stars, count: 1, avg: stars });
  }

  /* ---------- shared styles ---------- */
  var css = [
    '.rate{display:flex;align-items:center;gap:5px;flex-wrap:wrap;font-size:12px;color:#8791ad;font-style:normal}',
    '.rate .rb{background:none;border:0;padding:0 1px;margin:0;cursor:pointer;color:#39415c;font-size:15px;line-height:1.2;font-family:inherit;transition:color .12s,transform .12s}',
    '.rate .rb.on{color:#ffd166}',
    '.rate .rb:hover,.rate .rb:focus-visible{color:#ffd166;transform:scale(1.18)}',
    '.rate .rb:focus-visible{outline:2px solid #4ed5ff;outline-offset:2px;border-radius:4px}',
    '.rate .rt-l{letter-spacing:.04em}',
    '.rate .rt-avg{margin-inline-start:auto;color:#a7b2cc;white-space:nowrap}',
    '.rate .rt-avg b{color:#ffd166;font-weight:650}',
    '.rate .rt-note{flex-basis:100%;color:#7c87a4;font-size:11px}',
    '.shape{display:inline-block;width:15px;height:15px;flex:0 0 15px;border-radius:50%;border:2px solid currentColor;background:radial-gradient(circle at 50% 50%,currentColor 38%,transparent 42%)}',
    '.lb{list-style:none;margin:10px 0 0;padding:0;display:flex;flex-direction:column;gap:6px;font-size:13.5px}',
    '.lb li{display:flex;gap:10px;align-items:baseline;padding:7px 11px;border:1px solid #1b2236;border-radius:10px;background:#0a0d18}',
    '.lb li.mine{border-color:#2f6b8f;background:#081522}',
    '.lb li b{color:#7c87a4;font-weight:600;min-width:1.4em}',
    '.lb li span{color:#eef1f9;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}',
    '.lb li em{margin-inline-start:auto;font-style:normal;color:#8ef0c0;font-variant-numeric:tabular-nums}',
    '.lb-empty{color:#7c87a4;font-size:13px;margin:10px 0 0}',
    '.lb-note{color:#7c87a4;font-size:11.5px;margin:8px 0 0}',
    '.post{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:12px 0 0}',
    '.post input{background:#0a0d18;border:1px solid #1b2236;color:#eef1f9;border-radius:9px;padding:8px 11px;font:inherit;font-size:13px;width:9.5rem}',
    '.post button{font:inherit;font-size:13px;font-weight:650;border:0;border-radius:999px;padding:9px 16px;background:linear-gradient(96deg,#4ed5ff,#7b8cf8 55%,#9e6df7);color:#08101f;cursor:pointer}',
    '.post .msg{font-size:12.5px;color:#8ef0c0}',
    '.post .msg.err{color:#ff9bab}',
    '.card .rate{padding-top:8px;margin-top:2px;border-top:1px solid rgba(27,34,54,.7);gap:3px}',
    '.card .rate .rb{font-size:14px}',
    '.card .rate .rt-avg{font-size:11.5px;color:#8b96b4}',
    '.card .rate .rt-note{font-size:10.5px;line-height:1.4}'
  ].join('\n');

  function injectCss() {
    if (document.getElementById('mdn-arcade-css')) return;
    var s = document.createElement('style');
    s.id = 'mdn-arcade-css';
    s.textContent = css;
    (document.head || document.documentElement).appendChild(s);
  }

  /* ---------- star widgets ---------- */
  function buildRate(el) {
    var slug = el.getAttribute('data-rate');
    if (!slug || el.getAttribute('data-ready')) return;
    el.setAttribute('data-ready', '1');
    el.classList.add('rate');

    var label = document.createElement('span');
    label.className = 'rt-l';
    label.textContent = el.hasAttribute('data-no-label') ? '' : 'Rate';
    el.appendChild(label);

    var buttons = [];
    for (var i = 1; i <= 5; i++) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'rb';
      b.setAttribute('data-v', String(i));
      b.setAttribute('aria-label', 'Rate ' + i + ' out of 5');
      b.textContent = '★';
      el.appendChild(b);
      buttons.push(b);
    }

    var avg = document.createElement('span');
    avg.className = 'rt-avg';
    el.appendChild(avg);

    var note = document.createElement('span');
    note.className = 'rt-note';
    el.appendChild(note);

    var mine = myVote(slug);
    function paint() {
      buttons.forEach(function (b) {
        b.classList.toggle('on', Number(b.getAttribute('data-v')) <= mine);
      });
      avg.innerHTML = mine ? '<b>' + mine + '</b> / 5' : '';
    }
    paint();

    buttons.forEach(function (b) {
      b.addEventListener('click', function () {
        mine = Number(b.getAttribute('data-v'));
        setMyVote(slug, mine);
        paint();
        note.textContent = 'Thanks — your rating is saved on this device.';
      });
    });
  }

  /* ---------- leaderboards ---------- */
  function renderScores(el, rows) {
    el.innerHTML = '';
    if (!rows || !rows.length) {
      var p = document.createElement('p');
      p.className = 'lb-empty';
      p.textContent = 'No runs on this device yet — finish a round and post it.';
      el.appendChild(p);
      return;
    }
    var ol = document.createElement('ol');
    ol.className = 'lb';
    rows.forEach(function (r, i) {
      var li = document.createElement('li');
      var n = document.createElement('b');
      n.textContent = (i + 1) + '.';
      var name = document.createElement('span');
      name.textContent = r.name || r.n || 'Player';
      var sc = document.createElement('em');
      sc.textContent = Number(r.score).toLocaleString('en-US');
      li.appendChild(n); li.appendChild(name); li.appendChild(sc);
      ol.appendChild(li);
    });
    el.appendChild(ol);
    var note = document.createElement('p');
    note.className = 'lb-note';
    note.textContent = 'Saved on this device — the board is private to you.';
    el.appendChild(note);
  }

  function buildScores(el) {
    var slug = el.getAttribute('data-scores');
    if (!slug || el.getAttribute('data-ready')) return;
    el.setAttribute('data-ready', '1');
    var limit = parseInt(el.getAttribute('data-limit') || '10', 10) || 10;
    getScores(slug, limit).then(function (r) {
      renderScores(el, r && r.scores);
    });
    el._mdnReload = function (rows) { renderScores(el, rows); };
  }

  /* ---------- post a run ---------- */
  function buildSubmit(el) {
    var slug = el.getAttribute('data-submit-score');
    if (!slug || el.getAttribute('data-ready')) return;
    el.setAttribute('data-ready', '1');
    el.classList.add('post');

    var input = document.createElement('input');
    input.type = 'text';
    input.maxLength = 14;
    input.placeholder = 'Your name';
    input.value = playerName();
    input.setAttribute('aria-label', 'Name for the leaderboard');

    var btn = document.createElement('button');
    btn.type = 'button';
    btn.textContent = 'Post score';

    var msg = document.createElement('span');
    msg.className = 'msg';

    el.appendChild(input);
    el.appendChild(btn);
    el.appendChild(msg);

    var overSel = el.getAttribute('data-over');
    var scoreSel = el.getAttribute('data-score-src');
    var src = scoreSel ? document.querySelector(scoreSel) : null;

    // Read the finished run from the game's own score line at the moment of
    // the click, so posting never depends on an observer having fired.
    function currentScore() {
      if (src) {
        var live = parseInt(src.textContent, 10) || 0;
        if (live) return live;
      }
      return Math.round(Number(el._mdnScore) || 0);
    }

    el._mdnScore = 0;
    btn.addEventListener('click', function () {
      var score = currentScore();
      if (!score) { msg.className = 'msg err'; msg.textContent = 'Play a round first.'; return; }
      var name = (input.value || '').trim().slice(0, 14);
      saveName(name);
      postScore(slug, score, name).then(function (r) {
        msg.className = 'msg';
        msg.textContent = 'Saved — rank #' + r.rank + ' on this device.';
        var board = document.querySelector('[data-scores="' + slug + '"]');
        if (board && board._mdnReload) board._mdnReload(r.scores);
      });
    });

    if (overSel) {
      var over = document.querySelector(overSel);
      if (over && src) {
        new MutationObserver(function () {
          var open = !over.classList.contains('hide');
          if (open) {
            el._mdnScore = parseInt(src.textContent, 10) || 0;
            if (!el.style.display || el.style.display === 'none') el.style.display = '';
          }
        }).observe(over, { attributes: true, attributeFilter: ['class'] });
      }
    }
  }

  /* ---------- arcade cards ---------- */
  // play/index.html is generated from play/games*.txt, so the cards do not
  // carry a widget of their own: work the slug out of the cover image and
  // append one to each card.
  function autoCards() {
    var cards = [].slice.call(document.querySelectorAll('.card'));
    cards.forEach(function (card) {
      if (card.querySelector('.rate')) return;
      var img = card.querySelector('.cover img');
      if (!img) return;
      var m = /\/play\/covers\/([a-z0-9][a-z0-9-]*)\.jpg/.exec(img.getAttribute('src') || '');
      if (!m) return;
      var h = card.querySelector('h3');
      var box = document.createElement('div');
      box.className = 'rate';
      box.setAttribute('data-rate', m[1]);
      box.setAttribute('data-no-label', '1');
      box.setAttribute('aria-label', 'Rate ' + (h ? h.textContent.trim() : m[1]) + ' from 1 to 5');
      (card.querySelector('.body') || card).appendChild(box);
    });
  }

  /* ---------- boot ---------- */
  function boot() {
    injectCss();
    autoCards();
    [].slice.call(document.querySelectorAll('[data-rate]')).forEach(buildRate);
    [].slice.call(document.querySelectorAll('[data-scores]')).forEach(buildScores);
    [].slice.call(document.querySelectorAll('[data-submit-score]')).forEach(buildSubmit);
  }

  window.MDN = {
    local: true,
    getRatings: getRatings,
    postRate: postRate,
    getScores: getScores,
    postScore: postScore,
    voter: voter
  };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
