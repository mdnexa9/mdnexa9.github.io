/* MD Nexa arcade points — one score for every game.
 *
 * Games score on wildly different scales: a snake run might be 40, a tycoon
 * day thousands. Adding those together would make one game worth more than
 * another, so points are not the raw score at all:
 *
 *   - 20 points for finishing a run,
 *   - up to 60 more for beating your own best in that game,
 *   - a 1.2x weight for reflex games and 1x for the slower ones,
 *   - at most 250 points per game per day, so grinding one game is not a
 *     shortcut past playing the rest of the arcade.
 *
 * Everything lives in localStorage on the device, so it works offline and
 * needs no account. Levels are a square-root curve: level 2 at 100 points,
 * level 10 at 8,100, level 20 at 36,100.
 *
 *   MDNPoints.award('neon-runner', 312)   -> {xp, total, level, capped}
 *   MDNPoints.play('baron')               -> 15 points once per game per day
 *   MDNPoints.stats()                     -> {total, level, next, progress, games}
 *   MDNPoints.render(el)                  -> draws the widget into el
 */
(function () {
  'use strict';
  var KEY = 'mdn:xp';
  var DAY_CAP = 250;
  var PLAY_XP = 15;

  // Games where a run is won by reaction, not by waiting: slightly more.
  var FAST = {
    action: 1, shooter: 1, racing: 1, platformer: 1, rhythm: 1,
    tower: 1, runner: 1, stealth: 1, sports: 1, horror: 1
  };

  function read() {
    try {
      var raw = JSON.parse(localStorage.getItem(KEY) || '{}');
      if (!raw || typeof raw !== 'object') raw = {};
      raw.total = Number(raw.total) || 0;
      raw.games = raw.games || {};
      return raw;
    } catch (e) { return { total: 0, games: {} }; }
  }
  function write(d) {
    try { localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) {}
  }
  function today() {
    var d = new Date();
    return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate();
  }
  function slot(d, slug) {
    var s = d.games[slug];
    if (!s || typeof s !== 'object') s = { best: 0, day: '', today: 0 };
    if (s.day !== today()) { s.day = today(); s.today = 0; }
    return s;
  }
  function levelOf(total) {
    return Math.floor(Math.sqrt(Math.max(0, total) / 100)) + 1;
  }

  function stats() {
    var d = read();
    var lvl = levelOf(d.total);
    var floor = Math.pow(lvl - 1, 2) * 100;
    var next = Math.pow(lvl, 2) * 100;
    return {
      total: d.total,
      level: lvl,
      next: next,
      progress: Math.max(0, Math.min(1, (d.total - floor) / (next - floor))),
      games: Object.keys(d.games).length
    };
  }

  function award(slug, score, weight) {
    if (!slug) return null;
    var d = read();
    var s = slot(d, slug);
    var num = Number(score) || 0;
    var prev = Number(s.best) || 0;
    var gain = 20;
    if (num > prev) {
      gain += Math.round(60 * Math.min(1, (num - prev) / Math.max(prev, 20)));
      s.best = num;
    }
    var w = weight || 1;
    gain = Math.round(gain * w);
    var capped = false;
    if (s.today + gain > DAY_CAP) {
      gain = Math.max(0, DAY_CAP - s.today);
      capped = gain === 0;
    }
    s.today += gain;
    d.games[slug] = s;
    d.total += gain;
    write(d);
    boot();
    return { xp: gain, total: d.total, level: levelOf(d.total), capped: capped };
  }

  function play(slug) {
    if (!slug) return null;
    var d = read();
    var s = slot(d, slug);
    if (s.played) return { xp: 0, total: d.total, level: levelOf(d.total) };
    s.played = true;
    if (s.today + PLAY_XP > DAY_CAP) {
      d.games[slug] = s; write(d);
      return { xp: 0, total: d.total, level: levelOf(d.total) };
    }
    s.today += PLAY_XP;
    d.total += PLAY_XP;
    d.games[slug] = s;
    write(d);
    boot();
    return { xp: PLAY_XP, total: d.total, level: levelOf(d.total) };
  }

  var L = {
    ar: {
      title: 'نقاطك في الأركيد',
      level: 'المستوى',
      total: 'نقطة',
      next: 'للوصول إلى المستوى',
      games: 'لعبة لعبتها',
      none: 'العب أي لعبة لتفتح نقاطك.',
      earned: 'ربحت',
      point: 'نقطة',
      cap: 'وصلت للحد اليومي لهذه اللعبة — جرّب لعبة أخرى أو عد غدًا.',
      helped: 'النقاط تُحسب بأدائك لا برقم النتيجة، فكل لعبة تستحق نفس الجهد.'
    },
    en: {
      title: 'Your arcade points',
      level: 'Level',
      total: 'points',
      next: 'to level',
      games: 'games played',
      none: 'Play any game to start earning points.',
      earned: 'earned',
      point: 'points',
      cap: 'Daily cap reached for this game — try another or come back tomorrow.',
      helped: 'Points measure how you did, not the raw score, so every game pays the same for the same effort.'
    }
  };
  function lang() {
    var l = (document.documentElement.getAttribute('lang') || 'en').slice(0, 2);
    return L[l] ? l : 'en';
  }

  function render(el) {
    if (!el) return;
    var t = L[lang()];
    var s = stats();
    el.innerHTML = '';
    var box = document.createElement('div');
    box.className = 'mdn-xp';
    box.style.cssText = 'display:flex;flex-wrap:wrap;align-items:center;gap:12px;padding:14px 16px;' +
      'border:1px solid rgba(255,255,255,.12);border-radius:16px;background:rgba(10,13,24,.72);' +
      'font:inherit;color:#eef1f9';
    var badge = document.createElement('div');
    badge.style.cssText = 'display:grid;place-items:center;width:46px;height:46px;border-radius:13px;' +
      'background:linear-gradient(135deg,#4ed5ff,#9e6df7);color:#071021;font-weight:800;font-size:19px';
    badge.textContent = s.total ? 'L' + s.level : '★';
    var main = document.createElement('div');
    main.style.cssText = 'min-width:150px;flex:1';
    var h = document.createElement('b');
    h.style.cssText = 'display:block;font-size:13.5px;letter-spacing:.01em';
    h.textContent = t.title;
    var n = document.createElement('span');
    n.style.cssText = 'display:block;font-size:12.5px;color:#9aa6c4;margin-top:2px';
    n.textContent = s.total
      ? s.total.toLocaleString('en-US') + ' ' + t.total + ' · ' + t.level + ' ' + s.level +
        ' · ' + s.games + ' ' + t.games
      : t.none;
    main.appendChild(h); main.appendChild(n);
    if (s.total) {
      var bar = document.createElement('div');
      bar.style.cssText = 'width:100%;height:6px;border-radius:99px;background:#1b2236;overflow:hidden';
      var fill = document.createElement('div');
      fill.style.cssText = 'width:' + Math.round(s.progress * 100) + '%;height:100%;' +
        'background:linear-gradient(90deg,#4ed5ff,#9e6df7)';
      bar.appendChild(fill);
      var nx = document.createElement('span');
      nx.style.cssText = 'font-size:11.5px;color:#7c87a4';
      nx.textContent = (s.next - s.total).toLocaleString('en-US') + ' ' + t.next + ' ' + (s.level + 1);
      box.appendChild(badge); box.appendChild(main); box.appendChild(bar); box.appendChild(nx);
    } else {
      box.appendChild(badge); box.appendChild(main);
    }
    el.appendChild(box);
  }

  window.MDNPoints = {
    award: award, play: play, stats: stats, render: render,
    weight: function (cat) { return FAST[cat] ? 1.2 : 1; },
    labels: L
  };

  // Any page that shows the widget fills it on load.
  function boot() {
    var nodes = document.querySelectorAll('[data-xp], [data-points]');
    for (var i = 0; i < nodes.length; i++) render(nodes[i]);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
