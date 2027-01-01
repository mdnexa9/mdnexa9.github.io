/* MD Nexa arcade — player profile page (/play/me/ and /ar/play/me/).
 * Draws every local part of the player's progress in one place: level, XP,
 * coins, streak, badges (shareable cards), favourite games, continue playing,
 * best scores, daily + weekly quests, the theme shop and a transfer code to
 * move progress between devices.
 */
(function () {
  'use strict';
  var W = window, D = document;
  var ROOT = D.getElementById('mdn-profile');
  if (!ROOT) return;
  var AR = (D.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0;
  var BASE = 'https://mdnexa.online';
  var K_FAVS = 'mdn:favs:v1', K_RECENT = 'mdn:recent:v1';
  var ALLOW = ['mdn:xp', 'mdn:coins', 'mdn:qdays:v1', 'mdn:qclaim:v1', 'mdn:theme', 'mdn:themes',
    'mdn:favs:v1', 'mdn:recent:v1', 'mdn:daily:hist', 'mdn:daily:streak', 'mdn:name', 'mdn:coin:day', 'mdn:avatar'];
  var ALLOW_PREFIX = ['mdn:best:', 'mdn:lb:'];

  var S = AR ? {
    kicker: 'ملف اللاعب', title: 'ملفك', changeName: 'تغيير الاسم', guest: 'لاعب',
    level: 'المستوى', points: 'نقطة', streak: 'سلسلة الأيام', streakUnit: 'يوم', coins: 'عملة',
    games: 'ألعاب لعبتها', rounds: 'جولة', badges: 'الأوسمة', favs: 'المفضلة', best: 'أفضل نتيجة',
    profile: 'ملفي', daily: 'تحدّي اليوم', arcade: 'كل الألعاب', back: 'العودة للأركيد',
    statsTitle: 'إحصاءاتك', deviceTitle: 'تقدّمك على هذا الجهاز', deviceLevel: 'مستوى الجهاز', badgesTitle: 'الأوسمة والإنجازات', badgesHint: 'اضغط على أي وسام مفتوح لتصنع بطاقة مشاركة.',
    continueTitle: 'تابع اللعب', favTitle: 'قائمتي', scoresTitle: 'أفضل نتائجك', scoresEmpty: 'العب أي لعبة وسجّل نتيجة لتظهر هنا.',
    questsTitle: 'المهام والمتجر', syncTitle: 'نقل التقدم بين الأجهزة', syncHint: 'انسخ رمز النقل من جهاز، والصقه في جهاز آخر لتنقل النقاط والعملات والأوسمة والمفضلة. اختياري تمامًا ولا يحتاج حسابًا.',
    exportCode: 'أنشئ رمز النقل', importCode: 'طبّق الرمز', copyCode: 'انسخ الرمز', exported: 'جاهز — انسخ الرمز وضعه في جهازك الآخر.', copied: 'نُسخ الرمز ✓',
    imported: 'تم نقل تقدمك. جارٍ إعادة التحميل…', badCode: 'الرمز غير صالح. تأكد من نسخه كاملًا.', placeholder: 'ألصق رمز النقل هنا (يبدأ بـ MDN1.)',
    locked: 'مغلق', unlocked: 'مفتوح', noFavs: 'لا ألعاب في قائمتك بعد — اضغط ♥ على أي لعبة.', noRecent: 'لم تفتح أي لعبة بعد.',
    play: 'العب ▶', empty: '—', streakDays: '{n} يوم', footer: 'كل شيء يُحفظ على جهازك فقط. لا حساب ولا بيانات شخصية.',
    avatarTitle: 'الصورة الرمزية', avatarPick: 'اختر صورة', avatarHint: 'اختر صورة جاهزة أو ارفع صورتك من جهازك. الصورة تُحفظ على جهازك فقط.',
    avatarUpload: 'ارفع صورتك', avatarAuto: 'تلقائية', avatarSaved: 'تم حفظ الصورة ✓', avatarBad: 'تعذّر حفظ الصورة. جرّب صورة أصغر.',
    avatarHeic: 'هذه صورة HEIC من الآيفون ولا يقرأها هذا المتصفح. اختر صورة JPG أو PNG بدلًا منها.',
    metricsTitle: 'قياس الميزات على جهازك', metricsHint: 'عدّادات محلية لما استُخدم على هذا الجهاز فقط: التضمين، «العب بعدها»، بطاقة التقييم، التثبيت والمشاركة. لا تُرسل إلى أي خادم.',
    metricsEmpty: 'لا قياسات بعد — استخدم أي ميزة وسيظهر عددها هنا.', metricsCopy: 'انسخ JSON', metricsReset: 'صفّر العدّادات', metricsResetDone: 'صُفّرت العدّادات.', metricsCopied: 'نُسخ ✓', metricsToday: 'استخدامات اليوم',
    metricLabels: {
      embed_open: 'فتح نافذة «ضمّن اللعبة»', embed_copy: 'نسخ كود التضمين', embed_view: 'لعب عبر التضمين',
      play_next_click: 'نقرات «العب بعدها»', continue_play: 'نقرات «تابع اللعب»', play_click: 'نقرات اللعب من الفهرس',
      rate_prompt_shown: 'ظهور بطاقة التقييم', rate_prompt_dismiss: 'إغلاق بطاقة التقييم', rate_prompt_rated: 'تقييم من البطاقة', rate_prompt_review: 'نقرات «اكتب تعليقًا»',
      install_click: 'نقرات التثبيت', install_done: 'تثبيت مكتمل', badge_share: 'مشاركة الأوسمة',
      daily_start: 'بدء التحدي اليومي', daily_finish: 'إنهاء التحدي اليومي', daily_share: 'مشاركة التحدي اليومي',
      share_auto: 'مشاركة تلقائية للنتيجة', share_card: 'ظهور بطاقة المشاركة', favorite: 'إضافة إلى المفضلة'
    }
  } : {
    kicker: 'Player profile', title: 'Your profile', changeName: 'Change name', guest: 'Player',
    level: 'Level', points: 'points', streak: 'Day streak', streakUnit: 'days', coins: 'coins',
    games: 'Games played', rounds: 'Rounds', badges: 'Badges', favs: 'Favourites', best: 'Best',
    profile: 'My profile', daily: 'Daily challenge', arcade: 'All games', back: 'Back to the arcade',
    statsTitle: 'Your stats', deviceTitle: 'Progress on this device', deviceLevel: 'Device level', badgesTitle: 'Badges and achievements', badgesHint: 'Tap any unlocked badge to make a share card.',
    continueTitle: 'Continue playing', favTitle: 'My list', scoresTitle: 'Your best scores', scoresEmpty: 'Play any game and set a score to see it here.',
    questsTitle: 'Quests and shop', syncTitle: 'Move progress between devices', syncHint: 'Copy a transfer code on one device and paste it on another to move points, coins, badges and favourites. Optional, no account needed.',
    exportCode: 'Make a transfer code', importCode: 'Apply the code', copyCode: 'Copy code', exported: 'Ready — copy the code to your other device.', copied: 'Code copied ✓',
    imported: 'Progress moved. Reloading…', badCode: 'That code is not valid. Make sure you copied all of it.', placeholder: 'Paste a transfer code here (starts with MDN1.)',
    locked: 'Locked', unlocked: 'Unlocked', noFavs: 'No games in your list yet — tap ♥ on any game.', noRecent: 'You have not opened a game yet.',
    play: 'Play ▶', empty: '—', streakDays: '{n} days', footer: 'Everything stays in this browser only. No account, no personal data.',
    avatarTitle: 'Profile picture', avatarPick: 'Choose picture', avatarHint: 'Pick one of these pictures, or upload your own from this device. It stays on this device only.',
    avatarUpload: 'Upload picture', avatarAuto: 'Automatic', avatarSaved: 'Picture saved ✓', avatarBad: 'Could not save that picture. Try a smaller image.',
    avatarHeic: 'This is a HEIC photo from an iPhone and this browser cannot read it. Choose a JPG or PNG picture instead.',
    metricsTitle: 'Feature use on this device', metricsHint: 'Local counters for what was used on this device only: embed, “play next”, the rating prompt, install and sharing. Nothing is sent to a server.',
    metricsEmpty: 'No counts yet — use any feature and its number appears here.', metricsCopy: 'Copy JSON', metricsReset: 'Reset counters', metricsResetDone: 'Counters reset.', metricsCopied: 'Copied ✓', metricsToday: 'Uses today',
    metricLabels: {
      embed_open: 'Embed dialog opened', embed_copy: 'Embed code copied', embed_view: 'Played through an embed',
      play_next_click: '“Play next” clicks', continue_play: '“Continue playing” clicks', play_click: 'Play clicks from the index',
      rate_prompt_shown: 'Rating prompt shown', rate_prompt_dismiss: 'Rating prompt closed', rate_prompt_rated: 'Ratings from the prompt', rate_prompt_review: '“Write a review” clicks',
      install_click: 'Install clicks', install_done: 'Installs completed', badge_share: 'Badge shares',
      daily_start: 'Daily challenge started', daily_finish: 'Daily challenge finished', daily_share: 'Daily challenge shared',
      share_auto: 'Score auto-share', share_card: 'Share card shown', favorite: 'Added to My list'
    }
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
  function fmt(n) { return Number(n || 0).toLocaleString('en-US'); }
  function playHref(slug) { return '/play/' + slug + '/play/' + (AR ? '?lang=ar' : ''); }

  function name() {
    try {
      if (W.MDN && typeof W.MDN.playerName === 'function') return W.MDN.playerName() || S.guest;
      if (W.MDN && typeof W.MDN.autoName === 'function') return W.MDN.autoName() || S.guest;
    } catch (e) {}
    return ls('mdn:name') || S.guest;
  }
  function xpRaw() { var x = json('mdn:xp', {}); return x && typeof x === 'object' ? x : {}; }
  function bestOf(slug, xp) {
    var b = Number(ls('mdn:best:' + slug) || 0) || 0;
    if (xp && xp.games && xp.games[slug]) b = Math.max(b, Number(xp.games[slug].best) || 0);
    return b;
  }
  function gameRow(g, rightHtml, metaRight) {
    return '<a class="mdn-lrow" href="' + esc(playHref(g.slug)) + '">' +
      '<img src="/play/covers/' + esc(g.slug) + '.webp" alt="" loading="lazy" decoding="async" onerror="this.onerror=null;this.src=this.src.replace(\'.webp\',\'.jpg\')">' +
      '<span class="nm">' + esc(g.title) + '</span>' +
      (metaRight ? '<span class="meta">' + metaRight + '</span>' : '') +
      (rightHtml ? '<span class="val">' + rightHtml + '</span>' : '') + '</a>';
  }

  var MET_KEYS = ['embed_open', 'embed_copy', 'embed_view', 'play_next_click', 'continue_play', 'play_click',
    'rate_prompt_shown', 'rate_prompt_dismiss', 'rate_prompt_rated', 'rate_prompt_review',
    'install_click', 'install_done', 'badge_share', 'daily_start', 'daily_finish', 'daily_share',
    'share_auto', 'share_card', 'favorite'];
  function metricsSnap() {
    try { return (W.MDNMetrics && typeof W.MDNMetrics.snapshot === 'function' && W.MDNMetrics.snapshot()) || { c: {} }; } catch (e) { return { c: {} }; }
  }
  function paintMetrics() {
    var box = ROOT.querySelector('[data-pf-metrics]');
    if (!box) return;
    var c = metricsSnap().c || {};
    var keys = MET_KEYS.filter(function (k) { return c[k] && Number(c[k].n) > 0; });
    Object.keys(c).forEach(function (k) { if (keys.indexOf(k) < 0 && c[k] && Number(c[k].n) > 0) keys.push(k); });
    if (!keys.length) { box.innerHTML = '<p class="mdn-empty" style="margin:0">' + esc(S.metricsEmpty) + '</p>'; return; }
    var d = new Date(), day = d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate();
    var today = 0;
    var html = '<div class="mdn-stat-grid">';
    keys.forEach(function (k) {
      var label = (S.metricLabels && S.metricLabels[k]) || k;
      if (c[k].d === day) today += Number(c[k].t) || 0;
      html += '<div class="mdn-stat" title="' + esc(label) + '"><b>' + fmt(c[k].n) + '</b><small>' + esc(label) + '</small></div>';
    });
    html += '</div><p class="mdn-empty" style="margin:8px 0 0">' + esc(S.metricsToday) + ': ' + fmt(today) + '</p>';
    box.innerHTML = html;
  }

  function paint() {
    if (!ROOT) return;
    var st = null;
    try { st = W.MDNPoints ? W.MDNPoints.stats() : null; } catch (e) {}
    var xp = xpRaw();
    var q = null;
    try { q = W.MDNQuests ? W.MDNQuests.stats() : null; } catch (e) {}
    var nm = name();
    var av = W.MDNAvatar ? W.MDNAvatar.url(nm) : '';
    var rank = st ? (AR ? st.rank.ar : st.rank.en) : '';
    var coins = q ? q.coins : 0;
    var streak = st ? st.streak : 0;
    var total = st ? st.total : 0;
    var level = st ? st.level : 1;
    var pct = st ? Math.round(st.progress * 100) : 0;
    var favs = json(K_FAVS, []); if (!Array.isArray(favs)) favs = [];
    var recent = json(K_RECENT, []); if (!Array.isArray(recent)) recent = [];
    var badges = st ? (st.allBadges || []) : [];
    var owned = {};
    (st && st.badges || []).forEach(function (b) { owned[b.id] = 1; });
    var badgeCount = Object.keys(owned).length;
    var rounds = Number(xp.rounds) || 0;
    var bestBeats = Number(xp.bestBeats) || 0;
    var gamesPlayed = st ? st.games : 0;

    var h = '';
    h += '<div class="mdn-ptop"><a class="mdn-brand" href="' + (AR ? '/ar/play/' : '/play/') + '"><img src="/assets/logo-badge.svg" alt="" width="28" height="28">MD Nexa</a>' +
      '<nav><a href="' + (AR ? '/ar/play/daily/' : '/play/daily/') + '">🎯 ' + S.daily + '</a>' +
      '<a href="' + (AR ? '/ar/play/' : '/play/') + '">' + S.arcade + '</a></nav></div>';

    h += '<section class="mdn-hero">' + (av ? '<img class="mdn-av" src="' + esc(av) + '" alt="" width="78" height="78" data-pf-avatar style="cursor:pointer" title="' + esc(S.avatarPick) + '">' : '') +
      '<div class="mdn-hmain"><span class="mdn-dk" style="font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:#8ef0c0;font-weight:750">' + esc(S.kicker) + '</span>' +
      '<h1>' + esc(nm) + '</h1><div class="mdn-hsub">' + (st ? esc(rank) + ' · ' + S.level + ' ' + level + ' · ' + fmt(total) + ' ' + S.points : '') + '</div>' +
      '<div class="mdn-pills"><span class="mdn-pill gold">🪙 ' + fmt(coins) + ' ' + S.coins + '</span>' +
      '<span class="mdn-pill good">🔥 ' + streak + ' ' + esc(S.streakUnit) + '</span>' +
      '<span class="mdn-pill">🎮 ' + fmt(gamesPlayed) + '</span>' +
      '<span class="mdn-pill">🏅 ' + badgeCount + '/' + badges.length + '</span></div>' +
      '<div class="mdn-bar" style="margin-top:10px"><i style="width:' + pct + '%"></i></div>' +
      '<div class="mdn-mrow" style="gap:7px;margin-top:9px">' +
      '<button type="button" class="mdn-mini-btn" style="margin-top:0" data-pf-rename>' + esc(S.changeName) + '</button>' +
      '<button type="button" class="mdn-mini-btn" style="margin-top:0" data-pf-avatar>' + esc(S.avatarPick) + '</button></div>' +
      '</div></section>';

    var avCur = W.MDNAvatar && W.MDNAvatar.get ? W.MDNAvatar.get() : '';
    var avList = W.MDNAvatar && W.MDNAvatar.presets ? W.MDNAvatar.presets : [];
    h += '<section class="mdn-card" style="margin-bottom:14px" id="pf-avatar-card"><h2>' + esc(S.avatarTitle) + '</h2>' +
      '<p class="mdn-empty" style="margin-top:-6px">' + esc(S.avatarHint) + '</p>' +
      '<div class="mdn-avgrid">' + (avList.length ? '<button type="button" class="mdn-avpick' + (avCur ? '' : ' on') + '" data-av-auto aria-pressed="' + (avCur ? 'false' : 'true') + '">' +
        '<img src="' + esc(W.MDNAvatar.url(nm)) + '" alt="" width="44" height="44"><span>' + esc(S.avatarAuto) + '</span></button>' : '') +
      avList.map(function (p) {
        var on = avCur === 'p:' + p.id;
        return '<button type="button" class="mdn-avpick' + (on ? ' on' : '') + '" data-av-pick="' + esc(p.id) + '" aria-pressed="' + (on ? 'true' : 'false') + '">' +
          '<img src="' + esc(p.url) + '" alt="" width="44" height="44"><span>' + esc(AR ? (p.ar || p.en) : (p.en || p.ar)) + '</span></button>';
      }).join('') + '</div>' +
      '<div class="mdn-mrow"><button type="button" class="mdn-btn' + (/^data:/.test(avCur || '') ? ' av-on' : '') + '" data-av-upload>' + esc(S.avatarUpload) + '</button>' +
      '<input type="file" accept="image/*" data-av-file hidden></div>' +
      '<p class="mdn-note" id="pf-avnote"></p></section>';

    h += '<div class="mdn-grid2">';
    h += '<section class="mdn-card"><h2>' + S.deviceTitle + '</h2><div class="mdn-stat-grid">' +
      '<div class="mdn-stat"><b>' + fmt(total) + '</b><small>' + S.points + '</small></div>' +
      '<div class="mdn-stat"><b>' + fmt(level) + '</b><small>' + S.deviceLevel + '</small></div>' +
      '<div class="mdn-stat"><b>' + fmt(gamesPlayed) + '</b><small>' + S.games + '</small></div>' +
      '<div class="mdn-stat"><b>' + fmt(rounds) + '</b><small>' + S.rounds + '</small></div>' +
      '<div class="mdn-stat"><b>' + fmt(bestBeats) + '</b><small>📈</small></div>' +
      '<div class="mdn-stat"><b>' + fmt(favs.length) + '</b><small>' + S.favs + '</small></div>' +
      '</div></section>';

    h += '<section class="mdn-card"><h2>' + S.badgesTitle + '</h2><p class="mdn-empty" style="margin-top:-6px">' + esc(S.badgesHint) + '</p>' +
      '<div class="mdn-badges">' + badges.map(function (b) {
        var on = !!owned[b.id];
        var bn = AR ? (b.ar || b.en) : (b.en || b.ar);
        return '<button type="button" class="mdn-badge' + (on ? '' : ' locked') + '"' + (on ? ' data-share-badge="' + esc(b.id) + '"' : ' disabled') + '>' +
          '<span class="ic" aria-hidden="true">' + (b.icon || '🏅') + '</span><b>' + esc(bn) + '</b>' +
          '<small>' + (on ? (AR ? 'شارك الوسام ↗' : 'Share badge ↗') : S.locked) + '</small></button>';
      }).join('') + '</div></section>';
    h += '</div>';

    h += '<section class="mdn-card" style="margin-bottom:14px"><h2>' + S.questsTitle + '</h2><div data-quests></div></section>';

    h += '<div class="mdn-grid2">' +
      '<section class="mdn-card"><h2>' + S.continueTitle + '</h2><div class="mdn-list" data-pf-recent><p class="mdn-empty">' + esc(S.noRecent) + '</p></div></section>' +
      '<section class="mdn-card"><h2>' + S.favTitle + '</h2><div class="mdn-list" data-pf-favs><p class="mdn-empty">' + esc(S.noFavs) + '</p></div></section>' +
      '</div>';

    h += '<section class="mdn-card" style="margin-bottom:14px"><h2>' + S.scoresTitle + '</h2><div class="mdn-list" data-pf-scores><p class="mdn-empty">' + esc(S.scoresEmpty) + '</p></div></section>';

    h += '<section class="mdn-card mdn-metrics" style="margin-bottom:14px"><h2>' + S.metricsTitle + '</h2><p class="mdn-empty" style="margin-top:-6px">' + esc(S.metricsHint) + '</p>' +
      '<div data-pf-metrics></div><p class="mdn-note" id="pf-mnote"></p>' +
      '<div class="mdn-mrow"><button type="button" class="mdn-btn ghost" data-pf-mcopy>' + esc(S.metricsCopy) + '</button>' +
      '<button type="button" class="mdn-btn ghost" data-pf-mreset>' + esc(S.metricsReset) + '</button></div></section>';

    h += '<section class="mdn-card mdn-sync"><h2>' + S.syncTitle + '</h2><p class="mdn-empty">' + esc(S.syncHint) + '</p>' +
      '<textarea class="code" id="pf-code" dir="ltr" spellcheck="false" placeholder="' + esc(S.placeholder) + '"></textarea>' +
      '<p class="mdn-note" id="pf-note"></p>' +
      '<div class="mdn-mrow"><button type="button" class="mdn-btn" data-pf-export>' + esc(S.exportCode) + '</button>' +
      '<button type="button" class="mdn-btn ghost" data-pf-copy>' + esc(S.copyCode) + '</button>' +
      '<button type="button" class="mdn-btn ghost" data-pf-import>' + esc(S.importCode) + '</button></div></section>';

    h += '<p class="mdn-foot">' + esc(S.footer) + '</p>';
    ROOT.innerHTML = h;

    var qBox = ROOT.querySelector('[data-quests]');
    try { if (qBox && W.MDNQuests) W.MDNQuests.render(qBox); } catch (e) {}

    /* Local feature counters */
    paintMetrics();
    var mNote = ROOT.querySelector('#pf-mnote');
    function mMsg(t, ok) { if (mNote) { mNote.textContent = t; mNote.style.color = ok === false ? '#ff9d92' : '#8ef0c0'; } }
    var mCopy = ROOT.querySelector('[data-pf-mcopy]');
    if (mCopy) mCopy.addEventListener('click', function () {
      var json = '';
      try { json = JSON.stringify(metricsSnap()); } catch (e) {}
      try {
        if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(json);
        mMsg(S.metricsCopied, true);
      } catch (e) { mMsg(json, true); }
    });
    var mReset = ROOT.querySelector('[data-pf-mreset]');
    if (mReset) mReset.addEventListener('click', function () {
      try { if (W.MDNMetrics && W.MDNMetrics.reset) W.MDNMetrics.reset(); } catch (e) {}
      paintMetrics();
      mMsg(S.metricsResetDone, true);
    });

    /* Sync code buttons */
    var codeEl = ROOT.querySelector('#pf-code'), note = ROOT.querySelector('#pf-note');
    function noteMsg(t, ok) { if (note) { note.textContent = t; note.style.color = ok === false ? '#ff9d92' : '#8ef0c0'; } }
    function exportObj() {
      var o = {};
      for (var i = 0; i < localStorage.length; i++) {
        var k = localStorage.key(i);
        if (!k) continue;
        var ok = ALLOW.indexOf(k) > -1;
        if (!ok) for (var j = 0; j < ALLOW_PREFIX.length; j++) if (k.indexOf(ALLOW_PREFIX[j]) === 0) ok = true;
        if (ok) o[k] = localStorage.getItem(k);
      }
      return o;
    }
    function encode(obj) {
      try { return 'MDN1.' + btoa(unescape(encodeURIComponent(JSON.stringify(obj)))); } catch (e) { return ''; }
    }
    function decode(code) {
      try {
        code = String(code || '').trim();
        if (code.indexOf('MDN1.') !== 0) return null;
        var raw = decodeURIComponent(escape(atob(code.slice(5))));
        var o = JSON.parse(raw);
        return o && typeof o === 'object' && !Array.isArray(o) ? o : null;
      } catch (e) { return null; }
    }
    var ex = ROOT.querySelector('[data-pf-export]');
    if (ex) ex.addEventListener('click', function () {
      if (!codeEl) return;
      codeEl.value = encode(exportObj());
      if (codeEl.value) { try { codeEl.select(); } catch (e) {} noteMsg(S.exported, true); }
    });
    var cp = ROOT.querySelector('[data-pf-copy]');
    if (cp) cp.addEventListener('click', function () {
      if (!codeEl) return;
      if (!codeEl.value) codeEl.value = encode(exportObj());
      if (!codeEl.value) return;
      try {
        if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(codeEl.value);
        else { codeEl.select(); D.execCommand('copy'); }
        noteMsg(S.copied, true);
      } catch (e) { codeEl.select(); }
    });
    var im = ROOT.querySelector('[data-pf-import]');
    if (im) im.addEventListener('click', function () {
      if (!codeEl) return;
      var o = decode(codeEl.value);
      if (!o) { noteMsg(S.badCode, false); return; }
      var n = 0;
      Object.keys(o).forEach(function (k) {
        var ok = ALLOW.indexOf(k) > -1;
        if (!ok) for (var j = 0; j < ALLOW_PREFIX.length; j++) if (k.indexOf(ALLOW_PREFIX[j]) === 0) ok = true;
        if (ok && typeof o[k] === 'string' && o[k].length < 200000) {
          try { localStorage.setItem(k, o[k]); n++; } catch (e) {}
        }
      });
      if (!n) { noteMsg(S.badCode, false); return; }
      noteMsg(S.imported, true);
      setTimeout(function () { location.reload(); }, 700);
    });

    /* Lists that need the game index */
    var gm = W.MDNPlus && W.MDNPlus.games ? W.MDNPlus.games() : Promise.resolve([]);
    gm.then(function (games) {
      var by = {};
      games.forEach(function (g) { by[g.slug] = g; });
      var rc = ROOT.querySelector('[data-pf-recent]');
      if (rc) {
        var rec = recent.filter(function (s) { return by[s]; }).slice(0, 6);
        if (rec.length) rc.innerHTML = rec.map(function (s) {
          var g = by[s], b = bestOf(s, xp);
          return gameRow(g, b > 0 ? '★ ' + fmt(b) : '', S.play);
        }).join('');
      }
      var fv = ROOT.querySelector('[data-pf-favs]');
      if (fv) {
        var fl = favs.filter(function (s) { return by[s]; }).slice(0, 8);
        if (fl.length) fv.innerHTML = fl.map(function (s) {
          var g = by[s], b = bestOf(s, xp);
          return gameRow(g, b > 0 ? '★ ' + fmt(b) : '', S.play);
        }).join('');
      }
      var sc = ROOT.querySelector('[data-pf-scores]');
      if (sc) {
        var rows = games.map(function (g) {
          var slot = xp.games && xp.games[g.slug];
          return { g: g, best: bestOf(g.slug, xp), plays: slot ? Number(slot.plays) || 0 : 0 };
        }).filter(function (r) { return r.best > 0 || r.plays > 0 || !!(xp.games && xp.games[r.g.slug]); });
        rows.sort(function (a, b) { return (b.best - a.best) || (b.plays - a.plays); });
        if (rows.length) sc.innerHTML = rows.slice(0, 12).map(function (r) {
          return gameRow(r.g, r.best > 0 ? '★ ' + fmt(r.best) : S.empty, r.plays + ' ' + S.rounds);
        }).join('');
      }
    });
  }

  /* Rename and picture pickers: one delegated listener on the page root, so
     the buttons keep working after every repaint. */
  function changeName() {
    if (W.MDN && typeof W.MDN.askName === 'function') {
      try { W.MDN.askName(function () { paint(); }); return; } catch (e) {}
    }
    var v = null;
    try { v = W.prompt ? W.prompt(AR ? 'اكتب اسمك (حتى 14 حرفًا)' : 'Type your name (up to 14 characters)', name()) : null; } catch (e) {}
    if (v == null) return;
    v = String(v).replace(/[<>&"'`\\]/g, '').replace(/\s+/g, ' ').trim().slice(0, 14);
    if (!v) return;
    ls('mdn:name', v);
    ls('mdn:name:auto', '0');
    try { D.dispatchEvent(new CustomEvent('mdn:name', { detail: { name: v } })); } catch (e) {}
    paint();
  }
  function avMsg(ok) {
    var n = ROOT.querySelector('#pf-avnote');
    if (!n) return;
    n.textContent = ok === true ? S.avatarSaved : ok === 'heic' ? S.avatarHeic : S.avatarBad;
    n.style.color = ok === true ? '#8ef0c0' : '#ff9d92';
  }
  function pickAvatar(v) {
    var ok = false;
    try { ok = !!(W.MDNAvatar && W.MDNAvatar.set && W.MDNAvatar.set(v)); } catch (e) {}
    paint();
    avMsg(ok);
  }
  function uploadAvatar(file) {
    if (!file) { avMsg(false); return; }
    var tp = String(file.type || '').toLowerCase(), fn = String(file.name || '').toLowerCase();
    var heic = /hei[cf]/.test(tp) || /\.hei[cf]$/.test(fn);
    if (!/^image\//.test(tp) && !heic) { avMsg(false); return; }
    if (file.size > 8 * 1024 * 1024) { avMsg(false); return; }
    var fr = new FileReader();
    fr.onload = function () {
      var img = new Image();
      img.onload = function () {
        try {
          var size = 192, c = D.createElement('canvas'); c.width = size; c.height = size;
          var g = c.getContext('2d');
          var iw = img.naturalWidth || img.width, ih = img.naturalHeight || img.height;
          var s = Math.min(iw, ih);
          g.drawImage(img, (iw - s) / 2, (ih - s) / 2, s, s, 0, 0, size, size);
          pickAvatar(c.toDataURL('image/jpeg', 0.85));
        } catch (e) { avMsg(false); }
      };
      img.onerror = function () { avMsg(heic ? 'heic' : false); };
      img.src = fr.result;
    };
    fr.onerror = function () { avMsg(false); };
    fr.readAsDataURL(file);
  }
  ROOT.addEventListener('click', function (e) {
    var t = e.target && e.target.closest ? e.target : null;
    if (!t) return;
    if (t.closest('[data-pf-rename]')) { changeName(); return; }
    if (t.closest('[data-pf-avatar]')) {
      var card = ROOT.querySelector('#pf-avatar-card');
      if (card && card.scrollIntoView) card.scrollIntoView({ behavior: 'smooth', block: 'center' });
      return;
    }
    var ap = t.closest('[data-av-pick]');
    if (ap) { pickAvatar('p:' + ap.getAttribute('data-av-pick')); return; }
    if (t.closest('[data-av-auto]')) { pickAvatar(''); return; }
    if (t.closest('[data-av-upload]')) { var fi = ROOT.querySelector('[data-av-file]'); if (fi) fi.click(); return; }
    var sb = t.closest('[data-share-badge]');
    if (sb && W.MDNPlus && W.MDNPlus.shareBadge) W.MDNPlus.shareBadge(sb.getAttribute('data-share-badge'));
  });
  ROOT.addEventListener('change', function (e) {
    var f = e.target;
    if (f && f.hasAttribute && f.hasAttribute('data-av-file')) uploadAvatar(f.files && f.files[0]);
  });
  D.addEventListener('mdn:avatar', function () { if (ROOT.querySelector('[data-pf-avatar]')) paint(); });

  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', paint);
  else paint();
  D.addEventListener('mdn:name', paint);
  D.addEventListener('mdn:quests', function () {
    // The quests panel re-renders itself; refresh the coins pill in the hero.
    var pill = ROOT.querySelector('.mdn-pill.gold');
    if (pill) {
      var c = 0;
      try { c = W.MDNQuests ? W.MDNQuests.stats().coins : 0; } catch (e) {}
      pill.textContent = '🪙 ' + fmt(c) + ' ' + S.coins;
    }
  });
})();
