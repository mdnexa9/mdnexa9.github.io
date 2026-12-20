/* MD Nexa arcade — player reviews and comments.
 *
 * A review is a 1-5 star rating, a name and a few lines of text. It is kept
 * per game in localStorage, so it works today with no server and the author
 * can delete it. The module is written against one small remote contract, so
 * shared reviews switch on the day an endpoint exists:
 *
 *   window.MDN_REVIEWS_API = 'https://<reviews-worker>';
 *   GET  <api>/api/reviews?slug=<slug>  ->  {ok:true, reviews:[{id?, name, stars, text, at}]}
 *   POST <api>/api/reviews              ->  {ok:true, review:{id?, name, stars, text, at}}
 *        body: {slug, voter, name, stars, text}
 *
 * Until then the form says plainly that the review is saved on this device.
 *
 * Markup: <div data-reviews="<slug>"></div>   (one per page)
 */
(function () {
  'use strict';
  var D = document, W = window;
  var AR = (D.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0;
  var API = W.MDN_REVIEWS_API || null;
  var KEY = 'mdn:reviews:v1:';
  var S = AR ? {
    intro: 'رأيك يساعد اللاعب التالي على اختيار لعبة.',
    local: 'تعليقاتك تُحفظ على هذا الجهاز فقط، ويمكنك حذفها في أي وقت.',
    empty: 'لا تعليقات بعد — كن أول من يكتب رأيه.',
    stars: 'تقييمك', name: 'اسمك (اختياري)', namePh: 'لاعب',
    text: 'تعليقك', textPh: 'اكتب رأيك في اللعبة…',
    post: 'انشر التعليق', posting: 'جارٍ النشر…',
    done: 'شكرًا — نُشر تعليقك.', saved: 'حُفظ تعليقك على هذا الجهاز.',
    need: 'اختر عدد النجوم واكتب سطرًا أو سطرين أولًا.',
    del: 'احذف تعليقك', anon: 'لاعب', starsAria: '{n} من 5'
  } : {
    intro: 'Your review helps the next player pick a game.',
    local: 'Reviews are saved on this device only, and you can delete yours at any time.',
    empty: 'No reviews yet — be the first to write one.',
    stars: 'Your rating', name: 'Your name (optional)', namePh: 'Player',
    text: 'Your review', textPh: 'Write what you think of the game…',
    post: 'Post review', posting: 'Posting…',
    done: 'Thanks — your review is posted.', saved: 'Your review is saved on this device.',
    need: 'Pick a star rating and write a line or two first.',
    del: 'Delete your review', anon: 'Player', starsAria: '{n} out of 5'
  };

  var CSS = [
    '.rv{font-size:13.5px;line-height:1.6;color:#b6b1d6}',
    '.rv-intro{margin:0 0 4px}',
    '.rv-flag{margin:0 0 12px;font-size:12px;color:#817da6}',
    '.rv-list{display:flex;flex-direction:column;gap:8px;margin:0 0 14px}',
    '.rv-empty{margin:0 0 12px;color:#817da6;font-size:13px}',
    '.rv-item{border:1px solid #1e1c3d;border-radius:13px;background:rgba(9,8,22,.6);padding:10px 13px}',
    '.rv-head{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap;margin-bottom:2px}',
    '.rv-head b{color:#fff;font-size:13px}',
    '.rv-stars{color:#ffd166;letter-spacing:1px;font-size:12.5px}.rv-stars i{color:#3d4560;font-style:normal}',
    '.rv-when{color:#6f6b96;font-size:11.5px;margin-inline-start:auto}',
    '.rv-del{background:none;border:0;color:#817da6;cursor:pointer;font:inherit;font-size:16px;line-height:1;padding:2px 4px;border-radius:6px}',
    '.rv-del:hover,.rv-del:focus-visible{color:#ff9bab;outline:none}',
    '.rv-text{margin:0;white-space:pre-wrap;overflow-wrap:anywhere}',
    '.rv-form{display:flex;flex-direction:column;gap:8px;border-top:1px solid #1e1c3d;padding-top:12px}',
    '.rv-row{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center}',
    '.rv-lab{font-size:12px;color:#9b96bf;min-width:0}',
    '.rv-pick{display:inline-flex;gap:2px}',
    '.rv-pick button{background:none;border:0;padding:0 2px;font-size:21px;line-height:1.1;color:#3d4560;cursor:pointer;font-family:inherit;transition:color .12s,transform .12s}',
    '.rv-pick button.on{color:#ffd166}',
    '.rv-pick button:hover,.rv-pick button:focus-visible{transform:scale(1.15);color:#ffd166}',
    '.rv-pick button:focus-visible{outline:2px solid #5fe3ff;outline-offset:2px;border-radius:6px}',
    '.rv input[type=text],.rv textarea{width:100%;box-sizing:border-box;background:#090818;border:1px solid #262350;color:#eef1f9;border-radius:10px;padding:9px 11px;font:inherit;font-size:13px}',
    '.rv textarea{min-height:76px;resize:vertical}',
    '.rv input:focus-visible,.rv textarea:focus-visible{outline:2px solid #5fe3ff;outline-offset:1px}',
    '.rv-actions{display:flex;align-items:center;gap:10px;flex-wrap:wrap}',
    '.rv-send{font:inherit;font-size:13px;font-weight:750;border:0;border-radius:999px;padding:9px 18px;background:linear-gradient(96deg,#4ed5ff,#7b8cf8 55%,#9e6df7);color:#08101f;cursor:pointer}',
    '.rv-send[disabled]{opacity:.6;cursor:wait}',
    '.rv-msg{font-size:12.5px;color:#8ef0c0}.rv-msg.err{color:#ff9bab}'
  ].join('\n');

  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function ls(k, v) {
    try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) {}
    return null;
  }
  function read(slug) {
    try {
      var a = JSON.parse(ls(KEY + slug) || '[]');
      return Array.isArray(a) ? a.filter(function (r) { return r && r.text && r.stars; }) : [];
    } catch (e) { return []; }
  }
  function write(slug, list) {
    try { ls(KEY + slug, JSON.stringify(list.slice(0, 40))); } catch (e) {}
  }
  function date(ts) {
    try { return new Date(ts).toLocaleDateString(AR ? 'ar' : 'en', { year: 'numeric', month: 'short', day: 'numeric' }); }
    catch (e) { return ''; }
  }
  function starsHtml(n) {
    var h = '';
    for (var i = 1; i <= 5; i++) h += i <= n ? '★' : '<i>★</i>';
    return h;
  }
  function say(name, params) {
    try { if (W.MDNAnalytics && W.MDNAnalytics.event) W.MDNAnalytics.event(name, params || {}); } catch (e) {}
  }
  function clean(v, max) {
    return String(v == null ? '' : v).replace(/\s+/g, ' ').trim().slice(0, max);
  }

  function itemHtml(r, i) {
    return '<div class="rv-item" data-i="' + i + '"><div class="rv-head"><b>' + esc(r.name || S.anon) + '</b>' +
      '<span class="rv-stars" aria-label="' + esc(S.starsAria.replace('{n}', r.stars)) + '">' + starsHtml(+r.stars) + '</span>' +
      '<span class="rv-when">' + esc(date(r.at)) + '</span>' +
      (r.own ? '<button class="rv-del" type="button" data-del="' + i + '" aria-label="' + esc(S.del) + '" title="' + esc(S.del) + '">×</button>' : '') +
      '</div><p class="rv-text">' + esc(r.text) + '</p></div>';
  }

  function mount(box) {
    var slug = box.getAttribute('data-reviews');
    if (!slug || box.getAttribute('data-ready')) return;
    box.setAttribute('data-ready', '1');
    box.className = (box.className ? box.className + ' ' : '') + 'rv';
    var list = read(slug), pick = 0;

    box.innerHTML =
      '<p class="rv-intro">' + S.intro + '</p>' +
      (API ? '' : '<p class="rv-flag">' + S.local + '</p>') +
      '<div class="rv-list" aria-live="polite"></div>' +
      '<form class="rv-form" novalidate>' +
        '<div class="rv-row"><span class="rv-lab">' + S.stars + '</span><span class="rv-pick" role="group" aria-label="' + esc(S.stars) + '">' +
          [1, 2, 3, 4, 5].map(function (n) {
            return '<button type="button" data-v="' + n + '" aria-label="' + esc(S.starsAria.replace('{n}', n)) + '" aria-pressed="false">★</button>';
          }).join('') + '</span></div>' +
        '<div class="rv-row"><label class="rv-lab" style="flex:1;min-width:150px">' + S.name +
          '<input type="text" class="rv-name" maxlength="20" placeholder="' + esc(S.namePh) + '" autocomplete="nickname"></label></div>' +
        '<label class="rv-lab">' + S.text +
          '<textarea class="rv-textarea" maxlength="600" placeholder="' + esc(S.textPh) + '" required></textarea></label>' +
        '<div class="rv-actions"><button class="rv-send" type="submit">' + S.post + '</button><span class="rv-msg" role="status"></span></div>' +
      '</form>';

    var listEl = box.querySelector('.rv-list');
    var pickEl = box.querySelector('.rv-pick');
    var nameEl = box.querySelector('.rv-name');
    var textEl = box.querySelector('.rv-textarea');
    var sendEl = box.querySelector('.rv-send');
    var msgEl = box.querySelector('.rv-msg');
    var formEl = box.querySelector('.rv-form');
    nameEl.value = ls('mdn:name') || '';

    function paintList() {
      listEl.innerHTML = list.length ? list.map(itemHtml).join('') : '<p class="rv-empty" style="margin:0">' + S.empty + '</p>';
    }
    function paintPick() {
      [].forEach.call(pickEl.querySelectorAll('button'), function (b) {
        var on = +b.getAttribute('data-v') <= pick;
        b.classList.toggle('on', on);
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
    }
    pickEl.addEventListener('click', function (e) {
      var b = e.target.closest ? e.target.closest('button[data-v]') : null;
      if (!b) return;
      pick = +b.getAttribute('data-v');
      paintPick();
    });
    listEl.addEventListener('click', function (e) {
      var b = e.target.closest ? e.target.closest('[data-del]') : null;
      if (!b) return;
      var i = +b.getAttribute('data-del');
      var gone = list.splice(i, 1)[0];
      write(slug, list);
      paintList();
      say('review_delete', { slug: slug });
      if (API && gone && gone.id) {
        try { fetch(API + '/api/reviews?id=' + encodeURIComponent(gone.id), { method: 'DELETE', keepalive: true }); } catch (er) {}
      }
    });
    formEl.addEventListener('submit', function (e) {
      e.preventDefault();
      var text = clean(textEl.value, 600);
      if (!pick || text.length < 4) {
        msgEl.className = 'rv-msg err';
        msgEl.textContent = S.need;
        (pick ? textEl : pickEl.querySelector('button')).focus();
        return;
      }
      var who = clean(nameEl.value, 20);
      if (who) { try { ls('mdn:name', who); } catch (er) {} }
      var row = { id: 'r' + Date.now().toString(36) + Math.floor(Math.random() * 1e4).toString(36), name: who || S.anon, stars: pick, text: text, at: Date.now(), own: true };
      sendEl.disabled = true;
      msgEl.className = 'rv-msg';
      msgEl.textContent = S.posting;
      function finish(saved, shared) {
        sendEl.disabled = false;
        list.unshift(saved);
        write(slug, list);
        paintList();
        paintPick();
        pick = 0;
        textEl.value = '';
        msgEl.textContent = shared && !saved._local ? S.done : S.saved;
        say('review_post', { slug: slug, stars: saved.stars, shared: !!shared });
      }
      if (API) {
        fetch(API + '/api/reviews', {
          method: 'POST', headers: { 'content-type': 'application/json' },
          body: JSON.stringify({ slug: slug, voter: (W.MDN && W.MDN.voter && W.MDN.voter()) || '', name: row.name, stars: row.stars, text: row.text })
        }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
          .then(function (j) {
            if (!j || j.ok === false) throw new Error('api');
            var got = j.review || {};
            finish({ id: got.id || row.id, name: got.name || row.name, stars: got.stars || row.stars, text: got.text || row.text, at: got.at || row.at, own: true }, true);
          })
          .catch(function () { row._local = true; finish(row, false); });
      } else {
        row._local = true;
        setTimeout(function () { finish(row, false); }, 150);
      }
    });

    paintList();
    paintPick();

    if (API) {
      fetch(API + '/api/reviews?slug=' + encodeURIComponent(slug))
        .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
        .then(function (j) {
          var remote = (j && j.reviews) || [];
          if (!remote.length) return;
          var seen = {}, merged = [];
          list.concat(remote).forEach(function (r) {
            if (!r || !r.text || !r.stars) return;
            var k = String(r.id || '') + '|' + r.text;
            if (seen[k]) return;
            seen[k] = 1;
            merged.push({ id: r.id, name: r.name || S.anon, stars: +r.stars, text: r.text, at: r.at || Date.now(), own: !!r.own || (r.id && list.some(function (x) { return x.id === r.id; })) });
          });
          merged.sort(function (a, b) { return (b.at || 0) - (a.at || 0); });
          list = merged;
          paintList();
        })
        .catch(function () {});
    }
  }

  function boot() {
    if (!D.getElementById('mdn-rv-css')) {
      var s = D.createElement('style');
      s.id = 'mdn-rv-css'; s.textContent = CSS;
      (D.head || D.documentElement).appendChild(s);
    }
    [].forEach.call(D.querySelectorAll('[data-reviews]'), mount);
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
