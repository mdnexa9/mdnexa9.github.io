/* Doubloon — tap two matching coins together and watch them climb.
 *
 * A six by six board of coins. Two neighbours of the same rank merge into the
 * next rank: copper, silver, gold, crown, ruby, emerald, sapphire, star, moon,
 * sun, comet, and finally the doubloon. Every fourth merge drops a new copper
 * on the board, so the board fills up while you climb. Merging again within two
 * seconds builds a multiplier. When the board is full and no two neighbours
 * match, the run is over.
 *
 * Everything is drawn per frame and every sound is synthesised with WebAudio:
 * no images, no audio files, no third-party code.
 *
 * Computer: arrows move, Space picks up or drops, S shuffles.
 * Phone: tap a coin, then tap a neighbour of the same rank.
 */
(function () {
  'use strict';

  var K = window.Kit;
  var cv = document.getElementById('c'), g = cv.getContext('2d');
  var W = 720, H = 1280;
  cv.width = W; cv.height = H;

  var scoreEl = document.getElementById('score'),
      levelEl = document.getElementById('time'),
      bestEl = document.getElementById('best'),
      ov = document.getElementById('ov'),
      ovTitle = document.getElementById('ovTitle'),
      ovScore = document.getElementById('ovScore'),
      ovNote = document.getElementById('ovNote');

  var BEST = 'mdn:best:doubloon';
  var FONT = '"Sora","Segoe UI",system-ui,sans-serif';

  var N = 6, CELL = 96, BX = 72, BY = 452;

  var RANKS = [
    { name: 'Copper', c1: '#d99a6c', c2: '#8a4f2c', ink: '#3a1d0e', mark: 'C' },
    { name: 'Silver', c1: '#e6eaf2', c2: '#8d97ab', ink: '#2b3040', mark: 'S' },
    { name: 'Gold', c1: '#ffdd7a', c2: '#c3912a', ink: '#4a3306', mark: 'G' },
    { name: 'Crown', c1: '#ffe9a8', c2: '#b8862c' , ink: '#4a3306', mark: '\u265b' },
    { name: 'Ruby', c1: '#ff8fa6', c2: '#a3123c', ink: '#3d0413', mark: '\u2666' },
    { name: 'Emerald', c1: '#8ff0b4', c2: '#0f7a44', ink: '#04351d', mark: '\u25c6' },
    { name: 'Sapphire', c1: '#8fc4ff', c2: '#12459c', ink: '#04183d', mark: '\u2726' },
    { name: 'Star', c1: '#fff3b0', c2: '#c98200', ink: '#3d2600', mark: '\u2605' },
    { name: 'Moon', c1: '#d9e3ff', c2: '#4c5fa8', ink: '#121a3d', mark: '\u263e' },
    { name: 'Sun', c1: '#ffd0a0', c2: '#d4470f', ink: '#3d1204', mark: '\u2600' },
    { name: 'Comet', c1: '#c8ffe8', c2: '#0b8a7a', ink: '#03352f', mark: '\u2604' },
    { name: 'Doubloon', c1: '#ffe9a8', c2: '#7a4bd0', ink: '#2c0f4d', mark: '\u2727' }
  ];

  var board, score, best, merges, combo, comboT, sel, cursor, screen, spawnEvery = 4;
  var mergesSinceSpawn = 0, shuffleLeft = 1, t = 0, pops = [], shakeT = 0, noMovesT = 0;
  var buttons = [];

  try { best = parseInt(localStorage.getItem(BEST) || '0', 10) || 0; } catch (e) {}

  function reset() {
    board = [];
    for (var r = 0; r < N; r++) {
      board.push([]);
      for (var c = 0; c < N; c++) board[r].push(null);
    }
    /* twenty-four coins, low ranks, in random spots */
    var cells = [];
    for (var r = 0; r < N; r++) for (var c = 0; c < N; c++) cells.push([c, r]);
    for (var i = cells.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var tmp = cells[i]; cells[i] = cells[j]; cells[j] = tmp;
    }
    var base = [0, 0, 0, 0, 1, 1, 1, 2];
    for (var i = 0; i < 24; i++) {
      var cell = cells[i];
      board[cell[1]][cell[0]] = { rank: base[(Math.random() * base.length) | 0], born: t, pop: 0 };
    }
    score = 0; merges = 0; combo = 0; comboT = 0; sel = null; noMovesT = 0;
    cursor = { c: 3, r: 3 }; shuffleLeft = 1; mergesSinceSpawn = 0;
    screen = 'run'; pops = [];
    ov.classList.add('hide');
  }

  function at(c, r) { return (c < 0 || r < 0 || c >= N || r >= N) ? null : board[r][c]; }

  function topRank() {
    var top = 0;
    for (var r = 0; r < N; r++) for (var c = 0; c < N; c++) if (board[r][c]) top = Math.max(top, board[r][c].rank);
    return top;
  }

  function emptyCells() {
    var out = [];
    for (var r = 0; r < N; r++) for (var c = 0; c < N; c++) if (!board[r][c]) out.push([c, r]);
    return out;
  }

  function hasMove() {
    for (var r = 0; r < N; r++) for (var c = 0; c < N; c++) {
      var a = board[r][c];
      if (!a) continue;
      if (c + 1 < N && board[r][c + 1] && board[r][c + 1].rank === a.rank) return true;
      if (r + 1 < N && board[r + 1][c] && board[r + 1][c].rank === a.rank) return true;
    }
    return false;
  }

  function adj(a, b) { return Math.abs(a.c - b.c) + Math.abs(a.r - b.r) === 1; }

  function tap(c, r) {
    if (screen !== 'run') return;
    var coin = at(c, r);
    cursor.c = c; cursor.r = r;
    if (!coin) { sel = null; return; }
    if (!sel) { sel = { c: c, r: r }; K.tone(660, 0.05, { type: 'triangle', vol: 0.2 }); return; }
    if (sel.c === c && sel.r === r) { sel = null; return; }
    var a = at(sel.c, sel.r);
    if (a && a.rank === coin.rank && adj(sel, { c: c, r: r })) {
      merge(sel, { c: c, r: r });
    } else if (a && a.rank !== coin.rank) {
      sel = { c: c, r: r };
      K.tone(520, 0.05, { type: 'triangle', vol: 0.18 });
    } else {
      sel = { c: c, r: r };
    }
  }

  function merge(from, to) {
    var a = board[from.r][from.c], b = board[to.r][to.c];
    if (!a || !b || a.rank !== b.rank) return false;
    var rank = a.rank;
    if (rank >= RANKS.length - 1) {
      /* two doubloons: the board pays a jackpot and they stay put */
      score += 5000 * (1 + combo * 0.5);
      K.fx('perfect'); K.shake(10);
      pops.push({ x: cx(to.c), y: cy(to.r), text: '+JACKPOT', life: 1.4, age: 0, color: '#ffe9a8' });
      combo = Math.min(6, combo + 1);
      return true;
    }
    board[from.r][from.c] = null;
    b.rank = rank + 1;
    b.pop = 1; b.born = t;
    merges++;
    mergesSinceSpawn++;
    combo = comboT > 0 ? Math.min(8, combo + 1) : 1;
    comboT = 2.2;
    var mult = 1 + (combo - 1) * 0.5;
    var gain = Math.round((10 * (rank + 1) * (rank + 1)) * mult);
    score += gain;
    if (score > best) best = score;

    K.fx(rank > 5 ? 'perfect' : 'point');
    K.tone(420 + rank * 60, 0.09, { type: 'triangle', to: 620 + rank * 60, vol: 0.26 });
    K.burst(cx(to.c), cy(to.r), 14 + rank * 2, { color: RANKS[b.rank].c1, speed: 5, life: 0.55 });
    pops.push({ x: cx(to.c), y: cy(to.r), text: '+' + gain + (mult > 1 ? ' \u00d7' + mult.toFixed(1) : ''), life: 0.9, age: 0, color: RANKS[b.rank].c1 });
    if (b.rank >= 8) K.shake(6);

    if (mergesSinceSpawn >= spawnEvery) {
      mergesSinceSpawn = 0;
      var empties = emptyCells();
      if (empties.length) {
        var e = empties[(Math.random() * empties.length) | 0];
        board[e[1]][e[0]] = { rank: Math.random() < 0.8 ? 0 : 1, born: t, pop: 0.5 };
      }
    }

    sel = null;
    return true;
  }

  function shuffle() {
    if (screen !== 'run' || shuffleLeft <= 0) return;
    shuffleLeft--;
    noMovesT = 0;
    var coins = [];
    for (var r = 0; r < N; r++) for (var c = 0; c < N; c++) if (board[r][c]) coins.push(board[r][c]);
    var spots = [];
    for (var r = 0; r < N; r++) for (var c = 0; c < N; c++) if (board[r][c]) spots.push([c, r]);
    for (var i = coins.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var tmp = coins[i]; coins[i] = coins[j]; coins[j] = tmp;
    }
    for (var i = 0; i < spots.length; i++) board[spots[i][1]][spots[i][0]] = coins[i];
    sel = null;
    K.fx('place');
    /* never leave a shuffle that still has no move */
    if (!hasMove()) { board[0][0] = { rank: board[0][1] ? board[0][1].rank : 0, born: t, pop: 0.6 }; }
  }

  function finish() {
    if (screen !== 'run') return;
    screen = 'done';
    try { localStorage.setItem(BEST, String(best)); } catch (e) {}
    ovTitle.textContent = 'The chest is full';
    ovScore.textContent = String(score);
    ovNote.textContent = merges + ' merges \u00b7 best coin ' + RANKS[topRank()].name;
    ov.classList.remove('hide');
    K.tone(300, 0.3, { type: 'triangle', to: 90, vol: 0.3 });
  }

  function cx(c) { return BX + c * CELL + CELL / 2; }
  function cy(r) { return BY + r * CELL + CELL / 2; }

  /* --------------------------------------------------------------- drawing */
  function rrect(x, y, w, h, r) {
    g.beginPath();
    g.moveTo(x + r, y);
    g.arcTo(x + w, y, x + w, y + h, r);
    g.arcTo(x + w, y + h, x, y + h, r);
    g.arcTo(x, y + h, x, y, r);
    g.arcTo(x, y, x + w, y, r);
    g.closePath();
  }

  function coin(x, y, rank, scale, alpha) {
    var d = RANKS[rank];
    var r = 38 * (scale || 1);
    g.save();
    g.globalAlpha = alpha == null ? 1 : alpha;
    g.translate(x, y);
    g.fillStyle = 'rgba(0,0,0,.4)';
    g.beginPath(); g.ellipse(0, r * 0.75, r * 0.92, r * 0.3, 0, 0, 6.2832); g.fill();
    var grd = g.createLinearGradient(-r, -r, r, r);
    grd.addColorStop(0, d.c1); grd.addColorStop(0.55, d.c1); grd.addColorStop(1, d.c2);
    g.fillStyle = grd;
    g.beginPath(); g.arc(0, 0, r, 0, 6.2832); g.fill();
    g.strokeStyle = d.c2; g.lineWidth = 3;
    g.beginPath(); g.arc(0, 0, r - 1.5, 0, 6.2832); g.stroke();
    g.fillStyle = 'rgba(255,255,255,.22)';
    g.beginPath(); g.ellipse(-r * 0.3, -r * 0.38, r * 0.42, r * 0.26, -0.5, 0, 6.2832); g.fill();
    g.fillStyle = d.ink;
    g.font = '900 ' + Math.round(r * 0.95) + 'px ' + FONT;
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText(d.mark, 0, r * 0.04);
    /* rank pips around the rim */
    for (var i = 0; i < Math.min(rank, 6); i++) {
      var a = -Math.PI / 2 + (i - (Math.min(rank, 6) - 1) / 2) * 0.42;
      g.fillStyle = d.ink;
      g.beginPath(); g.arc(Math.cos(a) * r * 0.76, Math.sin(a) * r * 0.76, 2, 0, 6.2832); g.fill();
    }
    g.restore();
  }

  function drawBoard() {
    /* plate */
    g.fillStyle = 'rgba(20,16,34,.9)';
    g.strokeStyle = 'rgba(255,220,150,.18)'; g.lineWidth = 3;
    rrect(BX - 14, BY - 14, N * CELL + 28, N * CELL + 28, 22); g.fill(); g.stroke();

    for (var r = 0; r < N; r++) {
      for (var c = 0; c < N; c++) {
        var x = BX + c * CELL, y = BY + r * CELL;
        g.fillStyle = (c + r) % 2 ? 'rgba(255,255,255,.022)' : 'rgba(255,255,255,.04)';
        rrect(x + 3, y + 3, CELL - 6, CELL - 6, 12); g.fill();
      }
    }

    /* selection / cursor */
    if (sel) {
      g.strokeStyle = RANKS[board[sel.r][sel.c] ? board[sel.r][sel.c].rank : 0].c1;
      g.lineWidth = 3;
      rrect(BX + sel.c * CELL + 4, BY + sel.r * CELL + 4, CELL - 8, CELL - 8, 14); g.stroke();
      var a = board[sel.r][sel.c];
      if (a) {
        for (var k = 0; k < 4; k++) {
          var dc = [1, -1, 0, 0][k], dr = [0, 0, 1, -1][k];
          var n = at(sel.c + dc, sel.r + dr);
          if (n && n.rank === a.rank) {
            g.fillStyle = 'rgba(255,233,168,.16)';
            rrect(BX + (sel.c + dc) * CELL + 4, BY + (sel.r + dr) * CELL + 4, CELL - 8, CELL - 8, 14); g.fill();
          }
        }
      }
    }
    g.strokeStyle = 'rgba(255,255,255,.22)'; g.lineWidth = 2;
    rrect(BX + cursor.c * CELL + 6, BY + cursor.r * CELL + 6, CELL - 12, CELL - 12, 12); g.stroke();

    /* coins */
    for (var r = 0; r < N; r++) {
      for (var c = 0; c < N; c++) {
        var coinObj = board[r][c];
        if (!coinObj) continue;
        var scale = coinObj.pop > 0 ? 1 + coinObj.pop * 0.35 : 1;
        coin(cx(c), cy(r), coinObj.rank, scale, 1);
      }
    }

    /* pops */
    for (var i = pops.length - 1; i >= 0; i--) {
      var p = pops[i];
      p.age += 1 / 60;
      if (p.age > p.life) { pops.splice(i, 1); continue; }
      var a = 1 - p.age / p.life;
      g.globalAlpha = a;
      g.fillStyle = p.color;
      g.font = '900 26px ' + FONT;
      g.textAlign = 'center';
      g.fillText(p.text, p.x, p.y - p.age * 46);
      g.globalAlpha = 1;
    }
  }

  function drawHud() {
    g.fillStyle = '#0b0817'; g.fillRect(0, 0, W, 200);

    g.textAlign = 'left';
    g.fillStyle = '#ffdd7a'; g.font = '800 15px ' + FONT;
    g.fillText('MD NEXA ARCADE', 40, 46);
    g.fillStyle = '#f6f0e2'; g.font = '900 60px ' + FONT;
    g.fillText('DOUBLOON', 36, 112);

    /* score plate */
    g.fillStyle = 'rgba(255,255,255,.045)';
    rrect(40, 130, 300, 52, 12); g.fill();
    g.fillStyle = '#9b8fae'; g.font = '700 13px ' + FONT;
    g.fillText('SCORE', 56, 150);
    g.fillStyle = '#ffdd7a'; g.font = '900 24px ' + FONT;
    g.fillText(String(score), 56, 174);

    /* combo */
    if (combo > 1) {
      g.fillStyle = 'rgba(255,221,122,.13)';
      rrect(356, 130, 148, 52, 12); g.fill();
      g.fillStyle = '#ffdd7a'; g.font = '900 26px ' + FONT;
      g.textAlign = 'center';
      g.fillText('\u00d7' + (1 + (combo - 1) * 0.5).toFixed(1), 430, 166);
      g.textAlign = 'left';
      g.fillStyle = 'rgba(255,221,122,.5)';
      rrect(356, 182, 148 * Math.max(0, comboT / 2.2), 4, 2); g.fill();
    }

    /* best coin */
    g.textAlign = 'right';
    g.fillStyle = '#9b8fae'; g.font = '700 13px ' + FONT;
    g.fillText('BEST COIN', W - 40, 150);
    g.fillStyle = RANKS[topRank()].c1; g.font = '800 24px ' + FONT;
    g.fillText(RANKS[topRank()].name, W - 40, 178);
    g.textAlign = 'left';

    g.fillStyle = '#6b6178'; g.font = '600 16px ' + FONT;
    g.fillText('Two neighbours of the same rank merge. Every ' + spawnEvery + ' merges a new copper drops.', 40, 226);
  }

  function drawPanel() {
    g.fillStyle = '#0b0817'; g.fillRect(0, BY + N * CELL + 16, W, H - BY - N * CELL - 16);
    var y = BY + N * CELL + 40;

    /* next coin meter */
    g.fillStyle = 'rgba(255,255,255,.05)';
    rrect(40, y, W - 80, 64, 14); g.fill();
    g.fillStyle = '#9b8fae'; g.font = '700 14px ' + FONT;
    g.fillText('NEXT COPPER', 60, y + 26);
    for (var i = 0; i < spawnEvery; i++) {
      g.fillStyle = i < mergesSinceSpawn ? '#ffdd7a' : 'rgba(255,255,255,.14)';
      g.beginPath(); g.arc(60 + 140 + i * 26, y + 22, 7, 0, 6.2832); g.fill();
    }

    g.fillStyle = shuffleLeft ? 'rgba(255,221,122,.14)' : 'rgba(255,255,255,.04)';
    g.strokeStyle = shuffleLeft ? '#ffdd7a' : 'rgba(255,255,255,.12)'; g.lineWidth = 2;
    rrect(40, y + 84, W - 80, 76, 14); g.fill(); g.stroke();
    g.fillStyle = shuffleLeft ? '#ffe9a8' : '#5f5668'; g.font = '800 22px ' + FONT; g.textAlign = 'center';
    g.fillText(shuffleLeft ? 'SHUFFLE (1 left)' : 'NO SHUFFLES LEFT', W / 2, y + 130);
    g.textAlign = 'left';
    buttons = [{ x: 40, y: y + 84, w: W - 80, h: 76, fn: shuffle }];

    if (noMovesT > 0.4 && shuffleLeft) {
      g.fillStyle = '#ffdd7a'; g.font = '800 20px ' + FONT; g.textAlign = 'center';
      g.fillText('No moves left \u2014 spend the shuffle', W / 2, H - 74);
    }
    g.fillStyle = '#4d4560'; g.font = '600 15px ' + FONT; g.textAlign = 'center';
    g.fillText('Tap a coin, then a neighbour of the same rank \u00b7 arrows and Space work too', W / 2, H - 46);
    g.textAlign = 'left';
  }

  function drawMenu() {
    buttons = [];
    g.textAlign = 'center';
    g.fillStyle = '#ffdd7a'; g.font = '800 16px ' + FONT;
    g.fillText('MD NEXA ARCADE', W / 2, 130);
    g.fillStyle = '#f6f0e2'; g.font = '900 84px ' + FONT;
    g.fillText('DOUBLOON', W / 2, 236);
    g.fillStyle = '#ffdd7a'; g.font = '700 20px ' + FONT;
    g.fillText('MERGE  \u00b7  CLIMB  \u00b7  KEEP THE BOARD OPEN', W / 2, 276);

    /* a fan of coins */
    var demo = [0, 2, 4, 6, 8, 10];
    for (var i = 0; i < demo.length; i++) {
      var a = -0.9 + i * 0.36;
      coin(W / 2 + Math.sin(a) * 200, 520 - Math.cos(a) * 60 + i * 10, demo[i], 1.15 - i * 0.05, 1);
    }
    coin(W / 2, 420, 11, 1.5, 1);

    g.fillStyle = '#a99cb8'; g.font = '600 22px ' + FONT;
    g.fillText('Copper becomes silver. Silver becomes gold.', W / 2, 760);
    g.fillText('Twelve ranks, and the last one is the doubloon.', W / 2, 796);
    g.fillText('Merge fast and the multiplier climbs.', W / 2, 832);

    g.fillStyle = 'rgba(255,221,122,.15)'; g.strokeStyle = '#ffdd7a'; g.lineWidth = 2;
    rrect(150, 920, 420, 92, 16); g.fill(); g.stroke();
    g.fillStyle = '#ffe9a8'; g.font = '800 28px ' + FONT;
    g.fillText('OPEN THE CHEST', W / 2, 976);
    buttons.push({ x: 150, y: 920, w: 420, h: 92, fn: reset });

    g.fillStyle = '#5f556e'; g.font = '600 19px ' + FONT;
    g.fillText('Best: ' + best, W / 2, 1060);
    g.textAlign = 'left';
  }

  /* ------------------------------------------------------------------ input */
  function pos(ev) {
    var r = cv.getBoundingClientRect();
    return { x: (ev.clientX - r.left) * W / r.width, y: (ev.clientY - r.top) * H / r.height };
  }

  cv.addEventListener('pointerdown', function (ev) {
    ev.preventDefault();
    var p = pos(ev);
    if (screen === 'menu') {
      for (var i = 0; i < buttons.length; i++) {
        var b = buttons[i];
        if (p.x >= b.x && p.x <= b.x + b.w && p.y >= b.y && p.y <= b.y + b.h) { b.fn(); return; }
      }
      return;
    }
    if (screen !== 'run') return;
    for (var i = 0; i < buttons.length; i++) {
      var b = buttons[i];
      if (p.x >= b.x && p.x <= b.x + b.w && p.y >= b.y && p.y <= b.y + b.h) { b.fn(); return; }
    }
    var c = Math.floor((p.x - BX) / CELL), r = Math.floor((p.y - BY) / CELL);
    if (c >= 0 && r >= 0 && c < N && r < N) tap(c, r);
  }, { passive: false });

  window.addEventListener('keydown', function (ev) {
    if (screen === 'menu') { if (ev.key === 'Enter' || ev.key === ' ') reset(); return; }
    if (screen !== 'run') return;
    if (ev.key === 'ArrowLeft') cursor.c = Math.max(0, cursor.c - 1);
    if (ev.key === 'ArrowRight') cursor.c = Math.min(N - 1, cursor.c + 1);
    if (ev.key === 'ArrowUp') cursor.r = Math.max(0, cursor.r - 1);
    if (ev.key === 'ArrowDown') cursor.r = Math.min(N - 1, cursor.r + 1);
    if (ev.code === 'Space' || ev.key === 'Enter') { ev.preventDefault(); tap(cursor.c, cursor.r); }
    if (ev.key.toLowerCase() === 's') shuffle();
  });

  document.getElementById('again').addEventListener('click', function () { reset(); });

  /* ------------------------------------------------------------------- loop */
  var last = 0;
  function frame(now) {
    var dt = Math.min(0.05, (now - last) / 1000 || 0.016);
    last = now; t += dt;
    if (comboT > 0) { comboT -= dt; if (comboT <= 0) combo = 0; }
    if (screen === 'run' && board && !hasMove() && emptyCells().length === 0) {
      noMovesT += dt;
      if (!shuffleLeft && noMovesT > 0.7) finish();
    } else if (noMovesT) noMovesT = 0;
    for (var r = 0; r < N; r++) for (var c = 0; c < N; c++) {
      var co = board && board[r][c];
      if (co && co.pop > 0) co.pop = Math.max(0, co.pop - dt * 3);
    }

    g.clearRect(0, 0, W, H);
    var grd = g.createLinearGradient(0, 0, 0, H);
    grd.addColorStop(0, '#0b0817'); grd.addColorStop(1, '#07050f');
    g.fillStyle = grd; g.fillRect(0, 0, W, H);
    /* vault glow */
    var rg = g.createRadialGradient(W / 2, 620, 40, W / 2, 620, 520);
    rg.addColorStop(0, 'rgba(255,220,140,.10)');
    rg.addColorStop(1, 'rgba(255,220,140,0)');
    g.fillStyle = rg; g.fillRect(0, 0, W, H);

    if (screen === 'menu') drawMenu();
    else {
      drawHud();
      drawBoard();
      drawPanel();
    }

    scoreEl.textContent = String(score || 0);
    levelEl.textContent = RANKS[board ? topRank() : 0].name;
    bestEl.textContent = String(best || 0);

    if (K) { K.update(dt); K.draw(g); }
    requestAnimationFrame(frame);
  }

  K.wireSound();
  reset(); screen = 'menu'; score = 0; merges = 0;
  requestAnimationFrame(frame);

  window.MDN = {
    start: reset,
    tap: tap,
    state: function () {
      return {
        screen: screen, score: score, merges: merges, combo: combo,
        top: board ? RANKS[topRank()].name : '', shuffles: shuffleLeft,
        empty: board ? emptyCells().length : 0, moves: board ? hasMove() : false
      };
    },
    board: function () {
      return board.map(function (row) { return row.map(function (c) { return c ? c.rank : -1; }); });
    },
    mergeAt: function (c1, r1, c2, r2) { return merge({ c: c1, r: r1 }, { c: c2, r: r2 }); },
    setBoard: function (rows) {
      for (var r = 0; r < N; r++) for (var c = 0; c < N; c++) {
        var v = rows[r][c];
        board[r][c] = v < 0 ? null : { rank: v, born: t, pop: 0 };
      }
    }
  };
})();
