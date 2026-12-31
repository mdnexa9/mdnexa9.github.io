/* MD Nexa Arena — "top arena players" widget under the weekly board on
 * /play/leaderboard/ and /ar/play/leaderboard/. Loads from the social RPC.
 * Does nothing when the social layer is disabled. */
(function () {
  'use strict';
  var W = window, D = document;
  var S = W.MDNSocial;
  if (!S || !S.enabled) return;
  var AR = (D.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0;
  function t(ar, en) { return AR ? ar : en; }
  function esc(v) { return S.esc(v); }
  function fmt(n) { return Number(n || 0).toLocaleString('en-US'); }

  function mount(list) {
    var main = D.querySelector('main.wrap') || D.querySelector('main') || D.body;
    if (D.getElementById('ar-board-root')) return;
    var box = D.createElement('div');
    box.id = 'ar-board-root';
    box.className = 'ar-board';
    var top3 = list.slice(0, 3);
    var podium = '', restHtml = '';
    if (top3.length === 3) {
      podium = '<div class="ar-podium">' + top3.map(function (p, i) {
        return '<a class="ar-pod p' + (i + 1) + '" href="' + esc(S.profileUrl(p.short_id)) + '">' +
          '<span class="ar-pod-rank">' + (i + 1) + '</span>' +
          '<img class="ar-av lg" alt="" src="' + esc(S.avatarUrl(p)) + '" loading="lazy">' +
          '<b>' + esc(p.display_name) + '</b>' +
          '<small>@' + esc(p.handle) + ' · ' + esc(t('مستوى', 'Lv')) + ' ' + esc(p.level) + '</small>' +
          '<span class="ar-pod-xp">' + fmt(p.xp) + ' XP</span></a>';
      }).join('') + '</div>';
    }
    var rest = top3.length === 3 ? list.slice(3) : list;
    var startRank = top3.length === 3 ? 4 : 1;
    if (rest.length) {
      restHtml = '<div class="ar-list">' + rest.map(function (p, j) {
        var i = startRank - 1 + j;
        return '<a class="ar-item" href="' + esc(S.profileUrl(p.short_id)) + '">' +
          '<span class="ar-rank">' + (i + 1) + '</span>' +
          '<img class="ar-av" alt="" src="' + esc(S.avatarUrl(p)) + '" loading="lazy">' +
          '<span class="ar-nm"><b>' + esc(p.display_name) + '</b><small>@' + esc(p.handle) + ' · ' + esc(t('مستوى', 'Lv')) + ' ' + esc(p.level) + (p.wins ? ' · ⚔ ' + fmt(p.wins) : '') + '</small></span>' +
          '<span class="ar-val">' + fmt(p.xp) + '<small>XP</small></span></a>';
      }).join('') + '</div>';
    }
    var items = list.length ? podium + restHtml
      : '<p class="ar-muted" style="margin:0">' + esc(t('لا لاعبين على لوحة الأرينا بعد — كن الأول.', 'No arena players yet — be the first.')) + '</p>';
    box.innerHTML = '<section class="ar-panel"><div class="ar-row ar-sp"><h2 class="ar-h2" style="margin:0">' + esc(t('أفضل لاعبي الأرينا', 'Top arena players')) + '</h2>' +
      '<div class="ar-row"><a class="ar-btn sm" href="' + (AR ? '/ar/play/p/' : '/play/p/') + '">' + esc(t('كل اللاعبين', 'All players')) + '</a>' +
      '<a class="ar-btn sm pri" href="' + (AR ? '/ar/play/c/' : '/play/c/') + '">' + esc(t('⚔ ابدأ تحديًا', '⚔ Start a challenge')) + '</a></div></div>' +
      '<p class="ar-muted" style="margin:6px 0 10px">' + esc(t('حسابات مؤكدة فقط، مرتّبون حسب نقاط الخبرة من اللعب والتحديات والتعليقات.', 'Confirmed accounts only, ranked by XP from play, challenges and comments.')) + '</p>' +
      items + '</section>';
    main.appendChild(box);
  }

  S.readyPromise().then(function () {
    return S.rpc('leaderboard_players', { p_limit: 10 });
  }).then(function (d) {
    var list = (d && d.players) || [];
    // The RPC may return the array directly.
    if (Array.isArray(d)) list = d;
    mount(list);
  }).catch(function () {});
})();
