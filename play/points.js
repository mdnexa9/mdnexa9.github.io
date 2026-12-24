/* MD Nexa arcade points v2 — one score for every game.
 *
 * Games score on wildly different scales, so points are not the raw score:
 *
 *   - 20 points for finishing a round, +15 the first time you clear a game;
 *   - up to 60 more for beating your own best in that game, +10 for a big jump;
 *   - +5 per day of a play streak (up to +30), once a day;
 *   - a 15 point bonus the first time you open a game each day;
 *   - a 1.2x weight for reflex games and 1x for the slower ones;
 *   - at most 300 points per game per day, so grinding one game is not a
 *     shortcut past playing the rest of the arcade.
 *
 * Levels use a square-root curve: level 2 at 100 points, level 10 at 8,100,
 * level 25 at 57,600. Every level band has a rank name, and milestones unlock
 * badges. Everything lives in localStorage, so it works offline with no account.
 *
 *   MDNPoints.award('neon-runner', 312)   -> {xp, total, level, streak, newBadges}
 *   MDNPoints.play('baron')               -> 15 points once per game per day
 *   MDNPoints.stats()                     -> {total, level, rank, next, progress, games, streak, badges}
 *   MDNPoints.render(el)                  -> draws the widget into el
 *   MDNPoints.version                     -> 2
 */
(function () {
  'use strict';
  var KEY = 'mdn:xp';
  var DAY_CAP = 300;
  var PLAY_XP = 15;

  // Games where a run is won by reaction, not by waiting: slightly more.
  var FAST = {
    action: 1, shooter: 1, racing: 1, platformer: 1, rhythm: 1,
    tower: 1, runner: 1, stealth: 1, sports: 1, horror: 1
  };

  var RANKS = [
    { min: 1, en: 'Rookie', ar: 'مبتدئ', icon: '🌱' },
    { min: 3, en: 'Player', ar: 'لاعب', icon: '🎮' },
    { min: 5, en: 'Rising', ar: 'محترف صاعد', icon: '⚡' },
    { min: 8, en: 'Pro', ar: 'محترف', icon: '🔥' },
    { min: 12, en: 'Ace', ar: 'نخبة', icon: '💎' },
    { min: 17, en: 'Master', ar: 'أستاذ', icon: '👑' },
    { min: 25, en: 'Legend', ar: 'أسطورة', icon: '🏆' }
  ];

  var BADGES = [
    { id: 'first', icon: '🎯', en: 'First run', ar: 'أول جولة', test: function (d) { return (d.rounds || 0) >= 1; } },
    { id: 'streak3', icon: '🔥', en: '3-day streak', ar: '٣ أيام متتالية', test: function (d) { return streakDays(d) >= 3; } },
    { id: 'streak7', icon: '🌟', en: '7-day streak', ar: '٧ أيام متتالية', test: function (d) { return streakDays(d) >= 7; } },
    { id: 'level5', icon: '⚡', en: 'Level 5', ar: 'المستوى ٥', test: function (d) { return levelOf(d.total) >= 5; } },
    { id: 'level10', icon: '💎', en: 'Level 10', ar: 'المستوى ١٠', test: function (d) { return levelOf(d.total) >= 10; } },
    { id: 'explorer', icon: '🧭', en: '10 games played', ar: '١٠ ألعاب', test: function (d) { return Object.keys(d.games || {}).length >= 10; } },
    { id: 'collector', icon: '🎁', en: '20 games played', ar: '٢٠ لعبة', test: function (d) { return Object.keys(d.games || {}).length >= 20; } },
    { id: 'climber', icon: '📈', en: 'Beat 5 records', ar: '٥ أرقام قياسية', test: function (d) { return (d.bestBeats || 0) >= 5; } }
  ];

  function levelOf(total) {
    return Math.floor(Math.sqrt(Math.max(0, total) / 100)) + 1;
  }
  function rankOf(level) {
    var r = RANKS[0];
    for (var i = 0; i < RANKS.length; i++) if (level >= RANKS[i].min) r = RANKS[i];
    return r;
  }
  function dayStr(d) {
    return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate();
  }
  function today() { return dayStr(new Date()); }
  function prevDay() { return dayStr(new Date(Date.now() - 86400000)); }

  function read() {
    try {
      var raw = JSON.parse(localStorage.getItem(KEY) || '{}');
      if (!raw || typeof raw !== 'object') raw = {};
      raw.total = Number(raw.total) || 0;
      raw.games = (raw.games && typeof raw.games === 'object') ? raw.games : {};
      raw.rounds = Number(raw.rounds) || 0;
      raw.bestBeats = Number(raw.bestBeats) || 0;
      raw.badges = (raw.badges && typeof raw.badges === 'object') ? raw.badges : {};
      if (!raw.streak || typeof raw.streak !== 'object') raw.streak = { count: 0, last: '', bonusDay: '' };
      return raw;
    } catch (e) { return { total: 0, games: {}, rounds: 0, bestBeats: 0, badges: {}, streak: { count: 0, last: '', bonusDay: '' } }; }
  }
  function write(d) {
    try { localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) {}
  }
  function slot(d, slug) {
    var s = d.games[slug];
    if (!s || typeof s !== 'object') s = { best: 0, day: '', today: 0 };
    if (s.day !== today()) { s.day = today(); s.today = 0; }
    return s;
  }
  function streakDays(d) {
    var st = d.streak || {};
    if (st.last !== today() && st.last !== prevDay()) return 0;
    return Number(st.count) || 0;
  }
  // Record that the player was here today. Returns the once-a-day streak bonus.
  function markDay(d) {
    var t = today(), st = d.streak;
    if (st.last !== t) {
      st.count = st.last === prevDay() ? (Number(st.count) || 0) + 1 : 1;
      st.last = t;
    }
    var bonus = 0;
    if (st.bonusDay !== t) {
      st.bonusDay = t;
      bonus = Math.min(Math.max((Number(st.count) || 1) - 1, 0), 7) * 5;
    }
    return bonus;
  }
  function checkBadges(d, justEarned) {
    var out = [];
    for (var i = 0; i < BADGES.length; i++) {
      var b = BADGES[i];
      if (d.badges[b.id]) continue;
      if (b.test(d) || (justEarned && justEarned.id === b.id)) {
        d.badges[b.id] = today();
        out.push(b);
      }
    }
    return out;
  }
  function unlockedBadges(d) {
    var out = [];
    for (var i = 0; i < BADGES.length; i++) if (d.badges[BADGES[i].id]) out.push(BADGES[i]);
    return out;
  }

  function fireBadges(list, slug) {
    if (!list || !list.length) return;
    try { document.dispatchEvent(new CustomEvent('mdn:badge', { detail: { badges: list, slug: slug || '' } })); } catch (e) {}
  }

  function stats() {
    var d = read();
    var lvl = levelOf(d.total);
    var floor = Math.pow(lvl - 1, 2) * 100;
    var next = Math.pow(lvl, 2) * 100;
    var todayXp = 0, g = d.games;
    for (var k in g) {
      if (Object.prototype.hasOwnProperty.call(g, k) && g[k] && g[k].day === today()) todayXp += Number(g[k].today) || 0;
    }
    return {
      total: d.total,
      level: lvl,
      rank: rankOf(lvl),
      next: next,
      progress: Math.max(0, Math.min(1, (d.total - floor) / (next - floor))),
      games: Object.keys(d.games).length,
      rounds: d.rounds || 0,
      streak: streakDays(d),
      todayXp: todayXp,
      badges: unlockedBadges(d),
      allBadges: BADGES
    };
  }

  function award(slug, score, weight) {
    if (!slug) return null;
    var d = read();
    var s = slot(d, slug);
    var num = Math.max(0, Number(score) || 0);
    var prev = Number(s.best) || 0;
    var gain = 20;
    var fresh = false, beat = false;
    if (num > 0) {
      if (prev === 0) { gain += 15; fresh = true; }
      else if (num > prev) {
        var ratio = Math.min(1, (num - prev) / Math.max(prev, 20));
        gain += Math.round(60 * ratio);
        if (ratio >= 0.25) gain += 10;
        beat = true;
      }
    }
    var w = Number(weight) || 1;
    gain = Math.round(gain * w);
    var capped = false;
    if (s.today + gain > DAY_CAP) {
      gain = Math.max(0, DAY_CAP - s.today);
      capped = gain === 0;
    }
    gain += markDay(d);
    if (num > prev) {
      s.best = num;
      if (beat) d.bestBeats = (d.bestBeats || 0) + 1;
    }
    s.plays = (Number(s.plays) || 0) + 1;
    s.today += gain;
    var before = d.total;
    d.total += gain;
    d.rounds = (Number(d.rounds) || 0) + 1;
    d.games[slug] = s;
    var freshBadges = checkBadges(d);
    write(d);
    boot();
    var lvl = levelOf(d.total);
    fireBadges(freshBadges, slug);
    if (gain > 0) fx({ xp: gain, leveledUp: lvl > levelOf(before), level: lvl, newBadges: freshBadges });
    return {
      xp: gain, total: d.total, level: lvl, rank: rankOf(lvl),
      leveledUp: lvl > levelOf(before), capped: capped, fresh: fresh, beat: beat,
      streak: streakDays(d), newBadges: freshBadges
    };
  }

  function play(slug) {
    if (!slug) return null;
    var d = read();
    var s = slot(d, slug);
    var t = today();
    if (s.playedDay === t) return { xp: 0, total: d.total, level: levelOf(d.total), streak: streakDays(d), already: true };
    s.playedDay = t;
    var gain = PLAY_XP;
    if (s.today + gain > DAY_CAP) gain = Math.max(0, DAY_CAP - s.today);
    gain += markDay(d);
    var before = d.total;
    s.today += gain;
    d.total += gain;
    d.games[slug] = s;
    var freshBadges = checkBadges(d);
    write(d);
    boot();
    var lvl = levelOf(d.total);
    fireBadges(freshBadges, slug);
    if (gain > 0) fx({ xp: gain, leveledUp: lvl > levelOf(before), level: lvl, newBadges: freshBadges, play: true });
    return { xp: gain, total: d.total, level: lvl, rank: rankOf(lvl), streak: streakDays(d), newBadges: freshBadges };
  }

  var L = {
    ar: {
      title: 'نقاطك في الأركيد',
      level: 'المستوى',
      total: 'نقطة',
      next: 'للوصول إلى المستوى',
      games: 'لعبة لعبتها',
      rounds: 'جولة',
      streak: 'يوم متتالي',
      today: 'اليوم',
      badges: 'أوسمتك',
      none: 'العب أي لعبة لتفتح نقاطك.',
      nextBadge: 'أوسمتك: ',
      earned: 'ربحت',
      point: 'نقطة',
      cap: 'وصلت للحد اليومي لهذه اللعبة — جرّب لعبة أخرى أو عد غدًا.',
      helped: 'النقاط تُحسب بأدائك لا برقم النتيجة، فكل لعبة تستحق نفس الجهد. اربح المزيد بتحسين رقمك ومواصلة اللعب كل يوم.',
      xp: 'نقطة',
      newLevel: 'مستوى جديد'
    },
    en: {
      title: 'Your arcade points',
      level: 'Level',
      total: 'points',
      next: 'to level',
      games: 'games played',
      rounds: 'rounds',
      streak: 'day streak',
      today: 'today',
      badges: 'badges',
      none: 'Play any game to start earning points.',
      nextBadge: 'Badges: ',
      earned: 'earned',
      point: 'points',
      cap: 'Daily cap reached for this game — try another or come back tomorrow.',
      helped: 'Points measure how you did, not the raw score, so every game pays the same for the same effort. Beat your own records and play daily to earn more.',
      xp: 'XP',
      newLevel: 'New level'
    }
  };
  function lang() {
    var l = (document.documentElement.getAttribute('lang') || 'en').slice(0, 2);
    return L[l] ? l : 'en';
  }
  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function render(el) {
    if (!el) return;
    var t = L[lang()];
    var s = stats();
    var rank = t === L.ar ? s.rank.ar : s.rank.en;
    el.innerHTML = '';
    var box = document.createElement('div');
    box.className = 'mdn-xp';
    box.style.cssText = 'display:flex;flex-wrap:wrap;align-items:center;gap:12px;padding:14px 16px;' +
      'border:1px solid rgba(255,255,255,.12);border-radius:16px;background:rgba(10,13,24,.72);' +
      'font:inherit;color:#eef1f9';
    var badge = document.createElement('div');
    badge.style.cssText = 'display:grid;place-items:center;width:48px;height:48px;border-radius:14px;' +
      'background:linear-gradient(135deg,#4ed5ff,#9e6df7);color:#071021;font-weight:800;font-size:20px;flex:0 0 auto';
    badge.textContent = s.total ? s.rank.icon : '★';
    badge.title = s.total ? rank : '';
    var main = document.createElement('div');
    main.style.cssText = 'min-width:150px;flex:1';
    var h = document.createElement('b');
    h.style.cssText = 'display:block;font-size:13.5px;letter-spacing:.01em';
    h.textContent = s.total ? t.title + ' · ' + rank : t.title;
    var n = document.createElement('span');
    n.style.cssText = 'display:block;font-size:12.5px;color:#9aa6c4;margin-top:2px';
    n.textContent = s.total
      ? s.total.toLocaleString('en-US') + ' ' + t.total + ' · ' + t.level + ' ' + s.level +
        ' · ' + s.games + ' ' + t.games +
        (s.streak > 1 ? ' · 🔥 ' + s.streak + ' ' + t.streak : '')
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
      nx.style.cssText = 'font-size:11.5px;color:#7c87a4;display:flex;gap:8px;flex-wrap:wrap;width:100%';
      var a = document.createElement('span');
      a.textContent = (s.next - s.total).toLocaleString('en-US') + ' ' + t.next + ' ' + (s.level + 1);
      nx.appendChild(a);
      if (s.badges.length) {
        var bd = document.createElement('span');
        bd.style.cssText = 'margin-inline-start:auto;color:#c7b9ff';
        bd.textContent = s.badges.map(function (b) { return b.icon; }).join(' ');
        bd.title = s.badges.map(function (b) { return t === L.ar ? b.ar : b.en; }).join(' · ');
        nx.appendChild(bd);
      }
      box.appendChild(badge); box.appendChild(main); box.appendChild(bar); box.appendChild(nx);
      if (s.todayXp) {
        var td = document.createElement('span');
        td.style.cssText = 'font-size:11px;color:#8ef0c0;width:100%';
        td.textContent = '+' + s.todayXp.toLocaleString('en-US') + ' ' + t.today;
        box.appendChild(td);
      }
    } else {
      box.appendChild(badge); box.appendChild(main);
    }
    el.appendChild(box);
  }

  // Small floating reward: "+24 XP" at the top corner of the play screen.
  var fxCSS = false;
  function fx(res) {
    if (!res || !res.xp || !document.body) return;
    if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    if (!fxCSS) {
      fxCSS = true;
      var st = document.createElement('style');
      st.textContent = '@keyframes mdnXpUp{0%{opacity:0;transform:translateY(8px) scale(.92)}12%{opacity:1;transform:none}75%{opacity:1}100%{opacity:0;transform:translateY(-14px)}}' +
        '.mdn-xp-fx{position:fixed;top:calc(10px + env(safe-area-inset-top));inset-inline-start:50%;transform:translateX(-50%);z-index:2147483500;' +
        'pointer-events:none;padding:7px 14px;border-radius:999px;border:1px solid rgba(142,240,192,.45);' +
        'background:rgba(8,10,20,.92);color:#8ef0c0;font:700 12.5px/1.3 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;' +
        'box-shadow:0 10px 26px -12px #000;animation:mdnXpUp 2.2s ease forwards;white-space:nowrap}';
      (document.head || document.documentElement).appendChild(st);
    }
    var ar = lang() === 'ar';
    var t = L[lang()];
    var el = document.createElement('div');
    el.className = 'mdn-xp-fx';
    el.setAttribute('role', 'status');
    el.textContent = '+' + res.xp + ' ' + t.xp +
      (res.leveledUp ? ' · ' + t.newLevel + ' ' + res.level + ' ' + rankOf(res.level || 1).icon : '') +
      (res.newBadges && res.newBadges.length ? ' · ' + res.newBadges[0].icon : '');
    document.body.appendChild(el);
    setTimeout(function () { if (el.parentNode) el.parentNode.removeChild(el); }, 2300);
    void ar;
  }

  window.MDNPoints = {
    award: award, play: play, stats: stats, render: render, fx: fx,
    weight: function (cat) { return FAST[cat] ? 1.2 : 1; },
    labels: L, ranks: RANKS, badges: BADGES, version: 2
  };

  // Any page that shows the widget fills it on load.
  function boot() {
    var nodes = document.querySelectorAll('[data-xp], [data-points]');
    for (var i = 0; i < nodes.length; i++) render(nodes[i]);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
