/* MD Nexa Arena — challenge hub and challenge view (/play/c/ and /ar/play/c/).
 * No challenge in the URL  -> hub: create a challenge, see your challenges.
 * ?c=<code>                -> one challenge: both cards, rounds, play buttons,
 *                             result, share link and rematch.
 */
(function () {
  'use strict';
  var W = window, D = document;
  var S = W.MDNSocial;
  var root = D.getElementById('arena-view');
  if (!root) return;
  var AR = (D.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0;
  function t(ar, en) { return AR ? ar : en; }
  function esc(v) { return S && S.esc ? S.esc(v) : String(v == null ? '' : v); }
  function fmt(n) { return Number(n || 0).toLocaleString('en-US'); }
  function arenaPath() { return (AR ? '/ar' : '') + '/play/c/'; }
  function playLink(round, code) {
    return round.play_path + '?c=' + encodeURIComponent(code) + '&r=' + encodeURIComponent(round.round_id) + (AR ? '&lang=ar' : '');
  }
  function soon() {
    root.innerHTML = '<p class="ar-eyebrow">ARENA</p><h1 class="ar-h1">' + esc(t('التحديات', 'Challenges')) + ' <span>' + esc(t('قريبًا', 'coming soon')) + '</span></h1>' +
      '<p class="ar-lead">' + esc(t('منصة التحديات بين اللاعبين قيد التجهيز. حتى تفتح، كل الألعاب تعمل كما هي.', 'Player challenges are being set up. Until then, every game works as before.')) + '</p>' +
      '<p><a class="ar-btn" href="' + (AR ? '/ar/play/' : '/play/') + '">' + esc(t('← كل الألعاب', '← All games')) + '</a></p>';
  }
  if (!S || !S.enabled) { soon(); return; }

  function playerCard(p, side, ch, isSelfRole) {
    var role = ch.viewer && ch.viewer.role;
    var mine = (side === 'creator' && role === 'creator') || (side === 'opponent' && role === 'opponent');
    var won = ch.status === 'completed' && ch.winner === side;
    var score;
    if (ch.mode === 'single') {
      var rd = (ch.rounds && ch.rounds[0]) || null;
      var v = rd ? (side === 'creator' ? rd.creator_score : rd.opponent_score) : null;
      score = v == null ? '—' : fmt(v);
    } else {
      score = String(side === 'creator' ? (ch.creator_points || 0) : (ch.opponent_points || 0));
    }
    if (!p) {
      return '<div class="ar-player empty"><span class="ar-tag">' + esc(side === 'creator' ? t('المستضيف', 'Host') : t('الخصم', 'Challenger')) + '</span>' +
        '<div class="ar-av lg" style="display:grid;place-items:center;font-size:24px;color:#55617f">?</div>' +
        '<span class="ar-sub">' + esc(t('بانتظار خصم', 'Waiting for a challenger')) + '</span>' +
        '<span class="ar-score">—</span></div>';
    }
    return '<div class="ar-player' + (won ? ' win' : '') + '">' +
      '<span class="ar-tag">' + esc(mine ? t('أنت', 'You') : side === 'creator' ? t('المستضيف', 'Host') : t('الخصم', 'Challenger')) + '</span>' +
      '<img class="ar-av lg" alt="" src="' + esc(S.avatarUrl(p)) + '">' +
      '<a class="ar-name" href="' + esc(S.profileUrl(p.short_id)) + '">' + esc(p.display_name) + '</a>' +
      '<span class="ar-sub"><bdi dir="ltr">@' + esc(p.handle) + '</bdi> · ' + esc(t('مستوى', 'Lv')) + ' ' + esc(p.level) + '</span>' +
      '<span class="ar-score">' + score + '</span>' +
      '<span class="ar-sub">' + esc(ch.mode === 'single' ? t('النقاط', 'score') : t('نقاط السلسلة', 'series points')) + '</span></div>';
  }

  function statusPill(ch) {
    var map = {
      draft: ['', t('بانتظار نتيجة المستضيف', 'Waiting for the host score')],
      open: ['open', t('مفتوح — بانتظار خصم', 'Open — waiting for a challenger')],
      active: ['open', t('جارٍ الآن', 'In progress')],
      completed: ['done', t('اكتمل', 'Completed')],
      expired: ['bad', t('انتهت الصلاحية', 'Expired')],
      cancelled: ['bad', t('أُلغي', 'Cancelled')]
    };
    var x = map[ch.status] || ['', ch.status];
    return '<span class="ar-status ' + x[0] + '">' + esc(x[1]) + '</span>';
  }

  function roundsHtml(ch, code) {
    var rows = (ch.rounds || []).map(function (r, i) {
      var cs = r.creator_score == null ? '<span class="ar-s miss">' + esc(t('لم يلعب', 'not played')) + '</span>' : '<span class="ar-s">' + esc(t('المستضيف', 'Host')) + ': <b>' + fmt(r.creator_score) + '</b></span>';
      var os = r.opponent_score == null ? '<span class="ar-s miss">' + esc(t('لم يلعب', 'not played')) + '</span>' : '<span class="ar-s">' + esc(t('الخصم', 'Challenger')) + ': <b>' + fmt(r.opponent_score) + '</b></span>';
      return '<div class="ar-round"><span class="ar-g"><i>' + esc(ch.mode === 'series' ? t('الجولة', 'Round') + ' ' + (i + 1) : t('اللعبة', 'Game')) + '</i>' + esc(r.title || r.slug) + '</span>' + cs + os + '</div>';
    }).join('');
    return rows ? '<div class="ar-card"><h2 class="ar-h2" style="margin-top:0">' + esc(t('الجولات والنتائج', 'Rounds and scores')) + '</h2>' + rows + '</div>' : '';
  }

  function shareBox(code, text) {
    var url = S.challengeUrl(code);
    var wa = 'https://wa.me/?text=' + encodeURIComponent(text + ' ' + url);
    var tg = 'https://t.me/share/url?url=' + encodeURIComponent(url) + '&text=' + encodeURIComponent(text);
    return '<div class="ar-share"><input type="text" readonly value="' + esc(url) + '" aria-label="' + esc(t('رابط التحدي', 'Challenge link')) + '" onclick="this.select()">' +
      '<button type="button" class="ar-btn pri" data-act="copy-link">' + esc(t('انسخ الرابط', 'Copy link')) + '</button>' +
      '<a class="ar-btn" target="_blank" rel="noopener" href="' + wa + '">WhatsApp</a>' +
      '<a class="ar-btn" target="_blank" rel="noopener" href="' + tg + '">Telegram</a></div>';
  }

  function renderChallenge(ch, code, doneFlag) {
    var role = (ch.viewer && ch.viewer.role) || 'guest';
    var next = ch.next_round;
    var isMine = role === 'creator' || role === 'opponent';
    var oppName = ch.opponent ? ch.opponent.display_name : '';
    var hostName = ch.creator ? ch.creator.display_name : '';
    var html = '<div class="ar-top"><a class="ar-brand" href="/"><i></i>MD Nexa</a><nav>' +
      '<a href="' + arenaPath() + '">' + esc(t('كل التحديات', 'All challenges')) + '</a>' +
      '<a href="' + (AR ? '/ar/play/' : '/play/') + '">' + esc(t('الألعاب', 'Games')) + '</a>' +
      '<a href="' + (AR ? '/ar/play/leaderboard/' : '/play/leaderboard/') + '">' + esc(t('الصدارة', 'Leaderboard')) + '</a>' +
      '<a href="' + (AR ? '/ar/play/p/' : '/play/p/') + '">' + esc(t('اللاعبون', 'Players')) + '</a></nav></div>';

    var chTitle = ch.mode === 'series' ? t('الأفضل من 3 ألعاب', 'Best of 3 games') : ((ch.rounds && ch.rounds[0] && ch.rounds[0].title) || t('تحدي', 'Challenge'));
    try { document.title = chTitle + ' — ' + (ch.creator ? ch.creator.display_name : 'MD Nexa Arena') + (ch.opponent ? ' vs ' + ch.opponent.display_name : '') + ' — MD Nexa Arena'; } catch (e) {}
    html += '<p class="ar-eyebrow">' + esc(t('تحدي بين لاعبين', 'Player challenge')) + '</p>';
    html += '<h1 class="ar-h1">' + esc(chTitle) + '</h1>';
    html += '<div class="ar-row" style="margin-bottom:10px">' + statusPill(ch) + '<span class="ar-muted">' + esc(ch.status === 'completed' ? t('انتهى', 'Ended') + ' ' + S.dateStr(ch.completed_at) : t('ينتهي', 'Ends') + ' ' + S.dateStr(ch.expires_at)) + '</span></div>';

    html += '<div class="ar-two">' + playerCard(ch.creator, 'creator', ch) + '<div class="ar-vs">VS</div>' + playerCard(ch.opponent, 'opponent', ch) + '</div>';

    // result banner
    if (ch.status === 'completed') {
      var msg, cls = 'ar-cta-big';
      if (ch.winner === 'draw') msg = t('تعادل!', "It's a draw!");
      else if (isMine && ch.winner === role) msg = t('فزت! 🏆', 'You win! 🏆');
      else if (isMine) msg = t('خسرت هذه المرة — اطلب إعادة.', 'You lost this one — ask for a rematch.');
      else msg = t('الفائز: ', 'Winner: ') + ((ch.winner === 'creator' ? ch.creator : ch.opponent) || {}).display_name;
      html += '<div class="' + cls + '"><div><b>' + esc(msg) + '</b><p>' +
        esc(ch.mode === 'series' ? t('نقاط السلسلة: ', 'Series points: ') + (ch.creator_points || 0) + ' – ' + (ch.opponent_points || 0) : t('النتيجة: ', 'Score: ') + scoreLine(ch)) + '</p></div>' +
        (isMine ? '<button type="button" class="ar-btn pri" data-act="rematch">' + esc(t('إعادة التحدي', 'Rematch')) + '</button>' : '') + '</div>';
      html += '<div class="ar-card"><h2 class="ar-h2" style="margin-top:0">' + esc(t('شارك النتيجة', 'Share the result')) + '</h2>' + shareBox(code, t('تحديتك في MD Nexa Arena — من يفوز؟', 'I challenged you on MD Nexa Arena — who wins?')) + '</div>';
    } else if (ch.status === 'draft') {
      if (role === 'creator' && next) {
        html += '<div class="ar-cta-big"><div><b>' + esc(t('أكمل دورك: ' + (next.title || ''), 'Finish your side: ' + (next.title || ''))) + '</b><p>' +
          esc(t('العب الجولة وسجّل نتيجتك. بعد إكمال كل الجولات يظهر لك رابط التحدي لإرساله.', 'Play the round and post your score. After all rounds are done you get the link to send.')) + '</p></div>' +
          '<a class="ar-btn pri" href="' + esc(playLink(next, code)) + '">' + esc(t('▶ العب الآن', '▶ Play now')) + '</a></div>';
      } else {
        html += '<div class="ar-state">' + esc(t('صاحب التحدي لم يسجّل نتيجته بعد. عد إلى هذا الرابط بعد قليل.', 'The host has not posted a score yet. Come back to this link in a moment.')) + '</div>';
      }
    } else if (ch.status === 'open' || ch.status === 'active') {
      if (role === 'creator') {
        if (next) {
          html += '<div class="ar-cta-big"><div><b>' + esc(t('دورك: ' + (next.title || ''), 'Your turn: ' + (next.title || ''))) + '</b><p>' +
            esc(t('أكمل جولتك. الرابط ينتظر خصمك في الوقت نفسه.', 'Finish your round. The link is waiting for a challenger meanwhile.')) + '</p></div>' +
            '<a class="ar-btn pri" href="' + esc(playLink(next, code)) + '">' + esc(t('▶ العب الآن', '▶ Play now')) + '</a></div>';
        } else {
          html += '<div class="ar-card"><h2 class="ar-h2" style="margin-top:0">' + esc(t('أرسل التحدي لصديق', 'Send the challenge to a friend')) + '</h2>' +
            '<p class="ar-muted" style="margin-top:0">' + esc(t('انسخ الرابط وأرسله. عندما يلعب الخصم تُحدَّث النتيجة هنا تلقائيًا.', 'Copy the link and send it. When your friend plays, the result updates here by itself.')) + '</p>' +
            shareBox(code, t('تحديتك في ' + ((ch.rounds && ch.rounds[0] && ch.rounds[0].title) || 'MD Nexa Arena') + ' — هل تتجاوز نتيجتي؟', 'I challenged you on ' + ((ch.rounds && ch.rounds[0] && ch.rounds[0].title) || 'MD Nexa Arena') + ' — can you beat my score?')) +
            '<p style="margin:12px 0 0"><button type="button" class="ar-link" data-act="cancel">' + esc(t('إلغاء التحدي', 'Cancel challenge')) + '</button></p></div>';
        }
      } else if (next && (ch.viewer && ch.viewer.can_play)) {
        html += '<div class="ar-cta-big"><div><b>' + esc(role === 'opponent' ? t('دورك: ' + (next.title || ''), 'Your turn: ' + (next.title || '')) : t('اقبل التحدي: ' + (next.title || ''), 'Accept the challenge: ' + (next.title || ''))) + '</b><p>' +
          esc(t('ستلعب بنفس شروط صاحب التحدي. من يسجّل نتيجة أعلى يفوز.', 'Same game and rules as the host. Highest score wins.')) + '</p></div>' +
          '<a class="ar-btn pri" href="' + esc(playLink(next, code)) + '">' + esc(t('▶ العب وسجّل نتيجتك', '▶ Play and post your score')) + '</a></div>';
      } else if (ch.viewer && ch.viewer.taken) {
        html += '<div class="ar-state">' + esc(t('هذا التحدي يخصّ لاعبًا آخر غيره. أنشئ تحديك الخاص وشاركه.', 'This challenge belongs to another player. Create your own and share it.')) + '</div>';
      } else {
        html += '<div class="ar-state">' + esc(t('بانتظار اللاعب الآخر لإكمال الجولة.', 'Waiting for the other player to finish the round.')) + '</div>';
      }
    } else if (ch.status === 'expired' || ch.status === 'cancelled') {
      html += '<div class="ar-state">' + esc(ch.status === 'expired' ? t('انتهت صلاحية هذا التحدي.', 'This challenge has expired.') : t('أُلغي هذا التحدي.', 'This challenge was cancelled.')) + '</div>';
      if (isMine) html += '<p><button type="button" class="ar-btn pri" data-act="rematch">' + esc(t('تحدٍّ جديد بنفس الألعاب', 'New challenge with the same games')) + '</button></p>';
    }

    if (ch.status !== 'open' && ch.status !== 'active' && next) {
      // rounds list follows
    }
    html += roundsHtml(ch, code);

    if (ch.status === 'completed' || ch.status === 'expired' || ch.status === 'cancelled') {
      html += '<p><a class="ar-btn" href="' + arenaPath() + '">' + esc(t('← كل التحديات', '← All challenges')) + '</a> ' +
        '<a class="ar-btn" href="' + (AR ? '/ar/play/' : '/play/') + '">' + esc(t('العب لعبة أخرى', 'Play another game')) + '</a></p>';
    }
    root.innerHTML = html;

    // wire actions
    root.querySelectorAll('[data-act="copy-link"]').forEach(function (b) {
      b.addEventListener('click', function () {
        S.copy(S.challengeUrl(code)).then(function () { S.toast(t('نُسخ الرابط ✓', 'Link copied ✓')); });
      });
    });
    var cancelBtn = root.querySelector('[data-act="cancel"]');
    if (cancelBtn) cancelBtn.addEventListener('click', function () {
      if (!W.confirm(t('إلغاء التحدي؟', 'Cancel this challenge?'))) return;
      S.rpc('cancel_challenge', { p_code: code }).then(function () {
        S.toast(t('أُلغي التحدي.', 'Challenge cancelled.'));
        loadChallenge(code);
      }).catch(function (e) { S.toast(S.errText ? S.errText(e.code) : t('تعذّر الإلغاء.', 'Could not cancel.'), true); });
    });
    root.querySelectorAll('[data-act="rematch"]').forEach(function (b) {
      b.addEventListener('click', function () {
        b.disabled = true;
        S.rpc('rematch_challenge', { p_code: code }).then(function (d) {
          if (!d || !d.ok) throw new Error('rematch');
          var rd = d.rounds[0];
          location.href = playLink(rd, d.code);
        }).catch(function () { b.disabled = false; S.toast(t('تعذّر إنشاء الإعادة.', 'Could not create the rematch.'), true); });
      });
    });
    if (doneFlag) {
      S.toast(t('تم إرسال نتيجتك ✓', 'Score sent ✓'));
      try { history.replaceState(null, '', arenaPath() + '?c=' + encodeURIComponent(code)); } catch (e) {}
    }
    schedulePoll(ch, code);
  }

  function scoreLine(ch) {
    var rd = (ch.rounds || [])[0];
    if (!rd) return '';
    return fmt(rd.creator_score) + ' – ' + fmt(rd.opponent_score);
  }

  var pollTimer = null;
  function schedulePoll(ch, code) {
    if (pollTimer) { clearTimeout(pollTimer); pollTimer = null; }
    if (['draft', 'open', 'active'].indexOf(ch.status) < 0) return;
    pollTimer = setTimeout(function () {
      if (D.hidden) { schedulePoll(ch, code); return; }
      S.rpc('get_challenge', { p_code: code }).then(function (d) {
        if (d && d.ok) renderChallenge(d, code, false);
      }).catch(function () { schedulePoll(ch, code); });
    }, 8000);
  }

  function loadChallenge(code, doneFlag) {
    if (pollTimer) { clearTimeout(pollTimer); pollTimer = null; }
    root.innerHTML = '<div class="ar-state">' + esc(t('جارٍ تحميل التحدي…', 'Loading the challenge…')) + '</div>';
    S.readyPromise().then(function () {
      return S.rpc('get_challenge', { p_code: code });
    }).then(function (ch) {
      if (!ch || !ch.ok) throw new Error('not_found');
      renderChallenge(ch, code, doneFlag);
    }).catch(function (e) {
      var msg = (e && e.code === 'not_found') ? t('لم نجد هذا التحدي. ربما الرابط ناقص.', 'We could not find this challenge. The link may be incomplete.') :
        t('تعذّر تحميل التحدي الآن.', 'The challenge could not load right now.');
      root.innerHTML = '<div class="ar-state bad">' + esc(msg) + '<br><br><a class="ar-btn" href="' + arenaPath() + '">' + esc(t('كل التحديات', 'All challenges')) + '</a></div>';
    });
  }

  /* ------------------------------------------------------------------- hub */
  function hubHtml(games, mine) {
    var me = S.me();
    var p = me && me.profile;
    var options = function (sel) {
      return games.map(function (g) {
        return '<option value="' + esc(g.slug) + '"' + (g.slug === sel ? ' selected' : '') + '>' + esc(g.title) + '</option>';
      }).join('');
    };
    var defs = games.slice(0, 3).map(function (g) { return g.slug; });
    var html = '<div class="ar-top"><a class="ar-brand" href="/"><i></i>MD Nexa</a><nav>' +
      '<a href="' + (AR ? '/ar/play/' : '/play/') + '">' + esc(t('الألعاب', 'Games')) + '</a>' +
      '<a href="' + (AR ? '/ar/play/leaderboard/' : '/play/leaderboard/') + '">' + esc(t('الصدارة', 'Leaderboard')) + '</a>' +
      '<a href="' + (AR ? '/ar/play/p/' : '/play/p/') + '">' + esc(t('اللاعبون', 'Players')) + '</a>' +
      (p ? '<a href="' + esc(S.profileUrl(p.short_id)) + '">' + esc(t('ملفي', 'My profile')) + '</a>' : '') + '</nav></div>';
    html += '<p class="ar-eyebrow">MD NEXA ARENA</p>';
    html += '<h1 class="ar-h1">' + esc(t('تحدَّ صديقًا.', 'Challenge a friend.')) + ' <span>' + esc(t('ارفع اسمك.', 'Climb the arena.')) + '</span></h1>';
    html += '<p class="ar-lead">' + esc(t('اختر لعبة أو ثلاثًا، سجّل نتيجتك أولًا، ثم أرسل رابطًا لصديق. من يسجّل نتيجة أعلى يأخذ النقاط والوسام. لا تحتاج أن يكون الطرفان متصلين في نفس اللحظة.',
      'Pick one game or three, post your score first, then send a link to a friend. Highest score takes the points and the badge. You do not need to be online at the same time.')) + '</p>';

    if (p) {
      html += '<div class="ar-card"><div class="ar-row ar-sp"><div class="ar-row">' +
        '<img class="ar-av" alt="" src="' + esc(S.avatarUrl(p)) + '">' +
        '<div><b>' + esc(p.display_name) + '</b><div class="ar-muted"><bdi dir="ltr">@' + esc(p.handle) + '</bdi> · ' + esc(t('مستوى', 'Level')) + ' ' + p.level + ' · ' + fmt(p.xp) + ' XP</div></div></div>' +
        '<div class="ar-row"><a class="ar-btn sm" href="' + esc(S.profileUrl(p.short_id)) + '">' + esc(t('ملفي العام', 'Public profile')) + '</a>' +
        (me.registered ? '' : '<button type="button" class="ar-btn sm pri" data-act="upgrade">' + esc(t('أنشئ حسابًا دائمًا', 'Create a permanent account')) + '</button>') +
        '</div></div></div>';
    }

    html += '<div class="ar-card"><h2 class="ar-h2" style="margin-top:0">' + esc(t('تحدٍّ جديد', 'New challenge')) + '</h2>' +
      '<form id="ar-new" class="ar-form" novalidate>' +
      '<div class="ar-seg" role="group"><button type="button" data-mode="single" class="on">' + esc(t('لعبة واحدة', 'One game')) + '</button>' +
      '<button type="button" data-mode="series">' + esc(t('الأفضل من 3 ألعاب', 'Best of 3 games')) + '</button></div>' +
      '<div class="ar-form-grid" id="ar-single">' +
      '<label>' + esc(t('اللعبة', 'Game')) + '<select name="g1">' + options(defs[0]) + '</select></label></div>' +
      '<div class="ar-form-grid" id="ar-series" hidden>' +
      '<label>' + esc(t('اللعبة 1', 'Game 1')) + '<select name="s1">' + options(defs[0]) + '</select></label>' +
      '<label>' + esc(t('اللعبة 2', 'Game 2')) + '<select name="s2">' + options(defs[1]) + '</select></label>' +
      '<label>' + esc(t('اللعبة 3', 'Game 3')) + '<select name="s3">' + options(defs[2]) + '</select></label></div>' +
      '<label style="max-width:220px">' + esc(t('صلاحية التحدي', 'Expires in')) + '<select name="days"><option value="1">' + esc(t('يوم واحد', '1 day')) + '</option><option value="3">' + esc(t('3 أيام', '3 days')) + '</option><option value="7" selected>' + esc(t('7 أيام', '7 days')) + '</option></select></label>' +
      '<div class="ar-form-row"><button type="submit" class="ar-btn pri">' + esc(t('أنشئ التحدي وابدأ بلعب دورك', 'Create it and play your side')) + '</button><span class="ar-form-msg"></span></div>' +
      '</form></div>';

    html += '<div class="ar-card"><h2 class="ar-h2" style="margin-top:0">' + esc(t('تحدياتي', 'My challenges')) + '</h2><div class="ar-list" id="ar-mine"></div></div>';
    html += '<div class="ar-card"><h2 class="ar-h2" style="margin-top:0">' + esc(t('كيف يعمل؟', 'How it works')) + '</h2>' +
      '<div class="ar-stat-grid">' +
      '<div class="ar-stat"><b>1</b><small>' + esc(t('اختر لعبة أو ثلاثًا', 'Pick 1 or 3 games')) + '</small></div>' +
      '<div class="ar-stat"><b>2</b><small>' + esc(t('العب وسجّل نتيجتك', 'Play and post your score')) + '</small></div>' +
      '<div class="ar-stat"><b>3</b><small>' + esc(t('أرسل الرابط لصديق', 'Send the link to a friend')) + '</small></div>' +
      '<div class="ar-stat"><b>4</b><small>' + esc(t('الأعلى نقاطًا يفوز', 'Highest score wins')) + '</small></div>' +
      '</div><p class="ar-muted" style="margin-bottom:0">' + esc(t('لكل لاعب 5 محاولات كحد أقصى في الجولة، وتُحفظ أفضل نتيجة. النتائج والأوسمة يحسبها الخادم.', 'Each player gets up to 5 attempts per round and the best one counts. The server calculates results and badges.')) + '</p></div>';
    root.innerHTML = html;

    // my challenges list
    var listEl = D.getElementById('ar-mine');
    if (!mine || !mine.length) {
      listEl.innerHTML = '<p class="ar-muted" style="margin:0">' + esc(t('لا تحديات بعد. أنشئ أول تحدٍّ من الأعلى.', 'No challenges yet. Create your first one above.')) + '</p>';
    } else {
      listEl.innerHTML = mine.map(function (c) {
        var other = c.opponent;
        var title = (c.games || []).map(function (g) { return g.title; }).join(' · ') || c.mode;
        var res = '';
        if (c.status === 'completed') {
          var outcome = c.winner === 'draw' ? 'draw' : (c.winner === c.role ? 'win' : 'loss');
          res = outcome === 'draw' ? '<span class="ar-tag-draw">' + esc(t('تعادل', 'Draw')) + '</span>' :
            outcome === 'win' ? '<span class="ar-tag-win">' + esc(t('فوز', 'Win')) + '</span>' : '<span class="ar-tag-loss">' + esc(t('خسارة', 'Loss')) + '</span>';
        } else {
          res = '<span class="ar-muted">' + esc(c.status === 'draft' ? t('بانتظارك', 'Your turn') : c.status === 'open' ? t('بانتظار خصم', 'Waiting') : c.status === 'active' ? t('جارٍ', 'Live') : c.status === 'expired' ? t('منتهي', 'Expired') : t('ملغى', 'Cancelled')) + '</span>';
        }
        var pts = c.status === 'completed' ? fmt(c.points || 0) + ' – ' + fmt(c.their_points || 0) : '';
        return '<a class="ar-item" href="' + arenaPath() + '?c=' + encodeURIComponent(c.code) + '">' +
          '<span class="ar-av" style="display:grid;place-items:center;font-size:16px;color:#8b96b4">⚔</span>' +
          '<span class="ar-nm"><b>' + esc(title) + '</b><small>' + esc((other ? t('مع ', 'vs ') + other.display_name : t('بانتظار خصم', 'Open link')) + ' · ' + S.dateStr(c.created_at)) + '</small></span>' +
          '<span class="ar-val">' + res + (pts ? '<small>' + pts + '</small>' : '') + '</span></a>';
      }).join('');
    }

    // wire hub
    var form = D.getElementById('ar-new');
    var mode = 'single';
    form.querySelectorAll('.ar-seg button').forEach(function (b) {
      b.addEventListener('click', function () {
        mode = b.getAttribute('data-mode');
        form.querySelectorAll('.ar-seg button').forEach(function (x) { x.classList.toggle('on', x === b); });
        D.getElementById('ar-single').hidden = mode !== 'single';
        D.getElementById('ar-series').hidden = mode !== 'series';
      });
    });
    var up = root.querySelector('[data-act="upgrade"]');
    if (up) up.addEventListener('click', function () { S.openAuth('register'); });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var fd = new FormData(form);
      var msg = form.querySelector('.ar-form-msg');
      var slugs = mode === 'single' ? [String(fd.get('g1') || '')] : [String(fd.get('s1') || ''), String(fd.get('s2') || ''), String(fd.get('s3') || '')];
      if (mode === 'series' && (new Set(slugs)).size !== 3) {
        msg.textContent = t('اختر ثلاث ألعاب مختلفة.', 'Pick three different games.'); msg.className = 'ar-form-msg bad'; return;
      }
      var btn = form.querySelector('button[type=submit]');
      btn.disabled = true;
      S.rpc('create_challenge', { p_slugs: slugs, p_days: parseInt(fd.get('days') || '7', 10) }).then(function (d) {
        if (!d || !d.ok) throw new Error('create');
        var rd = d.rounds[0];
        location.href = playLink(rd, d.code);
      }).catch(function (err) {
        btn.disabled = false;
        var code = (err && err.code) || '';
        msg.textContent = code === 'rate_limit' ? t('أنشأت تحديات كثيرة اليوم. جرّب غدًا.', 'You created many challenges today. Try tomorrow.')
          : t('تعذّر إنشاء التحدي. حاول مرة أخرى.', 'Could not create the challenge. Try again.');
        msg.className = 'ar-form-msg bad';
      });
    });
  }

  function loadHub() {
    root.innerHTML = '<div class="ar-top"><a class="ar-brand" href="/"><i></i>MD Nexa</a></div><div class="ar-state">' + esc(t('جارٍ تحميل الأرينا…', 'Loading the arena…')) + '</div>';
    S.readyPromise().then(function () {
      return Promise.all([
        fetch('/play/games.json').then(function (r) { return r.json(); }),
        S.rpc('my_challenges').catch(function () { return { ok: true, challenges: [] }; })
      ]);
    }).then(function (res) {
      hubHtml(res[0] || [], (res[1] && res[1].challenges) || []);
    }).catch(function () {
      root.innerHTML = '<div class="ar-state bad">' + esc(t('تعذّر تحميل الأرينا الآن.', 'The arena could not load right now.')) + '</div>';
    });
  }

  function init() {
    if (!S.enabled || !S.client) { soon(); return; }
    var q = new URLSearchParams(location.search);
    var code = q.get('c');
    if (code) loadChallenge(code, q.get('done') === '1');
    else loadHub();
    D.addEventListener('mdn:auth', function () {
      if (!q.get('c')) loadHub();
    });
  }
  S.readyPromise().then(init).catch(function () {
    root.innerHTML = '<div class="ar-state bad">' + esc(t('تعذّر تجهيز الجلسة. أعد تحميل الصفحة.', 'Could not set up the session. Reload the page.')) + '</div>';
  });
})();
