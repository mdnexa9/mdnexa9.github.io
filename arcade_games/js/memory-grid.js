(function () {
  'use strict';

  var board = document.getElementById('board');
  var movesEl = document.getElementById('score');
  var bestEl = document.getElementById('best');
  var timeEl = document.getElementById('time');
  var ov = document.getElementById('ov');
  var ovTitle = document.getElementById('ovTitle');
  var ovScore = document.getElementById('ovScore');
  var ovNote = document.getElementById('ovNote');
  var again = document.getElementById('again');
  var KEY = 'mdn:best:memory-grid';

  var SYMBOLS = ['\ud83c\udf19', '\u26a1', '\ud83d\udd25', '\ud83c\udf0a', '\ud83c\udf3f', '\ud83d\udc8e', '\ud83d\ude80', '\ud83c\udfa7'];
  var best = 0;
  try { best = parseInt(localStorage.getItem(KEY) || '0', 10) || 0; } catch (e) {}
  bestEl.textContent = best;

  var first = null, second = null, lock = false;
  var moves = 0, found = 0, started = 0, timer = null;

  function shuffle(a) {
    for (var i = a.length - 1; i > 0; i--) {
      var j = (Math.random() * (i + 1)) | 0;
      var tmp = a[i]; a[i] = a[j]; a[j] = tmp;
    }
    return a;
  }

  function startTimer() {
    if (timer) return;
    started = Date.now();
    timer = setInterval(function () {
      timeEl.textContent = Math.floor((Date.now() - started) / 1000) + 's';
    }, 500);
  }

  function stopTimer() { if (timer) { clearInterval(timer); timer = null; } }

  function reset() {
    board.innerHTML = '';
    first = second = null;
    lock = false;
    moves = 0; found = 0;
    started = 0;
    stopTimer();
    movesEl.textContent = '0';
    timeEl.textContent = '0s';
    ov.classList.add('hide');

    var deck = shuffle(SYMBOLS.concat(SYMBOLS));
    deck.forEach(function (sym, i) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'mcard';
      b.setAttribute('data-sym', sym);
      b.setAttribute('aria-label', 'Card ' + (i + 1));
      b.innerHTML = '<span class="face">?</span>';
      b.addEventListener('click', function () { flip(b); });
      board.appendChild(b);
    });
  }

  function flip(b) {
    if (lock || b === first || b.classList.contains('done')) return;
    startTimer();
    b.classList.add('open');
    b.querySelector('.face').textContent = b.getAttribute('data-sym');

    if (!first) { first = b; return; }

    second = b;
    moves += 1;
    movesEl.textContent = moves;

    if (first.getAttribute('data-sym') === second.getAttribute('data-sym')) {
      first.classList.add('done');
      second.classList.add('done');
      found += 1;
      first = second = null;
      if (found === SYMBOLS.length) finish();
      return;
    }

    lock = true;
    var a = first, c = second;
    setTimeout(function () {
      a.classList.remove('open');
      c.classList.remove('open');
      a.querySelector('.face').textContent = '?';
      c.querySelector('.face').textContent = '?';
      first = second = null;
      lock = false;
    }, 620);
  }

  function finish() {
    stopTimer();
    var secs = Math.max(1, Math.floor((Date.now() - started) / 1000));
    var points = Math.max(60, 420 - moves * 9 - secs * 2);
    ovTitle.textContent = 'Cleared';
    ovScore.textContent = points;
    ovNote.textContent = moves + ' moves in ' + secs + ' seconds';
    ov.classList.remove('hide');
    if (points > best) {
      best = points;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
      bestEl.textContent = best;
    }
  }

  again.addEventListener('click', reset);
  reset();
})();
