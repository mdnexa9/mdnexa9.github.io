/* MD Nexa Arena — moderation (/play/mod/ and /ar/play/mod/).
 * Only accounts listed in the private moderators table can use it.
 * Three queues:
 *   Comments — pending / hidden / visible comments (approve, hide, reject).
 *   Feedback — messages from the community form (new / read / done).
 *   Room chat — reported / recent / deleted messages from game rooms
 *               (delete removes a message from the room, restore puts it back).
 * Every action goes through a server-side RPC.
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
  function home(p) { return (AR ? '/ar' : '') + p; }

  var T = {
    title: t('لوحة الإشراف', 'Moderation'),
    lead: t('التعليقات الجديدة من الحسابات الجديدة أو التي فيها كلمات مبلّغ عنها تنتظر هنا. وافق لنشرها، أخفِها لتختفي مؤقتًا، أو ارفضها لحذفها نهائيًا.', 'Comments from new accounts or with flagged words wait here. Approve to publish, hide to take down, or reject to remove them for good.'),
    loading: t('جارٍ تحميل القائمة…', 'Loading the queue…'),
    retry: t('إعادة المحاولة', 'Try again'),
    loadErr: t('تعذّر تحميل القائمة الآن.', 'The queue could not load right now.'),
    deniedTitle: t('هذه الصفحة للمشرفين فقط', 'Moderators only'),
    deniedText: t('سجّل الدخول بحساب مصرّح له من لوحة الإعدادات. إن كنت لاعبًا، يمكنك الإبلاغ عن أي تعليق مخالف من صفحة اللعبة.', 'Sign in with an account listed by the site owner. If you are a player, you can report a bad comment from the game page.'),
    back: t('← كل الألعاب', '← All games'),
    modeComments: t('التعليقات', 'Comments'), modeFeedback: t('رسائل اللاعبين', 'Player messages'), modeChat: t('دردشة الغرف', 'Room chat'),
    chatLead: t('رسائل دردشة غرف Futtobe وNet Shooter. احذف الرسالة المخالفة فتختفي من الغرفة، أو استعدها.', 'Messages from the Futtobe and Net Shooter room chat. Delete a bad message to remove it from the room, or restore it.'),
    chatReported: t('المبلّغ عنها', 'Reported'), chatRecent: t('الأحدث', 'Recent'), chatDeleted: t('المحذوفة', 'Deleted'),
    emptyChat: t('لا رسائل في هذه القائمة.', 'No messages in this list.'),
    chatDel: t('حذف', 'Delete'), chatRestore: t('استعادة', 'Restore'),
    confirmChatDel: t('حذف هذه الرسالة من الغرفة؟', 'Delete this message from the room?'),
    okChatDel: t('حُذفت الرسالة ✓', 'Message deleted ✓'), okChatRestore: t('أُعيدت الرسالة ✓', 'Message restored ✓'),
    roomLabel: t('الغرفة', 'Room'), roomGame: { futtobe: 'Futtobe', 'net-shooter': 'Net Shooter' },
    modeAria: t('نوع قائمة الإشراف', 'Moderation queue'),
    tabPending: t('قيد المراجعة', 'Pending'), tabHidden: t('مخفية', 'Hidden'), tabVisible: t('منشورة', 'Visible'),
    fbNew: t('جديدة', 'New'), fbRead: t('مقروءة', 'Read'), fbDone: t('منجزة', 'Done'),
    approve: t('موافقة', 'Approve'), hide: t('إخفاء', 'Hide'), reject: t('رفض', 'Reject'),
    confirmReject: t('رفض هذا التعليق وحذفه؟', 'Reject and remove this comment?'),
    confirmHide: t('إخفاء هذا التعليق عن الزوار؟', 'Hide this comment from visitors?'),
    okApprove: t('نُشر التعليق ✓', 'Comment published ✓'),
    okHide: t('أُخفي التعليق.', 'Comment hidden.'),
    okReject: t('رُفض التعليق.', 'Comment rejected.'),
    okFb: t('حُدّثت حالة الرسالة ✓', 'Message status updated ✓'),
    fail: t('تعذّر تنفيذ الإجراء. حاول مرة أخرى.', 'That action failed. Try again.'),
    empty: t('لا تعليقات في هذه القائمة.', 'No comments in this list.'),
    emptyFb: t('لا رسائل في هذه القائمة.', 'No messages in this list.'),
    statusPill: { pending: t('قيد المراجعة', 'Pending'), visible: t('منشورة', 'Visible'), hidden: t('مخفية', 'Hidden'), deleted: t('مرفوضة', 'Rejected') },
    reply: t('رد على تعليق', 'Reply'),
    reports: t('بلاغات', 'reports'),
    author: t('لاعب', 'Player'),
    kind: { suggest: t('اقتراح لعبة', 'Game suggestion'), bug: t('مشكلة', 'Problem'), question: t('سؤال', 'Question'), other: t('أخرى', 'Other') },
    markRead: t('تعليم كمقروء', 'Mark read'), markDone: t('منجز', 'Done'), markNew: t('إعادة كجديدة', 'Mark new'),
    pageWas: t('من صفحة: ', 'From page: '),
    fbLead: t('رسائل اللاعبين من نموذج «اسأل أو اقترح» في صفحة المجتمع.', 'Player messages from the “Ask or suggest” form on the community page.')
  };

  function topBar() {
    if (S && S.topBar) return S.topBar('mod');
    return '<div class="ar-top"><a class="ar-brand" href="/"><i></i>MD Nexa</a><nav>' +
      '<a href="' + home('/play/') + '">' + esc(t('الألعاب', 'Games')) + '</a>' +
      '<a href="' + home('/play/leaderboard/') + '">' + esc(t('الصدارة', 'Leaderboard')) + '</a>' +
      '<a href="' + home('/play/me/') + '">' + esc(t('حسابي', 'My account')) + '</a></nav></div>';
  }
  function soon() {
    root.innerHTML = topBar() + '<h1 class="ar-h1">' + esc(T.title) + ' <span>' + esc(t('قريبًا', 'coming soon')) + '</span></h1>' +
      '<p class="ar-lead">' + esc(t('أداة الإشراف تفتح مع منصة اللاعبين.', 'Moderation opens with the player platform.')) + '</p>';
  }
  if (!S || !S.enabled) { soon(); return; }

  var st = { mode: 'comments', status: 'pending', data: null, fbStatus: 'new', fb: null, fbNew: 0, chat: null, chatFilter: 'reported', chatNew: 0, busy: false };

  function modeSwitch() {
    return '<div class="ar-seg" role="group" aria-label="' + esc(T.modeAria) + '" style="margin-bottom:12px">' +
      '<button type="button" data-mode="comments" class="' + (st.mode === 'comments' ? 'on' : '') + '" aria-pressed="' + (st.mode === 'comments') + '">' + esc(T.modeComments) + '</button>' +
      '<button type="button" data-mode="feedback" class="' + (st.mode === 'feedback' ? 'on' : '') + '" aria-pressed="' + (st.mode === 'feedback') + '">' + esc(T.modeFeedback) + (st.fbNew ? ' <b>' + fmt(st.fbNew) + '</b>' : '') + '</button>' +
      '<button type="button" data-mode="chat" class="' + (st.mode === 'chat' ? 'on' : '') + '" aria-pressed="' + (st.mode === 'chat') + '">' + esc(T.modeChat) + (st.chatNew ? ' <b>' + fmt(st.chatNew) + '</b>' : '') + '</button>' +
      '</div>';
  }
  function roomShort(r) {
    r = String(r || '');
    return r.length > 16 ? r.slice(0, 8) + '…' : r;
  }
  function chatHtml() {
    var d = st.chat || { items: [], counts: {} };
    var c = d.counts || {};
    var tabs = [['reported', T.chatReported], ['recent', T.chatRecent], ['deleted', T.chatDeleted]].map(function (x) {
      return '<button type="button" data-chat-filter="' + x[0] + '" aria-pressed="' + (st.chatFilter === x[0] ? 'true' : 'false') + '" class="' + (st.chatFilter === x[0] ? 'on' : '') + '">' +
        esc(x[1]) + (c[x[0]] != null ? ' <b>' + fmt(c[x[0]]) + '</b>' : '') + '</button>';
    }).join('');
    var items = (d.items || []).map(function (x) {
      var acts = x.deleted_at
        ? '<button type="button" class="ar-btn pri sm" data-chat-act="restore" data-id="' + x.id + '">' + esc(T.chatRestore) + '</button>'
        : '<button type="button" class="ar-btn danger sm" data-chat-act="delete" data-id="' + x.id + '">' + esc(T.chatDel) + '</button>';
      return '<article class="ar-mod-item">' +
        '<div class="ar-mod-head"><i class="ar-chip">' + esc(T.roomGame[x.game] || x.game) + '</i>' +
        '<b>' + esc(x.nickname || T.author) + '</b>' +
        '<span class="ar-muted">' + esc(T.roomLabel) + ' <bdi dir="ltr" title="' + esc(x.room) + '">' + esc(roomShort(x.room)) + '</bdi></span>' +
        (x.reports ? '<i class="ar-pend">' + esc(fmt(x.reports) + ' ' + T.reports) + '</i>' : '') +
        (x.deleted_at ? '<i class="ar-pend">' + esc(T.chatDeleted) + '</i>' : '') +
        '<time>' + esc(S.dateStr(x.created_at)) + '</time></div>' +
        '<p class="ar-mod-body">' + esc(x.body) + '</p>' +
        '<div class="ar-mod-acts">' + acts + '</div>' +
        '</article>';
    }).join('');
    return '<p class="ar-muted" style="margin-top:-4px">' + esc(T.chatLead) + '</p>' +
      '<div class="ar-tabs" role="group">' + tabs + '</div>' +
      (items || '<div class="ar-state">' + esc(T.emptyChat) + '</div>');
  }
  function feedbackHtml() {
    var d = st.fb || { items: [], counts: {} };
    var c = d.counts || {};
    var tabs = [['new', T.fbNew], ['read', T.fbRead], ['done', T.fbDone]].map(function (x) {
      return '<button type="button" data-fb-status="' + x[0] + '" aria-pressed="' + (st.fbStatus === x[0] ? 'true' : 'false') + '" class="' + (st.fbStatus === x[0] ? 'on' : '') + '">' +
        esc(x[1]) + ' <b>' + fmt(c[x[0]] || 0) + '</b></button>';
    }).join('');
    var items = (d.items || []).map(function (x) {
      var who = x.author
        ? '<a href="' + esc(S.profileUrl(x.author.short_id)) + '"><b>' + esc(x.author.display_name) + '</b> <bdi dir="ltr">@' + esc(x.author.handle) + '</bdi></a>'
        : '<b>' + esc(T.author) + '</b>';
      var acts = '';
      if (x.status !== 'read') acts += '<button type="button" class="ar-btn sm" data-fb-act="read" data-id="' + x.id + '">' + esc(T.markRead) + '</button>';
      if (x.status !== 'done') acts += '<button type="button" class="ar-btn pri sm" data-fb-act="done" data-id="' + x.id + '">' + esc(T.markDone) + '</button>';
      if (x.status !== 'new') acts += '<button type="button" class="ar-btn sm" data-fb-act="new" data-id="' + x.id + '">' + esc(T.markNew) + '</button>';
      var page = x.page && /^\//.test(x.page) ? ' <a href="' + esc(x.page) + '">' + esc(x.page) + '</a>' : '';
      return '<article class="ar-mod-item">' +
        '<div class="ar-mod-head"><span class="ar-cm-author">' + who + '</span>' +
        '<i class="ar-chip">' + esc(T.kind[x.kind] || x.kind) + '</i>' +
        '<i class="ar-pend">' + esc(x.status === 'new' ? T.fbNew : x.status === 'read' ? T.fbRead : T.fbDone) + '</i>' +
        '<time>' + esc(S.dateStr(x.created_at)) + '</time></div>' +
        '<p class="ar-mod-body">' + esc(x.message) + '</p>' +
        '<div class="ar-mod-head">' + (page ? '<span class="ar-muted">' + esc(T.pageWas) + page + '</span>' : '') + '</div>' +
        (acts ? '<div class="ar-mod-acts">' + acts + '</div>' : '') +
        '</article>';
    }).join('');
    return '<p class="ar-muted" style="margin-top:-4px">' + esc(T.fbLead) + '</p>' +
      '<div class="ar-tabs" role="group">' + tabs + '</div>' +
      (items || '<div class="ar-state">' + esc(T.emptyFb) + '</div>');
  }
  function commentsHtml() {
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
        '<a href="' + home('/play/' + encodeURIComponent(x.slug) + '/') + '">' + esc(x.game_title || x.slug) + '</a>' +
        '<span class="ar-cm-stars"><span class="on">★</span> ' + esc(x.stars) + '/5</span>' +
        '<i class="ar-pend">' + esc(T.statusPill[x.status] || x.status) + '</i>' +
        (x.parent_id ? '<i class="ar-muted">' + esc(T.reply) + '</i>' : '') +
        (x.reports ? '<i class="ar-pend">' + esc(fmt(x.reports) + ' ' + T.reports) + '</i>' : '') +
        '<time>' + esc(S.dateStr(x.created_at)) + '</time></div>' +
        '<p class="ar-mod-body">' + esc(x.body) + '</p>' +
        (acts ? '<div class="ar-mod-acts">' + acts + '</div>' : '') +
        '</article>';
    }).join('');
    return '<div class="ar-tabs" role="group">' + tabs + '</div>' +
      (items || '<div class="ar-state">' + esc(T.empty) + '</div>');
  }
  function render() {
    root.innerHTML = topBar() +
      '<p class="ar-eyebrow">MODERATION</p>' +
      '<h1 class="ar-h1">' + esc(T.title) + '</h1>' +
      '<p class="ar-lead">' + esc(T.lead) + '</p>' +
      modeSwitch() +
      (st.mode === 'comments' ? commentsHtml() : st.mode === 'feedback' ? feedbackHtml() : chatHtml()) +
      '<p><a class="ar-btn" href="' + home('/play/') + '">' + esc(T.back) + '</a></p>' + S.foot();
    if (S.paintTopAuth) S.paintTopAuth();

    root.querySelectorAll('[data-mode]').forEach(function (b) {
      b.addEventListener('click', function () {
        var m = b.getAttribute('data-mode');
        if (m === st.mode) return;
        st.mode = m;
        if ((m === 'feedback' && !st.fb) || (m === 'chat' && !st.chat)) load();
        else render();
      });
    });
    root.querySelectorAll('[data-status]').forEach(function (b) {
      b.addEventListener('click', function () {
        st.status = b.getAttribute('data-status');
        load();
      });
    });
    root.querySelectorAll('[data-fb-status]').forEach(function (b) {
      b.addEventListener('click', function () {
        st.fbStatus = b.getAttribute('data-fb-status');
        load();
      });
    });
    root.querySelectorAll('[data-act]').forEach(function (b) {
      b.addEventListener('click', function () { act(b); });
    });
    root.querySelectorAll('[data-fb-act]').forEach(function (b) {
      b.addEventListener('click', function () { fbAct(b); });
    });
    root.querySelectorAll('[data-chat-filter]').forEach(function (b) {
      b.addEventListener('click', function () {
        st.chatFilter = b.getAttribute('data-chat-filter');
        load();
      });
    });
    root.querySelectorAll('[data-chat-act]').forEach(function (b) {
      b.addEventListener('click', function () { chatAct(b); });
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
  function fbAct(btn) {
    if (st.busy) return;
    var action = btn.getAttribute('data-fb-act');
    var id = +btn.getAttribute('data-id');
    st.busy = true;
    btn.disabled = true;
    S.rpc('moderate_feedback', { p_id: id, p_status: action }).then(function (d) {
      if (d && d.ok === false) throw { code: d.error || '' };
      S.toast(T.okFb);
      st.busy = false;
      load();
    }).catch(function () {
      btn.disabled = false;
      st.busy = false;
      S.toast(T.fail, true);
    });
  }

  function chatAct(btn) {
    if (st.busy) return;
    var action = btn.getAttribute('data-chat-act');
    var id = +btn.getAttribute('data-id');
    if (action === 'delete' && !W.confirm(T.confirmChatDel)) return;
    st.busy = true;
    btn.disabled = true;
    S.rpc('moderate_room_chat', { p_id: id, p_action: action }).then(function (d) {
      if (d && d.ok === false) throw { code: d.error || '' };
      S.toast(action === 'delete' ? T.okChatDel : T.okChatRestore);
      st.busy = false;
      load();
    }).catch(function () {
      btn.disabled = false;
      st.busy = false;
      S.toast(T.fail, true);
    });
  }

  function denied() {
    root.innerHTML = topBar() + '<p class="ar-eyebrow">MODERATION</p><h1 class="ar-h1">' + esc(T.deniedTitle) + '</h1>' +
      '<div class="ar-state bad">' + esc(T.deniedText) + '</div>' +
      '<p><a class="ar-btn" href="' + home('/play/') + '">' + esc(T.back) + '</a></p>';
  }
  function load() {
    root.innerHTML = topBar() + '<div class="ar-state">' + esc(T.loading) + '</div>';
    S.readyPromise().then(function () {
      if (st.mode === 'chat') {
        return S.rpc('moderation_room_chat', { p_filter: st.chatFilter, p_limit: 50 }).then(function (d) {
          if (!d || d.ok === false) throw { code: (d && d.error) || '' };
          st.chat = d;
          st.chatNew = (d.counts && d.counts.reported) || 0;
        });
      }
      if (st.mode === 'feedback') {
        return S.rpc('moderation_feedback', { p_status: st.fbStatus, p_limit: 50 }).then(function (d) {
          if (!d || d.ok === false) throw { code: (d && d.error) || '' };
          st.fb = d;
          st.fbNew = (d.counts && d.counts.new) || 0;
        });
      }
      return S.rpc('moderation_queue', { p_status: st.status, p_limit: 50 }).then(function (d) {
        st.data = d || { comments: [] };
      });
    }).then(function () {
      render();
      if (st.mode === 'comments') {
        S.rpc('moderation_feedback', { p_status: 'new', p_limit: 1 }).then(function (d) {
          if (!d || d.ok === false) return;
          var n = (d.counts && d.counts.new) || 0;
          if (n !== st.fbNew) { st.fbNew = n; var sw = root.querySelector('[data-mode="feedback"]'); if (sw) sw.innerHTML = esc(T.modeFeedback) + (n ? ' <b>' + fmt(n) + '</b>' : ''); }
        }).catch(function () {});
        S.rpc('moderation_room_chat', { p_filter: 'reported', p_limit: 1 }).then(function (d) {
          if (!d || d.ok === false) return;
          var n = (d.counts && d.counts.reported) || 0;
          if (n !== st.chatNew) { st.chatNew = n; var cw = root.querySelector('[data-mode="chat"]'); if (cw) cw.innerHTML = esc(T.modeChat) + (n ? ' <b>' + fmt(n) + '</b>' : ''); }
        }).catch(function () {});
      }
    }).catch(function (e) {
      if (e && e.code === 'not_moderator') { denied(); return; }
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
