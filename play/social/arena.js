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
    var input = '<input type="text" readonly value="' + esc(url) + '" aria-label="' + esc(t('رابط التحدي', 'Challenge link')) + '" onclick="this.select()">';
    if (S.shareRow) {
      return '<div class="ar-share">' + input + '</div>' +
        S.shareRow(url, text, { pri: true, copy: t('انسخ الرابط', 'Copy link'), share: t('شارك', 'Share'), copied: t('نُسخ رابط التحدي ✓', 'Challenge link copied ✓') });
    }
    var wa = 'https://wa.me/?text=' + encodeURIComponent(text + ' ' + url);
    var tg = 'https://t.me/share/url?url=' + encodeURIComponent(url) + '&text=' + encodeURIComponent(text);
    return '<div class="ar-share">' + input +
      '<button type="button" class="ar-btn pri" data-act="copy-link">' + esc(t('انسخ الرابط', 'Copy link')) + '</button>' +
      '<a class="ar-btn" target="_blank" rel="noopener" href="' + wa + '">WhatsApp</a>' +
      '<a class="ar-btn" target="_blank" rel="noopener" href="' + tg + '">Telegram</a></div>';
  }

  function toggleListed(code, listed, btn) {
    btn.disabled = true;
    S.rpc('set_challenge_listed', { p_code: code, p_listed: listed }).then(function (d) {
      if (!d || !d.ok) throw { code: (d && d.error) || '' };
      S.toast(listed ? t('نُشر في التحديات المفتوحة ✓', 'Listed in open challenges ✓') : t('أُزيل من التحديات المفتوحة.', 'Removed from open challenges.'));
      loadChallenge(code);
    }).catch(function (e) {
      btn.disabled = false;
      var c = (e && e.code) || '';
      S.toast(c === 'need_account' ? t('انشره من حساب مؤكد (13+).', 'List it from a confirmed account (13+).')
        : c === 'not_ready' ? t('العب دورك أولًا ثم انشره.', 'Play your side first, then list it.')
        : t('تعذّر التحديث. حاول مرة أخرى.', 'Could not update. Try again.'), true);
    });
  }

  function renderChallenge(ch, code, doneFlag) {
    var role = (ch.viewer && ch.viewer.role) || 'guest';
    var next = ch.next_round;
    var isMine = role === 'creator' || role === 'opponent';
    var oppName = ch.opponent ? ch.opponent.display_name : '';
    var hostName = ch.creator ? ch.creator.display_name : '';
    var html = S.topBar('arena');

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
            '<div class="ar-listed-box">' +
            (ch.listed
              ? '<span class="ar-listed ok">' + esc(t('✓ منشور في التحديات المفتوحة — يظهر لكل اللاعبين المؤكدين.', '✓ Listed in open challenges — visible to every confirmed player.')) + '</span>' +
                '<button type="button" class="ar-link" data-act="unlist">' + esc(t('إزالة من القائمة', 'Remove from the open list')) + '</button>'
              : '<span class="ar-listed">' + esc(t('غير منشور في التحديات المفتوحة.', 'Not in the open list.')) + '</span>' +
                '<button type="button" class="ar-link" data-act="list">' + esc(t('انشره في التحديات المفتوحة (ابحث عن خصم)', 'List it in open challenges (find an opponent)')) + '</button>') +
            '</div>' +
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
    html += S.foot();
    root.innerHTML = html;
    if (S.paintTopAuth) S.paintTopAuth();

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
    var listBtn = root.querySelector('[data-act="list"]');
    if (listBtn) listBtn.addEventListener('click', function () { toggleListed(code, true, listBtn); });
    var unlistBtn = root.querySelector('[data-act="unlist"]');
    if (unlistBtn) unlistBtn.addEventListener('click', function () { toggleListed(code, false, unlistBtn); });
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
    root.innerHTML = S.topBar('arena') + '<div class="ar-state">' + esc(t('جارٍ تحميل التحدي…', 'Loading the challenge…')) + '</div>';
    S.readyPromise().then(function () {
      return S.rpc('get_challenge', { p_code: code });
    }).then(function (ch) {
      if (!ch || !ch.ok) throw new Error('not_found');
      renderChallenge(ch, code, doneFlag);
    }).catch(function (e) {
      var msg = (e && e.code === 'not_found') ? t('لم نجد هذا التحدي. ربما الرابط ناقص.', 'We could not find this challenge. The link may be incomplete.') :
        t('تعذّر تحميل التحدي الآن.', 'The challenge could not load right now.');
      root.innerHTML = S.topBar('arena') + '<div class="ar-state bad">' + esc(msg) + '<br><br><a class="ar-btn" href="' + arenaPath() + '">' + esc(t('كل التحديات', 'All challenges')) + '</a></div>';
    });
  }

  /* ------------------------------------------------------------------- hub */
  function hubHtml(games, mine, openList) {
    var me = S.me();
    var p = me && me.profile;
    var options = function (sel) {
      return games.map(function (g) {
        return '<option value="' + esc(g.slug) + '"' + (g.slug === sel ? ' selected' : '') + '>' + esc(g.title) + '</option>';
      }).join('');
    };
    var defs = games.slice(0, 3).map(function (g) { return g.slug; });
    var html = S.topBar('arena');
    html += '<section class="ar-hero"><p class="ar-eyebrow"><i></i>MD NEXA ARENA</p>' +
      '<h1 class="ar-h1">' + esc(t('تحدَّ صديقًا.', 'Challenge a friend.')) + ' <span>' + esc(t('ارفع اسمك.', 'Climb the arena.')) + '</span></h1>' +
      '<p class="ar-lead">' + esc(t('اختر لعبة أو ثلاثًا، سجّل نتيجتك أولًا، ثم أرسل رابطًا لصديق. من يسجّل نتيجة أعلى يأخذ النقاط والوسام. لا تحتاج أن يكون الطرفان متصلين في نفس اللحظة.',
        'Pick one game or three, post your score first, then send a link to a friend. Highest score takes the points and the badge. You do not need to be online at the same time.')) + '</p>' +
      '<div class="ar-tags"><span>' + esc(t('لعبة واحدة أو ثلاث', '1 game or best of 3')) + '</span><span>' + esc(t('الأعلى نتيجة يفوز', 'Highest score wins')) + '</span><span>' + esc(t('تلعب في وقتك', 'Play at your own time')) + '</span></div></section>';

    if (p) {
      var pLvl = Math.max(1, Number(p.level) || 1), pXp = Math.max(0, Number(p.xp) || 0);
      var pBase = 100 * (pLvl - 1) * (pLvl - 1), pNext = 100 * pLvl * pLvl;
      var pPct = pNext > pBase ? Math.max(0, Math.min(100, Math.round((pXp - pBase) / (pNext - pBase) * 100))) : 0;
      html += '<section class="ar-playerbar"><div class="ar-playerbar-main">' +
        '<span class="ar-ring"><img class="ar-av lg" alt="" src="' + esc(S.avatarUrl(p)) + '"></span>' +
        '<div class="ar-playerbar-id"><b>' + esc(p.display_name) + '</b>' +
        '<span class="ar-muted"><bdi dir="ltr">@' + esc(p.handle) + '</bdi> · ' + esc(t('مستوى', 'Level')) + ' ' + p.level + ' · ' + fmt(p.xp) + ' XP</span>' +
        '<div class="ar-progress" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="' + pPct + '" aria-label="' + esc(t('التقدّم إلى المستوى التالي', 'Progress to the next level')) + '"><i style="width:' + pPct + '%"></i></div></div></div>' +
        '<div class="ar-playerbar-act">' +
        (me.registered ? '' : '<button type="button" class="ar-btn sm pri" data-act="upgrade">' + esc(t('أنشئ حسابًا دائمًا', 'Create a permanent account')) + '</button>') +
        '<a class="ar-btn sm" href="' + esc(S.profileUrl(p.short_id)) + '">' + esc(t('ملفي العام', 'Public profile')) + '</a></div></div></section>';
    }

    html += '<section class="ar-steps" aria-label="' + esc(t('كيف يعمل', 'How it works')) + '">' +
      '<div class="ar-step"><i>1</i><span>' + esc(t('اختر لعبة أو ثلاثًا', 'Pick 1 or 3 games')) + '</span></div>' +
      '<div class="ar-step"><i>2</i><span>' + esc(t('العب وسجّل نتيجتك', 'Play and post your score')) + '</span></div>' +
      '<div class="ar-step"><i>3</i><span>' + esc(t('أرسل الرابط لصديق', 'Send the link to a friend')) + '</span></div>' +
      '<div class="ar-step"><i>4</i><span>' + esc(t('الأعلى نقاطًا يفوز', 'Highest score wins')) + '</span></div></section>';

    html += '<section class="ar-panel" id="ar-create"><div class="ar-panel-head"><span class="ar-stepno">01</span><div><h2 class="ar-h2">' + esc(t('تحدٍّ جديد', 'New challenge')) + '</h2>' +
      '<p class="ar-muted">' + esc(t('اختر اللعبة والمدة، ثم العب دورك أولًا.', 'Pick the game and the window, then play your turn first.')) + '</p></div></div>' +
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
      (me && me.registered ? '<label class="ar-check"><input type="checkbox" name="open" checked> <span>' + esc(t('انشره في التحديات المفتوحة ليبحث لك عن خصم', 'List it in open challenges so a rival can find you')) + '</span></label>' : '') +
      '<div class="ar-form-row"><button type="submit" class="ar-btn pri lg">' + esc(t('أنشئ التحدي وابدأ بلعب دورك', 'Create it and play your side')) + '</button><span class="ar-form-msg" role="status"></span></div>' +
      '<p class="ar-muted" style="margin:0">' + esc(t('لكل لاعب 5 محاولات كحد أقصى في الجولة، وتُحفظ أفضل نتيجة. النتائج والأوسمة يحسبها الخادم.', 'Each player gets up to 5 attempts per round and the best one counts. The server calculates results and badges.')) + '</p>' +
      '</form></section>';

    var openItems = openList || [];
    html += '<section class="ar-panel" id="ar-open-panel"><div class="ar-panel-head"><span class="ar-stepno">02</span><div><h2 class="ar-h2">' + esc(t('تحديات مفتوحة — ابحث عن خصم', 'Open challenges — find an opponent')) + '</h2>' +
      '<p class="ar-muted">' + esc(t('لاعبون مؤكدون سجّلوا نتائجهم ويبحثون عن منافس. اقبل تحديًا والعب فورًا دون رابط.', 'Confirmed players posted their scores and look for a rival. Accept one and play right away, no link needed.')) + '</p></div></div>' +
      '<div id="ar-open" aria-live="polite"><p class="ar-muted" style="margin:0">' + esc(t('جارٍ تحميل التحديات المفتوحة…', 'Loading open challenges…')) + '</p></div></section>';

    var liveCount = (mine || []).filter(function (c) { return c.status === 'draft' || c.status === 'open' || c.status === 'active'; }).length;
    var doneCount = (mine || []).filter(function (c) { return c.status === 'completed'; }).length;
    html += '<section class="ar-panel" id="ar-mine-panel"><div class="ar-panel-head"><span class="ar-stepno">03</span><div><h2 class="ar-h2">' + esc(t('تحدياتي', 'My challenges')) + '</h2></div></div>' +
      '<div class="ar-tabs" role="group" aria-label="' + esc(t('تصفية التحديات', 'Filter challenges')) + '">' +
      '<button type="button" data-f="all" class="on">' + esc(t('الكل', 'All')) + ' <b>' + (mine || []).length + '</b></button>' +
      '<button type="button" data-f="live">' + esc(t('نشطة', 'Active')) + ' <b>' + liveCount + '</b></button>' +
      '<button type="button" data-f="done">' + esc(t('مكتملة', 'Completed')) + ' <b>' + doneCount + '</b></button></div>' +
      '<div class="ar-list" id="ar-mine"></div></section>';
    html += S.foot();
    root.innerHTML = html;
    if (S.paintTopAuth) S.paintTopAuth();

    // my challenges list with filter tabs
    var listEl = D.getElementById('ar-mine');
    var allMine = mine || [];
    function paintMine(f) {
      var rows = allMine.filter(function (c) {
        if (f === 'live') return c.status === 'draft' || c.status === 'open' || c.status === 'active';
        if (f === 'done') return c.status === 'completed';
        return true;
      });
      if (!rows.length) {
        listEl.innerHTML = '<p class="ar-muted" style="margin:0">' + esc(allMine.length
          ? t('لا تحديات في هذه القائمة.', 'No challenges in this list.')
          : t('لا تحديات بعد. أنشئ أول تحدٍّ من الأعلى.', 'No challenges yet. Create your first one above.')) + '</p>';
        return;
      }
      listEl.innerHTML = rows.map(function (c) {
        var other = c.opponent;
        var title = (c.games || []).map(function (g) { return g.title; }).join(' · ') || c.mode;
        var res;
        if (c.status === 'completed') {
          var outcome = c.winner === 'draw' ? 'draw' : (c.winner === c.role ? 'win' : 'loss');
          res = '<i class="ar-res ' + outcome + '">' + esc(outcome === 'draw' ? t('تعادل', 'Draw') : outcome === 'win' ? t('فوز', 'Win') : t('خسارة', 'Loss')) + '</i>';
        } else {
          var stt = c.status === 'draft' ? ['wait', t('بانتظارك', 'Your turn')] : c.status === 'open' ? ['wait', t('بانتظار خصم', 'Waiting')] :
            c.status === 'active' ? ['wait', t('جارٍ', 'Live')] : ['off', c.status === 'expired' ? t('منتهي', 'Expired') : t('ملغى', 'Cancelled')];
          res = '<i class="ar-res ' + stt[0] + '">' + esc(stt[1]) + '</i>';
        }
        var pts = c.status === 'completed' ? fmt(c.points || 0) + ' – ' + fmt(c.their_points || 0) : '';
        return '<a class="ar-item" href="' + arenaPath() + '?c=' + encodeURIComponent(c.code) + '">' +
          '<span class="ar-item-ic" aria-hidden="true">⚔</span>' +
          '<span class="ar-nm"><b>' + esc(title) + '</b><small>' + esc((other ? t('مع ', 'vs ') + other.display_name : t('رابط مفتوح', 'Open link')) + (c.listed && (c.status === 'draft' || c.status === 'open') ? ' · ' + t('منشور للعموم', 'Listed') : '') + ' · ' + S.dateStr(c.created_at)) + '</small></span>' +
          '<span class="ar-val">' + res + (pts ? '<small>' + pts + '</small>' : '') + '</span></a>';
      }).join('');
    }
    paintMine('all');
    root.querySelectorAll('#ar-mine-panel .ar-tabs button').forEach(function (b) {
      b.addEventListener('click', function () {
        root.querySelectorAll('#ar-mine-panel .ar-tabs button').forEach(function (x) { x.classList.toggle('on', x === b); });
        paintMine(b.getAttribute('data-f') || 'all');
      });
    });

    // open challenges lobby
    var openEl = D.getElementById('ar-open');
    function paintOpen() {
      if (!openItems.length) {
        openEl.innerHTML = '<p class="ar-muted" style="margin:0">' + esc(t('لا تحديات مفتوحة الآن. أنشئ تحديًا وفعّل خيار النشر في التحديات المفتوحة ليجدك خصم.', 'No open challenges right now. Create one and tick "list it in open challenges" so a rival can find you.')) + '</p>';
        return;
      }
      openEl.innerHTML = openItems.map(function (o) {
        var cr = o.creator || {};
        var gs = (o.games || []).map(function (g) { return g.title; }).join(' · ');
        var meta = (o.mode === 'single' && o.score_to_beat != null ? t('نتيجة تتجاوزها: ', 'Score to beat: ') + fmt(o.score_to_beat) + ' · ' : '') +
          t('ينتهي ', 'Ends ') + S.dateStr(o.expires_at);
        return '<div class="ar-open-row">' +
          '<img class="ar-av" alt="" src="' + esc(S.avatarUrl(cr)) + '" loading="lazy">' +
          '<div class="ar-open-info"><b>' + esc(cr.display_name || '') + ' <small><bdi dir="ltr">@' + esc(cr.handle || '') + '</bdi> · ' + esc(t('مستوى', 'Lv')) + ' ' + esc(cr.level || 1) + '</small></b>' +
          '<span>' + esc(gs) + '</span><small>' + esc(meta) + '</small></div>' +
          '<button type="button" class="ar-btn sm pri" data-accept="' + esc(o.code) + '">' + esc(t('اقبل التحدي', 'Accept')) + '</button></div>';
      }).join('');
    }
    paintOpen();
    openEl.addEventListener('click', function (e) {
      var b = e.target && e.target.closest ? e.target.closest('[data-accept]') : null;
      if (!b) return;
      e.preventDefault();
      function needAccount() {
        S.toast(t('أنشئ حسابًا مؤكدًا (13+) لتقبل التحديات المفتوحة.', 'Create a confirmed account (13+) to accept open challenges.'), true);
        if (S.openAuth) S.openAuth('register');
      }
      var cur = S.me();
      if (!cur || !cur.profile || !cur.registered) { needAccount(); return; }
      var code = b.getAttribute('data-accept');
      b.disabled = true;
      S.rpc('accept_open_challenge', { p_code: code }).then(function (d) {
        if (!d || !d.ok) throw { code: (d && d.error) || '' };
        location.href = playLink(d.next_round, d.code);
      }).catch(function (err) {
        b.disabled = false;
        var c = (err && err.code) || '';
        if (c === 'need_account') { needAccount(); }
        else if (c === 'taken' || c === 'not_open' || c === 'expired' || c === 'not_ready') {
          S.toast(t('سبقك لاعب إلى هذا التحدي أو انتهى.', 'Another player took this challenge, or it ended.'), true);
          loadHub();
        } else if (c === 'own') { S.toast(t('هذا تحديك أنت.', 'This is your own challenge.'), true); }
        else { S.toast(t('تعذّر قبول التحدي الآن.', 'Could not accept the challenge right now.'), true); }
      });
    });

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
      var useOpen = !!(me && me.registered) && fd.get('open') === 'on';
      S.rpc(useOpen ? 'create_open_challenge' : 'create_challenge', { p_slugs: slugs, p_days: parseInt(fd.get('days') || '7', 10) }).then(function (d) {
        if (!d || !d.ok) throw { code: (d && d.error) || '' };
        var rd = d.rounds[0];
        location.href = playLink(rd, d.code);
      }).catch(function (err) {
        btn.disabled = false;
        var code = (err && err.code) || '';
        msg.textContent = code === 'rate_limit' ? t('أنشأت تحديات كثيرة اليوم. جرّب غدًا.', 'You created many challenges today. Try tomorrow.')
          : code === 'need_account' ? t('أنشئ حسابًا مؤكدًا (13+) للنشر في التحديات المفتوحة.', 'Create a confirmed account (13+) to list in open challenges.')
          : t('تعذّر إنشاء التحدي. حاول مرة أخرى.', 'Could not create the challenge. Try again.');
        msg.className = 'ar-form-msg bad';
      });
    });
  }

  function loadHub() {
    root.innerHTML = (S.topBar ? S.topBar('arena') : '') + '<div class="ar-state">' + esc(t('جارٍ تحميل الأرينا…', 'Loading the arena…')) + '</div>';
    S.readyPromise().then(function () {
      return Promise.all([
        fetch('/play/games.json').then(function (r) { return r.json(); }),
        S.rpc('my_challenges').catch(function () { return { ok: true, challenges: [] }; }),
        S.rpc('list_open_challenges', { p_limit: 12 }).catch(function () { return []; })
      ]);
    }).then(function (res) {
      hubHtml(res[0] || [], (res[1] && res[1].challenges) || [], Array.isArray(res[2]) ? res[2] : []);
    }).catch(function () {
      root.innerHTML = (S.topBar ? S.topBar('arena') : '') + '<div class="ar-state bad">' + esc(t('تعذّر تحميل الأرينا الآن.', 'The arena could not load right now.')) + '</div>';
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
