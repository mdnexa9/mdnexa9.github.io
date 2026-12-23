/* MD Nexa arcade — automatic leaderboard posting for hosted games.
 *
 * Hosted games (own: false in play/games.json) run unchanged in an iframe at
 * /play/<slug>/game/ and never send mdn:score through bridge.js. Their play
 * page has a small glue script that reads a result (or counts minutes when the
 * game keeps its score inside a canvas) and shows a "Post" button.
 *
 * This file closes the gap without touching any copied game file: it reads the
 * same run value from the game's own public state or from minutes played, and
 * posts the session best to the shared board by itself:
 *
 *   - score games: when the score stops rising for a few seconds (end of a
 *     run) and when the player leaves the page;
 *   - minutes games: when the player leaves or hides the page, once the value
 *     is at least one minute;
 *   - pelican-ride posts its run through MDN.postScore itself: this file
 *     saves the default name before the first run and shares that post.
 *
 * After a shared post the score is shared the same way own games do it
 * (MDNShare.auto). A default name ("Player XXX") is saved on the first visit
 * so no dialog blocks the automatic post.
 */
(function () {
  'use strict';
  var W = window, D = document;
  var m = /^\/play\/([a-z0-9][a-z0-9-]*)\/play\/?$/.exec(location.pathname);
  if (!m) return;
  var SLUG = m[1];

  /* The 28 hosted games. Own games that also use an iframe are not in this
     list: bridge.js + share-score.js already handle their scores. */
  var HOSTED = {
    'sunforge': 1, 'cayley': 1, 'ring-battle': 1, 'voidsea': 1, 'hexgl': 1,
    'skyline': 1, 'kilnheart': 1, 'voxel-musou': 1, 'classic-pool': 1,
    'cinderwatch': 1, 'baron': 1, 'loststorm': 1, 'pelican-ride': 1,
    'regolith': 1, 'kart-royale': 1, 'mahjong-solitaire': 1, 'chess': 1,
    'solitaire': 1, 'dark-room': 1, 'hextris': 1, 'space-company': 1,
    'minipunk': 1, 'antimatter-dimensions': 1, 'micropolis': 1,
    'slay-the-web': 1, 'shapez': 1, 'shattered-pixel-dungeon': 1, 'doom': 1
  };
  if (!HOSTED[SLUG]) return;

  /* These four have no readable result (the score board was removed for
     regolith and kart-royale; shattered-pixel-dungeon and doom keep their
     numbers inside their own saves). Nothing is invented for them. */
  var SKIP = {
    'regolith': 1, 'kart-royale': 1, 'shattered-pixel-dungeon': 1, 'doom': 1
  };
  if (SKIP[SLUG]) return;

  var frame = D.querySelector('.pstage iframe');
  if (!frame) return;
  if (W.MDNShareHosted) return;

  var QUIET_MS = 6000;

  function num(v) {
    v = parseFloat(v);
    return isFinite(v) && v > 0 ? v : 0;
  }
  function win() { try { return frame.contentWindow; } catch (e) { return null; } }
  function doc() { try { return frame.contentDocument; } catch (e) { return null; } }
  function ssGet(k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } }
  function ssSet(k, v) { try { sessionStorage.setItem(k, v); } catch (e) {} }

  function defaultName() {
    try {
      if (W.MDN && typeof W.MDN.autoName === 'function') return W.MDN.autoName() || '';
      if (W.MDN && typeof W.MDN.playerName === 'function') return W.MDN.playerName() || '';
    } catch (e) {}
    return '';
  }

  /* ---------------------------------------------------------------- readers */
  var started = Date.now(), deepestZone = 0, bestLap = 0;
  var SCORE = {
    'sunforge': function () {
      var w = win(), h = w && w.__sunforge;
      if (!h || typeof h.state !== 'function') return 0;
      var s = h.state();
      if (!s) return 0;
      return num(s.kills) * 10 + num(s.depth) * 100 + num(s.level) * 50;
    },
    'ring-battle': function () {
      var w = win(), h = w && w.__game;
      if (!h || typeof h.getState !== 'function') return 0;
      var s = h.getState();
      return s && s.scores ? num(s.scores.blue) : 0;
    },
    'voidsea': function () {
      var w = win(), h = w && w.__VOIDSEA__;
      if (!h || typeof h.state !== 'function') return 0;
      var s = h.state();
      return s ? num(s.credits) : 0;
    },
    'hexgl': function () {
      var d = doc(), el = d && d.getElementById('time');
      if (!el) return 0;
      var txt = String(el.textContent || '').trim();
      if (!txt) return 0;
      var mm = /^(\d+):(\d+(?:\.\d+)?)$/.exec(txt);
      var t = mm ? num(mm[1]) * 60 + num(mm[2]) : num(txt);
      if (!(t > 1)) return 0;
      if (!bestLap || t < bestLap) bestLap = t;
      return Math.round(600000 / bestLap);
    },
    'kilnheart': function () {
      var w = win();
      if (!w || !w.KILNHEART || typeof w.KILNHEART.state !== 'function') return 0;
      var s = w.KILNHEART.state();
      if (!s) return 0;
      var z = parseInt(s.zone, 10);
      if (z > deepestZone && z >= 0) deepestZone = z;
      return (parseInt(s.kills, 10) || 0) * 10 + deepestZone * 250;
    },
    'hextris': function () {
      var w = win();
      return w ? num(w.score) : 0;
    },
    'solitaire': function () {
      var w = win(), e = w && w.Engine;
      if (!e || typeof e.getState !== 'function') return 0;
      var s = e.getState();
      return s && s.score ? num(s.score.total) : 0;
    }
  };
  var kind = SCORE[SLUG] ? 'score' : 'minutes';
  var reader = SCORE[SLUG] || function () {
    return Math.floor((Date.now() - started) / 60000);
  };

  /* ------------------------------------------------------------ pelican-ride */
  /* The game already posts its own run through parent.MDN.postScore. Save the
     default name first so player.js does not open the name dialog, then share
     the post and offer the rating prompt once the run is on the board. */
  if (SLUG === 'pelican-ride') {
    defaultName();
    if (W.MDN && typeof W.MDN.postScore === 'function' && !W.MDN.__hostedWrap) {
      W.MDN.__hostedWrap = true;
      var origPost = W.MDN.postScore;
      W.MDN.postScore = function (slug, score, name) {
        var p = origPost.apply(W.MDN, arguments);
        try {
          p.then(function (r) {
            if (!r || !r.shared || slug !== 'pelican-ride') return;
            if (!W.MDNShare) return;
            var who = '';
            try { who = (W.MDN.playerName && W.MDN.playerName()) || name || ''; } catch (e) {}
            if (W.MDNShare.auto) W.MDNShare.auto('pelican-ride', Math.round(Number(score) || 0), who, r.rank);
            if (W.MDNShare.promptRate) W.MDNShare.promptRate('pelican-ride', 3200);
          }, function () {});
        } catch (e) {}
        return p;
      };
    }
    W.MDNShareHosted = { slug: SLUG, kind: 'own', value: function () { return 0; }, flush: function () {} };
    return;
  }

  /* ------------------------------------------------------------- auto-posting */
  var sessionBest = 0, postedValue = 0, quietTimer = 0;

  function sameValueRecently(v) {
    var g = ssGet('mdn:ha:' + SLUG);
    if (!g) return false;
    try {
      var j = JSON.parse(g);
      return !!(j && j.v === v && Date.now() - j.at < 60000);
    } catch (e) { return false; }
  }
  function markPosted(v) {
    postedValue = Math.max(postedValue, v);
    ssSet('mdn:ha:' + SLUG, JSON.stringify({ v: v, at: Date.now() }));
  }

  function beacon(v, name) {
    try {
      var base = (W.MDN && typeof W.MDN.api === 'string') ? W.MDN.api : '';
      if (!base || !W.MDN.voter) return;
      /* This leave path posts with a raw beacon, not MDN.postScore, so it
         sends its own game_score. The visible post path goes through
         MDN.postScore and gets the event from ratings.js there. */
      try {
        if (W.MDNAnalytics && typeof W.MDNAnalytics.event === 'function') {
          W.MDNAnalytics.event('game_score', { slug: SLUG, score: v });
        }
      } catch (e) {}
      var body = JSON.stringify({ slug: SLUG, voter: W.MDN.voter(), score: v, name: name });
      var url = base.replace(/\/+$/, '') + '/api/score';
      if (navigator.sendBeacon) {
        navigator.sendBeacon(url, new Blob([body], { type: 'text/plain' }));
      } else if (typeof fetch === 'function') {
        fetch(url, {
          method: 'POST', headers: { 'content-type': 'application/json' },
          body: body, keepalive: true
        }).catch(function () {});
      }
    } catch (e) {}
  }

  /* share=true only while the page is visible: a share sheet cannot open from
     a hidden tab, so a leaving player just gets the run on the board. */
  function post(v, share, leave) {
    v = Math.round(Number(v) || 0);
    if (!(v > 0) || v <= postedValue) return;
    if (!W.MDN || typeof W.MDN.postScore !== 'function') return;
    var name = defaultName();
    if (!name) return;
    if (sameValueRecently(v)) { markPosted(v); return; }
    markPosted(v);
    if (leave) { beacon(v, name); return; }
    W.MDN.postScore(SLUG, v, name).then(function (r) {
      if (!r || !r.shared) return;
      if (!W.MDNShare) return;
      if (share && W.MDNShare.auto) W.MDNShare.auto(SLUG, v, name, r.rank);
      if (share && W.MDNShare.promptRate) W.MDNShare.promptRate(SLUG, 3200);
    }, function () {});
  }

  function sample() {
    var v = 0;
    try { v = Math.round(num(reader())); } catch (e) { v = 0; }
    if (v > sessionBest) {
      sessionBest = v;
      if (kind === 'score') {
        clearTimeout(quietTimer);
        quietTimer = setTimeout(function () {
          if (sessionBest > postedValue) post(sessionBest, true, false);
        }, QUIET_MS);
      }
      return true;
    }
    return false;
  }

  D.addEventListener('visibilitychange', function () {
    if (D.visibilityState !== 'hidden') return;
    sample();
    clearTimeout(quietTimer);
    if (sessionBest > postedValue) post(sessionBest, false, false);
  });
  W.addEventListener('pagehide', function () {
    sample();
    clearTimeout(quietTimer);
    if (sessionBest > postedValue) post(sessionBest, false, true);
  });

  function init() {
    defaultName();
    sample();
    setInterval(sample, 1000);
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', init);
  else init();

  W.MDNShareHosted = {
    slug: SLUG, kind: kind,
    value: function () { return sessionBest; },
    flush: function () { sample(); clearTimeout(quietTimer); if (sessionBest > postedValue) post(sessionBest, true, false); }
  };
})();
