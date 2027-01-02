/* MD Nexa Arena — game page view.
 *
 * Every game landing page (/play/<slug>/ and /ar/play/<slug>/) gets four tabs
 * right under the game hero:
 *   Comments (default) · Scores · About · More games
 * Comments move to the top, the rating stars live inside the comment form,
 * the old scoreboards become one table read from Supabase (game_top_scores),
 * and the extra links (FAQ, related, source kit) sit in their own tabs.
 *
 * On pages that embed the game itself (.app + #ov), the overlay gets Share
 * and Challenge buttons and the score posts itself when a round ends.
 */
(function () {
  'use strict';
  var W = window, D = document;
  var m = /^\/(?:ar\/)?play\/([a-z0-9-]+)\/$/.exec(location.pathname);
  if (!m) return;
  var slug = m[1];
  if (['me', 'leaderboard', 'c', 'p', 'mod', 'daily', 'reviews', 'social', 'index', 'daily-games', 'offline-games'].indexOf(slug) >= 0) return;
  var AR = location.pathname.indexOf('/ar/') === 0 || (D.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0;

  var T = AR ? {
    tabs: 'أقسام اللعبة', comments: 'التعليقات', scores: 'النتائج', about: 'الوصف', more: 'المزيد',
    topScores: 'أفضل النتائج', weekly: 'لوحة الصدارة الأسبوعية',
    scoreNote: 'أفضل نتيجة لكل لاعب في هذه اللعبة، من حساب MD Nexa Arena.',
    scoreAuto: 'تُنشر نتيجتك تلقائيًا في اللوحة بعد كل جولة.',
    loading: 'جارٍ تحميل النتائج…', noScores: 'لا نتائج بعد — كن أول من يسجّل نتيجة.',
    failed: 'تعذّر تحميل النتائج الآن.', retry: 'أعد المحاولة',
    share: 'شارك نتيجتك', challenge: 'تحدَّ صديقًا', copied: 'نُسخ رابط التحدي ✓',
    pts: 'نقطة'
  } : {
    tabs: 'Game sections', comments: 'Comments', scores: 'Scores', about: 'About', more: 'More games',
    topScores: 'Top scores', weekly: 'Weekly leaderboard',
    scoreNote: 'Best score per player in this game, from MD Nexa Arena accounts.',
    scoreAuto: 'Your score posts to the board by itself after each round.',
    loading: 'Loading scores…', noScores: 'No scores yet — be the first to post one.',
    failed: 'Scores could not load right now.', retry: 'Try again',
    share: 'Share score', challenge: 'Challenge a friend', copied: 'Challenge link copied ✓',
    pts: 'pts'
  };

  W.MDNGameView = { enabled: true, slug: slug };

  /* GA4: did this visitor open (see) the comments section? One event per page view. */
  var saidComments = false;
  function say(name, params) {
    try { if (W.MDNAnalytics && W.MDNAnalytics.event) W.MDNAnalytics.event(name, params || {}); } catch (e) {}
  }
  function commentsOpen(via) {
    if (saidComments) return;
    saidComments = true;
    say('comments_open', { slug: slug, via: via, content_group: via });
  }

  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function fmt(n) { return Number(n || 0).toLocaleString('en-US'); }

  var CSS =
    '.gv{margin:18px 0 6px;color:#eef1f9;font-family:inherit}' +
    '.gv.about{max-width:760px;margin:18px auto 40px;padding:0 20px}' +
    '.gv-tabs{display:flex;gap:6px;flex-wrap:wrap;padding:6px;border:1px solid rgba(140,160,255,.18);border-radius:16px;background:rgba(10,14,28,.8);position:sticky;top:8px;z-index:20;backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px)}' +
    '.gv-tab{flex:1 1 auto;display:inline-flex;align-items:center;justify-content:center;gap:6px;min-height:40px;padding:9px 14px;border:0;border-radius:11px;background:transparent;color:#b9c6ea;font:inherit;font-size:14.5px;font-weight:700;cursor:pointer;white-space:nowrap;transition:background .15s,color .15s}' +
    '.gv-tab:hover{background:rgba(123,140,248,.14);color:#fff}' +
    '.gv-tab.on{background:linear-gradient(100deg,#5fe3ff,#7b8cf8 55%,#c084ff);color:#050812}' +
    '.gv-tab:focus-visible{outline:2px solid #5fe3ff;outline-offset:2px}' +
    '.gv-count{display:none;min-width:20px;padding:0 6px;border-radius:999px;background:rgba(5,8,18,.28);font-size:12px;line-height:19px;text-align:center}' +
    '.gv-count.has{display:inline-block}' +
    '.gv-tab:not(.on) .gv-count{background:rgba(123,140,248,.22);color:#dfe7ff}' +
    '.gv-panels{margin-top:14px}' +
    '.gv-panel[hidden]{display:none}' +
    '.gv-panel>section.panel:first-child,.gv-panel>div:first-child{margin-top:0}' +
    '.gv-card{border:1px solid var(--line,#1e2740);border-radius:18px;background:rgba(10,14,28,.72);padding:16px 18px}' +
    '.gv-card-head{display:flex;align-items:baseline;justify-content:space-between;gap:10px;flex-wrap:wrap}' +
    '.gv-card h2{margin:0;font-size:19px;color:#f4f7ff}' +
    '.gv-card-head a{font-size:13px;font-weight:650;color:#5fe3ff;white-space:nowrap}' +
    '.gv-note{margin:6px 0 12px;font-size:13px;line-height:1.6;color:#98a3bf}' +
    '.gv-note.gv-small{margin:12px 0 0;font-size:12px;color:#7f8aa8}' +
    '.gv-board{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:6px;counter-reset:gvr}' +
    '.gv-board li{display:flex;align-items:center;gap:10px;padding:8px 12px;border:1px solid #1b2236;border-radius:12px;background:#0a0d18}' +
    '.gv-rank{flex:0 0 24px;height:24px;border-radius:50%;display:grid;place-items:center;font-size:12.5px;font-weight:800;color:#c9d6f2;background:rgba(123,140,248,.16)}' +
    '.gv-board li:nth-child(1) .gv-rank{background:#ffd166;color:#20160a}' +
    '.gv-board li:nth-child(2) .gv-rank{background:#cfd8ee;color:#111827}' +
    '.gv-board li:nth-child(3) .gv-rank{background:#e0a06a;color:#1d1209}' +
    '.gv-who{display:flex;align-items:center;gap:9px;min-width:0;flex:1 1 auto}' +
    '.gv-who img{width:28px;height:28px;border-radius:50%;object-fit:cover;flex:0 0 auto;background:#131a2c}' +
    '.gv-who b{font-weight:650;font-size:14px;color:#eef1f9;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
    'a.gv-who{color:inherit;text-decoration:none}a.gv-who:hover b{color:#5fe3ff}' +
    '.gv-score{flex:0 0 auto;font-weight:800;font-size:14.5px;color:#8ef0c0;font-variant-numeric:tabular-nums}' +
    '.gv-state{margin:0;padding:12px 14px;border:1px dashed #24304d;border-radius:12px;color:#98a3bf;font-size:13.5px;list-style:none}' +
    '.gv-state button{margin-inline-start:8px;background:none;border:0;color:#5fe3ff;font:inherit;font-weight:700;cursor:pointer;text-decoration:underline}' +
    '.gv-hero-share{display:inline-flex;align-items:center;justify-content:center;gap:5px;min-height:44px;padding:10px 16px;border-radius:999px;border:1px solid rgba(140,160,255,.35);background:rgba(123,140,248,.14);color:#dfe7ff;font:inherit;font-size:14px;font-weight:700;cursor:pointer;align-self:center}' +
    '.gv-hero-share:hover{background:rgba(95,227,255,.18);border-color:#5fe3ff;color:#fff}' +
    '.gv-ovbtn{margin:0;padding:11px 16px;border-radius:999px;border:1px solid rgba(255,255,255,.24);background:rgba(255,255,255,.08);color:#eef1f9;font:700 14px system-ui,-apple-system,Segoe UI,Tahoma,sans-serif;cursor:pointer}' +
    '.gv-ovbtn:hover{background:rgba(95,227,255,.18);border-color:#5fe3ff}' +
    '@media(max-width:640px){.gv-tabs{gap:2px;padding:5px;border-radius:14px;top:4px;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}.gv-tabs::-webkit-scrollbar{display:none}.gv-tab{flex:1 1 auto;font-size:12px;padding:8px 3px;gap:3px;min-height:38px}.gv-card{padding:14px}.gv-hero-share{min-height:40px;padding:9px 14px;font-size:13px}}';

  function injectCss() {
    if (D.getElementById('gv-css')) return;
    var st = D.createElement('style');
    st.id = 'gv-css';
    st.textContent = CSS;
    (D.head || D.documentElement).appendChild(st);
  }

  function headingOf(el) {
    if (/^H[1-3]$/.test(el.tagName)) return el.textContent.trim();
    var h = el.querySelector ? el.querySelector('h2, h3') : null;
    return h ? h.textContent.trim() : '';
  }
  function isMoreHeading(t) {
    return /more from|games like|read more|related|source code|مقالات|صفحات مشابهة|ألعاب مشابهة|ألعاب مثل|الكود المصدري|المزيد|اقرأ المزيد/i.test(t || '');
  }

  function classify(el) {
    if (!el || el.nodeType !== 1) return null;
    if (el.id === 'reviews' || (el.querySelector && el.querySelector('[data-reviews]'))) return 'comments';
    if (el.id === 'ar-game-cta') return 'comments';
    if (el.matches && el.matches('[data-scores], [data-submit-score]')) return 'drop';
    if (el.querySelector && el.querySelector('[data-scores], [data-submit-score]')) return 'drop';
    if (el.classList && (el.classList.contains('ratebox') || el.classList.contains('card')) && el.querySelector && el.querySelector('[data-rate]')) return 'drop';
    var txt = headingOf(el);
    if (el.classList && (el.classList.contains('rel') || el.classList.contains('relmore'))) return 'more';
    if (el.querySelector && el.querySelector('.rel, .relcard, .relmore')) return 'more';
    if (isMoreHeading(txt)) return 'more';
    if (/^(read more|اقرأ المزيد)/i.test((el.textContent || '').trim().slice(0, 30))) return 'more';
    return 'about';
  }

  function collect(parent, hero, out) {
    [].slice.call(parent.children).forEach(function (el) {
      if (/^(HEADER|FOOTER|NAV|SCRIPT|STYLE|LINK)$/.test(el.tagName)) return;
      if (el === hero || (el.contains && hero && el.contains(hero))) return;
      if (el.classList && (el.classList.contains('top') || el.classList.contains('crumbs'))) return;
      if (el.classList && el.classList.contains('grid2')) { collect(el, hero, out); return; }
      if (el.tagName === 'ASIDE') { collect(el, hero, out); return; }
      var kind = classify(el);
      if (kind) out.push({ el: el, kind: kind });
    });
  }

  function build() {
    if (D.getElementById('gv')) return;
    var main = D.querySelector('main.about') || D.querySelector('main.wrap') || D.querySelector('main');
    if (!main) return;
    var app = D.querySelector('.app');
    var hero = app || D.querySelector('main section.hero') || D.querySelector('.hero-game') || D.querySelector('header.hero');
    var anchor = hero || D.querySelector('.top');
    if (!anchor || !anchor.parentNode) return;
    injectCss();

    /* hide the old standalone star box: stars now live in the comment form */
    [].forEach.call(D.querySelectorAll('.ratebox'), function (b) { b.style.display = 'none'; });

    var footer = main.querySelector('footer') || D.querySelector('footer.site');
    var blocks = [];
    collect(main, hero, blocks);

    var gv = D.createElement('section');
    gv.id = 'gv';
    gv.className = 'gv' + (main.classList.contains('about') ? ' about' : '');
    gv.setAttribute('aria-label', T.tabs);
    gv.innerHTML =
      '<div class="gv-tabs" role="tablist" aria-label="' + esc(T.tabs) + '">' +
        '<button type="button" role="tab" class="gv-tab on" id="gv-t-comments" aria-controls="gv-p-comments" aria-selected="true" data-gv="comments">💬 ' + esc(T.comments) + ' <span class="gv-count" id="gv-cc"></span></button>' +
        '<button type="button" role="tab" class="gv-tab" id="gv-t-scores" aria-controls="gv-p-scores" aria-selected="false" data-gv="scores">🏆 ' + esc(T.scores) + '</button>' +
        '<button type="button" role="tab" class="gv-tab" id="gv-t-about" aria-controls="gv-p-about" aria-selected="false" data-gv="about">📖 ' + esc(T.about) + '</button>' +
        '<button type="button" role="tab" class="gv-tab" id="gv-t-more" aria-controls="gv-p-more" aria-selected="false" data-gv="more">🎮 ' + esc(T.more) + '</button>' +
      '</div>' +
      '<div class="gv-panels">' +
        '<div class="gv-panel" id="gv-p-comments" role="tabpanel" aria-labelledby="gv-t-comments" data-gv-panel="comments"></div>' +
        '<div class="gv-panel" id="gv-p-about" role="tabpanel" aria-labelledby="gv-t-about" data-gv-panel="about" hidden></div>' +
        '<div class="gv-panel" id="gv-p-more" role="tabpanel" aria-labelledby="gv-t-more" data-gv-panel="more" hidden></div>' +
        '<div class="gv-panel" id="gv-p-scores" role="tabpanel" aria-labelledby="gv-t-scores" data-gv-panel="scores" hidden>' +
          '<div class="gv-card">' +
            '<div class="gv-card-head"><h2>' + esc(T.topScores) + '</h2><a href="' + (AR ? '/ar' : '') + '/play/leaderboard/">' + esc(T.weekly) + ' →</a></div>' +
            '<p class="gv-note">' + esc(T.scoreNote) + '</p>' +
            '<ol class="gv-board" id="gv-board"><li class="gv-state">' + esc(T.loading) + '</li></ol>' +
            '<p class="gv-note gv-small">' + esc(T.scoreAuto) + '</p>' +
          '</div>' +
        '</div>' +
      '</div>';

    var panels = {
      comments: gv.querySelector('[data-gv-panel="comments"]'),
      about: gv.querySelector('[data-gv-panel="about"]'),
      more: gv.querySelector('[data-gv-panel="more"]')
    };
    var hasComments = false;

    /* Keep the page order inside each panel: about first, more last. */
    blocks.forEach(function (b) {
      var el = b.el;
      if (b.kind === 'drop') { if (el.parentNode) el.parentNode.removeChild(el); return; }
      if (b.kind === 'comments') {
        panels.comments.appendChild(el);
        hasComments = true;
        return;
      }
      if (b.kind === 'more') panels.more.appendChild(el);
      else panels.about.appendChild(el);
    });

    if (!hasComments) {
      var sec = D.createElement('section');
      sec.className = 'panel';
      sec.id = 'reviews';
      sec.innerHTML = '<div data-reviews="' + esc(slug) + '"></div>';
      panels.comments.appendChild(sec);
    }
    if (!panels.about.children.length) {
      var ab = D.createElement('section');
      ab.className = 'panel';
      ab.innerHTML = '<h2>' + esc(AR ? 'عن اللعبة' : 'About the game') + '</h2><p>' + esc(D.title.split('—')[0].trim()) + '</p>';
      panels.about.appendChild(ab);
    }
    if (!panels.more.children.length) {
      var ml = D.createElement('section');
      ml.className = 'panel';
      ml.innerHTML = '<h2>' + esc(AR ? 'المزيد من الألعاب' : 'More games') + '</h2><p><a href="' + (AR ? '/ar' : '') + '/play/">' + esc(AR ? 'كل الألعاب ←' : 'All games →') + '</a></p>';
      panels.more.appendChild(ml);
    }

    /* the crumbs (2048-style pages) belong with the description */
    var crumbs = main.querySelector('.crumbs');
    if (crumbs && main.classList.contains('about')) panels.about.insertBefore(crumbs, panels.about.firstChild);

    anchor.parentNode.insertBefore(gv, anchor.nextSibling);
    heroShare(hero);

    /* move the page footer below the tabs when it was inside the old main */
    if (footer && main.contains(footer) && main.classList.contains('about')) {
      main.parentNode.insertBefore(footer, main.nextSibling);
    }
    /* drop empty layout wrappers left behind */
    [].forEach.call(main.querySelectorAll('aside'), function (w) {
      if (!w.children.length) w.parentNode.removeChild(w);
    });
    [].forEach.call(main.querySelectorAll('.grid2, .grid'), function (w) {
      if (w !== gv && !w.children.length && !w.textContent.trim()) w.parentNode.removeChild(w);
    });
    if (main.classList.contains('about') && !main.children.length && !main.textContent.trim()) main.parentNode.removeChild(main);

    /* tabs */
    var tabs = [].slice.call(gv.querySelectorAll('.gv-tab'));
    function show(name) {
      tabs.forEach(function (t) {
        var on = t.getAttribute('data-gv') === name;
        t.classList.toggle('on', on);
        t.setAttribute('aria-selected', on ? 'true' : 'false');
      });
      [].forEach.call(gv.querySelectorAll('.gv-panel'), function (p) {
        p.hidden = p.getAttribute('data-gv-panel') !== name;
      });
      if (name === 'scores') loadBoard(false);
    }
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () {
        var name = t.getAttribute('data-gv');
        show(name);
        if (name === 'comments') commentsOpen('tab');
      });
      t.addEventListener('keydown', function (e) {
        var d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
        if (!d) return;
        var n = tabs[(i + (AR ? -d : d) + tabs.length) % tabs.length];
        n.focus(); show(n.getAttribute('data-gv'));
      });
    });

    /* comment count on the tab */
    var cc = D.getElementById('gv-cc');
    var rev = D.getElementById('reviews');
    function countComments() {
      if (!cc || !rev) return;
      var n = rev.querySelectorAll('.ar-cm-list > .ar-cm-item').length;
      cc.textContent = n ? String(n) : '';
      cc.classList.toggle('has', n > 0);
    }
    if (rev) {
      try { new MutationObserver(countComments).observe(rev, { childList: true, subtree: true }); } catch (e) {}
      countComments();
    }
    /* comments_open: the comments panel became clearly visible on screen. */
    var cPanel = gv.querySelector('[data-gv-panel="comments"]');
    if (cPanel && 'IntersectionObserver' in W) {
      try {
        var cio = new W.IntersectionObserver(function (entries) {
          for (var i = 0; i < entries.length; i++) {
            if (entries[i].isIntersecting && entries[i].intersectionRatio >= 0.4) {
              commentsOpen('view');
              cio.disconnect();
              break;
            }
          }
        }, { threshold: [0.4] });
        cio.observe(cPanel);
      } catch (e) {}
    }
    wireOverlay();
  }

  /* Share button next to the game name (phone share sheet, else copy link) */
  function heroShare(hero) {
    if (!hero || hero.querySelector('.gv-hero-share')) return;
    var cta = hero.querySelector('.cta');
    if (!cta) return;
    var b = D.createElement('button');
    b.type = 'button';
    b.className = 'gv-hero-share';
    b.textContent = '🔗 ' + (AR ? 'شارك' : 'Share');
    b.setAttribute('aria-label', AR ? 'شارك هذه اللعبة مع صديق' : 'Share this game with a friend');
    b.addEventListener('click', function () {
      var url = location.href.split('#')[0];
      var h = hero.querySelector('h1');
      var name = (h && h.textContent.trim()) || String(D.title || '').split('—')[0].trim();
      var text = name + ' — ' + (AR ? 'العبها مجانًا على MD Nexa Arena' : 'play it free on MD Nexa Arena');
      var S = W.MDNSocial;
      if (navigator.share) {
        try { navigator.share({ title: name, text: text, url: url }).catch(function () {}); return; } catch (e) {}
      }
      var done = function () { if (S && S.toast) S.toast(AR ? 'نُسخ رابط اللعبة ✓' : 'Game link copied ✓'); };
      if (S && S.copy) S.copy(url).then(done);
      else { try { if (navigator.clipboard) navigator.clipboard.writeText(url).then(done, function () {}); } catch (e) {} }
    });
    cta.appendChild(b);
  }

  /* ---------------------------------------------------------------- scores */
  function cfg() {
    var c = W.MDN_SOCIAL_CONFIG || {};
    return c.url && c.anonKey ? c : null;
  }
  function fetchScores() {
    var S = W.MDNSocial;
    if (S && typeof S.publicRpc === 'function') return S.publicRpc('game_top_scores', { p_slug: slug, p_limit: 10 });
    var c = cfg();
    if (!c) return Promise.reject(new Error('config'));
    return fetch(c.url + '/rest/v1/rpc/game_top_scores', {
      method: 'POST',
      headers: { 'apikey': c.anonKey, 'Authorization': 'Bearer ' + c.anonKey, 'Content-Type': 'application/json' },
      body: JSON.stringify({ p_slug: slug, p_limit: 10 })
    }).then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); });
  }
  function renderBoard(rows) {
    var box = D.getElementById('gv-board');
    if (!box) return;
    var S = W.MDNSocial;
    if (!rows || !rows.length) {
      box.innerHTML = '<li class="gv-state">' + esc(T.noScores) + '</li>';
      return;
    }
    box.innerHTML = rows.map(function (r, i) {
      var name = r.display_name || (AR ? 'لاعب' : 'Player');
      var av = S && S.avatarUrl ? S.avatarUrl(r) : '';
      var img = av ? '<img alt="" src="' + esc(av) + '" width="28" height="28" loading="lazy">' : '';
      var who = img + '<b>' + esc(name) + '</b>';
      var link = S && r.short_id && S.profileUrl ? S.profileUrl(r.short_id) : '';
      return '<li><span class="gv-rank">' + (i + 1) + '</span>' +
        (link ? '<a class="gv-who" href="' + esc(link) + '">' + who + '</a>' : '<span class="gv-who">' + who + '</span>') +
        '<span class="gv-score">' + esc(fmt(r.score)) + '</span></li>';
    }).join('');
  }
  var boardLoaded = false;
  function loadBoard(force) {
    var box = D.getElementById('gv-board');
    if (!box || (boardLoaded && !force)) return;
    box.innerHTML = '<li class="gv-state">' + esc(T.loading) + '</li>';
    fetchScores().then(function (rows) {
      boardLoaded = true;
      renderBoard(rows);
    }).catch(function () {
      box.innerHTML = '<li class="gv-state">' + esc(T.failed) + '<button type="button" id="gv-retry">' + esc(T.retry) + '</button></li>';
      var b = D.getElementById('gv-retry');
      if (b) b.addEventListener('click', function () { loadBoard(true); });
    });
  }

  /* ------------------------------------------------- embedded game overlay */
  function autoName() {
    try {
      if (W.MDN && typeof W.MDN.autoName === 'function') return W.MDN.autoName() || '';
      if (W.MDN && typeof W.MDN.playerName === 'function') return W.MDN.playerName() || '';
    } catch (e) {}
    return '';
  }
  function pageTitle() {
    var h = D.querySelector('h1');
    if (h && h.textContent.trim()) return h.textContent.trim().slice(0, 60);
    return String(D.title || '').split('—')[0].trim() || slug;
  }
  function challengeHref(score, name) {
    var u = location.origin + (AR ? '/ar' : '') + '/play/' + slug + '/?s=' + encodeURIComponent(String(score));
    if (name) u += '&n=' + encodeURIComponent(String(name).slice(0, 14));
    return u;
  }
  function openShare(score) {
    var S = W.MDNShare;
    if (S && typeof S.share === 'function') { S.share(slug, score, autoName()); return; }
    var url = challengeHref(score, autoName());
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url);
    } catch (e) {}
  }
  function wireOverlay() {
    var ov = D.getElementById('ov');
    if (!ov) return;
    var scEl = D.getElementById('ovScore');
    /* Share + Challenge next to Play again */
    var again = ov.querySelector('#again');
    if (again && again.parentNode && !ov.querySelector('[data-gv-share]')) {
      var row = again.parentNode;
      function mk(label, attr) {
        var b = D.createElement('button');
        b.type = 'button'; b.className = 'gv-ovbtn'; b.textContent = label;
        b.setAttribute(attr, '1');
        row.appendChild(b);
        return b;
      }
      var curScore = function () {
        return scEl ? (parseInt(String(scEl.textContent || '').replace(/[^0-9]/g, ''), 10) || 0) : 0;
      };
      mk('🔗 ' + T.share, 'data-gv-share').addEventListener('click', function () { openShare(curScore()); });
      mk('⚔ ' + T.challenge, 'data-gv-challenge').addEventListener('click', function () {
        var S = W.MDNSocial;
        if (S && typeof S.openCreateChallenge === 'function') S.openCreateChallenge(slug, pageTitle());
      });
    }
    if (!scEl) return;
    var lastPosted = 0, lastAt = 0, timer = 0;
    function check() {
      if (W.MDNStartEnd && W.MDNStartEnd.gated && !W.MDNStartEnd.started) return;
      var on = !ov.hidden && !ov.classList.contains('hide');
      if (!on) return;
      var sc = parseInt(String(scEl.textContent || '').replace(/[^0-9]/g, ''), 10) || 0;
      if (sc <= 0 || (sc === lastPosted && Date.now() - lastAt < 20000)) return;
      lastPosted = sc; lastAt = Date.now();
      clearTimeout(timer);
      timer = setTimeout(function () {
        if (!W.MDN || typeof W.MDN.postScore !== 'function') return;
        try {
          Promise.resolve(W.MDN.postScore(slug, sc, autoName())).then(function () {
            boardLoaded = false;
            var tb = D.getElementById('gv-t-scores');
            if (tb && tb.classList.contains('on')) loadBoard(true);
          }, function () {});
        } catch (e) {}
      }, 600);
    }
    try {
      var mo = new MutationObserver(check);
      mo.observe(ov, { attributes: true, attributeFilter: ['class', 'hidden'] });
      mo.observe(scEl, { childList: true, characterData: true, subtree: true });
    } catch (e) {}
    check();
  }

  function init() {
    try { build(); } catch (e) { try { if (W.console) console.warn('game-view', e); } catch (e2) {} }
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', init);
  else init();
})();
