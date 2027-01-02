/* MD Nexa Arena — community hub (/play/community/ and /ar/play/community/).
 *
 * Four tabs in one place:
 *   comments    latest visible comments across every game (recent_comments)
 *   players     weekly leaders + newest confirmed players
 *   challenges  open challenges with an Accept button
 *   ask         feedback form (suggest a game / report a problem / ask)
 * The page is public; guests can read everything and send a message.
 */
(function () {
  'use strict';
  var W = window, D = document;
  var S = W.MDNSocial;
  var root = D.getElementById('community-view');
  if (!root) return;
  var AR = (D.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0;
  function t(ar, en) { return AR ? ar : en; }
  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function fmt(n) { return Number(n || 0).toLocaleString('en-US'); }
  function home(p) { return (AR ? '/ar' : '') + p; }
  function gameUrl(slug) { return home('/play/' + encodeURIComponent(slug) + '/'); }
  function profileUrl(shortId) { return (AR ? '/ar' : '') + '/play/p/?u=' + encodeURIComponent(shortId || ''); }
  function dateStr(s) { try { return S.dateStr(s); } catch (e) { return String(s || '').slice(0, 10); } }

  var T = {
    eyebrow: t('MD NEXA ARENA · المجتمع', 'MD NEXA ARENA · COMMUNITY'),
    h1a: t('مكان واحد للاعبين.', 'One place for players.'),
    h1b: t('تعليقات ونتائج وتحديات.', 'Comments, scores and challenges.'),
    lead: t('أحدث التعليقات في كل الألعاب، أفضل اللاعبين هذا الأسبوع، اللاعبون الجدد، التحديات المفتوحة، وزر لإرسال اقتراح أو مشكلة.',
      'The latest comments on every game, the best players this week, new players, open challenges, and a box to send a suggestion or a problem.'),
    tagComments: t('تعليقات جديدة', 'Latest comments'),
    tagPlayers: t('أفضل اللاعبين', 'Top players'),
    tagChallenges: t('تحديات مفتوحة', 'Open challenges'),
    tagAsk: t('اسأل / اقترح', 'Ask / suggest'),
    tabComments: t('💬 التعليقات', '💬 Comments'),
    tabPlayers: t('🏆 اللاعبون', '🏆 Players'),
    tabChallenges: t('⚔ تحديات مفتوحة', '⚔ Open challenges'),
    tabAsk: t('✉️ اسأل / اقترح', '✉️ Ask / suggest'),
    tabsAria: t('أقسام المجتمع', 'Community sections'),
    loading: t('جارٍ التحميل…', 'Loading…'),
    retry: t('إعادة المحاولة', 'Try again'),
    commentsTitle: t('أحدث التعليقات', 'Latest comments'),
    commentsSub: t('آخر ما كتبه اللاعبون عن الألعاب، من كل الصفحات.', 'What players wrote lately about the games, from every page.'),
    commentsEmpty: t('لا تعليقات بعد. العب لعبة وكن أول من يكتب رأيه في صفحتها.', 'No comments yet. Play a game and be the first to write on its page.'),
    commentsErr: t('تعذّر تحميل التعليقات الآن.', 'Comments could not load right now.'),
    player: t('لاعب', 'Player'),
    likes: t('إعجاب', 'likes'),
    weeklyTitle: t('أفضل اللاعبين هذا الأسبوع', 'Top players this week'),
    weeklySub: t('أفضل نتيجة لكل لعبة خلال آخر 7 أيام لحسابات الأرينا المؤكدة.', 'Best score per game over the last 7 days for confirmed Arena accounts.'),
    weeklyEmpty: t('لا نتائج هذا الأسبوع بعد. العب وسجّل نتيجة لتظهر هنا.', 'No scores this week yet. Play and post one to appear here.'),
    newTitle: t('لاعبون جدد', 'New players'),
    newSub: t('أحدث الحسابات المؤكدة على الأرينا.', 'The newest confirmed Arena accounts.'),
    newEmpty: t('لا لاعبين جدد بعد.', 'No new players yet.'),
    joined: t('انضم', 'Joined'),
    pts: t('نقطة', 'pts'),
    weeklyBoard: t('لوحة الصدارة الأسبوعية', 'Weekly leaderboard'),
    allPlayers: t('كل اللاعبين', 'All players'),
    challengesTitle: t('تحديات مفتوحة', 'Open challenges'),
    challengesSub: t('لاعبون مؤكدون سجّلوا نتائجهم ويبحثون عن منافس. اقبل تحديًا والعب فورًا.', 'Confirmed players posted their scores and look for a rival. Accept one and play right away.'),
    challengesEmpty: t('لا تحديات مفتوحة الآن. أنشئ تحديك وانشره ليجدك خصم.', 'No open challenges right now. Create one and list it so a rival can find you.'),
    challengesErr: t('تعذّر تحميل التحديات المفتوحة الآن.', 'Open challenges could not load right now.'),
    createChallenge: t('أنشئ تحديًا', 'Create a challenge'),
    allChallenges: t('صفحة التحديات', 'Challenges page'),
    accept: t('اقبل التحدي', 'Accept'),
    beat: t('نتيجة تتجاوزها: ', 'Score to beat: '),
    ends: t('ينتهي ', 'Ends '),
    openLink: t('رابط مفتوح', 'Open link'),
    needAccount: t('أنشئ حسابًا مؤكدًا (13+) لتقبل التحديات المفتوحة.', 'Create a confirmed account (13+) to accept open challenges.'),
    taken: t('سبقك لاعب إلى هذا التحدي أو انتهى.', 'Another player took this challenge, or it ended.'),
    own: t('هذا تحديك أنت.', 'This is your own challenge.'),
    acceptErr: t('تعذّر قبول التحدي الآن.', 'Could not accept the challenge right now.'),
    askTitle: t('اسأل أو اقترح', 'Ask or suggest'),
    askSub: t('اقترح لعبة، أبلغ عن مشكلة، أو اسأل سؤالًا. نقرأ كل رسالة.', 'Suggest a game, report a problem, or ask a question. We read every message.'),
    kindSuggest: t('🎮 اقترح لعبة', '🎮 Suggest a game'),
    kindBug: t('🐞 أبلغ عن مشكلة', '🐞 Report a problem'),
    kindQuestion: t('❓ اسأل', '❓ Ask'),
    kindOther: t('💬 أخرى', '💬 Other'),
    kindAria: t('نوع الرسالة', 'Message kind'),
    msgLabel: t('رسالتك', 'Your message'),
    msgPh: t('اكتب هنا… (5 أحرف على الأقل، وحتى 1000 حرف)', 'Write here… (5+ characters, up to 1000)'),
    pageLabel: t('الصفحة التي كنت فيها', 'Page you were on'),
    send: t('أرسل الرسالة', 'Send message'),
    sending: t('جارٍ الإرسال…', 'Sending…'),
    askNote: t('نرد عليك هنا في الصفحة وفي إشعارات حسابك. لا تشارك كلمات المرور أو معلومات شخصية.', 'We answer here on the page and in your account notifications. Do not share passwords or personal details.'),
    errShort: t('الرسالة قصيرة جدًا — اكتب 5 أحرف على الأقل.', 'That message is too short — write at least 5 characters.'),
    errLong: t('الرسالة طويلة — الحد 1000 حرف.', 'That message is too long — 1000 characters max.'),
    errRate: t('أرسلت رسائل كثيرة اليوم. جرّب غدًا.', 'You sent many messages today. Try again tomorrow.'),
    errGeneric: t('تعذّر إرسال الرسالة. حاول مرة أخرى.', 'Could not send the message. Try again.'),
    sentTitle: t('✓ وصلتنا رسالتك', '✓ We got your message'),
    sentText: t('نجيبك هنا في الصفحة وفي إشعارات حسابك. شكرًا لأنك ساعدتنا في تحسين الأركيد.', 'We answer here on the page and in your account notifications. Thanks for helping us make the arcade better.'),
    sentAgain: t('أرسل رسالة أخرى', 'Send another message'),
    myAccount: t('حسابي', 'My account'),
    makeAccount: t('أنشئ حسابًا دائمًا لتتابع الرد', 'Create a permanent account to follow the answer')
  };

  var st = {
    comments: null, commentsErr: false,
    weekly: null, weeklyErr: false, fresh: null, freshErr: false,
    open: null, openErr: false,
    kind: 'suggest', sent: false
  };

  function starsHtml(n) {
    var h = '';
    n = Math.max(0, Math.min(5, parseInt(n, 10) || 0));
    for (var i = 1; i <= 5; i++) h += '<span class="' + (i <= n ? 'on' : '') + '">★</span>';
    return h;
  }

  function shell() {
    root.innerHTML = (S.topBar ? S.topBar('community') : '') +
      '<section class="ar-hero"><p class="ar-eyebrow"><i></i>' + esc(T.eyebrow) + '</p>' +
      '<h1 class="ar-h1">' + esc(T.h1a) + ' <span>' + esc(T.h1b) + '</span></h1>' +
      '<p class="ar-lead">' + esc(T.lead) + '</p>' +
      '<div class="ar-tags"><span>' + esc(T.tagComments) + '</span><span>' + esc(T.tagPlayers) + '</span><span>' + esc(T.tagChallenges) + '</span><span>' + esc(T.tagAsk) + '</span></div></section>' +
      '<div class="ar-tabs ar-comm-tabs" role="tablist" aria-label="' + esc(T.tabsAria) + '">' +
        '<button type="button" role="tab" data-tab="comments" aria-selected="true" class="on">' + esc(T.tabComments) + ' <b id="cc-n-comments"></b></button>' +
        '<button type="button" role="tab" data-tab="players" aria-selected="false">' + esc(T.tabPlayers) + '</button>' +
        '<button type="button" role="tab" data-tab="challenges" aria-selected="false">' + esc(T.tabChallenges) + ' <b id="cc-n-challenges"></b></button>' +
        '<button type="button" role="tab" data-tab="ask" aria-selected="false">' + esc(T.tabAsk) + '</button>' +
      '</div>' +
      '<div data-panel="comments" role="tabpanel">' +
        '<section class="ar-panel"><div class="ar-panel-head"><span class="ar-stepno">💬</span><div><h2 class="ar-h2" style="margin:0">' + esc(T.commentsTitle) + '</h2>' +
        '<p class="ar-muted" style="margin:4px 0 0">' + esc(T.commentsSub) + '</p></div></div>' +
        '<div id="cc-comments" aria-live="polite"><p class="ar-muted" style="margin:0">' + esc(T.loading) + '</p></div>' +
        '<p style="margin:14px 0 0"><a class="ar-btn" href="' + home('/play/') + '">' + esc(t('← كل الألعاب', '← All games')) + '</a> <a class="ar-btn sm" href="' + home('/play/p/') + '">' + esc(T.allPlayers) + '</a></p></section>' +
      '</div>' +
      '<div data-panel="players" role="tabpanel" hidden>' +
        '<section class="ar-panel"><div class="ar-panel-head"><span class="ar-stepno">🏆</span><div><h2 class="ar-h2" style="margin:0">' + esc(T.weeklyTitle) + '</h2>' +
        '<p class="ar-muted" style="margin:4px 0 0">' + esc(T.weeklySub) + '</p></div></div>' +
        '<div id="cc-weekly" aria-live="polite"><p class="ar-muted" style="margin:0">' + esc(T.loading) + '</p></div></section>' +
        '<section class="ar-panel"><div class="ar-panel-head"><span class="ar-stepno">✨</span><div><h2 class="ar-h2" style="margin:0">' + esc(T.newTitle) + '</h2>' +
        '<p class="ar-muted" style="margin:4px 0 0">' + esc(T.newSub) + '</p></div></div>' +
        '<div id="cc-fresh" aria-live="polite"><p class="ar-muted" style="margin:0">' + esc(T.loading) + '</p></div>' +
        '<p style="margin:14px 0 0"><a class="ar-btn" href="' + home('/play/leaderboard/') + '">' + esc(T.weeklyBoard) + '</a> <a class="ar-btn" href="' + home('/play/p/') + '">' + esc(T.allPlayers) + '</a></p></section>' +
      '</div>' +
      '<div data-panel="challenges" role="tabpanel" hidden>' +
        '<section class="ar-panel"><div class="ar-panel-head"><span class="ar-stepno">⚔</span><div><h2 class="ar-h2" style="margin:0">' + esc(T.challengesTitle) + '</h2>' +
        '<p class="ar-muted" style="margin:4px 0 0">' + esc(T.challengesSub) + '</p></div></div>' +
        '<div id="cc-open" class="ar-list" aria-live="polite"><p class="ar-muted" style="margin:0">' + esc(T.loading) + '</p></div>' +
        '<p style="margin:14px 0 0"><a class="ar-btn pri" href="' + home('/play/c/') + '">' + esc(T.createChallenge) + '</a> <a class="ar-btn" href="' + home('/play/c/') + '">' + esc(T.allChallenges) + '</a></p></section>' +
      '</div>' +
      '<div data-panel="ask" role="tabpanel" hidden>' +
        '<section class="ar-panel"><div class="ar-panel-head"><span class="ar-stepno">✉️</span><div><h2 class="ar-h2" style="margin:0">' + esc(T.askTitle) + '</h2>' +
        '<p class="ar-muted" style="margin:4px 0 0">' + esc(T.askSub) + '</p></div></div>' +
        '<div id="cc-ask"></div></section>' +
      '</div>' +
      (S.foot ? S.foot() : '');
    if (S.paintTopAuth) S.paintTopAuth();
  }

  /* --------------------------------------------------------------- tabs */
  function showTab(name) {
    if (['comments', 'players', 'challenges', 'ask'].indexOf(name) < 0) name = 'comments';
    [].forEach.call(root.querySelectorAll('.ar-comm-tabs [data-tab]'), function (b) {
      var on = b.getAttribute('data-tab') === name;
      b.classList.toggle('on', on);
      b.setAttribute('aria-selected', on ? 'true' : 'false');
    });
    [].forEach.call(root.querySelectorAll('[data-panel]'), function (p) {
      p.hidden = p.getAttribute('data-panel') !== name;
    });
  }
  function hashTab() {
    var h = (location.hash || '').replace('#', '').toLowerCase();
    if (h === 'feedback' || h === 'ask') return 'ask';
    return h;
  }

  /* ----------------------------------------------------------- comments */
  function paintComments() {
    var box = D.getElementById('cc-comments');
    if (!box) return;
    if (st.commentsErr) {
      box.innerHTML = '<div class="ar-state bad">' + esc(T.commentsErr) + ' <button type="button" class="ar-link" id="cc-rt-comments">' + esc(T.retry) + '</button></div>';
      var b = D.getElementById('cc-rt-comments');
      if (b) b.addEventListener('click', loadComments);
      return;
    }
    if (!st.comments) { box.innerHTML = '<p class="ar-muted" style="margin:0">' + esc(T.loading) + '</p>'; return; }
    if (!st.comments.length) {
      box.innerHTML = '<div class="ar-state">' + esc(T.commentsEmpty) + '</div>' +
        '<p style="margin:0"><a class="ar-btn pri" href="' + home('/play/') + '">' + esc(t('🎮 العب الآن', '🎮 Play now')) + '</a></p>';
      return;
    }
    box.innerHTML = '<div class="ar-comm-list">' + st.comments.map(function (c) {
      var a = c.author || {};
      var who = a.short_id
        ? '<a class="ar-cm-author" href="' + esc(profileUrl(a.short_id)) + '"><img class="ar-av sm" alt="" src="' + esc(S.avatarUrl(a)) + '" loading="lazy"><b>' + esc(a.display_name || T.player) + '</b>' + (a.level ? '<i class="ar-lvl">' + esc(t('مستوى', 'Lv')) + ' ' + esc(a.level) + '</i>' : '') + '</a>'
        : '<span class="ar-cm-author"><img class="ar-av sm" alt="" src="' + esc(S.avatarUrl({ display_name: T.player })) + '"><b>' + esc(T.player) + '</b></span>';
      return '<article class="ar-card ar-comm-item">' +
        '<div class="ar-comm-head">' + who +
          '<span class="ar-cm-stars">' + starsHtml(c.stars) + '</span>' +
          '<time class="ar-muted">' + esc(dateStr(c.created_at)) + '</time></div>' +
        '<p class="ar-comm-body">' + esc(c.body) + '</p>' +
        '<div class="ar-comm-foot">' +
          (c.slug ? '<a class="ar-comm-game" href="' + esc(gameUrl(c.slug)) + '">🎮 ' + esc(c.game_title || c.slug) + '</a>' : '') +
          (c.like_count ? '<span class="ar-muted">♥ ' + fmt(c.like_count) + '</span>' : '') +
        '</div></article>';
    }).join('') + '</div>';
  }
  function loadComments() {
    st.commentsErr = false; st.comments = null;
    paintComments();
    S.publicRpc('recent_comments', { p_limit: 12 }).then(function (rows) {
      st.comments = Array.isArray(rows) ? rows : [];
      var n = D.getElementById('cc-n-comments');
      if (n) n.textContent = st.comments.length ? String(st.comments.length) : '';
      paintComments();
    }).catch(function () { st.commentsErr = true; paintComments(); });
  }

  /* ------------------------------------------------------------ players */
  function paintWeekly() {
    var box = D.getElementById('cc-weekly');
    if (!box) return;
    if (st.weeklyErr) {
      box.innerHTML = '<div class="ar-state bad">' + esc(t('تعذّر تحميل لوحة الأسبوع الآن.', 'The weekly board could not load right now.')) + ' <button type="button" class="ar-link" id="cc-rt-week">' + esc(T.retry) + '</button></div>';
      var b = D.getElementById('cc-rt-week');
      if (b) b.addEventListener('click', loadPlayers);
      return;
    }
    if (!st.weekly) { box.innerHTML = '<p class="ar-muted" style="margin:0">' + esc(T.loading) + '</p>'; return; }
    if (!st.weekly.length) { box.innerHTML = '<div class="ar-state">' + esc(T.weeklyEmpty) + '</div>'; return; }
    box.innerHTML = '<div class="ar-list">' + st.weekly.map(function (p, i) {
      return '<a class="ar-item" href="' + esc(profileUrl(p.short_id)) + '">' +
        '<span class="ar-rank">' + (i + 1) + '</span>' +
        '<img class="ar-av" alt="" src="' + esc(S.avatarUrl(p)) + '" loading="lazy">' +
        '<span class="ar-nm"><b>' + esc(p.display_name || T.player) + '</b>' +
        '<small>' + (p.handle ? '@' + esc(p.handle) + ' · ' : '') + esc(t('مستوى', 'Lv')) + ' ' + esc(p.level || 1) + (p.best_title ? ' · ' + esc(p.best_title) : '') + '</small></span>' +
        '<span class="ar-val">' + fmt(p.total) + '<small>' + esc(T.pts) + '</small></span></a>';
    }).join('') + '</div>';
  }
  function paintFresh() {
    var box = D.getElementById('cc-fresh');
    if (!box) return;
    if (st.freshErr) {
      box.innerHTML = '<div class="ar-state bad">' + esc(t('تعذّر تحميل اللاعبين الجدد الآن.', 'New players could not load right now.')) + '</div>';
      return;
    }
    if (!st.fresh) { box.innerHTML = '<p class="ar-muted" style="margin:0">' + esc(T.loading) + '</p>'; return; }
    if (!st.fresh.length) { box.innerHTML = '<div class="ar-state">' + esc(T.newEmpty) + '</div>'; return; }
    box.innerHTML = '<div class="ar-comm-grid">' + st.fresh.map(function (p) {
      return '<a class="ar-card ar-comm-player" href="' + esc(profileUrl(p.short_id)) + '">' +
        '<img class="ar-av lg" alt="" src="' + esc(S.avatarUrl(p)) + '" loading="lazy">' +
        '<b>' + esc(p.display_name || T.player) + '</b>' +
        '<small>' + (p.handle ? '@' + esc(p.handle) + ' · ' : '') + esc(t('مستوى', 'Lv')) + ' ' + esc(p.level || 1) + '</small>' +
        '<small class="ar-muted">' + esc(T.joined) + ' ' + esc(dateStr(p.created_at)) + '</small></a>';
    }).join('') + '</div>';
  }
  function loadPlayers() {
    st.weeklyErr = false; st.weekly = null; st.freshErr = false; st.fresh = null;
    paintWeekly(); paintFresh();
    S.publicRpc('weekly_leaderboard', { p_days: 7, p_limit: 10 }).then(function (rows) {
      st.weekly = Array.isArray(rows) ? rows : ((rows && rows.players) || []);
      paintWeekly();
    }).catch(function () { st.weeklyErr = true; paintWeekly(); });
    S.publicRpc('new_players', { p_limit: 8 }).then(function (rows) {
      st.fresh = Array.isArray(rows) ? rows : [];
      paintFresh();
    }).catch(function () { st.freshErr = true; paintFresh(); });
  }

  /* --------------------------------------------------------- challenges */
  function playLink(round, code) {
    return round.play_path + '?c=' + encodeURIComponent(code) + '&r=' + encodeURIComponent(round.round_id) + (AR ? '&lang=ar' : '');
  }
  function paintOpen() {
    var box = D.getElementById('cc-open');
    if (!box) return;
    if (st.openErr) {
      box.innerHTML = '<div class="ar-state bad">' + esc(T.challengesErr) + ' <button type="button" class="ar-link" id="cc-rt-open">' + esc(T.retry) + '</button></div>';
      var b = D.getElementById('cc-rt-open');
      if (b) b.addEventListener('click', loadChallenges);
      return;
    }
    if (!st.open) { box.innerHTML = '<p class="ar-muted" style="margin:0">' + esc(T.loading) + '</p>'; return; }
    if (!st.open.length) {
      box.innerHTML = '<div class="ar-state">' + esc(T.challengesEmpty) + '</div>' +
        '<p style="margin:0"><a class="ar-btn pri" href="' + home('/play/c/') + '">' + esc(T.createChallenge) + '</a></p>';
      return;
    }
    box.innerHTML = st.open.map(function (o) {
      var cr = o.creator || {};
      var gs = (o.games || []).map(function (g) { return g.title; }).join(' · ');
      var meta = (o.mode === 'single' && o.score_to_beat != null ? T.beat + fmt(o.score_to_beat) + ' · ' : '') + T.ends + dateStr(o.expires_at);
      return '<div class="ar-open-row">' +
        '<img class="ar-av" alt="" src="' + esc(S.avatarUrl(cr)) + '" loading="lazy">' +
        '<div class="ar-open-info"><b><a href="' + esc(profileUrl(cr.short_id)) + '">' + esc(cr.display_name || T.player) + '</a> <small>' + (cr.handle ? '<bdi dir="ltr">@' + esc(cr.handle) + '</bdi> · ' : '') + esc(t('مستوى', 'Lv')) + ' ' + esc(cr.level || 1) + '</small></b>' +
        '<span>' + esc(gs) + '</span><small>' + esc(meta) + '</small></div>' +
        '<button type="button" class="ar-btn sm pri" data-accept="' + esc(o.code) + '">' + esc(T.accept) + '</button></div>';
    }).join('');
  }
  function onAcceptClick(e) {
    var b = e.target && e.target.closest ? e.target.closest('[data-accept]') : null;
    if (!b || !D.getElementById('cc-open') || !D.getElementById('cc-open').contains(b)) return;
    e.preventDefault();
    var me = S.me ? S.me() : null;
    if (!me || !me.profile || !me.registered) {
      S.toast(T.needAccount, true);
      if (S.openAuth) S.openAuth('register');
      return;
    }
    var code = b.getAttribute('data-accept');
    b.disabled = true;
    S.rpc('accept_open_challenge', { p_code: code }).then(function (d) {
      if (!d || !d.ok) throw { code: (d && d.error) || '' };
      location.href = playLink(d.next_round, d.code);
    }).catch(function (err) {
      b.disabled = false;
      var c = (err && err.code) || '';
      if (c === 'own') S.toast(T.own, true);
      else if (c === 'need_account') { S.toast(T.needAccount, true); if (S.openAuth) S.openAuth('register'); }
      else if (c === 'taken' || c === 'not_open' || c === 'expired' || c === 'not_ready') { S.toast(T.taken, true); loadChallenges(); }
      else S.toast(T.acceptErr, true);
    });
  }
  function loadChallenges() {
    st.openErr = false; st.open = null;
    paintOpen();
    S.readyPromise().then(function () {
      return S.rpc('list_open_challenges', { p_limit: 12 });
    }).then(function (rows) {
      st.open = Array.isArray(rows) ? rows : [];
      var n = D.getElementById('cc-n-challenges');
      if (n) n.textContent = st.open.length ? String(st.open.length) : '';
      paintOpen();
    }).catch(function () { st.openErr = true; paintOpen(); });
  }

  /* ---------------------------------------------------------------- ask */
  function paintAsk() {
    var box = D.getElementById('cc-ask');
    if (!box) return;
    if (st.sent) {
      var me = S.me ? S.me() : null;
      var p = me && me.profile;
      box.innerHTML = '<div class="ar-card ar-comm-sent"><h3>' + esc(T.sentTitle) + '</h3><p>' + esc(T.sentText) + '</p>' +
        '<div class="ar-form-row">' +
        (p && p.short_id ? '<a class="ar-btn" href="' + esc(profileUrl(p.short_id)) + '">' + esc(t('ملفي', 'My profile')) + '</a>' : '') +
        '<a class="ar-btn" href="' + home('/play/me/') + '">' + esc(T.myAccount) + '</a>' +
        '<button type="button" class="ar-btn pri" id="cc-again">' + esc(T.sentAgain) + '</button>' +
        '</div>' +
        (me && !me.registered ? '<p class="ar-muted" style="margin:10px 0 0">' + esc(t('أنت تلعب كضيف. أنشئ حسابًا دائمًا لتتابع الرد في إشعاراتك.', 'You are playing as a guest. Create a permanent account to follow the answer in your notifications.')) + ' <button type="button" class="ar-link" id="cc-reg">' + esc(T.makeAccount) + '</button></p>' : '') +
        '</div>';
      var again = D.getElementById('cc-again');
      if (again) again.addEventListener('click', function () { st.sent = false; paintAsk(); });
      var reg = D.getElementById('cc-reg');
      if (reg) reg.addEventListener('click', function () { if (S.openAuth) S.openAuth('register'); });
      return;
    }
    var kinds = [['suggest', T.kindSuggest], ['bug', T.kindBug], ['question', T.kindQuestion], ['other', T.kindOther]];
    box.innerHTML = '<form class="ar-form" id="cc-form" novalidate>' +
      '<div class="ar-seg" role="group" aria-label="' + esc(T.kindAria) + '">' +
        kinds.map(function (k) {
          return '<button type="button" data-kind="' + k[0] + '" class="' + (st.kind === k[0] ? 'on' : '') + '" aria-pressed="' + (st.kind === k[0] ? 'true' : 'false') + '">' + esc(k[1]) + '</button>';
        }).join('') +
      '</div>' +
      '<label>' + esc(T.msgLabel) + '<textarea name="message" id="cc-msg" maxlength="1000" rows="5" required placeholder="' + esc(T.msgPh) + '"></textarea></label>' +
      '<label>' + esc(T.pageLabel) + '<input type="text" name="page" id="cc-page" maxlength="160" readonly value="' + esc(location.pathname) + '"></label>' +
      '<div class="ar-form-row"><button type="submit" class="ar-btn pri" id="cc-send">' + esc(T.send) + '</button><span class="ar-form-msg" role="status"></span></div>' +
      '<p class="ar-muted" style="margin:0">' + esc(T.askNote) + '</p>' +
      '</form>';
    var form = D.getElementById('cc-form');
    form.querySelectorAll('[data-kind]').forEach(function (b) {
      b.addEventListener('click', function () {
        st.kind = b.getAttribute('data-kind');
        form.querySelectorAll('[data-kind]').forEach(function (x) {
          var on = x === b;
          x.classList.toggle('on', on);
          x.setAttribute('aria-pressed', on ? 'true' : 'false');
        });
      });
    });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var msgEl = D.getElementById('cc-msg');
      var out = form.querySelector('.ar-form-msg');
      var btn = D.getElementById('cc-send');
      var text = String(msgEl.value || '').trim();
      var setErr = function (s) { out.textContent = s; out.className = 'ar-form-msg bad'; };
      if (text.length < 5) { setErr(T.errShort); msgEl.focus(); return; }
      if (text.length > 1000) { setErr(T.errLong); return; }
      out.textContent = ''; out.className = 'ar-form-msg';
      btn.disabled = true; btn.textContent = T.sending;
      S.readyPromise().then(function () {
        return S.rpc('submit_feedback', { p_kind: st.kind, p_message: text, p_page: String(D.getElementById('cc-page').value || '') });
      }).then(function (d) {
        if (d && d.ok === false) throw { code: d.error || '' };
        st.sent = true;
        paintAsk();
      }).catch(function (err) {
        btn.disabled = false; btn.textContent = T.send;
        var c = (err && (err.code || err.message)) || '';
        setErr(c === 'short' ? T.errShort : c === 'long' ? T.errLong : c === 'rate_day' ? T.errRate : T.errGeneric);
      });
    });
  }

  /* --------------------------------------------------------------- boot */
  function init() {
    shell();
    paintAsk();
    showTab(hashTab());
    root.addEventListener('click', onAcceptClick);
    [].forEach.call(root.querySelectorAll('.ar-comm-tabs [data-tab]'), function (b) {
      b.addEventListener('click', function () {
        var name = b.getAttribute('data-tab');
        showTab(name);
        try { history.replaceState(null, '', name === 'comments' ? location.pathname + location.search : '#' + name); } catch (e) {}
      });
    });
    W.addEventListener('hashchange', function () { showTab(hashTab()); });
    D.addEventListener('mdn:auth', function () {
      if (S.paintTopAuth) S.paintTopAuth();
      if (st.sent) paintAsk();
      if (st.openErr) loadChallenges();
    });
    S.readyPromise().then(function () {
      loadComments();
      loadPlayers();
      loadChallenges();
    }).catch(function () {
      st.commentsErr = true; st.openErr = true; st.weeklyErr = true; st.freshErr = true;
      paintComments(); paintWeekly(); paintFresh(); paintOpen();
    });
  }

  if (!S || !S.enabled) {
    root.innerHTML = '<h1 class="ar-h1">' + esc(T.h1a) + '</h1><p class="ar-lead">' + esc(T.lead) + '</p>' +
      '<p><a class="ar-btn" href="' + home('/play/') + '">' + esc(t('← كل الألعاب', '← All games')) + '</a></p>';
    return;
  }
  init();
})();
