/* 2048 — MD Nexa Game Kit
 * The classic 4x4 sliding puzzle. Swipe or arrow keys.
 */
(function () {
  'use strict';

  var N = 4;
  var boardEl = document.getElementById('board');
  var scoreEl = document.getElementById('score');
  var bestEl = document.getElementById('best');
  var ov = document.getElementById('ov');
  var ovScore = document.getElementById('ovScore');

  var board = [];
  var score = 0;
  var best = 0;
  var locked = false;
  var cells = [];

  function loadBest() {
    try { return parseInt(localStorage.getItem('mdk_2048_best') || '0', 10) || 0; } catch (e) { return 0; }
  }
  function saveBest(v) {
    try { localStorage.setItem('mdk_2048_best', String(v)); } catch (e) {}
  }

  function buildDom() {
    boardEl.innerHTML = '';
    cells = [];
    for (var i = 0; i < N * N; i++) {
      var d = document.createElement('div');
      d.className = 'cell';
      boardEl.appendChild(d);
      cells.push(d);
    }
  }

  function render(popIndex) {
    for (var i = 0; i < N * N; i++) {
      var v = board[i];
      var d = cells[i];
      d.className = 'cell' + (v ? ' t' + v : '');
      d.textContent = v ? String(v) : '';
      if (popIndex === i) {
        d.classList.remove('pop');
        void d.offsetWidth;
        d.classList.add('pop');
      }
    }
    scoreEl.textContent = String(score);
    bestEl.textContent = String(best);
  }

  function emptyIndexes() {
    var out = [];
    for (var i = 0; i < board.length; i++) if (!board[i]) out.push(i);
    return out;
  }

  function addTile() {
    var e = emptyIndexes();
    if (!e.length) return -1;
    var idx = e[Math.floor(Math.random() * e.length)];
    board[idx] = Math.random() < 0.9 ? 2 : 4;
    return idx;
  }

  function slideLine(line) {
    var arr = line.filter(function (v) { return v; });
    var out = [];
    var gained = 0;
    for (var i = 0; i < arr.length; i++) {
      if (i < arr.length - 1 && arr[i] === arr[i + 1]) {
        out.push(arr[i] * 2);
        gained += arr[i] * 2;
        i++;
      } else {
        out.push(arr[i]);
      }
    }
    while (out.length < N) out.push(0);
    return { line: out, gained: gained };
  }

  function linesFor(dir) {
    // returns array of index arrays, each ordered in the direction of travel
    var out = [], i, r, c;
    for (i = 0; i < N; i++) {
      var line = [];
      for (var j = 0; j < N; j++) {
        if (dir === 'left') { r = i; c = j; }
        else if (dir === 'right') { r = i; c = N - 1 - j; }
        else if (dir === 'up') { r = j; c = i; }
        else { r = N - 1 - j; c = i; }
        line.push(r * N + c);
      }
      out.push(line);
    }
    return out;
  }

  function move(dir) {
    if (locked) return;
    var before = board.join(',');
    var gainedTotal = 0;
    var lines = linesFor(dir);
    for (var i = 0; i < lines.length; i++) {
      var idx = lines[i];
      var values = idx.map(function (k) { return board[k]; });
      var res = slideLine(values);
      gainedTotal += res.gained;
      for (var j = 0; j < idx.length; j++) board[idx[j]] = res.line[j];
    }
    if (board.join(',') === before) return;

    score += gainedTotal;
    var pop = addTile();
    if (score > best) { best = score; saveBest(best); }
    render(pop);
    if (!movesLeft()) gameOver();
  }

  function movesLeft() {
    if (emptyIndexes().length) return true;
    for (var r = 0; r < N; r++) {
      for (var c = 0; c < N; c++) {
        var v = board[r * N + c];
        if (c < N - 1 && board[r * N + c + 1] === v) return true;
        if (r < N - 1 && board[(r + 1) * N + c] === v) return true;
      }
    }
    return false;
  }

  function gameOver() {
    locked = true;
    ovScore.textContent = String(score);
    ov.classList.remove('hide');
  }

  function reset() {
    board = new Array(N * N).fill(0);
    score = 0;
    locked = false;
    best = loadBest();
    addTile();
    addTile();
    ov.classList.add('hide');
    render();
  }

  /* -------- input -------- */
  var startX = 0, startY = 0, tracking = false;

  boardEl.addEventListener('pointerdown', function (e) {
    tracking = true;
    startX = e.clientX;
    startY = e.clientY;
  });

  window.addEventListener('pointerup', function (e) {
    if (!tracking) return;
    tracking = false;
    var dx = e.clientX - startX;
    var dy = e.clientY - startY;
    if (Math.max(Math.abs(dx), Math.abs(dy)) < 24) return;
    if (Math.abs(dx) > Math.abs(dy)) move(dx > 0 ? 'right' : 'left');
    else move(dy > 0 ? 'down' : 'up');
  });

  window.addEventListener('keydown', function (e) {
    var map = { ArrowLeft: 'left', ArrowRight: 'right', ArrowUp: 'up', ArrowDown: 'down' };
    if (map[e.key]) { e.preventDefault(); move(map[e.key]); }
    if (e.key === 'Enter' && locked) reset();
  });

  document.getElementById('again').addEventListener('click', reset);
  document.getElementById('restart').addEventListener('click', reset);

  buildDom();
  reset();
})();
