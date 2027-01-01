/* MD Nexa Arena — weekly leaderboard page (/play/leaderboard/ and
 * /ar/play/leaderboard/).
 *
 * Panel 01 — weekly board: real Arena accounts only (confirmed, public, 13+).
 * For each player the best score in every game inside the last 7 or 30 days
 * is added up, straight from the weekly_leaderboard RPC.
 * Panel 02 — all-time top Arena players by XP (leaderboard_players RPC).
 * Both boards are public reads: the page works for guests too, and every row
 * opens the player's Arena card. The old local-name board is not used here.
 */
(function () {
  'use strict';
  var W = window, D = document;
  var S = W.MDNSocial;
  var root = D.getElementById('board-view');
  if (!root) return;
  var AR = (D.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0;
  function t(ar, en) { return AR ? ar : en; }
  function esc(v) { return S && S.esc ? S.esc(v) : String(v == null ? '' : v); }
  function fmt(n) { return Number(n || 0).toLocaleString('en-US'); }
  function home(path) { return (AR ? '/ar' : '') + path; }

  if (!S || !S.enabled) {
    root.innerHTML = '<div class="ar-top"><a class="ar-brand" href="/"><span class="ar-logo" aria-hidden="true">⚡</span><span class="ar-brand-t">MD Nexa<i>Arena</i></span></a></div>' +
      '<h1 class="ar-h1">' + esc(t('لوحة الصدارة', 'Leaderboard')) + '</h1>' +
      '<p class="ar-lead">' + esc(t('لوحة الصدارة الأسبوعية تعمل مع حسابات أرينا. كل الألعاب تعمل كما هي.', 'The weekly board runs with Arena accounts. Every game works as before.')) + '</p>' +
      '<p><a class="ar-btn" href="' + home('/play/') + '">' + esc(t('← كل الألعاب', '← All games')) + '</a></p>';
    return;
  }

  var T = {
    eyebrow: t('MD NEXA ARENA · لوحة الصدارة', 'MD NEXA ARENA · LEADERBOARD'),
    h1a: t('أبطال الأسبوع.', "This week's leaders."),
    h1b: t('نقاط من كل الألعاب.', 'Points from every game.'),
    lead: t('لوحة الصدارة الأسبوعية لحسابات الأرينا المؤكدة: نجمع أفضل نتيجة لكل لاعب في كل لعبة خلال آخر سبعة أيام (أو ثلاثين يومًا)، والأعلى مجموعًا يتقدّم. تقدّم الضيف يبقى على جهازه، وينتقل معه إلى الأرينا عند إنشاء حساب دائم.',
      'The weekly board for confirmed Arena accounts: we add up the best score in every game over the last 7 days (or 30), and the highest total leads. Guest progress stays on the device and moves to the Arena when a permanent account is made.'),
    tag7: t('7 أيام', '7 days'),
    tagAccounts: t('حسابات مؤكدة (13+)', 'Confirmed accounts (13+)'),
    tagBest: t('أفضل نتيجة لكل لعبة', 'Best score per game'),
    weekTitle: t('لوحة الأسبوع', 'Weekly board'),
    weekSub: t('أفضل نتيجة واحدة لكل لعبة تُحسب — لا تحسم جولة واحدة الأسبوع. الحسابات المؤكدة (13+) فقط.', 'Only your best run in each game counts — one lucky round does not decide the week. Confirmed accounts (13+) only.'),
    d7: t('آخر 7 أيام', 'Last 7 days'),
    d30: t('آخر 30 يومًا', 'Last 30 days'),
    allTitle: t('أفضل لاعبي الأرينا', 'Top Arena players'),
    allSub: t('كل الأوقات — حسابات مؤكدة فقط، مرتّبون حسب نقاط الخبرة (XP) من اللعب والتحديات والتعليقات.', 'All time — confirmed accounts only, ranked by XP from play, challenges and comments.'),
    loading: t('جارٍ تحميل اللوحة…', 'Loading the board…'),
    err: t('تعذّر تحميل اللوحة الآن. حاول مرة أخرى.', 'The board could not load right now. Try again.'),
    retry: t('إعادة المحاولة', 'Try again'),
    cached: t('نعرض آخر لوحة محفوظة أثناء إعادة الاتصال.', 'Showing the last saved board while we reconnect.'),
    emptyWeek: t('لا لاعبين بحساب أرينا مؤكد على اللوحة في هذه المدة بعد. العب وسجّل نتيجة، وأنشئ حساب أرينا دائمًا لتظهر هنا.', 'No confirmed Arena players on the board for this period yet. Play a game to post a score, then create a permanent Arena account to appear here.'),
    emptyAll: t('لا لاعبين بحساب مؤكد بعد — كن أول من يفتح بطاقته.', 'No confirmed players yet — be the first to open a card.'),
    ctaPlay: t('🎮 العب الآن', '🎮 Play now'),
    ctaAccount: t('افتح حسابي', 'Open my account'),
    ctaCreate: t('أنشئ حساب أرينا', 'Create an Arena account'),
    ctaCard: t('افتح بطاقتي', 'Open my player card'),
    lvl: t('مستوى', 'Lv'),
    pts: t('نقطة', 'pts'),
    you: t('أنت', 'You'),
    tabAria: t('مدة اللوحة', 'Board period')
  };
  function gamesLabel(n) {
    n = Number(n) || 0;
    if (AR) return n === 1 ? 'لعبة واحدة' : fmt(n) + ' ألعاب';
    return fmt(n) + (n === 1 ? ' game' : ' games');
  }

  var st = { days: 7, seq: 0, week: null, weekState: 'loading', weekCached: false, all: null, allState: 'loading' };
  var weekBox = null, allBox = null;

  function shell() {
    root.innerHTML = S.topBar('board') +
      '<section class="ar-hero">' +
        '<p class="ar-eyebrow"><i></i>' + esc(T.eyebrow) + '</p>' +
        '<h1 class="ar-h1">' + esc(T.h1a) + ' <span>' + esc(T.h1b) + '</span></h1>' +
        '<p class="ar-lead">' + esc(T.lead) + '</p>' +
        '<div class="ar-tags"><span>' + esc(T.tag7) + '</span><span>' + esc(T.tagAccounts) + '</span><span>' + esc(T.tagBest) + '</span></div>' +
      '</section>' +
      '<section class="ar-panel" aria-labelledby="lb-week-h">' +
        '<div class="ar-panel-head"><span class="ar-stepno">01</span><div><h2 class="ar-h2" id="lb-week-h" style="margin:0">' + esc(T.weekTitle) + '</h2>' +
        '<p class="ar-muted" style="margin:4px 0 0">' + esc(T.weekSub) + '</p></div></div>' +
        '<div class="ar-seg" role="group" aria-label="' + esc(T.tabAria) + '">' +
          '<button type="button" data-days="7" class="on" aria-pressed="true">' + esc(T.d7) + '</button>' +
          '<button type="button" data-days="30" aria-pressed="false">' + esc(T.d30) + '</button>' +
        '</div>' +
        '<div id="lb-week" aria-live="polite" style="margin-top:12px"></div>' +
      '</section>' +
      '<section class="ar-panel" aria-labelledby="lb-all-h">' +
        '<div class="ar-panel-head"><span class="ar-stepno">02</span><div><h2 class="ar-h2" id="lb-all-h" style="margin:0">' + esc(T.allTitle) + '</h2>' +
        '<p class="ar-muted" style="margin:4px 0 0">' + esc(T.allSub) + '</p></div></div>' +
        '<div id="lb-all" aria-live="polite"></div>' +
      '</section>' +
      S.foot();
    weekBox = root.querySelector('#lb-week');
    allBox = root.querySelector('#lb-all');
  }

  function myShort() {
    var me = S.me();
    return me && me.profile ? me.profile.short_id : '';
  }
  function youPill(p) {
    return p && p.short_id && p.short_id === myShort() ? ' <i class="ar-pill">' + esc(T.you) + '</i>' : '';
  }

  function podWeek(p, i) {
    return '<a class="ar-pod p' + (i + 1) + '" href="' + esc(S.profileUrl(p.short_id)) + '">' +
      '<span class="ar-pod-rank">' + (i + 1) + '</span>' +
      '<img class="ar-av lg" alt="" src="' + esc(S.avatarUrl(p)) + '" loading="lazy">' +
      '<b>' + esc(p.display_name) + youPill(p) + '</b>' +
      '<small><span dir="ltr">@' + esc(p.handle) + '</span> · ' + esc(T.lvl) + ' ' + esc(p.level) + '</small>' +
      '<span class="ar-pod-xp">' + fmt(p.total) + ' ' + esc(T.pts) + '</span></a>';
  }
  function rowWeek(p, i) {
    return '<a class="ar-item" href="' + esc(S.profileUrl(p.short_id)) + '">' +
      '<span class="ar-rank">' + (i + 1) + '</span>' +
      '<img class="ar-av" alt="" src="' + esc(S.avatarUrl(p)) + '" loading="lazy">' +
      '<span class="ar-nm"><b>' + esc(p.display_name) + youPill(p) + '</b>' +
      '<small><span dir="ltr">@' + esc(p.handle) + '</span> · ' + esc(T.lvl) + ' ' + esc(p.level) + ' · ' + esc(gamesLabel(p.games)) + '</small></span>' +
      '<span class="ar-val">' + fmt(p.total) + '<small>' + esc(T.pts) + '</small></span></a>';
  }
  function podAll(p, i) {
    return '<a class="ar-pod p' + (i + 1) + '" href="' + esc(S.profileUrl(p.short_id)) + '">' +
      '<span class="ar-pod-rank">' + (i + 1) + '</span>' +
      '<img class="ar-av lg" alt="" src="' + esc(S.avatarUrl(p)) + '" loading="lazy">' +
      '<b>' + esc(p.display_name) + youPill(p) + '</b>' +
      '<small><span dir="ltr">@' + esc(p.handle) + '</span> · ' + esc(T.lvl) + ' ' + esc(p.level) + '</small>' +
      '<span class="ar-pod-xp">' + fmt(p.xp) + ' XP</span></a>';
  }
  function rowAll(p, i) {
    return '<a class="ar-item" href="' + esc(S.profileUrl(p.short_id)) + '">' +
      '<span class="ar-rank">' + (i + 1) + '</span>' +
      '<img class="ar-av" alt="" src="' + esc(S.avatarUrl(p)) + '" loading="lazy">' +
      '<span class="ar-nm"><b>' + esc(p.display_name) + youPill(p) + '</b>' +
      '<small><span dir="ltr">@' + esc(p.handle) + '</span> · ' + esc(T.lvl) + ' ' + esc(p.level) + (p.wins ? ' · ⚔ ' + fmt(p.wins) : '') + '</small></span>' +
      '<span class="ar-val">' + fmt(p.xp) + '<small>XP</small></span></a>';
  }
  function boardHtml(list, pod, row) {
    if (!list.length) return '';
    if (list.length < 3) return '<div class="ar-list">' + list.map(function (p, i) { return row(p, i); }).join('') + '</div>';
    var top = list.slice(0, 3), rest = list.slice(3);
    return '<div class="ar-podium">' + top.map(pod).join('') + '</div>' +
      (rest.length ? '<div class="ar-list">' + rest.map(function (p, i) { return row(p, i + 3); }).join('') + '</div>' : '');
  }

  function emptyWeekHtml() {
    var me = S.me();
    var reg = !!(me && me.registered);
    return '<div class="ar-state">' + esc(T.emptyWeek) + '</div>' +
      '<div class="ar-row" style="gap:8px;flex-wrap:wrap;margin-top:10px">' +
      '<a class="ar-btn pri" href="' + home('/play/') + '">' + esc(T.ctaPlay) + '</a>' +
      '<a class="ar-btn" href="' + home('/play/me/') + '">' + esc(reg ? T.ctaAccount : T.ctaCreate) + '</a>' +
      '</div>';
  }

  function paintWeek() {
    if (!weekBox) return;
    if (st.weekState === 'loading') { weekBox.innerHTML = '<div class="ar-state">' + esc(T.loading) + '</div>'; return; }
    if (st.weekState === 'error') {
      weekBox.innerHTML = '<div class="ar-state bad">' + esc(T.err) + ' <button type="button" class="ar-btn sm" data-act="retry-week">' + esc(T.retry) + '</button></div>';
      return;
    }
    var list = st.week || [];
    if (!list.length) { weekBox.innerHTML = emptyWeekHtml(); return; }
    weekBox.innerHTML = boardHtml(list, podWeek, rowWeek) +
      (st.weekCached ? '<p class="ar-muted" style="margin:10px 0 0">' + esc(T.cached) + '</p>' : '');
  }
  function paintAll() {
    if (!allBox) return;
    if (st.allState === 'loading') { allBox.innerHTML = '<div class="ar-state">' + esc(T.loading) + '</div>'; return; }
    if (st.allState === 'error') {
      allBox.innerHTML = '<div class="ar-state bad">' + esc(T.err) + ' <button type="button" class="ar-btn sm" data-act="retry-all">' + esc(T.retry) + '</button></div>';
      return;
    }
    var list = st.all || [];
    if (!list.length) {
      allBox.innerHTML = '<div class="ar-state">' + esc(T.emptyAll) + '</div>' +
        '<p style="margin:10px 0 0"><a class="ar-btn pri" href="' + home('/play/me/') + '">' + esc(T.ctaCard) + '</a></p>';
      return;
    }
    allBox.innerHTML = boardHtml(list, podAll, rowAll);
  }

  function loadWeek() {
    var seq = ++st.seq;
    st.weekState = 'loading'; st.weekCached = false;
    paintWeek();
    S.weekBoard(st.days, 50).then(function (d) {
      if (seq !== st.seq) return;
      st.week = (d && d.players) || [];
      st.weekCached = !!(d && d.cached);
      st.weekState = 'ok';
      paintWeek();
    }).catch(function () {
      if (seq !== st.seq) return;
      st.weekState = 'error';
      paintWeek();
    });
  }
  function loadAll() {
    st.allState = 'loading';
    paintAll();
    S.publicRpc('leaderboard_players', { p_limit: 12 }).then(function (d) {
      st.all = Array.isArray(d) ? d : ((d && d.players) || []);
      st.allState = 'ok';
      paintAll();
    }).catch(function () {
      st.allState = 'error';
      paintAll();
    });
  }

  shell();
  loadWeek();
  loadAll();

  root.addEventListener('click', function (e) {
    var b = e.target && e.target.closest ? e.target.closest('button') : null;
    if (!b) return;
    if (b.hasAttribute('data-days')) {
      var d = parseInt(b.getAttribute('data-days'), 10) || 7;
      if (d === st.days) return;
      st.days = d;
      [].forEach.call(root.querySelectorAll('.ar-seg [data-days]'), function (x) {
        var on = x === b;
        x.classList.toggle('on', on);
        x.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
      loadWeek();
      return;
    }
    var act = b.getAttribute('data-act');
    if (act === 'retry-week') { loadWeek(); return; }
    if (act === 'retry-all') { loadAll(); return; }
  });

  S.readyPromise().then(function () {
    S.paintTopAuth();
    paintWeek();
    paintAll();
  }).catch(function () {});
  D.addEventListener('mdn:me', function () {
    S.paintTopAuth();
    paintWeek();
    paintAll();
  });
})();
