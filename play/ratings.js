/* MD Nexa arcade client — shared star ratings and shared leaderboards.
 *
 * Every widget talks to our own Arcade API (the Worker in arcade_api/), so a
 * rating or a run is seen by every visitor, not just the device it came from.
 * If the API cannot be reached the widget falls back to the copy kept in
 * localStorage, so the page never shows an error where a number should be.
 *
 * Rating method (v2):
 *   - Every game has an MD Nexa score (1-5) from our own play tests, stored
 *     in play/games.json and shown as "MD Nexa ★ 4.9".
 *   - Visitors give 1-5 stars. The shared average and the number of votes are
 *     shown next to it, and the same widget works on the index cards, the
 *     game pages and the site itself (slug "mdnexa-site").
 *   - MDN.weighted() blends both into one number for the Leaders list:
 *     W = (8 * editorial + avg * votes) / (8 + votes). The 8-vote weight
 *     means a single 5-star vote cannot push a game to the top; it takes a
 *     real crowd to move the order.
 *
 * Widgets:
 *   <div data-rate="dodge" data-base="4.6"></div>        five clickable stars
 *   <div data-rate="mdnexa-site" data-site="1"></div>    site rating, no editorial score
 *   <div data-scores="dodge" data-limit="10"></div>      shared top runs
 *   <div data-submit-score="dodge" data-over="#ov" data-score-src="#ovScore"></div>
 *
 * Gentle rating prompt: on a game play page, after about a minute of real play
 * (and only when the visitor has not rated this game yet), a small card in the
 * corner asks for 1-5 stars. No overlay, no sound, no ads. "Not now" hides it
 * for 30 days; an ignored card hides for 14 days; at most one card per day.
 */
(function () {
  'use strict';
  var API = (window.MDNAPI && window.MDNAPI.base) || 'https://md-nexa-arcade-hub-cyd50b.freebuff.site';
  var VKEY = 'mdn:vid';
  var CACHE_KEY = 'mdn:ratings:v2';
  var CACHE_TTL = 10 * 60 * 1000;
  var BATCH = 80;
  var PRIOR = 8; // votes needed before the crowd outweighs our own score

  var AR = (document.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0;
  var S = AR ? {
    editor: 'MD Nexa', players: 'اللاعبون', noneYet: 'لا تقييمات من اللاعبين بعد',
    noRatings: 'لا تقييمات بعد', yours: 'تقييمك', rateThis: 'قيّم',
    saving: 'جارٍ الحفظ…',
    thanks: 'شكرًا — تقييمك ظهر لجميع اللاعبين.',
    thanksSite: 'شكرًا — تقييمك للموقع ظهر للجميع.',
    savedLocal: 'حُفظ على جهازك؛ سيظهر للجميع عند عودة الاتصال.',
    rateAria: 'قيّم {n} من 5',
    name: 'اسمك', post: 'انشر النتيجة', needRound: 'العب جولة أولًا.', posting: 'جارٍ النشر…',
    posted: 'نُشرت — ترتيبك #{n} على اللوحة المشتركة.',
    savedScore: 'حُفظت على جهازك — تُنشر عند عودة الاتصال.',
    rejectedScore: 'لم تُقبل النتيجة — لم تُنشر.',
    emptyBoard: 'لا أحد نشر نتيجة بعد — كن أول اسم على اللوحة.',
    sharedBoard: 'لوحة مشتركة — كل اللاعبين على MD Nexa، وتتحدث مباشرة.',
    localBoard: 'دون اتصال: نعرض النتائج المحفوظة على هذا الجهاز.',
    loading: 'جارٍ تحميل اللوحة…', boardName: 'اسم لوحة الصدارة',
    rpTitle: 'هل تستمتع باللعبة؟', rpAria: 'قيّم هذه اللعبة', rpNo: 'ليس الآن', rpClose: 'إغلاق',
    rpThanks: 'شكرًا — وصل تقييمك!', rpThanksLocal: 'حُفظ على جهازك؛ يُنشر عند عودة الاتصال.'
  } : {
    editor: 'MD Nexa', players: 'Players', noneYet: 'No player ratings yet',
    noRatings: 'No ratings yet', yours: 'Your rating', rateThis: 'Rate',
    saving: 'Saving…',
    thanks: 'Thanks — your rating is in for everyone playing this game.',
    thanksSite: 'Thanks — your rating is in for everyone visiting the arcade.',
    savedLocal: 'Saved on this device; it will show for everyone once you are back online.',
    rateAria: 'Rate {n} out of 5',
    name: 'Your name', post: 'Post score', needRound: 'Play a round first.', posting: 'Posting…',
    posted: 'Posted — you are #{n} on the shared board.',
    savedScore: 'Saved on this device — it posts when you are back online.',
    rejectedScore: 'Score not accepted — not posted.',
    emptyBoard: 'Nobody has posted a run yet — be the first on the board.',
    sharedBoard: 'Shared board — every player on MD Nexa, updated live.',
    localBoard: 'Offline: showing the runs saved on this device.',
    loading: 'Loading the board…', boardName: 'Name for the leaderboard',
    rpTitle: 'Enjoying this game?', rpAria: 'Rate this game', rpNo: 'Not now', rpClose: 'Close',
    rpThanks: 'Thanks — your rating is in!', rpThanksLocal: 'Saved on this device; it posts when you are online.'
  };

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
  // Save the name the server accepted with a score (a first post may get a
  // free alternative). Uses player.js when it is on the page so the name
  // stops being a local-only default and all widgets update.
  function rememberName(n) {
    n = String(n == null ? '' : n).replace(/\s+/g, ' ').trim().slice(0, 14);
    if (!n) return;
    var M = window.MDN;
    if (M && typeof M.confirmName === 'function') {
      try { if (M.confirmName(n)) return; } catch (e) {}
    }
    try { ls('mdn:name', n); ls('mdn:name:auto', '0'); } catch (e) {}
    try { document.dispatchEvent(new CustomEvent('mdn:name', { detail: { name: n } })); } catch (e) {}
  }
  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function api(path, body) {
    var ctrl = typeof AbortController === 'function' ? new AbortController() : null;
    var timer = ctrl && setTimeout(function () { ctrl.abort(); }, 6000);
    var init = { method: body ? 'POST' : 'GET', headers: { 'content-type': 'application/json' } };
    if (ctrl) init.signal = ctrl.signal;
    if (body) init.body = JSON.stringify(body);
    return fetch(API + path, init).then(function (r) {
      if (timer) clearTimeout(timer);
      if (!r.ok) {
        var err = new Error(r.status);
        err.status = r.status;
        throw err;
      }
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
  /* Every accepted score comes through here or the offline queue below:
     bridge.js, hosted-auto.js, the Post button and share-score.js all call
     MDN.postScore. One game_score event therefore matches one score on the
     shared board. Rejected and not-yet-posted scores send nothing. */
  function trackScore(slug, score) {
    try {
      if (window.MDNAnalytics && typeof window.MDNAnalytics.event === 'function') {
        window.MDNAnalytics.event('game_score', { slug: slug, score: Math.round(Number(score) || 0) });
      }
    } catch (e) {}
  }
  function postScore(slug, score, nameIn) {
    var row = { name: (nameIn || '').slice(0, 14) || 'Player', score: Math.round(score) };
    /* One points currency for the whole arcade: the raw score is only ever
       compared with your own best in the same game (play/points.js). */
    try { if (window.MDNPoints) window.MDNPoints.award(slug, row.score); } catch (e) {}
    var rows = board(slug); rows.push(row); saveBoard(slug, rows);
    var local = rows.indexOf(row) + 1;
    return api('/api/score', { slug: slug, voter: voter(), score: row.score, name: row.name })
      .then(function (j) {
        trackScore(slug, row.score);
        return { shared: true, rank: j.rank || local, scores: j.scores || [], name: j.name || row.name };
      })
      .catch(function (e) {
        // A score the API refused (above the game cap, unusual, bad input)
        // will be refused again: do not queue it for endless retries.
        if (e && Number(e.status) === 400) {
          return { shared: false, rejected: true, rank: 0, scores: rows.slice(0, 10), name: row.name };
        }
        var q = pending(PEND_SCORE);
        q.push({ id: 's' + Date.now().toString(36) + Math.floor(Math.random() * 1e4).toString(36), slug: slug, score: row.score, name: row.name });
        savePending(PEND_SCORE, q);
        return { shared: false, rank: local, scores: rows.slice(0, 10), name: row.name };
      });
  }

  /* ------------------------------------------------------------ rating cache */
  function readCache() {
    try {
      var box = JSON.parse(ls(CACHE_KEY) || 'null');
      if (!box || !box.map || !box.at) return null;
      return box;
    } catch (e) { return null; }
  }
  function writeCache(map) {
    try { ls(CACHE_KEY, JSON.stringify({ at: Date.now(), map: map })); } catch (e) {}
  }
  var live = {};
  (function seed() {
    var c = readCache();
    if (c && Date.now() - c.at < CACHE_TTL) {
      for (var k in c.map) if (Object.prototype.hasOwnProperty.call(c.map, k)) live[k] = c.map[k];
    }
  })();

  function noteLive(slug, d, shared) {
    if (!slug || !d) return;
    live[slug] = { avg: Number(d.avg) || 0, count: Number(d.count) || 0 };
    try {
      MDN._ratings = live;
      document.dispatchEvent(new CustomEvent('mdn:ratings', { detail: { slug: slug, rating: live[slug], shared: shared !== false } }));
    } catch (e) {}
  }

  function getRatings(slugs) {
    if (!slugs.length) return Promise.resolve({});
    return api('/api/ratings?slugs=' + encodeURIComponent(slugs.join(',')))
      .then(function (j) {
        var map = j.ratings || {};
        var merged = {};
        for (var k in live) if (Object.prototype.hasOwnProperty.call(live, k)) merged[k] = live[k];
        for (var s in map) if (Object.prototype.hasOwnProperty.call(map, s)) {
          merged[s] = { avg: Number(map[s].avg) || 0, count: Number(map[s].count) || 0 };
          live[s] = merged[s];
        }
        writeCache(merged);
        return map;
      })
      .catch(function () {
        var out = {};
        slugs.forEach(function (s) { if (live[s] && mine(s)) out[s] = live[s]; });
        return out;
      });
  }
  var PEND_RATE = 'mdn:pend:rate';
  var PEND_SCORE = 'mdn:pend:score';
  function pending(k) {
    try { var v = JSON.parse(ls(k) || '[]'); return Array.isArray(v) ? v : []; } catch (e) { return []; }
  }
  function savePending(k, v) { try { ls(k, JSON.stringify(v.slice(0, 40))); } catch (e) {} }
  function dropPending(k, match) { savePending(k, pending(k).filter(function (x) { return !match(x); })); }

  function postRate(slug, stars) {
    ls('mdn:v:' + slug, String(stars));
    var q = pending(PEND_RATE).filter(function (x) { return x.slug !== slug; });
    q.push({ slug: slug, stars: stars });
    savePending(PEND_RATE, q);
    return api('/api/rate', { slug: slug, voter: voter(), stars: stars })
      .then(function (j) {
        var d = { avg: Number(j.avg) || stars, count: Number(j.count) || 1 };
        dropPending(PEND_RATE, function (x) { return x.slug === slug && x.stars === stars; });
        noteLive(slug, d, true);
        [].forEach.call(document.querySelectorAll('[data-rate="' + slug + '"]'), function (b) {
          if (b._setVote) b._setVote(stars);
          if (b._setAvg) b._setAvg(d);
        });
        return { shared: true, avg: d.avg, count: d.count };
      })
      .catch(function () { return { shared: false, avg: stars, count: 1 }; });
  }

  /* Ratings and scores written while the API is unreachable wait here and post
     as soon as the connection is back. */
  function flushPending() {
    pending(PEND_RATE).forEach(function (x) {
      if (!x || !x.slug || !x.stars) return;
      api('/api/rate', { slug: x.slug, voter: voter(), stars: x.stars }).then(function (j) {
        var d = { avg: Number(j.avg) || x.stars, count: Number(j.count) || 1 };
        dropPending(PEND_RATE, function (y) { return y.slug === x.slug && y.stars === x.stars; });
        noteLive(x.slug, d, true);
        [].forEach.call(document.querySelectorAll('[data-rate="' + x.slug + '"]'), function (b) {
          if (b._setVote) b._setVote(x.stars);
          if (b._setAvg) b._setAvg(d);
        });
      }).catch(function () {});
    });
    pending(PEND_SCORE).forEach(function (x) {
      if (!x || !x.slug || !x.score) return;
      api('/api/score', { slug: x.slug, voter: voter(), score: x.score, name: x.name || 'Player' }).then(function (j) {
        trackScore(x.slug, x.score);
        dropPending(PEND_SCORE, function (y) { return y.id === x.id; });
        if (j && j.name) rememberName(j.name);
        var b = document.querySelector('[data-scores="' + x.slug + '"]');
        if (b && b._mdnReload && j && j.scores) b._mdnReload(j.scores);
      }).catch(function (e) {
        // Queued score refused for good: drop it instead of retrying for ever.
        if (e && Number(e.status) === 400) dropPending(PEND_SCORE, function (y) { return y.id === x.id; });
      });
    });
  }

  /* Weighted score used by the Leaders list: our own score plus the crowd.
     With no votes it is the editorial score; a few votes move it a little;
     a large crowd moves it to the real average. */
  function weighted(base, d) {
    var b = Number(base) || 0;
    var count = d && d.count ? Number(d.count) : 0;
    var avg = d && d.avg ? Number(d.avg) : 0;
    if (!count || !avg) return b;
    return (PRIOR * b + avg * count) / (PRIOR + count);
  }

  var CSS = [
    '.rate-w{display:flex;align-items:center;gap:3px 4px;flex-wrap:wrap;font-size:12.5px;line-height:1.5;color:#8791ad;font-family:inherit}',
    '.rate-w .rb{background:none;border:0;padding:0 1px;margin:0;cursor:pointer;color:#3d4560;font-size:17px;line-height:1.2;font-family:inherit;transition:color .12s,transform .12s}',
    '.rate-w .rb.on{color:#ffd166}.rate-w .rb:hover,.rate-w .rb:focus-visible{color:#ffd166;transform:scale(1.18)}',
    '.rate-w .rb:focus-visible{outline:2px solid #5fe3ff;outline-offset:2px;border-radius:6px}',
    '.rate-w .rt-avg{margin-inline-start:auto;display:inline-flex;flex-wrap:wrap;align-items:center;gap:3px 6px;color:#a7b2cc;font-size:12px;white-space:nowrap;font-variant-numeric:tabular-nums}',
    '.rate-w .rt-avg b{color:#ffd166;font-weight:750}',
    '.rate-w .rt-avg .ed{color:#9aa6c4}.rate-w .rt-avg .ed b{color:#ffd166}',
    '.rate-w .rt-avg .pl{color:#a7b2cc}.rate-w .rt-avg .pl b{color:#ffd166}',
    '.rate-w .rt-avg .n{color:#7c87a4;font-size:11px}',
    '.rate-w .rt-avg .sep{color:#4b5574}',
    '.rate-w .rt-avg .dim{color:#6b7590}',
    '.rate-w .rt-note{flex-basis:100%;color:#7c87a4;font-size:11px}.rate-w .rt-note:empty{display:none}',
    '.rate-w.rate-compact{padding-top:7px;margin-top:3px;border-top:1px solid rgba(123,140,248,.16);gap:1px 3px;position:relative;z-index:7}',
    '.rate-w.rate-compact .rb{font-size:15px;padding:0}',
    '.rate-w.rate-compact .rt-avg{font-size:11.5px;gap:2px 3px}',
    '.rate-w.rate-compact .rt-note{font-size:10.5px}',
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
    '.rp{position:fixed;inset-inline-start:12px;bottom:calc(12px + env(safe-area-inset-bottom,0px));z-index:2147483000;box-sizing:border-box;max-width:min(270px,calc(100vw - 24px));padding:11px 32px 9px 14px;border-radius:14px;background:#12102a;border:1px solid rgba(255,255,255,.16);box-shadow:0 10px 30px rgba(0,0,0,.5);color:#e9ecff;font-family:inherit;font-size:13px;line-height:1.4;text-align:start;animation:rpIn .25s ease-out}',
    '@keyframes rpIn{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}',
    '@media (prefers-reduced-motion:reduce){.rp{animation:none}}',
    '.rp-t{font-weight:700;font-size:13px;padding-inline-end:4px}',
    '.rp-x{position:absolute;top:4px;inset-inline-end:5px;background:none;border:0;color:#8791ad;font-family:inherit;font-size:20px;line-height:1;padding:3px 6px;cursor:pointer;border-radius:8px}',
    '.rp-x:hover,.rp-x:focus-visible{color:#fff}',
    '.rp-x:focus-visible,.rp-b:focus-visible,.rp-no:focus-visible{outline:2px solid #5fe3ff;outline-offset:2px}',
    '.rp-s{display:flex;gap:2px;margin:3px 0 1px}',
    '.rp-b{background:none;border:0;padding:0 2px;margin:0;cursor:pointer;color:#3d4560;font-family:inherit;font-size:25px;line-height:1.15;transition:color .12s,transform .12s}',
    '.rp-b.on,.rp-b:hover,.rp-b:focus-visible{color:#ffd166;transform:scale(1.12)}',
    '.rp-b:disabled{cursor:default}',
    '.rp-n{font-size:11.5px;color:#8791ad;min-height:16px}',
    '.rp-no{background:none;border:0;padding:0;color:#8791ad;font-family:inherit;font-size:11.5px;text-decoration:underline;cursor:pointer}',
    '.rp-no:hover{color:#e9ecff}',
    '.rp-thanks .rp-t{color:#ffd166}'
  ].join('\n');

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  /* ------------------------------------------------------------- star widget */
  function buildRate(box) {
    var slug = box.getAttribute('data-rate');
    if (!slug || box.getAttribute('data-ready')) return;
    box.setAttribute('data-ready', '1');
    var compact = box.hasAttribute('data-compact');
    var site = !!box.getAttribute('data-site');
    var base = parseFloat(box.getAttribute('data-base')) || 0;
    box.classList.add('rate-w');
    if (compact) box.classList.add('rate-compact');
    var stars = [], mineNow = mine(slug);
    for (var i = 1; i <= 5; i++) {
      var b = el('button', 'rb', '★');
      b.type = 'button';
      b.setAttribute('data-v', String(i));
      b.setAttribute('aria-label', S.rateAria.replace('{n}', i));
      b.addEventListener('click', rate);
      box.appendChild(b);
      stars.push(b);
    }
    var avg = el('span', 'rt-avg');
    box.appendChild(avg);
    var note = el('span', 'rt-note');
    box.appendChild(note);

    function paint() {
      stars.forEach(function (b) {
        var on = +b.getAttribute('data-v') <= mineNow;
        b.classList.toggle('on', on);
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
    }
    function paintAvg(d) {
      var count = d && d.count ? Number(d.count) : 0;
      var a = count ? Number(d.avg) || 0 : 0;
      var html = '';
      if (compact) {
        if (count) html = '<b>★ ' + a.toFixed(1) + '</b> <span class="n">(' + count + ')</span>';
        else html = '<span class="dim">' + (mineNow ? S.yours : S.rateThis) + '</span>';
      } else if (site || !base) {
        if (count) html = '<span class="pl">' + S.players + ' <b>★ ' + a.toFixed(1) + '</b> <span class="n">(' + count + ')</span></span>';
        else html = '<span class="dim">' + (mineNow ? S.yours : S.noRatings) + '</span>';
      } else {
        html = '<span class="ed">' + S.editor + ' <b>★ ' + base.toFixed(1) + '</b></span>';
        if (count) html += '<span class="sep">·</span><span class="pl">' + S.players + ' <b>★ ' + a.toFixed(1) + '</b> <span class="n">(' + count + ')</span></span>';
        else html += '<span class="sep">·</span><span class="dim">' + S.noneYet + '</span>';
      }
      avg.innerHTML = html;
    }
    function rate(ev) {
      var btn = ev && ev.currentTarget;
      mineNow = +btn.getAttribute('data-v');
      paint();
      note.textContent = S.saving;
      postRate(slug, mineNow).then(function (r) {
        paintAvg(r);
        note.textContent = r.shared ? (site ? S.thanksSite : S.thanks) : S.savedLocal;
        try {
          if (window.MDNAnalytics && window.MDNAnalytics.event) {
            window.MDNAnalytics.event('game_rate', { slug: slug, stars: mineNow, shared: r.shared });
          }
        } catch (e) {}
      });
    }
    paint();
    box._setAvg = paintAvg;
    box._setVote = function (v) { mineNow = v; paint(); };
    box._ratingSlug = slug;
    var seeded = live[slug] || null;
    paintAvg(seeded);
  }

  /* --------------------------------------------------------- scores widgets */
  function renderScores(box, res) {
    box.innerHTML = '';
    var rows = (res && res.scores) || [];
    if (!rows.length) {
      box.appendChild(el('p', 'lb-empty', S.emptyBoard));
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
    box.appendChild(el('p', 'lb-note', res && res.shared ? S.sharedBoard : S.localBoard));
  }

  function buildScores(box) {
    var slug = box.getAttribute('data-scores');
    if (!slug || box.getAttribute('data-ready')) return;
    box.setAttribute('data-ready', '1');
    box.innerHTML = '';
    box.appendChild(el('p', 'lb-note', S.loading));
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
    input.type = 'text'; input.maxLength = 14; input.placeholder = S.name;
    input.value = name() || (window.MDN && window.MDN.autoName ? window.MDN.autoName() || '' : '');
    input.readOnly = true; input.setAttribute('aria-label', S.boardName);
    document.addEventListener('mdn:name', function (e) {
      var n = (e && e.detail && e.detail.name) || name();
      if (n) input.value = n;
    });
    var btn = el('button', null, S.post); btn.type = 'button';
    var msg = el('span', 'msg');
    box.appendChild(input); box.appendChild(btn); box.appendChild(msg);

    var src = document.querySelector(box.getAttribute('data-score-src') || '');
    var over = document.querySelector(box.getAttribute('data-over') || '');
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
      if (!s) { msg.className = 'msg err'; msg.textContent = S.needRound; return; }
      var M = window.MDN;
      var who = (M && M.autoName ? M.autoName() : '') || (input.value || '').trim().slice(0, 14);
      if (!who) { msg.className = 'msg err'; msg.textContent = S.name + '?'; return; }
      input.value = who;
      msg.className = 'msg'; msg.textContent = S.posting;
      postScore(slug, s, who).then(function (r) {
        if (r && r.name) {
          if (r.shared !== false) rememberName(r.name);
          else { try { ls('mdn:name', r.name); } catch (e) {} }
          input.value = r.name;
        }
        msg.className = 'msg';
        msg.textContent = r.shared ? S.posted.replace('{n}', r.rank) : (r.rejected ? S.rejectedScore : S.savedScore);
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

  /* ------------------------------------------------ index cards: star widget */
  function autoCards() {
    [].forEach.call(document.querySelectorAll('.card'), function (card) {
      if (card.querySelector('.rate')) return;
      var img = card.querySelector('.cover img');
      var m = img && /\/play\/covers\/([a-z0-9][a-z0-9-]*)\.jpg/.exec(img.getAttribute('src') || '');
      if (!m) return;
      var h = card.querySelector('h3');
      var box = el('div', 'rate');
      box.setAttribute('data-rate', m[1]);
      box.setAttribute('data-compact', '1');
      var base = card.getAttribute('data-score');
      if (base) box.setAttribute('data-base', base);
      box.setAttribute('aria-label', (AR ? 'قيّم ' : 'Rate ') + (h ? h.textContent.trim() : m[1]) + (AR ? ' من 1 إلى 5' : ' from 1 to 5'));
      var foot = card.querySelector('.card-foot');
      var body = card.querySelector('.body') || card;
      if (foot) body.insertBefore(box, foot); else body.appendChild(box);
    });
  }

  /* -------------------------------------------------------- rating prompt */
  var RP_PLAY_MS = 60000;          // visible play time before asking
  var RP_HIDE_MS = 25000;          // remove the card when it is ignored
  var RP_SNOOZE_DISMISS = 30 * 864e5;
  var RP_SNOOZE_IGNORE = 14 * 864e5;
  var RP_GLOBAL_GAP = 20 * 3600e3; // at most one prompt per day per device

  function rpTarget() {
    if (window.top !== window.self) return null;
    var m = /^\/(?:ar\/)?play\/([a-z0-9-]+)\/play\/?$/.exec(location.pathname);
    if (m) return m[1];
    // Landing pages of games that play in the page itself (canvas or iframe).
    var box = document.querySelector('[data-rate]');
    var slug = box && box.getAttribute('data-rate');
    if (!slug || slug === 'mdnexa-site') return null;
    if (!document.querySelector('canvas, iframe')) return null;
    return slug;
  }
  function rpAllowed(slug) {
    if (mine(slug)) return false;
    var now = Date.now();
    var last = parseInt(ls('mdn:rp:last') || '0', 10) || 0;
    if (last && now - last < RP_GLOBAL_GAP) return false;
    var rec = null;
    try { rec = JSON.parse(ls('mdn:rp:' + slug) || 'null'); } catch (e) {}
    if (rec && rec.t) {
      var wait = rec.d ? RP_SNOOZE_DISMISS : RP_SNOOZE_IGNORE;
      if (now - rec.t < wait) return false;
    }
    return true;
  }
  function rpMark(slug, dismissed) {
    try { ls('mdn:rp:' + slug, JSON.stringify({ t: Date.now(), d: dismissed ? 1 : 0 })); } catch (e) {}
  }
  function rpEvent(name, slug) {
    try {
      if (window.MDNAnalytics && window.MDNAnalytics.event) window.MDNAnalytics.event(name, { slug: slug });
    } catch (e) {}
  }

  function initRatePrompt() {
    var slug = null;
    try { slug = rpTarget(); } catch (e) {}
    if (!slug || !rpAllowed(slug)) return;
    var visible = 0, lastTick = 0, signal = false, done = false;
    function engage() { signal = true; }
    ['pointerdown', 'keydown', 'touchstart'].forEach(function (ev) {
      window.addEventListener(ev, engage, { passive: true, capture: true });
    });
    // A click into the game iframe blurs this window: that means play started.
    window.addEventListener('blur', function () {
      if (document.visibilityState === 'visible') engage();
    });
    var timer = setInterval(function () {
      var now = Date.now();
      if (document.visibilityState === 'visible') {
        if (lastTick) visible += Math.min(now - lastTick, 2000);
        lastTick = now;
      } else { lastTick = 0; }
      if (!done && signal && visible >= RP_PLAY_MS) { done = true; clearInterval(timer); showPrompt(); }
      else if (!done && !signal && visible >= 240000) { done = true; clearInterval(timer); }
    }, 1000);

    function showPrompt() {
      if (!rpAllowed(slug)) return;
      ls('mdn:rp:last', String(Date.now()));
      rpMark(slug, false);
      rpEvent('rate_prompt_shown', slug);
      var card = el('aside', 'rp');
      card.setAttribute('role', 'complementary');
      card.setAttribute('aria-label', S.rpAria);
      var x = el('button', 'rp-x', '\u00d7');
      x.type = 'button'; x.setAttribute('aria-label', S.rpClose);
      var title = el('div', 'rp-t', S.rpTitle);
      var row = el('div', 'rp-s');
      row.setAttribute('role', 'group');
      row.setAttribute('aria-label', S.rpAria);
      var note = el('div', 'rp-n');
      var no = el('button', 'rp-no', S.rpNo);
      no.type = 'button';
      note.appendChild(no);
      var stars = [];
      function paint(n) {
        stars.forEach(function (b) {
          b.classList.toggle('on', n > 0 && +b.getAttribute('data-v') <= n);
        });
      }
      function close() {
        clearTimeout(hideT);
        if (card.parentNode) card.parentNode.removeChild(card);
      }
      function dismiss() {
        rpMark(slug, true);
        rpEvent('rate_prompt_dismissed', slug);
        close();
      }
      function vote(n) {
        paint(n);
        stars.forEach(function (b) { b.disabled = true; });
        note.textContent = S.saving;
        postRate(slug, n).then(function (r) {
          card.classList.add('rp-thanks');
          row.style.display = 'none';
          title.textContent = r.shared ? S.rpThanks : S.rpThanksLocal;
          if (no.parentNode) no.parentNode.removeChild(no);
          try {
            if (window.MDNAnalytics && window.MDNAnalytics.event) {
              window.MDNAnalytics.event('game_rate', { slug: slug, stars: n, shared: r.shared, prompt: 1 });
            }
          } catch (e) {}
          clearTimeout(hideT);
          setTimeout(close, r.shared ? 2400 : 4500);
        });
      }
      for (var i = 1; i <= 5; i++) {
        (function (n) {
          var b = el('button', 'rp-b', '\u2605');
          b.type = 'button';
          b.setAttribute('data-v', String(n));
          b.setAttribute('aria-label', S.rateAria.replace('{n}', n));
          b.addEventListener('mouseenter', function () { paint(n); });
          b.addEventListener('mouseleave', function () { paint(0); });
          b.addEventListener('click', function () { vote(n); });
          row.appendChild(b);
          stars.push(b);
        })(i);
      }
      x.addEventListener('click', dismiss);
      no.addEventListener('click', dismiss);
      card.appendChild(x);
      card.appendChild(title);
      card.appendChild(row);
      card.appendChild(note);
      document.body.appendChild(card);
      var hideT = setTimeout(close, RP_HIDE_MS);
    }
  }

  /* ------------------------------------------------------------- averages */
  function boxes() { return [].slice.call(document.querySelectorAll('[data-rate]:not([data-sitedup])')); }
  function loadAvg() {
    var list = boxes(), slugs = [];
    list.forEach(function (b) {
      var s = b.getAttribute('data-rate');
      if (s && slugs.indexOf(s) < 0) slugs.push(s);
    });
    for (var i = 0; i < slugs.length; i += BATCH) {
      (function (batch) {
        getRatings(batch).then(function (map) {
          list.forEach(function (b) {
            var s = b.getAttribute('data-rate');
            if (batch.indexOf(s) > -1 && b._setAvg) b._setAvg(map[s] || live[s] || null);
          });
          try {
            document.dispatchEvent(new CustomEvent('mdn:ratings', { detail: { batch: batch, ratings: map } }));
          } catch (e) {}
        });
      })(slugs.slice(i, i + BATCH));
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
    flushPending();
    try { initRatePrompt(); } catch (e) {}
  }
  window.addEventListener('online', function () { flushPending(); });

  window.MDN = Object.assign(window.MDN || {}, {
    shared: true, api: API, voter: voter,
    getRatings: getRatings, postRate: postRate,
    getScores: getScores, postScore: postScore,
    weighted: weighted, prior: PRIOR
  });
  window.MDN._ratings = live;

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
