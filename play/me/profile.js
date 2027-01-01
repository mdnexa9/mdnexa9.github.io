/* MD Nexa Arcade — local extras on /play/me/ and /ar/play/me/.
 *
 * The Arena account card above this block holds the identity (name, handle,
 * picture, level, XP, notifications and sign-in). This file adds only what is
 * saved in this browser: local points and level, badges, quests, continue
 * playing, My list, best scores and the transfer code between devices.
 * The old local profile blocks (top bar, hero, picture picker, counters and
 * footer) are no longer built; the Arena account card replaces them.
 */
(function () {
  'use strict';
  var W = window, D = document;
  var ROOT = D.getElementById('mdn-profile');
  if (!ROOT) return;
  var AR = (D.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0;
  var K_FAVS = 'mdn:favs:v1', K_RECENT = 'mdn:recent:v1';
  var ALLOW = ['mdn:xp', 'mdn:coins', 'mdn:qdays:v1', 'mdn:qclaim:v1', 'mdn:theme', 'mdn:themes',
    'mdn:favs:v1', 'mdn:recent:v1', 'mdn:daily:hist', 'mdn:daily:streak', 'mdn:name', 'mdn:coin:day', 'mdn:avatar'];
  var ALLOW_PREFIX = ['mdn:best:', 'mdn:lb:'];

  var S = AR ? {
    deviceTitle: 'تقدّمك على هذا الجهاز',
    deviceHint: 'إضافات محلية منفصلة عن حساب الأرينا: تُحفظ في هذا المتصفح فقط.',
    points: 'نقطة محلية', deviceLevel: 'المستوى المحلي', games: 'ألعاب لعبتها', rounds: 'جولة', beats: 'تحسين نتائج', favs: 'المفضلة',
    badgesTitle: 'الأوسمة والإنجازات', badgesHint: 'اضغط على أي وسام مفتوح لتصنع بطاقة مشاركة.', locked: 'مغلق',
    questsTitle: 'المهام والمتجر',
    continueTitle: 'تابع اللعب', favTitle: 'قائمتي', scoresTitle: 'أفضل نتائجك', scoresEmpty: 'العب أي لعبة وسجّل نتيجة لتظهر هنا.',
    noFavs: 'لا ألعاب في قائمتك بعد — اضغط ♥ على أي لعبة.', noRecent: 'لم تفتح أي لعبة بعد.',
    play: 'العب ▶', empty: '—',
    syncTitle: 'نقل التقدّم المحلي بين الأجهزة',
    syncHint: 'انسخ رمز النقل من جهاز، والصقه في جهاز آخر لتنقل النقاط المحلية والأوسمة والمفضلة. اختياري تمامًا — حساب الأرينا لا يحتاج رمزًا.',
    exportCode: 'أنشئ رمز النقل', importCode: 'طبّق الرمز', copyCode: 'انسخ الرمز',
    exported: 'جاهز — انسخ الرمز وضعه في جهازك الآخر.', copied: 'نُسخ الرمز ✓',
    imported: 'تم نقل التقدم. جارٍ إعادة التحميل…', badCode: 'الرمز غير صالح. تأكد من نسخه كاملًا.',
    placeholder: 'ألصق رمز النقل هنا (يبدأ بـ MDN1.)'
  } : {
    deviceTitle: 'Your progress on this device',
    deviceHint: 'Local extras kept apart from your Arena account: they stay in this browser only.',
    points: 'local points', deviceLevel: 'local level', games: 'games played', rounds: 'rounds', beats: 'records beaten', favs: 'favourites',
    badgesTitle: 'Badges and achievements', badgesHint: 'Tap any unlocked badge to make a share card.', locked: 'Locked',
    questsTitle: 'Quests and shop',
    continueTitle: 'Continue playing', favTitle: 'My list', scoresTitle: 'Your best scores', scoresEmpty: 'Play any game and set a score to see it here.',
    noFavs: 'No games in your list yet — tap ♥ on any game.', noRecent: 'You have not opened a game yet.',
    play: 'Play ▶', empty: '—',
    syncTitle: 'Move local progress between devices',
    syncHint: 'Copy a transfer code on one device and paste it on another to move local points, badges and favourites. Optional — your Arena account needs no code.',
    exportCode: 'Make a transfer code', importCode: 'Apply the code', copyCode: 'Copy code',
    exported: 'Ready — copy the code to your other device.', copied: 'Code copied ✓',
    imported: 'Progress moved. Reloading…', badCode: 'That code is not valid. Make sure you copied all of it.',
    placeholder: 'Paste a transfer code here (starts with MDN1.)'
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
  function stat(key, value, label) {
    return '<div class="mdn-stat"><b data-stat="' + key + '">' + value + '</b><small>' + esc(label) + '</small></div>';
  }

  function updateStats() {
    var st = null;
    try { st = W.MDNPoints ? W.MDNPoints.stats() : null; } catch (e) {}
    if (!st) return;
    var map = { points: st.total, level: st.level, games: st.games };
    Object.keys(map).forEach(function (k) {
      var el = ROOT.querySelector('[data-stat="' + k + '"]');
      if (el) el.textContent = fmt(map[k]);
    });
  }

  function paint() {
    if (!ROOT) return;
    var st = null;
    try { st = W.MDNPoints ? W.MDNPoints.stats() : null; } catch (e) {}
    var xp = xpRaw();
    var q = null;
    try { q = W.MDNQuests ? W.MDNQuests.stats() : null; } catch (e) {}
    var favs = json(K_FAVS, []); if (!Array.isArray(favs)) favs = [];
    var recent = json(K_RECENT, []); if (!Array.isArray(recent)) recent = [];
    var badges = st ? (st.allBadges || []) : [];
    var owned = {};
    (st && st.badges || []).forEach(function (b) { owned[b.id] = 1; });
    var rounds = Number(xp.rounds) || 0;
    var bestBeats = Number(xp.bestBeats) || 0;
    var gamesPlayed = st ? st.games : 0;
    var total = st ? st.total : 0;
    var level = st ? st.level : 1;

    var h = '';
    h += '<section class="mdn-card" style="margin-bottom:14px"><h2>' + esc(S.deviceTitle) + '</h2>' +
      '<p class="mdn-empty" style="margin:-4px 0 12px">' + esc(S.deviceHint) + '</p>' +
      '<div class="mdn-stat-grid">' +
      stat('points', fmt(total), S.points) +
      stat('level', fmt(level), S.deviceLevel) +
      stat('games', fmt(gamesPlayed), S.games) +
      stat('rounds', fmt(rounds), S.rounds) +
      stat('best', fmt(bestBeats), S.beats) +
      stat('favs', fmt(favs.length), S.favs) +
      '</div></section>';

    h += '<section class="mdn-card" style="margin-bottom:14px"><h2>' + esc(S.badgesTitle) + '</h2>' +
      '<p class="mdn-empty" style="margin:-4px 0 12px">' + esc(S.badgesHint) + '</p>' +
      '<div class="mdn-badges">' + badges.map(function (b) {
        var on = !!owned[b.id];
        var bn = AR ? (b.ar || b.en) : (b.en || b.ar);
        return '<button type="button" class="mdn-badge' + (on ? '' : ' locked') + '"' + (on ? ' data-share-badge="' + esc(b.id) + '"' : ' disabled') + '>' +
          '<span class="ic" aria-hidden="true">' + (b.icon || '🏅') + '</span><b>' + esc(bn) + '</b>' +
          '<small>' + (on ? (AR ? 'شارك الوسام ↗' : 'Share badge ↗') : S.locked) + '</small></button>';
      }).join('') + '</div></section>';

    h += '<section class="mdn-card" style="margin-bottom:14px"><h2>' + esc(S.questsTitle) + '</h2><div data-quests></div></section>';

    h += '<div class="mdn-grid2">' +
      '<section class="mdn-card"><h2>' + esc(S.continueTitle) + '</h2><div class="mdn-list" data-pf-recent><p class="mdn-empty">' + esc(S.noRecent) + '</p></div></section>' +
      '<section class="mdn-card"><h2>' + esc(S.favTitle) + '</h2><div class="mdn-list" data-pf-favs><p class="mdn-empty">' + esc(S.noFavs) + '</p></div></section>' +
      '</div>';

    h += '<section class="mdn-card" style="margin-bottom:14px"><h2>' + esc(S.scoresTitle) + '</h2><div class="mdn-list" data-pf-scores><p class="mdn-empty">' + esc(S.scoresEmpty) + '</p></div></section>';

    h += '<section class="mdn-card mdn-sync"><h2>' + esc(S.syncTitle) + '</h2><p class="mdn-empty">' + esc(S.syncHint) + '</p>' +
      '<textarea class="code" id="pf-code" dir="ltr" spellcheck="false" placeholder="' + esc(S.placeholder) + '"></textarea>' +
      '<p class="mdn-note" id="pf-note"></p>' +
      '<div class="mdn-mrow"><button type="button" class="mdn-btn" data-pf-export>' + esc(S.exportCode) + '</button>' +
      '<button type="button" class="mdn-btn ghost" data-pf-copy>' + esc(S.copyCode) + '</button>' +
      '<button type="button" class="mdn-btn ghost" data-pf-import>' + esc(S.importCode) + '</button></div></section>';
    ROOT.innerHTML = h;

    var qBox = ROOT.querySelector('[data-quests]');
    try { if (qBox && W.MDNQuests) W.MDNQuests.render(qBox); } catch (e) {}

    /* Transfer code buttons */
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

  ROOT.addEventListener('click', function (e) {
    var t = e.target && e.target.closest ? e.target.closest('[data-share-badge]') : null;
    if (t && W.MDNPlus && W.MDNPlus.shareBadge) W.MDNPlus.shareBadge(t.getAttribute('data-share-badge'));
  });
  D.addEventListener('mdn:quests', updateStats);

  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', paint);
  else paint();
})();
