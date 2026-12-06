/* MD Nexa play-page player: one remembered display name, and the weekly board.
 *
 * Loaded after /play/ratings.js on every game page. It does not replace the
 * ratings client; it wraps MDN.postScore so the first post asks for a name and
 * every later post reuses the one saved in localStorage next to the anonymous
 * device id the boards already use. No account, no e-mail, no password.
 */
(function () {
  'use strict';
  var MDN = window.MDN;
  if (!MDN || !MDN.postScore) return;
  if (MDN.__player) return;
  MDN.__player = true;

  var KEY = 'mdn:name';
  var CSS = [
    '.mdn-modal{position:fixed;inset:0;z-index:9999;background:rgba(4,5,11,.78);backdrop-filter:blur(6px);display:flex;align-items:center;justify-content:center;padding:20px}',
    '.mdn-modal-card{width:min(100%,400px);background:#0b0f1c;border:1px solid #26304a;border-radius:18px;padding:22px 22px 18px;box-shadow:0 30px 80px -30px #000;color:#eef1f9;font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}',
    '.mdn-modal-card h2{margin:0 0 6px;font-size:19px;letter-spacing:-.01em}',
    '.mdn-modal-card p{margin:0 0 14px;color:#98a3bf;font-size:13.5px}',
    '.mdn-modal-card input{width:100%;background:#070a14;border:1px solid #26304a;color:#eef1f9;border-radius:11px;padding:11px 13px;font:inherit;font-size:15px}',
    '.mdn-modal-card input:focus{outline:none;border-color:#4d5f8c}',
    '.mdn-modal-row{display:flex;gap:9px;margin:14px 0 0}',
    '.mdn-modal-row button{font:inherit;font-size:13.5px;font-weight:650;border-radius:999px;padding:9px 16px;cursor:pointer;border:0}',
    '.mdn-modal-row .pri{background:linear-gradient(96deg,#4ed5ff,#7b8cf8 55%,#9e6df7);color:#08101f}',
    '.mdn-modal-row .gho{background:transparent;border:1px solid #2b3450;color:#c3cde4}',
    '.mdn-who{display:inline-flex;align-items:center;gap:7px;font-size:12.5px;color:#8b96b4;margin-inline-end:8px}',
    '.mdn-who b{color:#eef1f9;font-weight:650}',
    '.mdn-who button{background:none;border:0;color:#9fb0ff;font:inherit;font-size:12.5px;cursor:pointer;padding:0;text-decoration:underline;text-decoration-color:#33405e}'
  ].join('\n');

  function ls(k, v) {
    try {
      if (v === undefined) return localStorage.getItem(k);
      localStorage.setItem(k, v);
    } catch (e) {}
    return null;
  }
  function clean(v) {
    return String(v == null ? '' : v).replace(/[<>&"'`\\]/g, '').replace(/\s+/g, ' ').trim().slice(0, 14);
  }
  function usable(v) {
    v = clean(v);
    return v && !/^(player|walker|guest|you|me|tester)$/i.test(v) ? v : '';
  }
  function current() { return clean(ls(KEY) || ''); }
  function suggest() { return 'Player ' + String(MDN.voter() || 'X').slice(-3).toUpperCase(); }
  function save(v, push) {
    v = clean(v);
    if (!v) return '';
    ls(KEY, v);
    if (push && MDN.api) {
      try { MDN.api('/api/name', { voter: MDN.voter(), name: v }).catch(function () {}); } catch (e) {}
    }
    return v;
  }

  var box = null;
  function ask(done) {
    if (box) return;
    if (!document.getElementById('mdn-player-css')) {
      var st = document.createElement('style');
      st.id = 'mdn-player-css'; st.textContent = CSS;
      (document.head || document.documentElement).appendChild(st);
    }
    var wrap = document.createElement('div');
    wrap.className = 'mdn-modal';
    wrap.setAttribute('role', 'dialog');
    wrap.setAttribute('aria-modal', 'true');
    wrap.setAttribute('aria-label', 'Choose your leaderboard name');
    wrap.innerHTML = '<div class="mdn-modal-card"><h2>Pick a name for the board</h2>' +
      '<p>It is shown next to your scores. Asked once, then remembered on this device — no account, no e-mail.</p>' +
      '<input type="text" maxlength="14" aria-label="Display name, up to 14 characters">' +
      '<div class="mdn-modal-row"><button type="button" class="pri">Save name</button>' +
      '<button type="button" class="gho">Not now</button></div></div>';
    (document.body || document.documentElement).appendChild(wrap);
    box = wrap;
    var input = wrap.querySelector('input');
    input.value = current() || suggest();
    setTimeout(function () { try { input.focus(); input.select(); } catch (e) {} }, 30);
    function close(v) {
      if (box && box.parentNode) box.parentNode.removeChild(box);
      box = null;
      done(v || '');
    }
    wrap.querySelector('.pri').addEventListener('click', function () {
      close(save(input.value || suggest(), true));
    });
    wrap.querySelector('.gho').addEventListener('click', function () { close(usable(input.value)); });
    wrap.addEventListener('click', function (e) { if (e.target === wrap) close(usable(input.value)); });
    input.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') { e.preventDefault(); close(save(input.value || suggest(), true)); }
      if (e.key === 'Escape') close('');
    });
  }
  function ensure() {
    var cur = current();
    if (cur) return Promise.resolve(cur);
    return new Promise(function (resolve) {
      ask(function (v) { resolve(usable(v) || ''); });
    });
  }

  // Wrap the poster: name first, then the score.
  var post = MDN.postScore;
  MDN.postScore = function (slug, score, nameIn) {
    var given = usable(nameIn);
    if (given && !current()) save(given, true);
    return ensure().then(function (who) {
      if (!who) throw new Error('no name');
      return post.call(MDN, slug, score, who);
    });
  };

  // The shared weekly board, when this build of ratings.js does not carry it.
  if (!MDN.getWeek) {
    MDN.getWeek = function (limit, days) {
      return MDN.api('/api/week?limit=' + (limit || 25) + '&days=' + (days || 7))
        .then(function (j) { return { shared: true, players: j.players || [], since: j.since }; })
        .catch(function () { return { shared: false, players: [] }; });
    };
  }

  MDN.askName = ask;
  MDN.playerName = current;

  // Show "Playing as X · change" beside the post button on game pages.
  function strip() {
    var bars = [].slice.call(document.querySelectorAll('.pbar .pactions'));
    bars.forEach(function (bar) {
      if (bar.querySelector('.mdn-who')) return;
      var who = document.createElement('span');
      who.className = 'mdn-who';
      function paint() {
        who.innerHTML = '';
        var cur = current();
        who.appendChild(document.createTextNode(cur ? 'Playing as ' : 'No name yet '));
        if (cur) { var b = document.createElement('b'); b.textContent = cur; who.appendChild(b); }
        var edit = document.createElement('button');
        edit.type = 'button';
        edit.textContent = cur ? 'change' : 'set';
        edit.addEventListener('click', function () { ask(paint); });
        who.appendChild(edit);
      }
      paint();
      bar.insertBefore(who, bar.firstChild);
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', strip);
  else strip();
})();
