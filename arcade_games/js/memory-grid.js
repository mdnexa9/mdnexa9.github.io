(function () {
  'use strict';

  var board = document.getElementById('board');
  var wrap = document.getElementById('vwrap');
  var movesEl = document.getElementById('score');
  var bestEl = document.getElementById('best');
  var timeEl = document.getElementById('time');
  var ov = document.getElementById('ov');
  var ovTitle = document.getElementById('ovTitle');
  var ovScore = document.getElementById('ovScore');
  var ovNote = document.getElementById('ovNote');
  var again = document.getElementById('again');
  var KEY = 'mdn:best:memory-grid';

  /* Eight pairs. Every pair has its own shape and its own colour, so the board
     is readable without relying on colour alone. */
  var PAIRS = [
    { g: '\u25c6', c: '#38e8ff' }, /* diamond   */
    { g: '\u25b2', c: '#ff5fd2' }, /* triangle  */
    { g: '\u25cf', c: '#8ef0c0' }, /* circle    */
    { g: '\u25a0', c: '#ffd166' }, /* square    */
    { g: '\u271a', c: '#a06bff' }, /* cross     */
    { g: '\u2726', c: '#ff8a4c' }, /* star      */
    { g: '\u2b22', c: '#7b8cf8' }, /* hexagon   */
    { g: '\u25c8', c: '#f4f2ff' }  /* ring      */
  ];

  var best = 0;
  try { best = parseInt(localStorage.getItem(KEY) || '0', 10) || 0; } catch (e) {}
  bestEl.textContent = best;

  var first = null, second = null, lock = false;
  var moves = 0, found = 0, streak = 0, bestStreak = 0;
  var started = 0, timer = null, over = false, cards = [];

  function shuffle(a) {
    for (var i = a.length - 1; i > 0; i--) {
      var j = (Math.random() * (i + 1)) | 0;
      var tmp = a[i]; a[i] = a[j]; a[j] = tmp;
    }
    return a;
  }

  function sound(freq, dur, opt) {
    if (window.Kit && window.Kit.tone) window.Kit.tone(freq, dur, opt || {});
  }

  function startTimer() {
    if (timer) return;
    started = Date.now();
    timer = setInterval(function () {
      timeEl.textContent = Math.floor((Date.now() - started) / 1000) + 's';
    }, 500);
  }

  function stopTimer() { if (timer) { clearInterval(timer); timer = null; } }

  function faceDown(b) {
    b.classList.remove('open', 'done', 'wrong');
    b.setAttribute('aria-label', b.getAttribute('data-name') + ', face down');
  }

  function sparks(b) {
    var colour = b.style.getPropertyValue('--g') || '#38e8ff';
    for (var i = 0; i < 7; i++) {
      var s = document.createElement('span');
      var a = (Math.PI * 2 * i) / 7 + Math.random() * 0.6;
      var r = 26 + Math.random() * 26;
      s.className = 'mspark';
      s.style.setProperty('--g', colour);
      s.style.setProperty('--dx', Math.cos(a) * r + 'px');
      s.style.setProperty('--dy', Math.sin(a) * r + 'px');
      b.appendChild(s);
      (function (node) {
        setTimeout(function () { if (node.parentNode) node.parentNode.removeChild(node); }, 600);
      })(s);
    }
  }

  function reset() {
    board.innerHTML = '';
    first = second = null;
    lock = false;
    over = false;
    moves = 0; found = 0; streak = 0; bestStreak = 0;
    started = 0;
    stopTimer();
    movesEl.textContent = '0';
    timeEl.textContent = '0s';
    ov.classList.add('hide');

    var deck = shuffle(PAIRS.concat(PAIRS));
    cards = [];
    deck.forEach(function (pair, i) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'mcard3';
      b.style.setProperty('--g', pair.c);
      b.setAttribute('data-sym', pair.g);
      b.setAttribute('data-name', 'Card ' + (i + 1));
      b.setAttribute('role', 'gridcell');
      b.setAttribute('aria-label', 'Card ' + (i + 1) + ', face down');
      b.innerHTML = '<span class="in">' +
        '<span class="face back" aria-hidden="true"></span>' +
        '<span class="face front" aria-hidden="true"><b>' + pair.g + '</b></span>' +
        '</span>';
      b.addEventListener('click', function () { flip(b); });
      board.appendChild(b);
      cards.push(b);
    });
  }

  function flip(b) {
    if (lock || over || b === first || b.classList.contains('done') || b.classList.contains('open')) return;
    startTimer();
    b.classList.add('open');
    b.setAttribute('aria-label', b.getAttribute('data-name') + ', ' + b.getAttribute('data-sym'));
    sound(520 + Math.random() * 90, 0.09, { type: 'triangle', vol: 0.18 });

    if (!first) { first = b; return; }

    second = b;
    moves += 1;
    movesEl.textContent = moves;

    if (first.getAttribute('data-sym') === second.getAttribute('data-sym')) {
      first.classList.add('done');
      second.classList.add('done');
      found += 1;
      streak += 1;
      if (streak > bestStreak) bestStreak = streak;
      sparks(second);
      sound(660 + found * 45, 0.16, { type: 'square', to: 1100, vol: 0.22 });
      first = second = null;
      if (found === PAIRS.length) finish();
      return;
    }

    streak = 0;
    lock = true;
    var a = first, c = second;
    a.classList.add('wrong');
    c.classList.add('wrong');
    sound(190, 0.14, { type: 'sawtooth', to: 130, vol: 0.16 });
    setTimeout(function () {
      faceDown(a);
      faceDown(c);
      first = second = null;
      lock = false;
    }, 640);
  }

  function finish() {
    stopTimer();
    over = true;
    var secs = Math.max(1, Math.floor((Date.now() - started) / 1000));
    var points = Math.max(80, 1000 - moves * 14 - secs * 4 + bestStreak * 15);
    ovTitle.textContent = 'Vault cleared';
    ovScore.textContent = points;
    ovNote.textContent = moves + ' moves in ' + secs + 's · best streak ' + bestStreak;
    ov.classList.remove('hide');
    sound(523, 0.18, { type: 'square', vol: 0.25 });
    setTimeout(function () { sound(784, 0.3, { type: 'square', to: 1200, vol: 0.25 }); }, 120);
    if (points > best) {
      best = points;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
      bestEl.textContent = best;
    }
  }

  /* Keyboard: arrows walk the grid, Enter/Space flips (native on a button). */
  board.addEventListener('keydown', function (e) {
    var i = cards.indexOf(document.activeElement);
    if (i < 0) return;
    var n = i;
    if (e.key === 'ArrowRight') n = i % 4 === 3 ? i - 3 : i + 1;
    else if (e.key === 'ArrowLeft') n = i % 4 === 0 ? i + 3 : i - 1;
    else if (e.key === 'ArrowDown') n = (i + 4) % 16;
    else if (e.key === 'ArrowUp') n = (i + 12) % 16;
    else return;
    e.preventDefault();
    cards[n].focus();
  });

  /* The board tips toward the pointer: the depth is real perspective, but it
     is decoration, so it is off on touch screens and for reduced motion. */
  var fine = false;
  try { fine = window.matchMedia('(hover:hover) and (pointer:fine)').matches; } catch (e) {}
  var calm = false;
  try { calm = window.matchMedia('(prefers-reduced-motion:reduce)').matches; } catch (e) {}
  if (fine && !calm && wrap) {
    wrap.addEventListener('pointermove', function (e) {
      var r = wrap.getBoundingClientRect();
      var x = (e.clientX - r.left) / r.width - 0.5;
      var y = (e.clientY - r.top) / r.height - 0.5;
      board.style.setProperty('--ty', (x * 9).toFixed(2) + 'deg');
      board.style.setProperty('--tx', (10 - y * 7).toFixed(2) + 'deg');
    });
    wrap.addEventListener('pointerleave', function () {
      board.style.setProperty('--ty', '0deg');
      board.style.setProperty('--tx', '10deg');
    });
  }

  again.addEventListener('click', reset);
  reset();

  window.MDN = {
    restart: reset,
    state: function () {
      return { moves: moves, found: found, over: over, streak: bestStreak };
    }
  };
})();
