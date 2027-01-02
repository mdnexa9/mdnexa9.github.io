/* MD Nexa Arena — account comments on every game page.
 *
 * Takes over the old [data-reviews] boxes when the social layer is enabled:
 * reading is open to all; writing, liking, replying and reporting need a
 * permanent account (email added, 13+). New accounts wait for review first.
 * The old /play/reviews.js stays in place as a fallback when disabled.
 */
(function () {
  'use strict';
  var W = window, D = document;
  var S = W.MDNSocial;
  var on = !!(S && S.enabled);
  W.MDNComments = { takeover: on, enabled: on };
  if (!on) return;
  var AR = S.ar, t = S.t, esc = S.esc, fmt = S.fmt, dateStr = S.dateStr;

  var T = {
    intro: t('رأي اللاعبين في هذه اللعبة. القراءة للجميع، والكتابة والإعجاب لأصحاب الحسابات الدائمة.',
             'What players think of this game. Everyone can read; comments and likes need a permanent account.'),
    empty: t('لا تعليقات بعد — كن أول من يكتب رأيه.', 'No comments yet — be the first to write one.'),
    top: t('الأفضل', 'Top'), fresh: t('الأحدث', 'Newest'),
    reply: t('رد', 'Reply'), report: t('إبلاغ', 'Report'), del: t('حذف', 'Delete'),
    like: t('أعجبني', 'Helpful'), liked: t('أعجبك', 'Liked'),
    pending: t('قيد المراجعة', 'In review'),
    deleted: t('حُذف هذا التعليق', 'This comment was deleted'),
    player: t('لاعب', 'Player'),
    yourStars: t('تقييمك', 'Your rating'), yourText: t('تعليقك', 'Your comment'),
    ph: t('اكتب رأيك في اللعبة… (4 أحرف على الأقل، بلا روابط)', 'Write what you think of the game… (4+ characters, no links)'),
    post: t('انشر التعليق', 'Post comment'), posting: t('جارٍ النشر…', 'Posting…'),
    replyTo: t('الرد على {name}', 'Replying to {name}'), cancelReply: t('إلغاء الرد', 'Cancel reply'),
    gateTitle: t('سجّل لتعلّق', 'Sign in to comment'),
    gateText: t('التعليق والإعجاب من الحسابات الدائمة فقط (13 عامًا أو أكثر). أنشئ حسابًا في نصف دقيقة — اسمك وصورتك يظهران بجانب رأيك، ورابط ملفك العام يصبح جاهزًا.',
                'Commenting and liking are for permanent accounts only (13+). Create one in half a minute — your name and picture sit beside your view, and your public profile link is ready.'),
    gateBtn: t('أنشئ حسابًا دائمًا', 'Create a permanent account'),
    gateLogin: t('لدي حساب — تسجيل الدخول', 'I have an account — sign in'),
    sentPending: t('شكرًا — تعليقك قيد المراجعة وسيظهر بعد الموافقة.', 'Thanks — your comment is in review and will appear once approved.'),
    sentVisible: t('نُشر تعليقك ✓', 'Your comment is posted ✓'),
    sortAria: t('ترتيب التعليقات', 'Sort comments'),
    loadErr: t('تعذّر تحميل التعليقات الآن.', 'Comments could not load right now.'),
    retry: t('إعادة المحاولة', 'Try again'),
    confirmDel: t('حذف تعليقك؟', 'Delete your comment?'),
    confirmRep: t('إبلاغ عن هذا التعليق للإدارة؟', 'Report this comment to the moderators?'),
    reported: t('شكرًا — أُرسل البلاغ.', 'Thanks — the report was sent.')
  };
  function errMsg(code) {
    var map = {
      need_account: T.gateText,
      no_links: t('بلا روابط من فضلك.', 'No links, please.'),
      body_length: t('التعليق من 4 إلى 600 حرف.', 'A comment is 4–600 characters.'),
      stars: t('اختر من 1 إلى 5 نجوم.', 'Pick 1 to 5 stars.'),
      rate_slow: t('انتظر 20 ثانية بين تعليق وآخر.', 'Wait 20 seconds between comments.'),
      rate_day: t('وصلت حد التعليقات اليومي.', 'You reached the daily comment limit.'),
      parent: t('التعليق الأصلي لم يعد متاحًا.', 'The original comment is no longer available.'),
      parent_depth: t('الرد بمستوى واحد فقط.', 'Replies are one level deep.'),
      not_found: t('لم يعد هذا التعليق متاحًا.', 'That comment is no longer available.'),
      not_owner: t('يمكنك حذف تعليقك فقط.', 'You can delete only your own comment.'),
      own: t('لا تُبلغ عن تعليقك.', 'You cannot report your own comment.')
    };
    return map[code] || t('تعذّر إتمام الطلب. حاول مرة أخرى.', 'Could not finish. Try again.');
  }
  function starsHtml(n) {
    var h = '';
    for (var i = 1; i <= 5; i++) h += '<span class="' + (i <= n ? 'on' : '') + '">★</span>';
    return h;
  }
  function authorHtml(c) {
    if (c.status === 'deleted') return '';
    if (c.author) {
      return '<a class="ar-cm-author" href="' + esc(S.profileUrl(c.author.short_id)) + '">' +
        '<img class="ar-av sm" alt="" src="' + esc(S.avatarUrl(c.author)) + '" loading="lazy">' +
        '<b>' + esc(c.author.display_name) + '</b>' +
        '<i class="ar-lvl">' + esc(t('مستوى', 'Lv')) + ' ' + esc(c.author.level) + '</i></a>';
    }
    return '<span class="ar-cm-author"><img class="ar-av sm" alt="" src="' + esc(S.avatarUrl({ display_name: c.legacy_name || T.player })) + '">' +
      '<b>' + esc(c.legacy_name || T.player) + '</b></span>';
  }
  function itemHtml(c, st, isReply) {
    var actions = '';
    if (c.status !== 'deleted') {
      actions += '<button type="button" class="ar-cm-act' + (c.liked_by_me ? ' on' : '') + '" data-act="like" data-id="' + c.id + '" aria-pressed="' + (c.liked_by_me ? 'true' : 'false') + '">' +
        '♥ <span>' + (c.liked_by_me ? T.liked : T.like) + '</span>' + (c.like_count ? ' <b>' + fmt(c.like_count) + '</b>' : '') + '</button>';
      if (!isReply && c.status === 'visible') actions += '<button type="button" class="ar-cm-act" data-act="reply" data-id="' + c.id + '" data-name="' + esc((c.author && c.author.display_name) || c.legacy_name || T.player) + '">' + T.reply + '</button>';
      if (c.status === 'visible' && !c.is_own) actions += '<button type="button" class="ar-cm-act" data-act="report" data-id="' + c.id + '">' + T.report + '</button>';
      if (c.is_own) actions += '<button type="button" class="ar-cm-act danger" data-act="delete" data-id="' + c.id + '">' + T.del + '</button>';
    }
    var body = c.status === 'deleted'
      ? '<p class="ar-cm-body deleted">' + esc(T.deleted) + '</p>'
      : '<p class="ar-cm-body">' + esc(c.body) + '</p>';
    var head = c.status === 'deleted' ? '' :
      '<div class="ar-cm-meta">' + authorHtml(c) + '<span class="ar-cm-stars">' + starsHtml(c.stars) + '</span>' +
      (c.status === 'pending' ? '<i class="ar-pend">' + T.pending + '</i>' : '') +
      '<time>' + esc(dateStr(c.created_at)) + '</time></div>';
    var replies = '';
    if (!isReply && c.replies && c.replies.length) {
      replies = '<div class="ar-cm-replies">' + c.replies.map(function (r) { return itemHtml(r, st, true); }).join('') + '</div>';
    }
    return '<article class="ar-cm-item' + (c.status === 'pending' ? ' pend' : '') + (c.status === 'deleted' ? ' gone' : '') + '" data-cid="' + c.id + '">' +
      head + body + (actions ? '<div class="ar-cm-actions">' + actions + '</div>' : '') + replies + '</article>';
  }

  function mount(box) {
    var slug = box.getAttribute('data-reviews');
    if (!slug || box.getAttribute('data-ar-mounted')) return;
    var stat = D.querySelector('[data-static-reviews="' + slug + '"]');
    if (stat && stat.parentNode) stat.parentNode.removeChild(stat);
    box.setAttribute('data-ar-mounted', '1');
    var st = { slug: slug, sort: 'top', list: [], viewer: null, loaded: false, error: false, pick: 0, reply: null };

    box.innerHTML = '<div class="ar-cm">' +
      '<div class="ar-cm-top"><p class="ar-cm-intro">' + esc(T.intro) + '</p>' +
      '<div class="ar-cm-tabs" role="group" aria-label="' + esc(T.sortAria) + '"><button type="button" data-sort="top" aria-pressed="true">' + T.top + '</button>' +
      '<button type="button" data-sort="new" aria-pressed="false">' + T.fresh + '</button></div></div>' +
      '<div class="ar-cm-list" aria-live="polite"></div>' +
      '<div class="ar-cm-compose"></div></div>';
    var listEl = box.querySelector('.ar-cm-list');
    var compEl = box.querySelector('.ar-cm-compose');

    function paintList() {
      if (st.error) {
        listEl.innerHTML = '<p class="ar-cm-state">' + esc(T.loadErr) + ' <button type="button" class="ar-link" data-act="retry">' + esc(T.retry) + '</button></p>';
        return;
      }
      if (!st.loaded) { listEl.innerHTML = '<p class="ar-cm-state">' + esc(t('جارٍ تحميل التعليقات…', 'Loading comments…')) + '</p>'; return; }
      listEl.innerHTML = st.list.length ? st.list.map(function (c) { return itemHtml(c, st, false); }).join('')
        : '<p class="ar-cm-state">' + esc(T.empty) + '</p>';
    }
    function paintComposer() {
      var v = st.viewer || {};
      if (st.reply) {
        // reply target is shown inside the form below
      }
      if (!v.registered) {
        compEl.innerHTML = '<div class="ar-cm-gate"><b>' + esc(T.gateTitle) + '</b><p>' + esc(T.gateText) + '</p>' +
          '<div class="ar-form-row"><button type="button" class="ar-btn pri" data-act="auth-register">' + esc(T.gateBtn) + '</button>' +
          '<button type="button" class="ar-btn" data-act="auth-login">' + esc(T.gateLogin) + '</button></div></div>';
        return;
      }
      compEl.innerHTML = '<form class="ar-cm-form" novalidate>' +
        (st.reply ? '<div class="ar-cm-replying"><span>' + esc(T.replyTo.replace('{name}', st.reply.name)) + '</span><button type="button" class="ar-link" data-act="cancel-reply">' + esc(T.cancelReply) + '</button></div>' : '') +
        '<div class="ar-cm-row"><span class="ar-cm-lab">' + esc(T.yourStars) + '</span><span class="ar-pick" role="group">' +
        [1, 2, 3, 4, 5].map(function (n) {
          return '<button type="button" data-v="' + n + '" class="' + (n <= st.pick ? 'on' : '') + '" aria-label="' + n + '/5" aria-pressed="' + (n <= st.pick ? 'true' : 'false') + '">★</button>';
        }).join('') + '</span></div>' +
        '<label class="ar-cm-lab">' + esc(T.yourText) + '<textarea maxlength="600" required placeholder="' + esc(T.ph) + '"></textarea></label>' +
        '<div class="ar-form-row"><button type="submit" class="ar-btn pri">' + esc(T.post) + '</button><span class="ar-form-msg" role="status"></span></div></form>';
    }
    function load(quiet) {
      if (!quiet) { st.error = false; paintList(); }
      return S.rpc('list_comments', { p_slug: st.slug, p_sort: st.sort }).then(function (d) {
        st.list = (d && d.comments) || [];
        st.viewer = (d && d.viewer) || {};
        st.loaded = true; st.error = false;
        paintList(); paintComposer();
      }).catch(function () {
        if (st.list.length) return;
        st.error = true; paintList();
      });
    }

    box.querySelector('.ar-cm-tabs').addEventListener('click', function (e) {
      var b = e.target.closest ? e.target.closest('button[data-sort]') : null;
      if (!b) return;
      st.sort = b.getAttribute('data-sort') === 'new' ? 'new' : 'top';
      box.querySelectorAll('.ar-cm-tabs button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      load();
    });

    box.addEventListener('click', function (e) {
      var b = e.target.closest ? e.target.closest('[data-act]') : null;
      if (!b) return;
      var act = b.getAttribute('data-act');
      if (act === 'retry') { load(); return; }
      if (act === 'auth-register') { S.openAuth('register'); return; }
      if (act === 'auth-login') { S.openAuth('login'); return; }
      if (act === 'cancel-reply') { st.reply = null; paintComposer(); return; }
      if (act === 'reply') {
        if (!(st.viewer && st.viewer.registered)) { S.openAuth('register'); return; }
        st.reply = { id: +b.getAttribute('data-id'), name: b.getAttribute('data-name') || T.player };
        paintComposer();
        var ta = compEl.querySelector('textarea'); if (ta) ta.focus();
        return;
      }
      if (act === 'like') {
        if (!(st.viewer && st.viewer.registered)) { S.openAuth('register'); return; }
        var id = +b.getAttribute('data-id');
        S.rpc('like_comment', { p_comment: id }).then(function (d) {
          function upd(list) {
            (list || []).forEach(function (c) {
              if (c.id === id) { c.like_count = d.like_count; c.liked_by_me = d.liked; }
              if (c.replies) upd(c.replies);
            });
          }
          upd(st.list); paintList();
        }).catch(function () {});
        return;
      }
      if (act === 'delete') {
        if (!W.confirm(T.confirmDel)) return;
        var did = +b.getAttribute('data-id');
        S.rpc('delete_comment', { p_comment: did }).then(function () { S.toast(t('حُذف التعليق.', 'Comment deleted.')); load(true); }).catch(function () { S.toast(errMsg('not_owner'), true); });
        return;
      }
      if (act === 'report') {
        if (!(st.viewer && st.viewer.registered)) { S.openAuth('register'); return; }
        if (!W.confirm(T.confirmRep)) return;
        var rid = +b.getAttribute('data-id');
        S.rpc('report_comment', { p_comment: rid, p_reason: 'reported' }).then(function () { S.toast(T.reported); load(true); }).catch(function () {});
      }
    });

    compEl.addEventListener('click', function (e) {
      var p = e.target.closest ? e.target.closest('.ar-pick button[data-v]') : null;
      if (p) {
        st.pick = +p.getAttribute('data-v');
        compEl.querySelectorAll('.ar-pick button').forEach(function (x) {
          var on = +x.getAttribute('data-v') <= st.pick;
          x.classList.toggle('on', on); x.setAttribute('aria-pressed', on ? 'true' : 'false');
        });
      }
    });
    compEl.addEventListener('submit', function (e) {
      e.preventDefault();
      var form = e.target;
      var ta = form.querySelector('textarea');
      var msg = form.querySelector('.ar-form-msg');
      var btn = form.querySelector('button[type=submit]');
      var body = String(ta.value || '').replace(/\s+/g, ' ').trim();
      function bad(text) { msg.textContent = text; msg.className = 'ar-form-msg bad'; }
      if (!st.pick) { bad(errMsg('stars')); return; }
      if (body.length < 4) { bad(errMsg('body_length')); ta.focus(); return; }
      if (/(https?:\/\/|www\.)/i.test(body)) { bad(errMsg('no_links')); ta.focus(); return; }
      btn.disabled = true; msg.className = 'ar-form-msg'; msg.textContent = T.posting;
      S.rpc('post_comment', {
        p_slug: st.slug, p_stars: st.pick, p_body: body,
        ...(st.reply ? { p_parent_id: st.reply.id } : {})
      }).then(function (d) {
        btn.disabled = false;
        var kind = st.reply ? 'reply' : 'comment';
        try { if (W.MDNAnalytics && W.MDNAnalytics.event) W.MDNAnalytics.event('comment_post', { slug: st.slug, kind: kind, content_group: kind, status: d && d.status }); } catch (e) {}
        st.pick = 0; st.reply = null; ta.value = '';
        S.toast(d.status === 'pending' ? T.sentPending : T.sentVisible);
        load(true);
      }).catch(function (err) {
        btn.disabled = false;
        var code = (err && err.code) || '';
        if (code === 'need_account') { S.openAuth('register'); return; }
        bad(errMsg(code));
      });
    });

    paintList(); paintComposer();
    load(true);
    boxes.push({ box: box, load: load });
  }

  var boxes = [];
  function boot() {
    D.querySelectorAll('[data-reviews]').forEach(mount);
    D.addEventListener('mdn:auth', function () {
      boxes.forEach(function (x) { x.load(true); });
    });
  }
  function safeBoot() {
    if (!S.enabled || !S.client) {
      W.MDNComments.takeover = false;
      W.MDNComments.enabled = false;
      if (W.MDNReviews && typeof W.MDNReviews.boot === 'function') W.MDNReviews.boot();
      return;
    }
    try { boot(); } catch (e) {
      W.MDNComments.takeover = false;
      if (W.MDNReviews && typeof W.MDNReviews.boot === 'function') W.MDNReviews.boot();
    }
  }
  if (S.readyPromise) S.readyPromise().then(safeBoot, safeBoot);
  else if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', safeBoot);
  else safeBoot();
})();
