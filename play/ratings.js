/* MD Nexa arcade client — player star ratings, leaderboards and score posting.
 *
 * Used by /play/ (one widget per card) and by our own game pages.
 *   <div data-rate="dodge"></div>                       five clickable stars + average
 *   <div data-scores="dodge" data-limit="10"></div>     top runs
 *   <div data-submit-score="dodge" data-over="#ov" data-score-src="#ovScore"></div>
 *
 * Every vote and run carries a random per-device id, so one device = one vote
 * per game (re-voting replaces the old score). If the API is unreachable the
 * widget still records the vote on the device and simply hides the average.
 */
(function () {
  'use strict';

  var API = 'https://md-nexa-arcade-api-ogvayp-preview.freebuff.site';
  var VKEY = 'mdn:vid';

  /* ---------- device id ---------- */
  function uid() {
    var s = '';
    try {
      var a = new Uint8Array(16);
      crypto.getRandomValues(a);
      for (var i = 0; i < a.length; i++) s += ('0' + a[i].toString(16)).slice(-2);
      if (/^[0-9a-f]{32}$/.test(s)) return s;
    } catch (e) {}
    return 'x' + Date.now().toString(16) + Math.random().toString(16).slice(2, 12);
  }
  function voter() {
    try {
      var v = localStorage.getItem(VKEY);
      if (v && /^[a-z0-9]{16,64}$/.test(v)) return v;
      v = uid();
      localStorage.setItem(VKEY, v);
      return v;
    } catch (e) {
      return uid();
    }
  }
  function myVote(slug) {
    try { return parseInt(localStorage.getItem('mdn:v:' + slug) || '0', 10) || 0; } catch (e) { return 0; }
  }
  function setMyVote(slug, n) {
    try { localStorage.setItem('mdn:v:' + slug, String(n)); } catch (e) {}
  }
  function playerName() {
    try { return localStorage.getItem('mdn:name') || ''; } catch (e) { return ''; }
  }
  function saveName(n) {
    try { localStorage.setItem('mdn:name', n); } catch (e) {}
  }

  /* ---------- network ---------- */
  function req(path, opts, ms) {
    var ctl = typeof AbortController !== 'undefined' ? new AbortController() : null;
    var timer = setTimeout(function () { if (ctl) ctl.abort(); }, ms || 8000);
    return fetch(API + path, Object.assign({ mode: 'cors', signal: ctl ? ctl.signal : undefined }, opts || {}))
      .then(function (r) {
        clearTimeout(timer);
        if (!r.ok) throw new Error('http ' + r.status);
        return r.json();
      });
  }

  function getRatings(slugs) {
    var i, out = {};
    var chunks = [];
    for (i = 0; i < slugs.length; i += 40) chunks.push(slugs.slice(i, i + 40));
    return Promise.all(chunks.map(function (c) {
      return req('/api/ratings?slugs=' + encodeURIComponent(c.join(','))).catch(function () { return null; });
    })).then(function (parts) {
      parts.forEach(function (p) { if (p && p.ratings) Object.assign(out, p.ratings); });
      return out;
    });
  }

  function postRate(slug, stars) {
    return req('/api/rate', {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ slug: slug, stars: stars, voter: voter() })
    }, 9000);
  }

  function getScores(slug, limit) {
    return req('/api/scores?slug=' + encodeURIComponent(slug) + '&limit=' + (limit || 10));
  }

  function postScore(slug, score, name) {
    return req('/api/score', {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ slug: slug, score: score, name: name || '', voter: voter() })
    }, 9000);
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
    '.rate.done .rb{cursor:default}',
    '.lb{list-style:none;margin:10px 0 0;padding:0;display:flex;flex-direction:column;gap:6px;font-size:13.5px}',
    '.lb li{display:flex;gap:10px;align-items:baseline;padding:7px 11px;border:1px solid #1b2236;border-radius:10px;background:#0a0d18}',
    '.lb li b{color:#7c87a4;font-weight:600;min-width:1.4em}',
    '.lb li span{color:#eef1f9;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}',
    '.lb li em{margin-inline-start:auto;font-style:normal;color:#8ef0c0;font-variant-numeric:tabular-nums}',
    '.lb-empty{color:#7c87a4;font-size:13px;margin:10px 0 0}',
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
      b.textContent = '\u2605';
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
    }
    paint();

    function showAvg(r) {
      if (!r || !r.count) {
        avg.textContent = '';
        return;
      }
      avg.innerHTML = '<b>' + r.avg.toFixed(1) + '</b> / 5 (' + r.count + ')';
      avg.setAttribute('data-avg', String(r.avg));
    }

    var cached = window.__mdnRatings && window.__mdnRatings[slug];
    if (cached) showAvg(cached);

    buttons.forEach(function (b) {
      b.addEventListener('click', function () {
        var stars = Number(b.getAttribute('data-v'));
        mine = stars;
        setMyVote(slug, stars);
        paint();
        note.textContent = 'Thanks \u2014 saved on this device.';
        postRate(slug, stars).then(function (r) {
          if (r && r.ok) {
            showAvg(r);
            note.textContent = 'Thanks! You rated this ' + stars + '/5.';
          }
        }).catch(function () {
          note.textContent = 'Saved on this device. The rating service is unreachable right now.';
        });
      });
    });

    el._mdnShowAvg = showAvg;
  }

  /* ---------- leaderboards ---------- */
  function renderScores(el, rows) {
    el.innerHTML = '';
    if (!rows || !rows.length) {
      var p = document.createElement('p');
      p.className = 'lb-empty';
      p.textContent = 'No scores yet \u2014 be the first to post one.';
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
      name.textContent = r.name || 'Player';
      var sc = document.createElement('em');
      sc.textContent = Number(r.score).toLocaleString('en-US');
      li.appendChild(n); li.appendChild(name); li.appendChild(sc);
      ol.appendChild(li);
    });
    el.appendChild(ol);
  }

  function buildScores(el) {
    var slug = el.getAttribute('data-scores');
    if (!slug || el.getAttribute('data-ready')) return;
    el.setAttribute('data-ready', '1');
    var limit = parseInt(el.getAttribute('data-limit') || '10', 10) || 10;
    var loading = document.createElement('p');
    loading.className = 'lb-empty';
    loading.textContent = 'Loading the board\u2026';
    el.appendChild(loading);
    getScores(slug, limit).then(function (r) {
      el.innerHTML = '';
      renderScores(el, r && r.scores);
    }).catch(function () {
      el.innerHTML = '';
      var p = document.createElement('p');
      p.className = 'lb-empty';
      p.textContent = 'The leaderboard is offline right now \u2014 your best runs are still saved on this device.';
      el.appendChild(p);
    });
    el._mdnReload = function (rows) { el.innerHTML = ''; renderScores(el, rows); };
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

    el._mdnScore = 0;
    btn.addEventListener('click', function () {
      var score = Math.round(Number(el._mdnScore) || 0);
      if (!score) { msg.className = 'msg err'; msg.textContent = 'Play a round first.'; return; }
      var name = (input.value || '').trim().slice(0, 14);
      saveName(name);
      btn.disabled = true;
      msg.className = 'msg';
      msg.textContent = 'Posting\u2026';
      postScore(slug, score, name).then(function (r) {
        btn.disabled = false;
        if (r && r.ok) {
          msg.textContent = 'Posted \u2014 rank #' + r.rank + ' of ' + (r.scores ? r.scores.length : 0) + ' shown.';
          var board = document.querySelector('[data-scores="' + slug + '"]');
          if (board && board._mdnReload) board._mdnReload(r.scores);
        } else {
          msg.className = 'msg err';
          msg.textContent = 'Could not post that run.';
        }
      }).catch(function () {
        btn.disabled = false;
        msg.className = 'msg err';
        msg.textContent = 'The server is unreachable \u2014 try again later.';
      });
    });

    var overSel = el.getAttribute('data-over');
    var scoreSel = el.getAttribute('data-score-src');
    if (overSel) {
      var over = document.querySelector(overSel);
      var src = scoreSel ? document.querySelector(scoreSel) : null;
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

    var rates = [].slice.call(document.querySelectorAll('[data-rate]'));
    var slugs = [];
    rates.forEach(function (el) {
      var s = el.getAttribute('data-rate');
      if (s && slugs.indexOf(s) < 0) slugs.push(s);
    });

    rates.forEach(buildRate);

    if (slugs.length) {
      getRatings(slugs).then(function (map) {
        window.__mdnRatings = Object.assign(window.__mdnRatings || {}, map);
        rates.forEach(function (el) {
          var r = map[el.getAttribute('data-rate')];
          if (r && el._mdnShowAvg) el._mdnShowAvg(r);
        });
      }, function () {});
    }

    [].slice.call(document.querySelectorAll('[data-scores]')).forEach(buildScores);
    [].slice.call(document.querySelectorAll('[data-submit-score]')).forEach(buildSubmit);
  }

  window.MDN = {
    api: API,
    getRatings: getRatings,
    postRate: postRate,
    getScores: getScores,
    postScore: postScore,
    voter: voter
  };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
