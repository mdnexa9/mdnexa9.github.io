/* MD Nexa Arena — simple comment moderation (/play/mod/ and /ar/play/mod/).
 * Only accounts listed in the private moderators table can use it. The page
 * lists pending / hidden / visible comments and lets a moderator approve,
 * hide or reject (soft-delete) them through two server-side RPCs.
 */
(function () {
  'use strict';
  var W = window, D = document;
  var S = W.MDNSocial;
  var root = D.getElementById('mod-view');
  if (!root) return;
  var AR = (D.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0;
  function t(ar, en) { return AR ? ar : en; }
  function esc(v) { return S && S.esc ? S.esc(v) : String(v == null ? '' : v); }
  function fmt(n) { return Number(n || 0).toLocaleString('en-US'); }

  var T = {
    title: t('الإشراف على التعليقات', 'Comment moderation'),
    lead: t('التعليقات الجديدة من الحسابات الجديدة أو التي فيها كلمات مبلّغ عنها تنتظر هنا. وافق لنشرها، أخفِها لتختفي مؤقتًا، أو ارفضها لحذفها نهائيًا.', 'Comments from new accounts or with flagged words wait here. Approve to publish, hide to take down, or reject to remove them for good.'),
    loading: t('جارٍ تحميل القائمة…', 'Loading the queue…'),
    retry: t('إعادة المحاولة', 'Try again'),
    loadErr: t('تعذّر تحميل القائمة الآن.', 'The queue could not load right now.'),
    deniedTitle: t('هذه الصفحة للمشرفين فقط', 'Moderators only'),
    deniedText: t('سجّل الدخول بحساب مصرّح له من لوحة الإعدادات. إن كنت لاعبًا، يمكنك الإبلاغ عن أي تعليق مخالف من صفحة اللعبة.', 'Sign in with an account listed by the site owner. If you are a player, you can report a bad comment from the game page.'),
    back: t('← كل الألعاب', '← All games'),
    tabPending: t('قيد المراجعة', 'Pending'), tabHidden: t('مخفية', 'Hidden'), tabVisible: t('منشورة', 'Visible'),
    approve: t('موافقة', 'Approve'), hide: t('إخفاء', 'Hide'), reject: t('رفض', 'Reject'),
    confirmReject: t('رفض هذا التعليق وحذفه؟', 'Reject and remove this comment?'),
    confirmHide: t('إخفاء هذا التعليق عن الزوار؟', 'Hide this comment from visitors?'),
    okApprove: t('نُشر التعليق ✓', 'Comment published ✓'),
    okHide: t('أُخفي التعليق.', 'Comment hidden.'),
    okReject: t('رُفض التعليق.', 'Comment rejected.'),
    fail: t('تعذّر تنفيذ الإجراء. حاول مرة أخرى.', 'That action failed. Try again.'),
    empty: t('لا تعليقات في هذه القائمة.', 'No comments in this list.'),
    statusPill: { pending: t('قيد المراجعة', 'Pending'), visible: t('منشورة', 'Visible'), hidden: t('مخفية', 'Hidden'), deleted: t('مرفوضة', 'Rejected') },
    reply: t('رد على تعليق', 'Reply'),
    reports: t('بلاغات', 'reports'),
    author: t('لاعب', 'Player')
  };

  function topBar() {
    if (S && S.topBar) return S.topBar('mod');
    return '<div class="ar-top"><a class="ar-brand" href="/"><i></i>MD Nexa</a><nav>' +
      '<a href="' + (AR ? '/ar/play/' : '/play/') + '">' + esc(t('الألعاب', 'Games')) + '</a>' +
      '<a href="' + (AR ? '/ar/play/leaderboard/' : '/play/leaderboard/') + '">' + esc(t('الصدارة', 'Leaderboard')) + '</a>' +
      '<a href="' + (AR ? '/ar/play/me/' : '/play/me/') + '">' + esc(t('حسابي', 'My account')) + '</a></nav></div>';
  }
  function soon() {
    root.innerHTML = topBar() + '<h1 class="ar-h1">' + esc(T.title) + ' <span>' + esc(t('قريبًا', 'coming soon')) + '</span></h1>' +
      '<p class="ar-lead">' + esc(t('أداة الإشراف تفتح مع منصة اللاعبين.', 'Moderation opens with the player platform.')) + '</p>';
  }
  if (!S || !S.enabled) { soon(); return; }

  var st = { status: 'pending', data: null, busy: false };

  function render() {
    var d = st.data || { comments: [], counts: {} };
    var c = d.counts || {};
    var tabs = [['pending', T.tabPending], ['hidden', T.tabHidden], ['visible', T.tabVisible]].map(function (x) {
      return '<button type="button" data-status="' + x[0] + '" aria-pressed="' + (st.status === x[0] ? 'true' : 'false') + '" class="' + (st.status === x[0] ? 'on' : '') + '">' +
        esc(x[1]) + ' <b>' + fmt(c[x[0]] || 0) + '</b></button>';
    }).join('');
    var items = (d.comments || []).map(function (x) {
      var who = x.author
        ? '<a href="' + esc(S.profileUrl(x.author.short_id)) + '"><b>' + esc(x.author.display_name) + '</b> <bdi dir="ltr">@' + esc(x.author.handle) + '</bdi></a>'
        : '<b>' + esc(x.legacy_name || T.author) + '</b>';
      var acts = '';
      if (x.status === 'pending' || x.status === 'hidden') acts += '<button type="button" class="ar-btn pri sm" data-act="approve" data-id="' + x.id + '">' + esc(T.approve) + '</button>';
      if (x.status === 'visible' || x.status === 'pending') acts += '<button type="button" class="ar-btn sm" data-act="hide" data-id="' + x.id + '">' + esc(T.hide) + '</button>';
      if (x.status !== 'deleted') acts += '<button type="button" class="ar-btn danger sm" data-act="reject" data-id="' + x.id + '">' + esc(T.reject) + '</button>';
      return '<article class="ar-mod-item">' +
        '<div class="ar-mod-head"><span class="ar-cm-author">' + who + '</span>' +
        '<a href="/play/' + encodeURIComponent(x.slug) + '/">' + esc(x.game_title || x.slug) + '</a>' +
        '<span class="ar-cm-stars"><span class="on">★</span> ' + esc(x.stars) + '/5</span>' +
        '<i class="ar-pend">' + esc(T.statusPill[x.status] || x.status) + '</i>' +
        (x.parent_id ? '<i class="ar-muted">' + esc(T.reply) + '</i>' : '') +
        (x.reports ? '<i class="ar-pend">' + esc(fmt(x.reports) + ' ' + T.reports) + '</i>' : '') +
        '<time>' + esc(S.dateStr(x.created_at)) + '</time></div>' +
        '<p class="ar-mod-body">' + esc(x.body) + '</p>' +
        (acts ? '<div class="ar-mod-acts">' + acts + '</div>' : '') +
        '</article>';
    }).join('');
    root.innerHTML = topBar() +
      '<p class="ar-eyebrow">MODERATION</p>' +
      '<h1 class="ar-h1">' + esc(T.title) + '</h1>' +
      '<p class="ar-lead">' + esc(T.lead) + '</p>' +
      '<div class="ar-tabs" role="group">' + tabs + '</div>' +
      (items ? items : '<div class="ar-state">' + esc(T.empty) + '</div>') +
      '<p><a class="ar-btn" href="' + (AR ? '/ar/play/' : '/play/') + '">' + esc(T.back) + '</a></p>' + S.foot();

    root.querySelectorAll('[data-status]').forEach(function (b) {
      b.addEventListener('click', function () {
        st.status = b.getAttribute('data-status');
        load();
      });
    });
    root.querySelectorAll('[data-act]').forEach(function (b) {
      b.addEventListener('click', function () { act(b); });
    });
  }

  function act(btn) {
    if (st.busy) return;
    var action = btn.getAttribute('data-act');
    var id = +btn.getAttribute('data-id');
    if (action === 'reject' && !W.confirm(T.confirmReject)) return;
    if (action === 'hide' && !W.confirm(T.confirmHide)) return;
    st.busy = true;
    btn.disabled = true;
    S.rpc('moderate_comment', { p_comment: id, p_action: action }).then(function () {
      S.toast(action === 'approve' ? T.okApprove : action === 'hide' ? T.okHide : T.okReject);
      st.busy = false;
      load();
    }).catch(function () {
      btn.disabled = false;
      st.busy = false;
      S.toast(T.fail, true);
    });
  }

  function load() {
    root.innerHTML = topBar() + '<div class="ar-state">' + esc(T.loading) + '</div>';
    S.readyPromise().then(function () {
      return S.rpc('moderation_queue', { p_status: st.status, p_limit: 50 });
    }).then(function (d) {
      st.data = d || { comments: [] };
      render();
    }).catch(function (e) {
      if (e && e.code === 'not_moderator') {
        root.innerHTML = topBar() + '<p class="ar-eyebrow">MODERATION</p><h1 class="ar-h1">' + esc(T.deniedTitle) + '</h1>' +
          '<div class="ar-state bad">' + esc(T.deniedText) + '</div>' +
          '<p><a class="ar-btn" href="' + (AR ? '/ar/play/' : '/play/') + '">' + esc(T.back) + '</a></p>';
        return;
      }
      root.innerHTML = topBar() + '<div class="ar-state bad">' + esc(T.loadErr) + ' <button type="button" class="ar-link" id="mod-retry">' + esc(T.retry) + '</button></div>';
      var r = D.getElementById('mod-retry');
      if (r) r.addEventListener('click', load);
    });
  }
  /* keep the header account chip after every re-render */
  if (W.MutationObserver && S.paintTopAuth) {
    new W.MutationObserver(function () {
      var box = root.querySelector('[data-ar-top-auth]');
      if (box && !box.firstChild) S.paintTopAuth();
    }).observe(root, { childList: true });
  }
  load();
})();
