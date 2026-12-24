/* MD Nexa arcade — coins, daily and weekly quests, streaks and the theme shop.
 *
 * Builds on /play/points.js (XP, levels, badges). Points stay the level
 * currency; coins are the reward currency for quests and daily visits and
 * unlock colour themes in the shop.
 *
 *   MDNQuests.open(slug)        a game was opened on its play page
 *   MDNQuests.log('score')      a score was recorded (hooked from points.js)
 *   MDNQuests.tick(seconds)     active play seconds on a play page
 *   MDNQuests.finishDaily()     the daily challenge was completed
 *   MDNQuests.stats()           coins, quests, streak week, theme, owned
 *   MDNQuests.claim(id)         take a finished quest's coins
 *   MDNQuests.render(el)        draw the quests + shop panel into el
 *
 * Everything is stored in localStorage: mdn:coins, mdn:quests:v2,
 * mdn:qdays:v1, mdn:qclaim:v1, mdn:theme, mdn:themes, mdn:coin:day.
 * No personal data leaves the device.
 */
(function () {
  'use strict';
  var W = window, D = document;
  if (W.MDNQuests) return;

  var AR = (D.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0 ||
    /[?&]lang=ar\b/.test(location.search);
  var K_COINS = 'mdn:coins', K_DAYS = 'mdn:qdays:v1', K_CLAIM = 'mdn:qclaim:v1',
    K_THEME = 'mdn:theme', K_OWNED = 'mdn:themes', K_COINDAY = 'mdn:coin:day';

  function ls(k, v) {
    try {
      if (v === undefined) return localStorage.getItem(k);
      localStorage.setItem(k, v);
    } catch (e) {}
    return null;
  }
  function today() {
    var d = new Date();
    return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate();
  }
  function prevDay() {
    var d = new Date(Date.now() - 86400000);
    return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate();
  }
  function dayNum(d) { return Math.floor((d || new Date()).getTime() / 86400000); }
  function hashStr(s) {
    var h = 2166136261;
    for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); }
    return h >>> 0;
  }
  function rng(seed) {
    var x = seed || 1;
    return function () { x ^= x << 13; x ^= x >>> 17; x ^= x << 5; return (x >>> 0) / 4294967296; };
  }
  function num(v) { v = Number(v); return isFinite(v) && v > 0 ? v : 0; }

  /* --------------------------------------------------------------- storage */
  function readCoins() { return Math.max(0, Math.floor(num(ls(K_COINS)))); }
  function writeCoins(n) { ls(K_COINS, String(Math.max(0, Math.floor(n)))); }
  function readMap(key) {
    try {
      var v = JSON.parse(ls(key) || '{}');
      return v && typeof v === 'object' && !Array.isArray(v) ? v : {};
    } catch (e) { return {}; }
  }
  function writeMap(key, m) { try { ls(key, JSON.stringify(m)); } catch (e) {} }
  function blankDay() { return { sec: 0, games: {}, scores: {}, best: 0, rated: 0, fav: 0, daily: 0 }; }
  function readDays() {
    var m = readMap(K_DAYS), t = today();
    if (!m[t] || typeof m[t] !== 'object') m[t] = blankDay();
    var keys = Object.keys(m).sort();
    while (keys.length > 30) { delete m[keys.shift()]; }
    return m;
  }
  function saveDays(m) { writeMap(K_DAYS, m); }
  function dayOf(m, key) {
    var d = m[key];
    if (!d || typeof d !== 'object') return blankDay();
    return {
      sec: num(d.sec), games: d.games || {}, scores: d.scores || {},
      best: num(d.best), rated: num(d.rated), fav: num(d.fav), daily: num(d.daily)
    };
  }

  /* ---------------------------------------------------------------- quests */
  var POOL = [
    { id: 'play2', icon: '🎮', goal: 2, reward: 15, metric: 'games',
      en: 'Play 2 different games', ar: 'العب لعبتين مختلفتين' },
    { id: 'play3', icon: '🕹️', goal: 3, reward: 22, metric: 'games',
      en: 'Play 3 different games', ar: 'العب 3 ألعاب مختلفة' },
    { id: 'min5', icon: '⏱️', goal: 300, reward: 20, metric: 'sec',
      en: 'Play for 5 minutes', ar: 'العب 5 دقائق' },
    { id: 'score2', icon: '🏁', goal: 2, reward: 20, metric: 'scoredGames',
      en: 'Record a score in 2 games', ar: 'سجّل نتيجة في لعبتين' },
    { id: 'beat1', icon: '📈', goal: 1, reward: 25, metric: 'best',
      en: 'Beat your own best score', ar: 'تغلّب على أفضل نتيجة لك' },
    { id: 'daily', icon: '🎯', goal: 1, reward: 25, metric: 'daily',
      en: 'Finish the Daily Challenge', ar: 'أكمل التحدي اليومي' },
    { id: 'rate1', icon: '⭐', goal: 1, reward: 15, metric: 'rated',
      en: 'Rate a game you played', ar: 'قيّم لعبة لعبتها' },
    { id: 'fav1', icon: '♥', goal: 1, reward: 10, metric: 'fav',
      en: 'Save a game to My list', ar: 'احفظ لعبة في قائمتك' }
  ];
  var WEEKLY = [
    { id: 'w_play', icon: '🎮', goal: 6, reward: 70, metric: 'games',
      en: 'Play 6 different games this week', ar: 'العب 6 ألعاب مختلفة هذا الأسبوع' },
    { id: 'w_beat', icon: '📈', goal: 3, reward: 50, metric: 'best',
      en: 'Beat 3 records this week', ar: 'حطّم 3 أرقام قياسية هذا الأسبوع' },
    { id: 'w_streak', icon: '🔥', goal: 3, reward: 45, metric: 'streak',
      en: 'Reach a 3-day play streak', ar: 'وصل إلى سلسلة 3 أيام' }
  ];

  function dailyDefs() {
    var n = dayNum();
    var r = rng(hashStr('q:' + n));
    var pool = POOL.slice();
    // Fisher-Yates with the day seed: same list for every visitor, new each day.
    for (var i = pool.length - 1; i > 0; i--) {
      var j = Math.floor(r() * (i + 1)), tmp = pool[i]; pool[i] = pool[j]; pool[j] = tmp;
    }
    var pick = pool.slice(0, 3);
    // Most days should include one quick win and one real goal.
    var has = function (id) { return pick.some(function (q) { return q.id === id; }); };
    if (!has('play2') && !has('play3') && !has('daily')) pick[0] = POOL[0];
    return pick;
  }

  function weekSum(days) {
    var out = { games: 0, best: 0, sec: 0, rated: 0, daily: 0, scoredGames: 0 };
    var seen = {}, scored = {};
    for (var i = 0; i < 7; i++) {
      var d = new Date(Date.now() - i * 86400000);
      var key = d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate();
      var x = dayOf(days, key);
      for (var g in x.games) if (Object.prototype.hasOwnProperty.call(x.games, g)) seen[g] = 1;
      for (var s in x.scores) if (Object.prototype.hasOwnProperty.call(x.scores, s)) scored[s] = 1;
      out.best += x.best; out.sec += x.sec; out.rated += x.rated; out.daily += x.daily; out.fav = (out.fav || 0) + x.fav;
    }
    out.games = Object.keys(seen).length;
    out.scoredGames = Object.keys(scored).length;
    return out;
  }
  function streakNow() {
    try { if (W.MDNPoints && W.MDNPoints.stats) return Number(W.MDNPoints.stats().streak) || 0; } catch (e) {}
    var days = readDays(), n = 0, t = today();
    while (days[t] && n < 400) { n++; var d = new Date(t.split('-')[0], t.split('-')[1] - 1, t.split('-')[2]); t = new Date(d.getTime() - 86400000); t = t.getFullYear() + '-' + (t.getMonth() + 1) + '-' + t.getDate(); }
    return n;
  }

  function progressOf(metric, todayAct, weekAct) {
    if (metric === 'games') return Object.keys(todayAct.games).length;
    if (metric === 'scoredGames') return Object.keys(todayAct.scores).length;
    if (metric === 'sec') return todayAct.sec;
    if (metric === 'best') return todayAct.best;
    if (metric === 'rated') return todayAct.rated;
    if (metric === 'fav') return todayAct.fav;
    if (metric === 'daily') return todayAct.daily;
    if (metric === 'w_games') return weekAct.games;
    return 0;
  }
  function weekProgress(metric) {
    var w = weekSum(readDays());
    if (metric === 'games') return w.games;
    if (metric === 'best') return w.best;
    if (metric === 'streak') return streakNow();
    return 0;
  }

  var T = {
    ar: {
      title: 'مهامك', daily: 'مهام اليوم', weekly: 'مهام الأسبوع', shop: 'متجر الثيمات',
      coins: 'عملة', reward: 'مكافأة', claim: 'استلم', claimed: 'تم', done: 'جاهزة للاستلام',
      prog: 'التقدم', streak: '🔥 {n} أيام متتالية', streak0: 'ابدأ سلسلتك اليوم',
      dayNames: ['ح', 'ن', 'ث', 'ر', 'خ', 'ج', 'س'],
      owned: 'مملوك', use: 'استخدم', using: 'المستخدم الآن', buy: 'اشترِ',
      noCoins: 'تحتاج {n} عملة أخرى', got: 'استلمت {n} عملة', bought: 'فتحت الثيم {t}',
      picked: 'تم تطبيق الثيم {t}', todayNote: 'تُجدَّد المهام كل يوم منتصف الليل، والأسبوعية كل 7 أيام. اربح العملات لفتح الثيمات.',
      themeNames: { neon: 'نيون', emerald: 'زمرد', sunset: 'غروب', royal: 'ملكي', gold: 'ذهبي', ocean: 'محيط' }
    },
    en: {
      title: 'Your quests', daily: 'Today’s quests', weekly: 'Weekly quests', shop: 'Theme shop',
      coins: 'coins', reward: 'reward', claim: 'Claim', claimed: 'Claimed', done: 'Ready to claim',
      prog: 'Progress', streak: '🔥 {n}-day streak', streak0: 'Start your streak today',
      dayNames: ['S', 'M', 'T', 'W', 'T', 'F', 'S'],
      owned: 'Owned', use: 'Use', using: 'In use', buy: 'Buy',
      noCoins: 'You need {n} more coins', got: 'You got {n} coins', bought: 'Theme {t} unlocked',
      picked: 'Theme {t} applied', todayNote: 'Daily quests reset at midnight, weekly quests every 7 days. Earn coins to unlock themes.',
      themeNames: { neon: 'Neon', emerald: 'Emerald', sunset: 'Sunset', royal: 'Royal', gold: 'Gold', ocean: 'Ocean' }
    }
  };
  function L() { return AR ? T.ar : T.en; }
  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  var THEMES = [
    { id: 'neon', price: 0, sw: 'linear-gradient(96deg,#4ed5ff,#7b8cf8 55%,#9e6df7)' },
    { id: 'emerald', price: 60, sw: 'linear-gradient(96deg,#34e3b0,#22c55e 55%,#0ea5e9)' },
    { id: 'sunset', price: 90, sw: 'linear-gradient(96deg,#ffb35e,#ff7a59 55%,#ff4d6d)' },
    { id: 'royal', price: 120, sw: 'linear-gradient(96deg,#c084fc,#a855f7 55%,#f472b6)' },
    { id: 'gold', price: 150, sw: 'linear-gradient(96deg,#ffe08a,#f7b733 55%,#ff8a3c)' },
    { id: 'ocean', price: 110, sw: 'linear-gradient(96deg,#67e8f9,#38bdf8 55%,#2563eb)' }
  ];
  function ownedList() {
    var arr = [];
    try { arr = JSON.parse(ls(K_OWNED) || '[]'); } catch (e) {}
    if (!Array.isArray(arr)) arr = [];
    if (arr.indexOf('neon') < 0) arr.unshift('neon');
    return arr;
  }
  function currentTheme() {
    var t = ls(K_THEME) || 'neon';
    return ownedList().indexOf(t) > -1 ? t : 'neon';
  }
  function applyTheme(id) {
    try { D.documentElement.setAttribute('data-mdn-theme', id); } catch (e) {}
    try { D.dispatchEvent(new CustomEvent('mdn:theme', { detail: { theme: id } })); } catch (e) {}
  }
  function pickTheme(id) {
    if (ownedList().indexOf(id) < 0) return false;
    ls(K_THEME, id);
    applyTheme(id);
    return true;
  }
  function buyTheme(id) {
    var th = null;
    for (var i = 0; i < THEMES.length; i++) if (THEMES[i].id === id) th = THEMES[i];
    if (!th) return { ok: false };
    var owned = ownedList();
    if (owned.indexOf(id) > -1) { pickTheme(id); return { ok: true, already: true }; }
    var coins = readCoins();
    if (coins < th.price) return { ok: false, need: th.price - coins };
    writeCoins(coins - th.price);
    owned.push(id);
    ls(K_OWNED, JSON.stringify(owned));
    pickTheme(id);
    emitChange();
    return { ok: true, bought: true, theme: id };
  }

  /* ------------------------------------------------------------ activity log */
  var saveTimer = 0;
  function mutate(fn) {
    var days = readDays();
    var t = today();
    if (!days[t]) days[t] = blankDay();
    if (!days[t].games) days[t].games = {};
    if (!days[t].scores) days[t].scores = {};
    fn(days[t], days);
    days[t].sec = Math.min(num(days[t].sec), 24 * 3600);
    saveDays(days);
    emitChange();
  }
  function emitChange() {
    try { D.dispatchEvent(new CustomEvent('mdn:quests')); } catch (e) {}
  }
  function open(slug) {
    if (!slug) return;
    mutate(function (a) { a.games[slug] = 1; });
  }
  function score(slug) {
    if (!slug) return;
    mutate(function (a) { a.scores[slug] = 1; });
  }
  var lastBeat = '', lastBeatAt = 0;
  function beat(slug) {
    var now = Date.now();
    if (lastBeat === slug && now - lastBeatAt < 4000) return;
    lastBeat = slug; lastBeatAt = now;
    mutate(function (a) { a.best = num(a.best) + 1; });
  }
  function tick(sec) {
    sec = Math.max(1, Math.round(num(sec)));
    mutate(function (a) { a.sec = num(a.sec) + sec; });
  }
  var rateDone = '';
  function rated(slug) {
    if (rateDone === today() + ':' + slug) return;
    rateDone = today() + ':' + slug;
    mutate(function (a) { a.rated = num(a.rated) + 1; });
  }
  function fav() { mutate(function (a) { a.fav = num(a.fav) + 1; }); }
  function finishDaily() { mutate(function (a) { a.daily = 1; }); }

  /* First visit of the day pays a small streak bonus in coins. */
  function dailyBonus() {
    var t = today(), last = ls(K_COINDAY) || '';
    if (last === t) return 0;
    ls(K_COINDAY, t);
    var st = last === prevDay() ? streakNow() : Math.max(1, streakNow());
    var n = 5 + Math.min(Math.max(st - 1, 0), 5) * 2;
    writeCoins(readCoins() + n);
    return n;
  }

  /* ------------------------------------------------------------------ stats */
  function buildQuests() {
    var days = readDays(), todayAct = dayOf(days, today());
    var claims = readMap(K_CLAIM);
    var tkey = today();
    var out = { daily: [], weekly: [] };
    dailyDefs().forEach(function (q) {
      var raw = progressOf(q.metric, todayAct);
      var val = Math.min(q.goal, raw);
      var key = 'd:' + tkey + ':' + q.id;
      out.daily.push({
        id: q.id, icon: q.icon, goal: q.goal, reward: q.reward, metric: q.metric,
        title: AR ? q.ar : q.en, value: val, raw: raw, done: val >= q.goal,
        claimed: !!claims[key], key: key
      });
    });
    WEEKLY.forEach(function (q) {
      var val = Math.min(q.goal, weekProgress(q.metric));
      var wk = 'w:' + Math.floor(dayNum() / 7) + ':' + q.id;
      out.weekly.push({
        id: q.id, icon: q.icon, goal: q.goal, reward: q.reward, metric: q.metric,
        title: AR ? q.ar : q.en, value: val, raw: val, done: val >= q.goal,
        claimed: !!claims[wk], key: wk
      });
    });
    return out;
  }
  function weekStrip() {
    var days = readDays(), out = [], t = today();
    for (var i = 6; i >= 0; i--) {
      var d = new Date(Date.now() - i * 86400000);
      var key = d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate();
      var a = dayOf(days, key);
      out.push({
        key: key, on: Object.keys(a.games).length > 0 || a.sec >= 60 || a.daily > 0,
        today: key === t, label: L().dayNames[d.getDay()]
      });
    }
    return out;
  }
  function stats() {
    var q = buildQuests();
    return {
      coins: readCoins(), streak: streakNow(), quests: q, week: weekStrip(),
      theme: currentTheme(), owned: ownedList(),
      ready: q.daily.concat(q.weekly).filter(function (x) { return x.done && !x.claimed; }).length
    };
  }
  function claim(id) {
    var st = stats();
    var all = st.quests.daily.concat(st.quests.weekly), q = null;
    for (var i = 0; i < all.length; i++) if (all[i].id === id) q = all[i];
    if (!q || !q.done || q.claimed) return { ok: false };
    var claims = readMap(K_CLAIM);
    claims[q.key] = 1;
    // Keep the claim map small: drop entries older than 21 days.
    var kn = Object.keys(claims);
    if (kn.length > 160) { kn.sort(); while (kn.length > 120) delete claims[kn.shift()]; }
    writeMap(K_CLAIM, claims);
    writeCoins(readCoins() + q.reward);
    emitChange();
    return { ok: true, coins: q.reward, total: readCoins() };
  }

  /* --------------------------------------------------------------- rendering */
  function toast(msg) {
    try {
      if (W.MDNPlus && W.MDNPlus.toast) { W.MDNPlus.toast(msg); return; }
      if (W.MDNShare && W.MDNShare.toast) { W.MDNShare.toast(esc(msg), 2600); return; }
    } catch (e) {}
  }
  function questHtml(q) {
    var t = L();
    var pct = Math.round(100 * Math.min(1, q.value / q.goal));
    var unit = q.metric === 'sec'
      ? Math.floor(q.value / 60) + ':' + ('0' + Math.floor(q.value % 60)).slice(-2) + ' / ' + Math.floor(q.goal / 60) + ':00'
      : q.value + ' / ' + q.goal;
    var btn;
    if (q.claimed) btn = '<button type="button" class="mdn-claim ok" disabled>' + t.claimed + '</button>';
    else if (q.done) btn = '<button type="button" class="mdn-claim" data-claim="' + esc(q.id) + '">' + t.claim + ' +' + q.reward + '</button>';
    else btn = '<button type="button" class="mdn-claim" disabled>+' + q.reward + '</button>';
    return '<div class="mdn-qi' + (q.done ? ' done' : '') + '">' +
      '<span class="mdn-qi-ic" aria-hidden="true">' + q.icon + '</span>' +
      '<span class="mdn-qi-main"><b>' + esc(q.title) + '</b>' +
      '<small>' + esc(unit) + ' · ' + t.reward + ' ' + q.reward + ' ' + t.coins + '</small>' +
      '<span class="mdn-bar"><i style="width:' + pct + '%"></i></span></span>' + btn + '</div>';
  }
  function render(el) {
    if (!el) return;
    var t = L(), st = stats();
    var streakTxt = st.streak > 1 ? t.streak.replace('{n}', st.streak) : t.streak0;
    var h = '';
    h += '<div class="mdn-me" style="margin-bottom:12px"><span class="mdn-me-txt"><b>' +
      (AR ? 'رصيدك: ' : 'Balance: ') + st.coins.toLocaleString('en-US') + ' ' + t.coins + '</b>' +
      '<small>' + esc(streakTxt) + '</small></span>' +
      '<span class="mdn-coins" style="margin:0">🪙 ' + st.coins.toLocaleString('en-US') + '</span></div>';
    h += '<h3>' + t.daily + '</h3><div class="mdn-q">' + st.quests.daily.map(questHtml).join('') + '</div>';
    h += '<h3>' + t.weekly + '</h3><div class="mdn-q">' + st.quests.weekly.map(questHtml).join('') + '</div>';
    h += '<div class="mdn-week" aria-label="' + (AR ? 'أيام الأسبوع' : 'This week') + '">' +
      st.week.map(function (d) {
        return '<div class="mdn-day' + (d.on ? ' on' : '') + (d.today ? ' today' : '') + '"><b>' + d.label + '</b><i>' + (d.on ? '✓' : '·') + '</i></div>';
      }).join('') + '</div>';
    h += '<h3>' + t.shop + '</h3><div class="mdn-shop">' +
      THEMES.map(function (th) {
        var owned = st.owned.indexOf(th.id) > -1, cur = st.theme === th.id;
        var name = t.themeNames[th.id] || th.id;
        var sub = cur ? t.using : owned ? t.use : '<span class="mdn-price">🪙 ' + th.price + '</span>';
        return '<button type="button" class="mdn-th" data-theme="' + th.id + '" aria-pressed="' + (cur ? 'true' : 'false') + '"' +
          (!owned && st.coins < th.price ? ' disabled' : '') + '>' +
          '<span class="mdn-sw" style="background:' + th.sw + '"></span><b>' + esc(name) + '</b><small>' + sub + '</small></button>';
      }).join('') + '</div>';
    h += '<p class="mdn-bnote" style="margin-top:12px">' + esc(t.todayNote) + '</p>';
    el.innerHTML = h;

    el.onclick = function (e) {
      var b = e.target && e.target.closest ? e.target.closest('button') : null;
      if (!b || !el.contains(b)) return;
      if (b.hasAttribute('data-claim')) {
        var r = claim(b.getAttribute('data-claim'));
        if (r.ok) {
          toast((AR ? 'استلمت ' : 'You got ') + r.coins + (AR ? ' عملة 🪙' : ' coins 🪙'));
          render(el);
        }
        return;
      }
      var th = b.getAttribute('data-theme');
      if (th) {
        var st2 = stats();
        if (st2.owned.indexOf(th) > -1) {
          pickTheme(th);
          toast(t.picked.replace('{t}', t.themeNames[th] || th));
          render(el);
        } else {
          var r2 = buyTheme(th);
          if (r2.ok) {
            toast(t.bought.replace('{t}', t.themeNames[th] || th));
            render(el);
          } else {
            toast(t.noCoins.replace('{n}', r2.need || 0));
            render(el);
          }
        }
      }
    };
  }

  /* ------------------------------------------------------------------- hooks */
  function wrapPoints() {
    var P = W.MDNPoints;
    if (!P || P.__mdnQ) return;
    P.__mdnQ = true;
    var origAward = P.award, origPlay = P.play;
    P.award = function (slug, score, weight) {
      var res = origAward.apply(P, arguments);
      try {
        if (slug && res) {
          score(slug);
          if (res.beat) beat(slug);
        }
      } catch (e) {}
      return res;
    };
    P.play = function (slug) {
      var res = origPlay.apply(P, arguments);
      try { if (slug && res && !res.already) open(slug); } catch (e) {}
      return res;
    };
  }
  function wrapRatings() {
    var M = W.MDN;
    if (!M || typeof M.postRate !== 'function' || M.__mdnQR) return;
    M.__mdnQR = true;
    var origRate = M.postRate;
    M.postRate = function (slug, stars) {
      var p = origRate.apply(M, arguments);
      try { if (slug) rated(slug); } catch (e) {}
      return p;
    };
  }
  function hookFav() {
    D.addEventListener('click', function (e) {
      var b = e.target && e.target.closest ? e.target.closest('[data-favbtn]') : null;
      if (!b) return;
      setTimeout(function () {
        if (b.getAttribute('aria-pressed') === 'true') { try { fav(); } catch (err) {} }
      }, 60);
    });
  }

  function init() {
    applyTheme(currentTheme());
    wrapPoints();
    wrapRatings();
    hookFav();
    var got = dailyBonus();
    if (got > 0) {
      try { D.dispatchEvent(new CustomEvent('mdn:coins', { detail: { coins: readCoins(), got: got } })); } catch (e) {}
    }
    W.addEventListener('load', wrapPoints);
    setTimeout(wrapPoints, 1200);
    // A small observer keeps any rendered panel fresh after quests change.
    D.addEventListener('mdn:quests', function () {
      [].forEach.call(D.querySelectorAll('[data-quests]'), function (el) {
        if (!el.contains(D.activeElement)) render(el);
      });
    });
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', init);
  else init();

  W.MDNQuests = {
    version: 2,
    open: open, log: function (kind, slug) {
      if (kind === 'score') score(slug);
      else if (kind === 'best') beat(slug);
      else if (kind === 'daily') finishDaily();
      else if (kind === 'fav') fav();
      else if (kind === 'rate') rated(slug || 'game');
    },
    tick: tick, score: score, beat: beat, fav: fav, rated: rated,
    finishDaily: finishDaily, openGame: open,
    stats: stats, claim: claim, render: render,
    addCoins: function (n) { writeCoins(readCoins() + Math.max(0, Math.floor(num(n)))); emitChange(); },
    spend: function (n) {
      n = Math.max(0, Math.floor(num(n)));
      if (readCoins() < n) return false;
      writeCoins(readCoins() - n); emitChange(); return true;
    },
    buyTheme: buyTheme, pickTheme: pickTheme,
    themes: THEMES, currentTheme: currentTheme, applyTheme: applyTheme,
    dailyDefs: dailyDefs
  };
})();
