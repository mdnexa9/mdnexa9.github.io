(function () {
  'use strict';

  var board = document.getElementById('board');
  var statusEl = document.getElementById('status');
  var scoreEl = document.getElementById('score');
  var bestEl = document.getElementById('best');
  var ov = document.getElementById('ov');
  var ovTitle = document.getElementById('ovTitle');
  var ovScore = document.getElementById('ovScore');
  var ovNote = document.getElementById('ovNote');
  var again = document.getElementById('again');
  var levelBtns = [].slice.call(document.querySelectorAll('[data-level]'));
  var KEY = 'mdn:best:tic-tac-tactics';

  var LINES = [[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]];
  var level = 'normal';
  var grid = [], busy = false, over = false, cells = [];

  var best = 0;
  try { best = parseInt(localStorage.getItem(KEY) || '0', 10) || 0; } catch (e) {}
  bestEl.textContent = best;

  var score = 0;
  scoreEl.textContent = '0';

  function winner(b) {
    for (var i = 0; i < LINES.length; i++) {
      var a = LINES[i];
      if (b[a[0]] && b[a[0]] === b[a[1]] && b[a[1]] === b[a[2]]) return b[a[0]];
    }
    for (var j = 0; j < 9; j++) if (!b[j]) return '';
    return 'D';
  }

  function solve(b, player) {
    var w = winner(b);
    if (w === 'O') return { score: 10 };
    if (w === 'X') return { score: -10 };
    if (w === 'D') return { score: 0 };

    var options = [], bestScore = player === 'O' ? -99 : 99;
    for (var i = 0; i < 9; i++) {
      if (b[i]) continue;
      b[i] = player;
      var s = solve(b, player === 'O' ? 'X' : 'O').score;
      b[i] = '';
      if (player === 'O' ? s > bestScore : s < bestScore) { bestScore = s; options = [i]; }
      else if (s === bestScore) options.push(i);
    }
    return { score: bestScore, move: options[(Math.random() * options.length) | 0] };
  }

  function pickAi() {
    var free = [];
    for (var i = 0; i < 9; i++) if (!grid[i]) free.push(i);
    var randomChance = level === 'easy' ? 1 : level === 'normal' ? 0.3 : 0;
    if (Math.random() < randomChance) return free[(Math.random() * free.length) | 0];
    var bestMove = solve(grid.slice(), 'O').move;
    return typeof bestMove === 'number' ? bestMove : free[0];
  }

  function paint() {
    for (var i = 0; i < 9; i++) {
      var el = cells[i];
      el.textContent = grid[i];
      el.className = 'tcell' + (grid[i] ? ' ' + grid[i].toLowerCase() : '');
      el.disabled = !!grid[i] || over || busy;
    }
  }

  function endRound(result) {
    over = true;
    paint();
    var points = result === 'X' ? 10 : result === 'D' ? 3 : 0;
    score += points;
    scoreEl.textContent = score;
    if (result === 'X') statusEl.textContent = 'You win this round.';
    else if (result === 'D') statusEl.textContent = 'A draw \u2014 the AI is holding.';
    else statusEl.textContent = 'The AI took this round.';

    ovTitle.textContent = result === 'X' ? 'You win' : result === 'D' ? 'Draw' : 'AI wins';
    ovScore.textContent = score;
    ovNote.textContent = '+' + points + ' this round \u00b7 total ' + score;
    ov.classList.remove('hide');

    if (score > best) {
      best = score;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
      bestEl.textContent = best;
    }
  }

  function play(i) {
    if (busy || over || grid[i]) return;
    grid[i] = 'X';
    paint();
    var w = winner(grid);
    if (w) return endRound(w);

    busy = true;
    setTimeout(function () {
      var m = pickAi();
      if (typeof m === 'number') grid[m] = 'O';
      busy = false;
      paint();
      var w2 = winner(grid);
      if (w2) endRound(w2);
    }, 260);
  }

  function newRound() {
    grid = ['', '', '', '', '', '', '', '', ''];
    over = false;
    busy = false;
    statusEl.textContent = 'You are X and move first.';
    ov.classList.add('hide');
    paint();
  }

  for (var i = 0; i < 9; i++) {
    (function (idx) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'tcell';
      b.addEventListener('click', function () { play(idx); });
      board.appendChild(b);
      cells.push(b);
    })(i);
  }

  levelBtns.forEach(function (b) {
    b.addEventListener('click', function () {
      level = b.getAttribute('data-level');
      levelBtns.forEach(function (o) { o.classList.toggle('on', o === b); });
      newRound();
    });
  });

  again.addEventListener('click', newRound);
  newRound();
})();
