/* MD Nexa Arena — public player profile (/play/p/ and /ar/play/p/, ?u=<short_id|handle>).
 * Shows the public card, record, badges, best scores, favourites and recent
 * challenges. Private profiles hide everything from other visitors; the owner
 * still sees their own page. */
(function () {
  'use strict';
  var W = window, D = document;
  var S = W.MDNSocial;
  var root = D.getElementById('profile-view');
  if (!root) return;
  var AR = (D.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0;
  function t(ar, en) { return AR ? ar : en; }
  function esc(v) { return S && S.esc ? S.esc(v) : String(v == null ? '' : v); }
  function fmt(n) { return Number(n || 0).toLocaleString('en-US'); }

  function topBar() {
    if (S && S.topBar) return S.topBar('players');
    return '<div class="ar-top"><a class="ar-brand" href="/"><i></i>MD Nexa</a><nav>' +
      '<a href="' + (AR ? '/ar/play/' : '/play/') + '">' + esc(t('الألعاب', 'Games')) + '</a>' +
      '<a href="' + (AR ? '/ar/play/leaderboard/' : '/play/leaderboard/') + '">' + esc(t('الصدارة', 'Leaderboard')) + '</a>' +
      '<a href="' + (AR ? '/ar/play/c/' : '/play/c/') + '">' + esc(t('التحديات', 'Challenges')) + '</a></nav></div>';
  }
  function soon() {
    root.innerHTML = topBar() + '<h1 class="ar-h1">' + esc(t('ملف اللاعب', 'Player profile')) + ' <span>' + esc(t('قريبًا', 'coming soon')) + '</span></h1>' +
      '<p class="ar-lead">' + esc(t('الملفات العامة تُفتح مع منصة اللاعبين. حتى ذلك الحين كل الألعاب تعمل كما هي.', 'Public profiles open with the player platform. Until then every game works as before.')) + '</p>';
  }
  if (!S || !S.enabled) { soon(); return; }

  function playerHref(p) { return (AR ? '/ar' : '') + '/play/p/?u=' + encodeURIComponent(p.short_id); }

  var directory = { all: null, q: '', shown: 25, failed: false };

  function dirMatch(p, q) {
    var s = q.toLowerCase().replace(/^@/, '');
    return String(p.display_name || '').toLowerCase().indexOf(s) >= 0 ||
      String(p.handle || '').toLowerCase().indexOf(s) >= 0 ||
      String(p.short_id || '').toLowerCase().indexOf(s) >= 0;
  }

  function dirBoardHtml() {
    if (directory.failed) return '<div class="ar-state bad">' + esc(t('تعذّر تحميل اللاعبين الآن.', 'The players could not load right now.')) + '</div>';
    var all = directory.all || [];
    if (!all.length) {
      return '<div class="ar-state">' + esc(t('لا لاعبين بحساب مؤكد بعد — كن أول من يفتح بطاقته.', 'No confirmed players yet — be the first to open a card.')) + '</div>' +
        '<p style="margin:0"><a class="ar-btn pri" href="' + (AR ? '/ar/play/me/' : '/play/me/') + '">' + esc(t('افتح بطاقتي', 'Open my player card')) + '</a></p>';
    }
    var me = S.me();
    var myId = me && me.profile ? me.profile.short_id : '';
    var q = directory.q.trim();
    var list = q ? all.filter(function (p) { return dirMatch(p, q); }) : all;
    if (!list.length) {
      return '<div class="ar-state">' + esc(t('لا لاعب بهذا الاسم. جرّب اسمًا آخر أو استخدم البحث برمز الملف.', 'No player matches that name. Try another name or use the profile code search.')) + '</div>';
    }
    var podium = '', rest = list, start = 1;
    if (!q && list.length >= 3) {
      var top3 = list.slice(0, 3);
      rest = list.slice(3); start = 4;
      podium = '<div class="ar-podium">' + top3.map(function (p, i) {
        return '<a class="ar-pod p' + (i + 1) + '" href="' + esc(playerHref(p)) + '">' +
          '<span class="ar-pod-rank">' + (i + 1) + '</span>' +
          '<img class="ar-av lg" alt="" src="' + esc(S.avatarUrl(p)) + '" loading="lazy">' +
          '<b>' + esc(p.display_name) + '</b>' +
          '<small>@' + esc(p.handle) + ' · ' + esc(t('مستوى', 'Lv')) + ' ' + esc(p.level) + '</small>' +
          '<span class="ar-pod-xp">' + fmt(p.xp) + ' XP</span></a>';
      }).join('') + '</div>';
    }
    var visible = rest.slice(0, directory.shown);
    var rows = visible.map(function (p, j) {
      var i = start - 1 + j;
      return '<a class="ar-item" href="' + esc(playerHref(p)) + '">' +
        '<span class="ar-rank">' + (i + 1) + '</span>' +
        '<img class="ar-av" alt="" src="' + esc(S.avatarUrl(p)) + '" loading="lazy">' +
        '<span class="ar-nm"><b>' + esc(p.display_name) + (myId && p.short_id === myId ? ' <i class="ar-pill">' + esc(t('أنت', 'You')) + '</i>' : '') + '</b>' +
        '<small>@' + esc(p.handle) + ' · ' + esc(t('مستوى', 'Lv')) + ' ' + esc(p.level) + (p.wins ? ' · ⚔ ' + fmt(p.wins) + ' ' + esc(t('فوز', 'wins')) : '') + '</small></span>' +
        '<span class="ar-val">' + fmt(p.xp) + '<small>XP</small></span></a>';
    }).join('');
    var more = rest.length > visible.length
      ? '<p class="ar-more"><button type="button" class="ar-btn" id="pf-more">' + esc(t('أظهر المزيد', 'Show more')) + ' (' + fmt(rest.length - visible.length) + ')</button></p>' : '';
    return podium + (rows ? '<div class="ar-list">' + rows + '</div>' : '') + more;
  }

  function searchPage(prefill) {
    root.innerHTML = topBar() +
      '<section class="ar-hero"><p class="ar-eyebrow"><i></i>MD NEXA ARENA · ' + esc(t('اللاعبون', 'PLAYERS')) + '</p>' +
      '<h1 class="ar-h1">' + esc(t('ابحث عن لاعب.', 'Find a player.')) + ' <span>' + esc(t('افتح بطاقته.', 'Open their card.')) + '</span></h1>' +
      '<p class="ar-lead">' + esc(t('كل بطاقات اللاعبين العامة للحسابات المؤكدة في مكان واحد: المستوى والخبرة والأوسمة وأفضل النتائج وسجل التحديات. ابحث بالمعرّف أو رمز الملف، أو اختر لاعبًا من اللوحة.', 'Every public player card for confirmed accounts in one place: level, XP, badges, best scores and challenge record. Search by handle or profile code, or pick a player from the board.')) + '</p>' +
      '<div class="ar-tags"><span>' + esc(t('المستوى وXP', 'Level & XP')) + '</span><span>' + esc(t('الأوسمة', 'Badges')) + '</span><span>' + esc(t('سجل التحديات', 'Challenge record')) + '</span></div></section>' +
      '<section class="ar-panel"><div class="ar-panel-head"><span class="ar-stepno">01</span><div><h2 class="ar-h2">' + esc(t('ابحث عن لاعب', 'Find a player')) + '</h2></div></div>' +
      '<form class="ar-form" id="pf-find" novalidate><label>' + esc(t('اسم المستخدم أو رمز الملف', 'Handle or profile code')) +
      '<input type="text" name="key" autocomplete="off" spellcheck="false" placeholder="' + esc(t('مثال: @nexa أو 8k2m4q', 'e.g. @nexa or 8k2m4q')) + '" value="' + esc(prefill || '') + '"></label>' +
      '<div class="ar-form-row"><button type="submit" class="ar-btn pri">' + esc(t('افتح الملف', 'Open profile')) + '</button><span class="ar-form-msg bad" role="status"></span></div></form></section>' +
      '<section class="ar-panel"><div class="ar-panel-head"><span class="ar-stepno">02</span><div><h2 class="ar-h2">' + esc(t('أفضل اللاعبين', 'Top players')) + '</h2>' +
      '<p class="ar-muted">' + esc(t('حسابات مؤكدة فقط (13+)، مرتّبون حسب نقاط الخبرة من اللعب والتحديات والتعليقات.', 'Confirmed accounts only (13+), ranked by XP from play, challenges and comments.')) + '</p></div></div>' +
      '<div class="ar-form"><label>' + esc(t('ابحث في القائمة', 'Search the list')) +
      '<input type="search" id="pf-filter" autocomplete="off" placeholder="' + esc(t('الاسم أو @المعرّف', 'Name or @handle')) + '"></label></div>' +
      '<div id="pf-board" aria-live="polite"><p class="ar-muted" style="margin:0">' + esc(t('جارٍ تحميل اللاعبين…', 'Loading players…')) + '</p></div>' +
      '<p style="margin:14px 0 0"><a class="ar-btn sm" href="' + (AR ? '/ar/play/leaderboard/' : '/play/leaderboard/') + '">' + esc(t('لوحة الصدارة الأسبوعية', 'Weekly leaderboard')) + '</a></p></section>' +
      (S.foot ? S.foot() : '');
    if (S.paintTopAuth) S.paintTopAuth();
    var f = D.getElementById('pf-find');
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var v = String(f.key.value || '').trim();
      if (!v) { f.querySelector('.ar-form-msg').textContent = t('اكتب اسم المستخدم أو الرمز.', 'Type a handle or code.'); return; }
      location.href = (AR ? '/ar' : '') + '/play/p/?u=' + encodeURIComponent(v);
    });
    var box = D.getElementById('pf-board');
    var filter = D.getElementById('pf-filter');
    function paint() { if (box) box.innerHTML = dirBoardHtml(); }
    filter.addEventListener('input', function () { directory.q = filter.value || ''; directory.shown = 25; paint(); });
    if (box) box.addEventListener('click', function (e) {
      var more = e.target && e.target.closest ? e.target.closest('#pf-more') : null;
      if (!more) return;
      e.preventDefault();
      directory.shown += 25;
      paint();
      var again = D.getElementById('pf-more');
      if (again && again.focus) again.focus();
    });
    S.readyPromise().then(function () {
      return S.rpc('leaderboard_players', { p_limit: 100 });
    }).then(function (d) {
      directory.all = Array.isArray(d) ? d : ((d && d.players) || []);
      directory.failed = false;
      paint();
    }).catch(function () {
      directory.failed = true;
      paint();
    });
  }

  function badgeHtml(b) {
    var title = AR ? (b.title_ar || b.title_en) : (b.title_en || b.title_ar);
    var desc = AR ? (b.desc_ar || b.desc_en) : (b.desc_en || b.desc_ar);
    return '<div class="ar-badge' + (b.earned ? ' earned' : '') + '" title="' + esc(desc || '') + '">' +
      '<span class="ic">' + esc(b.icon || '🏅') + '</span><b>' + esc(title || b.code) + '</b>' +
      (b.earned ? '' : '') + '</div>';
  }

  function levelProgress(p) {
    var lvl = Math.max(1, Number(p.level) || 1);
    var xp = Math.max(0, Number(p.xp) || 0);
    var base = 100 * (lvl - 1) * (lvl - 1);
    var next = 100 * lvl * lvl;
    var pct = next > base ? Math.max(0, Math.min(100, Math.round((xp - base) / (next - base) * 100))) : 0;
    var left = Math.max(0, next - xp);
    return '<div class="ar-progress" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="' + pct + '" aria-label="' + esc(t('التقدّم إلى المستوى التالي', 'Progress to the next level')) + '"><i style="width:' + pct + '%"></i></div>' +
      '<span class="ar-muted ar-progress-lbl">' + esc(t(fmt(left) + ' XP إلى المستوى ' + (lvl + 1), fmt(left) + ' XP to level ' + (lvl + 1))) + '</span>';
  }

  function render(d) {
    var p = d.profile, r = d.record || {}, badges = d.badges || [], bests = d.bests || [], favs = d.favorites || [], recent = d.recent || [];
    var earned = badges.filter(function (b) { return b.earned; }).length;
    var isSelf = !!(d.viewer && d.viewer.is_self);
    var me = S.me();
    var viewerReg = !!(me && me.registered);
    var purl = location.origin + S.profileUrl(p.short_id);
    var shareText = t('بطاقة اللاعب ' + p.display_name + ' (@' + p.handle + ') على MD Nexa Arena — المستوى ' + p.level + ' و' + earned + ' أوسمة',
      'Player card of ' + p.display_name + ' (@' + p.handle + ') on MD Nexa Arena — Level ' + p.level + ' with ' + earned + ' badges');
    try { document.title = p.display_name + ' (@' + p.handle + ') — MD Nexa Arena'; } catch (e) {}
    var html = topBar();
    html += '<section class="ar-hero-card"><div class="ar-hero-main">' +
      '<span class="ar-ring"><img class="ar-av xl" alt="" src="' + esc(S.avatarUrl(p)) + '"></span>' +
      '<div class="ar-hero-id">' +
      '<p class="ar-eyebrow"><i></i>' + esc(t('بطاقة لاعب', 'Player card')) + '</p>' +
      '<h1 class="ar-name-h1">' + esc(p.display_name) + '</h1>' +
      '<div class="ar-handle"><bdi dir="ltr">@' + esc(p.handle) + '</bdi> · <bdi dir="ltr">#' + esc(String(p.short_id).toUpperCase()) + '</bdi></div>' +
      '<div class="ar-chips"><i class="ar-chip">' + esc(t('مستوى', 'Level')) + ' ' + esc(p.level) + '</i>' +
      '<i class="ar-chip">' + fmt(p.xp) + ' XP</i>' +
      (p.streak_days > 0 ? '<i class="ar-chip">🔥 ' + esc(p.streak_days) + ' ' + esc(t('يوم متتالي', 'day streak')) + '</i>' : '') +
      '<i class="ar-chip">' + esc(t('انضم', 'Joined')) + ' ' + esc(S.dateStr(p.created_at)) + '</i></div>' +
      '<div class="ar-xpwrap">' + levelProgress(p) + '</div></div></div>' +
      '<div class="ar-share">' +
      (isSelf
        ? '<a class="ar-btn pri" href="' + (AR ? '/ar/play/me/' : '/play/me/') + '">' + esc(t('إدارة حسابي وملفي', 'Manage my account and profile')) + '</a>'
        : '<a class="ar-btn pri" href="' + (AR ? '/ar/play/c/' : '/play/c/') + '">' + esc(t('⚔ تحدَّ هذا اللاعب', '⚔ Challenge this player')) + '</a>') +
      '<button type="button" class="ar-btn" id="pf-copy">' + esc(t('انسخ رابط الملف', 'Copy profile link')) + '</button>' +
      '<a class="ar-btn" target="_blank" rel="noopener" href="https://wa.me/?text=' + encodeURIComponent(shareText + ' ' + purl) + '">WhatsApp</a>' +
      '<a class="ar-btn" target="_blank" rel="noopener" href="https://t.me/share/url?url=' + encodeURIComponent(purl) + '&text=' + encodeURIComponent(shareText) + '">Telegram</a>' +
      '<a class="ar-btn" target="_blank" rel="noopener nofollow" href="https://twitter.com/intent/tweet?text=' + encodeURIComponent(shareText) + '&url=' + encodeURIComponent(purl) + '">X</a>' +
      '<button type="button" class="ar-btn" data-share-native data-url="' + esc(purl) + '" data-text="' + esc(shareText) + '">' + esc(t('شارك الملف', 'Share profile')) + '</button>' +
      (isSelf ? '' : '<button type="button" class="ar-btn" id="pf-copy-name">' + esc(t('انسخ اسم المستخدم', 'Copy handle')) + '</button>') +
      (!isSelf && !viewerReg ? '<button type="button" class="ar-btn" id="pf-join">' + esc(t('أنشئ بطاقتك أنت أيضًا', 'Create your own player card')) + '</button>' : '') +
      '</div></section>';

    html += '<div class="ar-card"><h2 class="ar-h2" style="margin-top:0">' + esc(t('السجل', 'Record')) + '</h2><div class="ar-stat-grid">' +
      '<div class="ar-stat win"><b>' + fmt(r.wins) + '</b><small>' + esc(t('فوز', 'Wins')) + '</small></div>' +
      '<div class="ar-stat loss"><b>' + fmt(r.losses) + '</b><small>' + esc(t('خسارة', 'Losses')) + '</small></div>' +
      '<div class="ar-stat draw"><b>' + fmt(r.draws) + '</b><small>' + esc(t('تعادل', 'Draws')) + '</small></div>' +
      '<div class="ar-stat rate"><b>' + fmt(r.win_rate) + '%</b><small>' + esc(t('نسبة الفوز', 'Win rate')) + '</small></div>' +
      '<div class="ar-stat"><b>' + fmt(p.games_played) + '</b><small>' + esc(t('لعبة لعبها', 'Games played')) + '</small></div>' +
      '</div><p class="ar-muted" style="margin:10px 0 0">' + esc(r.played > 0 ? t('من ' + r.played + ' تحديًا مكتملًا.', 'From ' + r.played + ' completed challenges.') : t('لم يكمل تحديات بعد. أنشئ تحديًا وشاركه.', 'No completed challenges yet. Create one and share it.')) + '</p></div>';

    html += '<div class="ar-card"><h2 class="ar-h2" style="margin-top:0">' + esc(t('الأوسمة', 'Badges')) + ' <span class="ar-pill">' + earned + ' / ' + badges.length + '</span></h2>' +
      '<div class="ar-badges">' + badges.map(badgeHtml).join('') + '</div></div>';

    html += '<div class="ar-card"><h2 class="ar-h2" style="margin-top:0">' + esc(t('أفضل النتائج', 'Best scores')) + '</h2>';
    if (bests.length) {
      html += '<div class="ar-list">' + bests.map(function (b, i) {
        return '<a class="ar-item" href="' + (AR ? '/ar' : '') + '/play/' + encodeURIComponent(b.slug) + '/">' +
          '<span class="ar-rank' + (i < 3 ? ' p' + (i + 1) : '') + '">' + (i + 1) + '</span>' +
          '<span class="ar-nm"><b>' + esc(b.title) + '</b><small>' + esc(b.slug) + '</small></span>' +
          '<span class="ar-val">' + fmt(b.score) + '</span></a>';
      }).join('') + '</div>';
    } else {
      html += '<p class="ar-muted" style="margin:0">' + esc(t('لا نتائج محفوظة بعد.', 'No saved scores yet.')) + '</p>';
    }
    html += '</div>';

    if (favs.length) {
      html += '<div class="ar-card"><h2 class="ar-h2" style="margin-top:0">' + esc(t('ألعابه المفضلة', 'Favourite games')) + '</h2><div class="ar-chips" style="gap:8px">' +
        favs.map(function (g) { return '<a class="ar-chip" style="text-decoration:none;padding:6px 12px" href="' + (AR ? '/ar' : '') + '/play/' + encodeURIComponent(g.slug) + '/">' + esc(g.title) + '</a>'; }).join('') +
        '</div></div>';
    }

    html += '<div class="ar-card"><h2 class="ar-h2" style="margin-top:0">' + esc(t('آخر التحديات', 'Recent challenges')) + '</h2>';
    if (recent.length) {
      html += '<div class="ar-list">' + recent.map(function (c) {
        var res = c.result === 'win' ? '<span class="ar-tag-win">' + esc(t('فوز', 'Win')) + '</span>' :
          c.result === 'draw' ? '<span class="ar-tag-draw">' + esc(t('تعادل', 'Draw')) + '</span>' :
          '<span class="ar-tag-loss">' + esc(t('خسارة', 'Loss')) + '</span>';
        var opp = c.opponent ? t('ضد ', 'vs ') + c.opponent.display_name : t('تحدي', 'Challenge');
        return '<a class="ar-item" href="' + (AR ? '/ar/play/c/' : '/play/c/') + '?c=' + encodeURIComponent(c.code) + '">' +
          '<span class="ar-item-ic" aria-hidden="true">⚔</span>' +
          '<span class="ar-nm"><b>' + esc(opp) + '</b><small>' + esc((c.mode === 'series' ? t('سلسلة 3 ألعاب', 'Best of 3') : t('لعبة واحدة', 'Single game')) + ' · ' + S.dateStr(c.completed_at)) + '</small></span>' +
          '<span class="ar-val">' + res + '</span></a>';
      }).join('') + '</div>';
    } else {
      html += '<p class="ar-muted" style="margin:0">' + esc(t('لا تحديات مكتملة بعد.', 'No completed challenges yet.')) + '</p>';
    }
    html += '</div>';
    html += '<p><a class="ar-btn" href="' + (AR ? '/ar/play/' : '/play/') + '">' + esc(t('← كل الألعاب', '← All games')) + '</a> ' +
      '<a class="ar-btn" href="' + (AR ? '/ar/play/leaderboard/' : '/play/leaderboard/') + '">' + esc(t('لوحة الصدارة', 'Leaderboard')) + '</a></p>';
    html += S.foot();
    root.innerHTML = html;

    var cp = D.getElementById('pf-copy');
    if (cp) cp.addEventListener('click', function () {
      S.copy(S.profileUrl(p.short_id)).then(function () { S.toast(t('نُسخ رابط الملف ✓', 'Profile link copied ✓')); });
    });
    var cn = D.getElementById('pf-copy-name');
    if (cn) cn.addEventListener('click', function () {
      S.copy('@' + p.handle).then(function () { S.toast(t('نُسخ اسم المستخدم ✓', 'Handle copied ✓')); });
    });
    var join = D.getElementById('pf-join');
    if (join) join.addEventListener('click', function () { S.openAuth('register'); });
  }

  function load(key) {
    root.innerHTML = topBar() + '<div class="ar-state">' + esc(t('جارٍ تحميل الملف…', 'Loading the profile…')) + '</div>';
    S.readyPromise().then(function () {
      if (!S.client) { soon(); return Promise.reject(new Error('disabled')); }
      return S.rpc('get_public_profile', { p_key: key });
    }).then(render).catch(function (e) {
      if (!S.client) return;
      var code = (e && e.code) || '';
      if (code === 'private') {
        root.innerHTML = topBar() + '<div class="ar-state bad">' + esc(t('هذا الملف خاص.', 'This profile is private.')) + '</div>' +
          '<p><a class="ar-btn" href="' + (AR ? '/ar/play/p/' : '/play/p/') + '">' + esc(t('ابحث عن لاعب آخر', 'Find another player')) + '</a></p>';
        return;
      }
      root.innerHTML = topBar() + '<div class="ar-state bad">' + esc(code === 'not_found' ? t('لم نجد هذا اللاعب. تأكد من اسم المستخدم أو الرمز.', 'We could not find that player. Check the handle or code.') : t('تعذّر تحميل الملف الآن.', 'The profile could not load right now.')) + '</div>' +
        '<div class="ar-card"><form class="ar-form" id="pf-find" novalidate><label>' + esc(t('اسم المستخدم أو رمز الملف', 'Handle or profile code')) +
        '<input type="text" name="key" autocomplete="off" spellcheck="false" value="' + esc(key) + '"></label>' +
        '<div class="ar-form-row"><button type="submit" class="ar-btn pri">' + esc(t('افتح الملف', 'Open profile')) + '</button></div></form></div>';
      var f = D.getElementById('pf-find');
      if (f) f.addEventListener('submit', function (ev) {
        ev.preventDefault();
        location.href = (AR ? '/ar' : '') + '/play/p/?u=' + encodeURIComponent(String(f.key.value || '').trim());
      });
    });
  }

  var q = new URLSearchParams(location.search);
  var key = q.get('u') || q.get('h');
  if (key) load(key);
  else searchPage('');
  /* keep the header account chip and bell after every re-render */
  if (W.MutationObserver && S && S.paintTopAuth) {
    new W.MutationObserver(function () {
      var box = root.querySelector('[data-ar-top-auth]');
      if (box && !box.firstChild) S.paintTopAuth();
    }).observe(root, { childList: true });
  }
})();
