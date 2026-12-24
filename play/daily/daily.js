/* MD Nexa Daily Challenge — one shared 5-round brain sprint per day.
 *
 * Same five questions for every visitor on the same UTC day (seeded from the
 * date), 10 seconds per question, four choices each. The result is a Wordle
 * style card (🟩/🟥 squares + score + time) that can be shared or copied.
 *
 * Storage: mdn:daily:hist (last 60 days), mdn:daily:streak. No account.
 */
(function () {
  'use strict';
  var W = window, D = document;
  var ROOT = D.getElementById('mdn-daily');
  if (!ROOT) return;
  var AR = (D.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0;
  var BASE = 'https://mdnexa.online';
  var PER_Q = 10000, TOTAL = 5;
  var K_HIST = 'mdn:daily:hist', K_STREAK = 'mdn:daily:streak';

  var S = AR ? {
    kicker: 'تحدّي MD Nexa اليومي', title: 'تحدّي اليوم', num: 'العدد #{n}',
    sub: '5 أسئلة حسابية سريعة، 10 ثوانٍ لكل سؤال. النتيجة نفسها لكل اللاعبين في نفس اليوم.',
    start: 'ابدأ التحدي', startHint: 'أجب بأسرع ما تستطيع — السرعة تظهر في بطاقة نتيجتك، والإجابات الصحيحة هي الأهم.',
    q: 'السؤال {n} من 5', timeUp: 'انتهى الوقت', right: 'إجابة صحيحة', wrong: 'إجابة خاطئة — الصحيح {a}',
    choose: 'اختر الإجابة', resultTitle: 'نتيجتك اليوم', score: '{s} من 5', time: 'الزمن {t} ثانية',
    msg5: 'خارق! خمس إجابات صحيحة.', msg4: 'ممتاز! جولة قوية جدًا.', msg3: 'جيد — جولة قوية.',
    msgLow: 'ليست سيئة — عد غدًا لتحدٍّ جديد.', streak: '🔥 {n} أيام متتالية', streak0: 'أكمل تحديًا لتبدأ سلسلتك',
    copy: 'انسخ النتيجة', copied: 'نُسخت النتيجة ✓', shareText: 'تحدّي MD Nexa اليومي #{n}\n{grid}\n{score}/5 · {time} ثانية\n{url}',
    again: 'العودة للألعاب', dailyLink: 'تحدّي اليوم', profile: 'ملفي', arcade: 'كل الألعاب',
    nextIn: 'التحدي التالي بعد', startAria: 'ابدأ تحدّي اليوم',
    rules: '5 أسئلة · 10 ثوانٍ لكل سؤال · نتيجة واحدة لكل يوم'
  } : {
    kicker: 'MD Nexa Daily Challenge', title: 'Daily Challenge', num: 'Puzzle #{n}',
    sub: 'Five quick number rounds, 10 seconds each. Every player gets the same puzzle on the same day.',
    start: 'Start the challenge', startHint: 'Answer as fast as you can — speed shows on your result card, correct answers matter most.',
    q: 'Question {n} of 5', timeUp: 'Time is up', right: 'Correct', wrong: 'Wrong — the answer is {a}',
    choose: 'Choose an answer', resultTitle: 'Today’s result', score: '{s} of 5', time: 'Time {t}s',
    msg5: 'Perfect! Five out of five.', msg4: 'Excellent! A very strong run.', msg3: 'Good — a solid run.',
    msgLow: 'Not bad — come back tomorrow for a new puzzle.', streak: '🔥 {n}-day streak', streak0: 'Finish a challenge to start your streak',
    copy: 'Copy result', copied: 'Result copied ✓', shareText: 'MD Nexa Daily #{n}\n{grid}\n{score}/5 · {time}s\n{url}',
    again: 'Back to the games', dailyLink: 'Daily challenge', profile: 'My profile', arcade: 'All games',
    nextIn: 'Next challenge in', startAria: 'Start today’s challenge',
    rules: '5 rounds · 10 seconds each · one shared result per day'
  };

  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function ls(k, v) {
    try {
      if (v === undefined) return localStorage.getItem(k);
      localStorage.setItem(k, v);
    } catch (e) {}
    return null;
  }
  function json(k, dflt) {
    try { var v = JSON.parse(ls(k) || 'null'); return v == null ? dflt : v; } catch (e) { return dflt; }
  }
  function hashStr(s) {
    var h = 2166136261;
    for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); }
    return h >>> 0;
  }
  function rng(seed) {
    var x = seed || 1;
    return function () { x ^= x << 16; x ^= x >>> 5; x ^= x << 1; return (x >>> 0) / 4294967296; };
  }
  function shuffle(arr, r) {
    for (var i = arr.length - 1; i > 0; i--) {
      var j = Math.floor(r() * (i + 1)), t = arr[i]; arr[i] = arr[j]; arr[j] = t;
    }
    return arr;
  }
  function utcKey(d) {
    d = d || new Date();
    return d.getUTCFullYear() + '-' + ('0' + (d.getUTCMonth() + 1)).slice(-2) + '-' + ('0' + d.getUTCDate()).slice(-2);
  }
  function puzzleNo(key) {
    var p = key.split('-');
    var days = Math.floor((Date.UTC(+p[0], +p[1] - 1, +p[2]) - Date.UTC(2025, 11, 31)) / 86400000);
    return Math.max(1, days);
  }
  function prevKey(key) {
    var p = key.split('-');
    var d = new Date(Date.UTC(+p[0], +p[1] - 1, +p[2]) - 86400000);
    return utcKey(d);
  }

  /* ------------------------------------------------------------- questions */
  function distractors(ans, r, extra) {
    var out = [], pool = [1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, 6, 8, 9, 10, -10, 12, -12];
    if (extra && extra.length) pool = extra.concat(pool);
    shuffle(pool, r);
    for (var i = 0; i < pool.length && out.length < 3; i++) {
      var v = ans + pool[i];
      if (v > 0 && v !== ans && out.indexOf(v) < 0) out.push(v);
    }
    var k = 1;
    while (out.length < 3) { var w = ans + 15 + k++; if (out.indexOf(w) < 0) out.push(w); }
    return out;
  }
  function makeQuestion(type, r) {
    var a, b, c, text, ans, extra = [];
    if (type === 'add') {
      a = 14 + Math.floor(r() * 76); b = 6 + Math.floor(r() * 23);
      text = a + ' + ' + b; ans = a + b; extra = [10, -10, 1, -1];
    } else if (type === 'sub') {
      a = 45 + Math.floor(r() * 55); b = 7 + Math.floor(r() * (a - 15));
      text = a + ' − ' + b; ans = a - b; extra = [10, -10, 2, -2];
    } else if (type === 'mul') {
      a = 3 + Math.floor(r() * 7); b = 4 + Math.floor(r() * 7);
      text = a + ' × ' + b; ans = a * b; extra = [a, -a, b, -b];
    } else if (type === 'missing') {
      a = 5 + Math.floor(r() * 20); b = 6 + Math.floor(r() * 28);
      text = a + ' + ? = ' + (a + b); ans = b; extra = [a, -a, 1, -1];
    } else {
      a = 4 + Math.floor(r() * 7); b = 3 + Math.floor(r() * 6); c = 2 + Math.floor(r() * 9);
      text = a + ' × ' + b + ' + ' + c; ans = a * b + c; extra = [c, -c, a, -a];
    }
    var opts = shuffle([ans].concat(distractors(ans, r, extra)), r);
    return { type: type, text: text, ans: ans, opts: opts };
  }
  function makeQuestions(key) {
    var r = rng(hashStr('mdnexa-daily:' + key + ':v1'));
    var types = shuffle(['add', 'sub', 'mul', 'missing', 'mixed'], r);
    var out = [], seen = {};
    for (var i = 0; i < types.length; i++) {
      var q = makeQuestion(types[i], r), tries = 0;
      while (seen[q.text] && tries++ < 6) q = makeQuestion(types[i], r);
      seen[q.text] = 1;
      out.push(q);
    }
    return out;
  }

  /* ---------------------------------------------------------------- state */
  var KEY = utcKey(), NO = puzzleNo(KEY);
  var questions = makeQuestions(KEY);
  var state = { active: false, idx: 0, score: 0, grid: [], qStart: 0, qTimer: 0, tickTimer: 0, elapsed: 0, locked: false };

  function url() { return BASE + (AR ? '/ar/play/daily/' : '/play/daily/'); }
  function gridStr(grid) { return grid.map(function (ok) { return ok ? '🟩' : '🟥'; }).join(''); }
  function shareText(rec) {
    return S.shareText.replace('{n}', NO).replace('{grid}', gridStr(rec.grid))
      .replace('{score}', rec.score).replace('{time}', rec.time).replace('{url}', url());
  }

  function saveResult(rec) {
    var hist = json(K_HIST, {});
    hist[KEY] = rec;
    var keys = Object.keys(hist).sort();
    while (keys.length > 60) { delete hist[keys.shift()]; }
    ls(K_HIST, JSON.stringify(hist));
    var st = json(K_STREAK, { count: 0, last: '' });
    if (st.last !== KEY) {
      st.count = st.last === prevKey(KEY) ? (Number(st.count) || 0) + 1 : 1;
      st.last = KEY;
    }
    ls(K_STREAK, JSON.stringify(st));
    try { if (W.MDNQuests && W.MDNQuests.finishDaily) W.MDNQuests.finishDaily(); } catch (e) {}
    try { if (W.MDNAnalytics && W.MDNAnalytics.event) W.MDNAnalytics.event('daily_finish', { score: rec.score, time: rec.time, n: NO }); } catch (e) {}
    try { if (W.MDNMetrics && W.MDNMetrics.count) W.MDNMetrics.count('daily_finish'); } catch (e) {}
  }
  function streakCount() {
    var st = json(K_STREAK, { count: 0, last: '' });
    if (!st.last) return 0;
    if (st.last === KEY || st.last === prevKey(KEY)) return Number(st.count) || 0;
    return 0;
  }

  /* ----------------------------------------------------------------- paint */
  function head() {
    return '<div class="mdn-daily"><nav class="mdn-ptop">' +
      '<a class="mdn-brand" href="' + (AR ? '/ar/play/' : '/play/') + '"><img src="/assets/logo-badge.svg" alt="" width="28" height="28">MD Nexa</a>' +
      '<nav><a href="' + (AR ? '/ar/play/daily/' : '/play/daily/') + '" aria-current="page">' + S.dailyLink + '</a>' +
      '<a href="' + (AR ? '/ar/play/me/' : '/play/me/') + '">' + S.profile + '</a>' +
      '<a href="' + (AR ? '/ar/play/' : '/play/') + '">' + S.arcade + '</a></nav></nav><div class="mdn-dcard" id="mdn-dcard"></div></div>';
  }
  function intro() {
    var c = D.getElementById('mdn-dcard');
    if (!c) return;
    c.innerHTML = '<span class="mdn-dk">' + esc(S.kicker) + '</span><div class="mdn-qnum" style="margin:2px 0 0;color:#8ef0c0;font-weight:750;font-size:12px">' + esc(S.num.replace('{n}', NO)) + '</div>' +
      '<h1>' + esc(S.title) + '</h1><p class="mdn-dsub">' + esc(S.sub) + '</p>' +
      '<p class="mdn-empty">' + esc(S.startHint) + '</p>' +
      '<div class="mdn-mrow"><button type="button" class="mdn-btn" id="mdn-dstart">' + esc(S.start) + '</button></div>' +
      '<p class="mdn-empty" style="margin-top:12px;font-size:11.5px">' + esc(S.rules) + '</p>';
    var b = D.getElementById('mdn-dstart');
    if (b) { b.focus(); b.addEventListener('click', start); }
  }
  function dots() {
    var h = '<div class="mdn-dots" aria-hidden="true">';
    for (var i = 0; i < TOTAL; i++) {
      var cls = i < state.grid.length ? (state.grid[i] ? 'done' : 'miss') : (i === state.idx && state.active ? 'now' : '');
      h += '<i class="' + cls + '"></i>';
    }
    return h + '</div>';
  }
  function paintQuestion() {
    var c = D.getElementById('mdn-dcard');
    if (!c) return;
    var q = questions[state.idx];
    c.innerHTML = '<span class="mdn-dk">' + esc(S.kicker) + ' · ' + esc(S.num.replace('{n}', NO)) + '</span>' +
      dots() +
      '<div class="mdn-timer" aria-hidden="true"><i id="mdn-dbar"></i></div>' +
      '<div class="mdn-qbox"><div class="mdn-qnum">' + esc(S.q.replace('{n}', state.idx + 1)) + '</div>' +
      '<div class="mdn-qtext" id="mdn-dtext" dir="ltr">' + esc(q.text) + '</div></div>' +
      '<div class="mdn-opts" role="group" aria-label="' + esc(S.choose) + '">' +
      q.opts.map(function (o, i) {
        return '<button type="button" class="mdn-opt" data-opt="' + o + '"><kbd>' + (i + 1) + '</kbd>' + o + '</button>';
      }).join('') + '</div>' +
      '<p class="mdn-empty" id="mdn-dfb" role="status" style="text-align:center;min-height:1.4em;margin-top:12px"></p>';
    [].forEach.call(c.querySelectorAll('.mdn-opt'), function (b) {
      b.addEventListener('click', function () { answer(parseInt(b.getAttribute('data-opt'), 10)); });
    });
    state.qStart = Date.now();
    state.locked = false;
    clearInterval(state.qTimer);
    state.qTimer = setInterval(tickQuestion, 80);
    tickQuestion();
  }
  function tickQuestion() {
    var bar = D.getElementById('mdn-dbar');
    var left = Math.max(0, PER_Q - (Date.now() - state.qStart));
    if (bar) bar.style.width = (100 * left / PER_Q).toFixed(1) + '%';
    if (left <= 0 && !state.locked) answer(null);
  }
  function answer(val) {
    if (state.locked || !state.active) return;
    state.locked = true;
    clearInterval(state.qTimer);
    var q = questions[state.idx];
    var ok = val === q.ans;
    var took = Math.min(PER_Q, Date.now() - state.qStart);
    state.elapsed += took;
    if (ok) state.score++;
    state.grid.push(ok);
    var fb = D.getElementById('mdn-dfb');
    if (fb) {
      fb.textContent = val === null ? S.timeUp + ' — ' + S.wrong.replace('{a}', q.ans)
        : ok ? S.right : S.wrong.replace('{a}', q.ans);
      fb.style.color = ok ? '#8ef0c0' : '#ff9d92';
    }
    [].forEach.call(D.querySelectorAll('.mdn-opt'), function (b) {
      b.disabled = true;
      var v = parseInt(b.getAttribute('data-opt'), 10);
      if (v === q.ans) b.classList.add('right');
      else if (val !== null && v === val) b.classList.add('wrong');
    });
    setTimeout(next, ok ? 620 : 1000);
  }
  function next() {
    state.idx++;
    if (state.idx >= TOTAL) { finish(); return; }
    paintQuestion();
  }
  function start() {
    state.active = true; state.idx = 0; state.score = 0; state.grid = []; state.elapsed = 0;
    paintQuestion();
    try { if (W.MDNAnalytics && W.MDNAnalytics.event) W.MDNAnalytics.event('daily_start', { n: NO }); } catch (e) {}
    try { if (W.MDNMetrics && W.MDNMetrics.count) W.MDNMetrics.count('daily_start'); } catch (e) {}
  }
  function finish() {
    state.active = false;
    clearInterval(state.qTimer);
    var rec = { score: state.score, time: Math.round(state.elapsed / 100) / 10, grid: state.grid.slice(), at: Date.now() };
    saveResult(rec);
    showResult(rec);
  }
  var countTimer = 0;
  function showResult(rec) {
    var c = D.getElementById('mdn-dcard');
    if (!c) return;
    var msg = rec.score === 5 ? S.msg5 : rec.score === 4 ? S.msg4 : rec.score === 3 ? S.msg3 : S.msgLow;
    var st = streakCount();
    var txt = shareText(rec);
    c.innerHTML = '<span class="mdn-dk">' + esc(S.kicker) + ' · ' + esc(S.num.replace('{n}', NO)) + '</span>' +
      '<div class="mdn-dres"><div class="mdn-qnum" style="margin-top:6px;color:#a7b2cc;font-weight:700">' + esc(S.resultTitle) + '</div>' +
      '<div class="mdn-grid" aria-label="' + esc(rec.score + '/5') + '">' + gridStr(rec.grid) + '</div>' +
      '<div class="mdn-big">' + rec.score + '<small> / 5</small></div>' +
      '<p>' + esc(msg) + ' · ' + esc(S.time.replace('{t}', Number(rec.time).toFixed(1))) + '</p>' +
      '<p style="color:#8ef0c0;font-weight:700">' + esc(st > 1 ? S.streak.replace('{n}', st) : S.streak0) + '</p>' +
      '<div class="mdn-mrow">' +
      '<button type="button" class="mdn-btn" data-d-copy>' + esc(S.copy) + '</button>' +
      '<a class="mdn-btn ghost" target="_blank" rel="noopener nofollow" href="https://wa.me/?text=' + encodeURIComponent(txt) + '">WhatsApp</a>' +
      '<a class="mdn-btn ghost" target="_blank" rel="noopener nofollow" href="https://t.me/share/url?url=' + encodeURIComponent(url()) + '&text=' + encodeURIComponent(txt.replace('\n' + url(), '')) + '">Telegram</a>' +
      '<a class="mdn-btn ghost" target="_blank" rel="noopener nofollow" href="https://twitter.com/intent/tweet?text=' + encodeURIComponent(txt) + '">X</a>' +
      (navigator.share ? '<button type="button" class="mdn-btn ghost" data-d-share>' + (AR ? 'مشاركة' : 'Share') + '</button>' : '') +
      '</div><p class="mdn-note" data-d-note></p>' +
      '<div class="mdn-count">' + esc(S.nextIn) + ' <b data-d-count>--:--:--</b></div>' +
      '<div class="mdn-dnav"><a href="' + (AR ? '/ar/play/' : '/play/') + '">' + esc(S.again) + '</a>' +
      '<a href="' + (AR ? '/ar/play/me/' : '/play/me/') + '">' + esc(S.profile) + '</a></div></div>';
    var note = c.querySelector('[data-d-note]');
    var cp = c.querySelector('[data-d-copy]');
    if (cp) cp.addEventListener('click', function () {
      copy(txt, function () { note.textContent = S.copied; });
      try { if (W.MDNMetrics && W.MDNMetrics.count) W.MDNMetrics.count('daily_share'); } catch (e) {}
    });
    var sh = c.querySelector('[data-d-share]');
    if (sh) sh.addEventListener('click', function () {
      try { navigator.share({ title: S.title, text: txt }).catch(function () {}); } catch (e) {}
      try { if (W.MDNMetrics && W.MDNMetrics.count) W.MDNMetrics.count('daily_share'); } catch (e) {}
    });
    [].forEach.call(c.querySelectorAll('.mdn-mrow a[target="_blank"]'), function (a) {
      a.addEventListener('click', function () {
        try { if (W.MDNMetrics && W.MDNMetrics.count) W.MDNMetrics.count('daily_share'); } catch (e) {}
      });
    });
    clearInterval(countTimer);
    function countdown() {
      var now = new Date();
      var next = Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate() + 1);
      var left = Math.max(0, Math.floor((next - now.getTime()) / 1000));
      var h = Math.floor(left / 3600), m = Math.floor((left % 3600) / 60), s = left % 60;
      var el = c.querySelector('[data-d-count]');
      if (el) el.textContent = ('0' + h).slice(-2) + ':' + ('0' + m).slice(-2) + ':' + ('0' + s).slice(-2);
    }
    countdown();
    countTimer = setInterval(countdown, 1000);
  }
  function copy(text, done) {
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, function () { fb(); });
        return;
      }
    } catch (e) {}
    fb();
    function fb() {
      try {
        var ta = D.createElement('textarea');
        ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
        D.body.appendChild(ta); ta.select(); D.execCommand('copy'); D.body.removeChild(ta);
        done();
      } catch (e) {}
    }
  }

  /* ------------------------------------------------------------------ boot */
  function boot() {
    ROOT.innerHTML = head();
    var hist = json(K_HIST, {});
    if (hist[KEY] && typeof hist[KEY].score === 'number' && Array.isArray(hist[KEY].grid)) {
      showResult(hist[KEY]);
    } else {
      intro();
    }
  }
  D.addEventListener('keydown', function (e) {
    if (!state.active || state.locked) {
      if (!state.active && (e.key === 'Enter' || e.key === ' ') && D.getElementById('mdn-dstart')) {
        e.preventDefault(); start();
      }
      return;
    }
    var n = parseInt(e.key, 10);
    if (n >= 1 && n <= 4) {
      var b = D.querySelectorAll('.mdn-opt')[n - 1];
      if (b) { e.preventDefault(); b.click(); }
    }
  });
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', boot);
  else boot();

  W.MDNDaily = { questions: questions, key: KEY, no: NO, questionsFor: makeQuestions };
})();
