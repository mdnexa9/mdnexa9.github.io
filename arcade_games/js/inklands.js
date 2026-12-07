/* Inklands — claim ground, cut your rivals, and do not cross a line.
 *
 * You leave a trail of ink behind you. Close the loop back into your own
 * territory and everything inside it becomes yours. Touch any trail — yours or
 * a rival's — and you burst, losing a third of your land. Three bots play by
 * the same rules, so a big lead is also a big target.
 *
 * Everything is drawn per frame and every sound is synthesised with WebAudio:
 * no images, no audio files, no third-party code.
 *
 * Computer: arrow keys or WASD turn, Space starts.
 * Phone: swipe anywhere, or tap the side of the board you want to go to.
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

  var BEST = 'mdn:best:inklands';
  var FONT = '"Sora","Segoe UI",system-ui,sans-serif';

  var N = 64, CELL = 10, BX = 40, BY = 250, BOARD = N * CELL;
  var TICK = 0.062, RUN_TIME = 120, WIN_AT = 0.45;

  var COLORS = ['#4ef0c0', '#ff5b7f', '#ffb347', '#a98bff'];
  var NAMES = ['YOU', 'CARMINE', 'SAFFRON', 'VIOLET'];

  var grid, trail, players, t = 0, screen = 'menu', best = 0, last = 0;
  var acc = 0, timeLeft = RUN_TIME, shakeT = 0, flashT = 0, buttons = [], tickNo = 0;
  var swirl = 0;

  try { best = parseInt(localStorage.getItem(BEST) || '0', 10) || 0; } catch (e) {}

  function idx(c, r) { return r * N + c; }

  function reset() {
    grid = new Int8Array(N * N).fill(-1);
    trail = new Int8Array(N * N).fill(-1);
    players = [];
    for (var i = 0; i < 4; i++) {
      var start = [[5, 32], [57, 32], [32, 5], [32, 57]][i];
      var p = {
        i: i, c: start[0], r: start[1],
        dc: i === 0 ? 1 : i === 2 ? 1 : i === 3 ? -1 : 0,
        dr: i === 1 ? -1 : 0,
        trail: [], alive: true, spawn: 0, kills: 0, deaths: 0, think: 0,
        dir: { dc: 1, dr: 0 }, target: null
      };
      /* a small base so the first loop has something to close into */
      for (var dc = -1; dc <= 1; dc++) for (var dr = -1; dr <= 1; dr++) {
        var cc = start[0] + dc, rr = start[1] + dr;
        if (cc >= 0 && rr >= 0 && cc < N && rr < N) grid[idx(cc, rr)] = i;
      }
      players.push(p);
    }
    timeLeft = RUN_TIME; acc = 0; screen = 'run'; shakeT = 0;
    ov.classList.add('hide');
  }

  function owned(i) {
    var n = 0;
    for (var k = 0; k < grid.length; k++) if (grid[k] === i) n++;
    return n;
  }

  function inside(c, r) { return c >= 0 && r >= 0 && c < N && r < N; }

  function die(p) {
    p.alive = false;
    p.deaths++;
    /* clear the trail, then lose a third of the land */
    for (var k = 0; k < p.trail.length; k++) trail[p.trail[k]] = -1;
    p.trail = [];
    var mine = [];
    for (var i = 0; i < grid.length; i++) if (grid[i] === p.i) mine.push(i);
    var lose = Math.floor(mine.length / 3);
    for (var i = 0; i < lose; i++) grid[mine[(Math.random() * mine.length) | 0]] = -1;
    /* respawn on the nearest edge to the base */
    var base = [[5, 32], [57, 32], [32, 5], [32, 57]][p.i];
    p.c = base[0]; p.r = base[1];
    p.dc = p.i === 0 || p.i === 2 ? 1 : p.i === 3 ? -1 : 0;
    p.dr = p.i === 1 ? -1 : 0;
    for (var dc = -1; dc <= 1; dc++) for (var dr = -1; dr <= 1; dr++) {
      if (inside(p.c + dc, p.r + dr)) grid[idx(p.c + dc, p.r + dr)] = p.i;
    }
    p.spawn = 1.6;
    p.alive = true;
    if (p.i === 0) {
      shakeT = 0.5; flashT = 0.4;
      K.fx('lose'); K.shake(14);
    } else {
      K.burst(BX + p.c * CELL, BY + p.r * CELL, 20, { color: COLORS[p.i], speed: 7, life: 0.6 });
    }
  }

  function closeLoop(p) {
    for (var k = 0; k < p.trail.length; k++) {
      grid[p.trail[k]] = p.i;
      trail[p.trail[k]] = -1;
    }
    var gained = p.trail.length;
    p.trail = [];

    /* everything unreachable from the border becomes mine */
    var seen = new Uint8Array(N * N);
    var stack = [];
    var push = function (c, r) {
      if (!inside(c, r)) return;
      var i = idx(c, r);
      if (seen[i] || grid[i] === p.i) return;
      seen[i] = 1; stack.push(i);
    };
    for (var c = 0; c < N; c++) { push(c, 0); push(c, N - 1); }
    for (var r = 0; r < N; r++) { push(0, r); push(N - 1, r); }
    while (stack.length) {
      var i = stack.pop(), cc = i % N, rr = (i / N) | 0;
      push(cc + 1, rr); push(cc - 1, rr); push(cc, rr + 1); push(cc, rr - 1);
    }
    var eaten = 0;
    for (var i = 0; i < grid.length; i++) {
      if (grid[i] !== p.i && !seen[i]) { grid[i] = p.i; eaten++; }
    }
    gained += eaten;
    if (p.i === 0) {
      K.fx(eaten > 60 ? 'perfect' : 'point');
      K.pop(BX + p.c * CELL, BY + p.r * CELL, '+' + gained, '#b6ffdf', eaten > 60 ? 30 : 22);
    }
    if (gained > 120) K.shake(p.i === 0 ? 5 : 0);
  }

  function move(p) {
    if (!p.alive || p.spawn > 0) return;
    if (!p.dc && !p.dr) return;
    var nc = p.c + p.dc, nr = p.r + p.dr;
    if (!inside(nc, nr)) { die(p); return; }
    var i = idx(nc, nr);
    if (trail[i] >= 0) {
      /* whoever owns the line that was crossed gets the credit */
      var victim = trail[i];
      if (victim !== p.i) players[victim].kills++;
      if (p.i === 0 || victim === 0) { K.fx('break'); K.shake(10); }
      die(p);
      return;
    }
    if (grid[i] === p.i && p.trail.length > 2) {
      closeLoop(p);
    } else if (grid[i] !== p.i) {
      trail[i] = p.i;
      p.trail.push(i);
    }
    p.c = nc; p.r = nr;
  }

  function canStep(p, dc, dr) {
    var nc = p.c + dc, nr = p.r + dr;
    if (!inside(nc, nr)) return false;
    if (trail[idx(nc, nr)] >= 0) return false;
    /* look two cells ahead so a bot does not walk into a line */
    for (var d = 2; d <= 3; d++) {
      var ac = p.c + dc * d, ar = p.r + dr * d;
      if (!inside(ac, ar)) break;
      if (trail[idx(ac, ar)] >= 0) return false;
    }
    /* never walk along the very edge unless it is already ours */
    if ((nc === 0 || nr === 0 || nc === N - 1 || nr === N - 1) && grid[idx(nc, nr)] !== p.i) return false;
    return true;
  }

  function nearestOwn(p) {
    var best = null, bd = 1e9;
    for (var r = Math.max(0, p.r - 9); r <= Math.min(N - 1, p.r + 9); r++) {
      for (var c = Math.max(0, p.c - 9); c <= Math.min(N - 1, p.c + 9); c++) {
        if (grid[idx(c, r)] !== p.i) continue;
        var d = Math.abs(c - p.c) + Math.abs(r - p.r);
        if (d < bd) { bd = d; best = { c: c, r: r }; }
      }
    }
    return best;
  }

  function botThink(p) {
    var dirs = [[1, 0], [-1, 0], [0, 1], [0, -1]];
    var home = p.trail.length > 3 ? nearestOwn(p) : null;
    var options = [];
    for (var i = 0; i < 4; i++) {
      var dc = dirs[i][0], dr = dirs[i][1];
      if (!canStep(p, dc, dr)) continue;
      var score = 0;
      if (dc === p.dc && dr === p.dr) score += 3;
      var nc = p.c + dc, nr = p.r + dr;
      /* closing the loop beats exploring once the line is long enough */
      if (home) {
        var now = Math.abs(home.c - p.c) + Math.abs(home.r - p.r);
        var after = Math.abs(home.c - nc) + Math.abs(home.r - nr);
        score += (now - after) * 6;
        if (grid[idx(nc, nr)] === p.i) score += 22;
      } else {
        /* a rough look for empty ground in that direction */
        for (var d = 1; d <= 8; d++) {
          var cc = p.c + dc * d, rr = p.r + dr * d;
          if (!inside(cc, rr)) break;
          if (grid[idx(cc, rr)] !== p.i) score += 1;
        }
      }
      options.push([score, dirs[i]]);
    }
    if (!options.length) { die(p); return; }
    options.sort(function (a, b) { return b[0] - a[0]; });
    var luck = home ? 0.08 : 0.3;
    var pick = Math.random() < luck && options.length > 1 ? options[1][1] : options[0][1];
    p.dc = pick[0]; p.dr = pick[1];
  }

  function turn(dc, dr) {
    if (!players || screen !== 'run') return;
    var p = players[0];
    if (!p.alive || p.spawn > 0) return;
    if (p.dc === -dc && p.dr === -dr) return;    /* no instant reverse */
    if (p.dc === dc && p.dr === dr) return;
    p.dc = dc; p.dr = dr;
  }

  function stepGame(dt) {
    acc += dt;
    var guard = 0;
    while (acc >= TICK && guard++ < 4) {
      acc -= TICK;
      tickNo++;
      var p0 = players[0];
      if (p0.trail.length === 0 && !p0.dc && !p0.dr) continue;
      for (var i = 0; i < players.length; i++) {
        if (players[i].spawn > 0) { players[i].spawn -= TICK; continue; }
        if (!players[i].alive) continue;
        if (i > 0) {
          /* the bots take a step every other tick: they are rivals, not reflexes */
          if (tickNo % 2) continue;
          players[i].think -= TICK;
          if (players[i].think <= 0) { players[i].think = 0.09; botThink(players[i]); }
        }
        move(players[i]);
      }
    }
    timeLeft -= dt;
    if (shakeT > 0) shakeT -= dt;
    if (flashT > 0) flashT -= dt;

    var me = players[0];
    var pct = owned(0) / (N * N);
    if (pct >= WIN_AT) finish('Inklands is yours', Math.round(pct * 100) + '% of the map');
    else if (timeLeft <= 0) finish('Time', Math.round(pct * 100) + '% of the map');
  }

  function finish(title, note) {
    if (screen !== 'run') return;
    screen = 'done';
    var pct = owned(0) / (N * N);
    var score = Math.round(pct * 1000 + players[0].kills * 120 + players[0].deaths * -20 + Math.max(0, timeLeft) * 2);
    if (score > best) { best = score; try { localStorage.setItem(BEST, String(best)); } catch (e) {} }
    ovTitle.textContent = title;
    ovScore.textContent = String(score);
    ovNote.textContent = note + ' \u00b7 ' + players[0].kills + ' cuts';
    ov.classList.remove('hide');
    K.tone(660, 0.24, { type: 'triangle', vol: 0.3 });
  }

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

  function drawBoard() {
    g.save();
    g.translate(BX, BY);

    /* water */
    var grd = g.createLinearGradient(0, 0, 0, BOARD);
    grd.addColorStop(0, '#08131a');
    grd.addColorStop(1, '#050d12');
    g.fillStyle = grd; g.fillRect(0, 0, BOARD, BOARD);

    /* territory */
    for (var k = 0; k < grid.length; k++) {
      var owner = grid[k];
      if (owner < 0) continue;
      var c = k % N, r = (k / N) | 0;
      g.globalAlpha = 0.55;
      g.fillStyle = COLORS[owner];
      g.fillRect(c * CELL, r * CELL, CELL, CELL);
    }
    g.globalAlpha = 1;

    /* grid lines */
    g.strokeStyle = 'rgba(255,255,255,.025)'; g.lineWidth = 1;
    for (var i = 0; i <= N; i += 8) {
      g.beginPath(); g.moveTo(i * CELL, 0); g.lineTo(i * CELL, BOARD); g.stroke();
      g.beginPath(); g.moveTo(0, i * CELL); g.lineTo(BOARD, i * CELL); g.stroke();
    }

    /* trails */
    for (var k = 0; k < trail.length; k++) {
      var o = trail[k];
      if (o < 0) continue;
      var c = k % N, r = (k / N) | 0;
      g.fillStyle = COLORS[o];
      g.globalAlpha = 0.85;
      g.fillRect(c * CELL + 1, r * CELL + 1, CELL - 2, CELL - 2);
    }
    g.globalAlpha = 1;

    /* heads */
    for (var i = 0; i < players.length; i++) {
      var p = players[i];
      if (!p.alive) continue;
      var x = p.c * CELL + CELL / 2, y = p.r * CELL + CELL / 2;
      g.save();
      g.translate(x, y);
      if (p.spawn > 0) {
        g.globalAlpha = 0.4 + Math.abs(Math.sin(t * 12)) * 0.5;
      }
      g.shadowColor = COLORS[i]; g.shadowBlur = 14;
      g.fillStyle = COLORS[i];
      g.beginPath(); g.arc(0, 0, i === 0 ? 6.5 : 5.5, 0, 6.2832); g.fill();
      g.shadowBlur = 0;
      g.fillStyle = '#04120e';
      g.beginPath(); g.arc(p.dc * 2.4, p.dr * 2.4, 2.2, 0, 6.2832); g.fill();
      g.restore();
    }
    g.restore();
  }

  function iral(v) { return v; }
  function drawHud() {
    g.fillStyle = '#050d12';
    g.fillRect(0, 0, W, 220);

    g.textAlign = 'left';
    g.fillStyle = '#4ef0c0'; g.font = '800 15px ' + FONT;
    g.fillText('MD NEXA ARCADE', 40, 48);
    g.fillStyle = '#eaf6f2'; g.font = '900 52px ' + FONT;
    g.fillText('INKLANDS', 36, 104);
    g.fillStyle = '#5d7a76'; g.font = '600 16px ' + FONT;
    g.fillText('claim \u00b7 close the loop \u00b7 cut the rest', 38, 130);

    /* timer */
    g.textAlign = 'right';
    g.fillStyle = timeLeft < 20 ? '#ff5b7f' : '#eaf6f2';
    g.font = '900 40px ' + FONT;
    g.fillText(Math.max(0, Math.ceil(timeLeft)) + 's', W - 40, 96);
    g.fillStyle = '#5d7a76'; g.font = '600 14px ' + FONT;
    g.fillText('TIME LEFT', W - 40, 118);

    /* scoreboard */
    var me = players ? owned(0) / (N * N) : 0;
    g.textAlign = 'left';
    for (var i = 0; i < 4; i++) {
      var x = 40 + i * 162, y = 154;
      var pct = players ? owned(i) / (N * N) : 0;
      g.fillStyle = COLORS[i] + (i === 0 ? '' : 'bb');
      g.fillRect(x, y, 10, 34);
      g.fillStyle = i === 0 ? '#eaf6f2' : '#8aa7a2';
      g.font = '800 20px ' + FONT;
      g.fillText(Math.round(pct * 100) + '%', x + 18, y + 20);
      g.fillStyle = '#5d7a76'; g.font = '700 11px ' + FONT;
      g.fillText(NAMES[i], x + 18, y + 36);
    }

    /* progress to the win */
    g.fillStyle = 'rgba(255,255,255,.06)';
    rrect(40, 206, W - 80, 4, 2); g.fill();
    g.fillStyle = '#4ef0c0';
    rrect(40, 206, Math.min(1, me / WIN_AT) * (W - 80), 4, 2); g.fill();
  }

  function drawPanel() {
    g.fillStyle = '#050d12';
    g.fillRect(0, BY + BOARD + 14, W, H - BY - BOARD - 14);
    var y = BY + BOARD + 26;

    g.textAlign = 'left';
    var tips = [
      ['1', 'Close a loop into your own ink and everything inside it is yours.'],
      ['2', 'Touch any trail \u2014 even your own \u2014 and you burst, losing a third of your land.'],
      ['3', 'The bots play by the same rules. A cut on their line is a third of their map.']
    ];
    for (var i = 0; i < tips.length; i++) {
      g.fillStyle = '#4ef0c0'; g.font = '800 16px ' + FONT;
      g.fillText(tips[i][0], 44, y + i * 52 + 16);
      g.fillStyle = '#7f9a96'; g.font = '600 16px ' + FONT;
      g.fillText(tips[i][1], 68, y + i * 52 + 16);
    }

    /* the tale of the round so far */
    var y2 = y + 3 * 52 + 22;
    g.fillStyle = 'rgba(255,255,255,.035)';
    rrect(40, y2, W - 80, 66, 14); g.fill();
    var stats = [
      ['CUTS', String(players ? players[0].kills : 0), '#ffd166'],
      ['BURSTS', String(players ? players[0].deaths : 0), '#ff5b7f'],
      ['BEST', String(best), '#4ef0c0']
    ];
    for (var i = 0; i < 3; i++) {
      var x = 40 + 20 + i * 212;
      g.fillStyle = '#5d7a76'; g.font = '700 12px ' + FONT;
      g.fillText(stats[i][0], x, y2 + 24);
      g.fillStyle = stats[i][2]; g.font = '900 24px ' + FONT;
      g.fillText(stats[i][1], x, y2 + 50);
    }

    /* who is who */
    g.textAlign = 'center';
    for (var i = 0; i < 4; i++) {
      var x = 96 + i * 176;
      g.fillStyle = COLORS[i];
      g.beginPath(); g.arc(x, H - 82, 7, 0, 6.2832); g.fill();
      g.fillStyle = i === 0 ? '#c9e6e0' : '#6f8b87';
      g.font = '700 14px ' + FONT;
      g.fillText(NAMES[i], x + 26, H - 77);
    }
    g.fillStyle = '#3f5754'; g.font = '600 15px ' + FONT;
    g.fillText('Arrows or WASD turn \u00b7 swipe on a phone \u00b7 one turn per cell', W / 2, H - 44);
    g.textAlign = 'left';
  }

  function drawMenu() {
    buttons = [];
    g.textAlign = 'center';
    g.fillStyle = '#4ef0c0'; g.font = '800 16px ' + FONT;
    g.fillText('MD NEXA ARCADE', W / 2, 138);
    g.fillStyle = '#eaf6f2'; g.font = '900 92px ' + FONT;
    g.fillText('INKLANDS', W / 2, 250);
    g.fillStyle = '#4ef0c0'; g.font = '700 20px ' + FONT;
    g.fillText('FOUR PLAYERS \u00b7 ONE MAP \u00b7 TWO MINUTES', W / 2, 292);

    /* a little map made of squares */
    var bx = 130, by = 380, cs = 26;
    for (var r = 0; r < 12; r++) {
      for (var c = 0; c < 16; c++) {
        var d = Math.hypot(c - 8, r - 6);
        var owner = d < 3.2 ? 0 : d < 4.4 ? 3 : d > 8.2 ? 1 : -1;
        if (owner < 0) continue;
        g.globalAlpha = 0.5;
        g.fillStyle = COLORS[owner];
        g.fillRect(bx + c * cs, by + r * cs, cs - 2, cs - 2);
      }
    }
    g.globalAlpha = 1;
    /* trail */
    g.strokeStyle = COLORS[0]; g.lineWidth = 8; g.lineCap = 'round';
    g.beginPath();
    g.moveTo(bx + 8 * cs, by + 6 * cs);
    g.lineTo(bx + 8 * cs, by + 1 * cs);
    g.lineTo(bx + 12 * cs, by + 1 * cs);
    g.lineTo(bx + 12 * cs, by + 6 * cs);
    g.stroke();

    g.fillStyle = '#9fb8b3'; g.font = '600 23px ' + FONT;
    g.fillText('Leave a line. Come back to your own ink.', W / 2, 800);
    g.fillText('Everything you closed in is yours.', W / 2, 836);
    g.fillText('Any line you touch is the end of you.', W / 2, 872);

    g.fillStyle = 'rgba(78,240,192,.15)'; g.strokeStyle = '#4ef0c0'; g.lineWidth = 2;
    rrect(150, 960, 420, 92, 16); g.fill(); g.stroke();
    g.fillStyle = '#b6ffdf'; g.font = '800 28px ' + FONT;
    g.fillText('TAKE THE MAP', W / 2, 1016);
    buttons.push({ x: 150, y: 960, w: 420, h: 92, fn: reset });

    g.fillStyle = '#55706c'; g.font = '600 19px ' + FONT;
    g.fillText('Best: ' + best, W / 2, 1100);
    g.textAlign = 'left';
  }

  /* ------------------------------------------------------------------ input */
  function pos(ev) {
    var r = cv.getBoundingClientRect();
    return { x: (ev.clientX - r.left) * W / r.width, y: (ev.clientY - r.top) * H / r.height };
  }

  var down = null;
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
    down = { x: p.x, y: p.y, t: Date.now() };
  }, { passive: false });

  cv.addEventListener('pointermove', function (ev) {
    if (!down || screen !== 'run') return;
    var p = pos(ev);
    var dx = p.x - down.x, dy = p.y - down.y;
    if (Math.abs(dx) + Math.abs(dy) < 34) return;
    if (Math.abs(dx) > Math.abs(dy)) turn(dx > 0 ? 1 : -1, 0);
    else turn(0, dy > 0 ? 1 : -1);
    down = { x: p.x, y: p.y, t: Date.now() };
  });

  cv.addEventListener('pointerup', function (ev) {
    if (down && screen === 'run' && Date.now() - down.t < 220) {
      var p = pos(ev);
      var dx = p.x - BX - BOARD / 2, dy = p.y - BY - BOARD / 2;
      if (Math.abs(dx) > Math.abs(dy)) turn(dx > 0 ? 1 : -1, 0);
      else turn(0, dy > 0 ? 1 : -1);
    }
    down = null;
  });

  window.addEventListener('keydown', function (ev) {
    if (screen === 'menu') { if (ev.key === 'Enter' || ev.key === ' ') reset(); return; }
    var k = ev.key.toLowerCase();
    if (k === 'arrowleft' || k === 'a') turn(-1, 0);
    if (k === 'arrowright' || k === 'd') turn(1, 0);
    if (k === 'arrowup' || k === 'w') turn(0, -1);
    if (k === 'arrowdown' || k === 's') turn(0, 1);
    if (k === 'r') reset();
  });

  document.getElementById('again').addEventListener('click', function () { reset(); });

  /* ------------------------------------------------------------------- loop */
  function frame(now) {
    var dt = Math.min(0.05, (now - last) / 1000 || 0.016);
    last = now; t += dt; swirl += dt;

    if (screen === 'run') stepGame(dt);

    g.clearRect(0, 0, W, H);
    g.fillStyle = '#050d12'; g.fillRect(0, 0, W, H);

    if (screen === 'menu') drawMenu();
    else {
      g.save();
      if (shakeT > 0) g.translate((Math.random() - 0.5) * 12, (Math.random() - 0.5) * 12);
      drawBoard();
      g.restore();
      drawHud();
      drawPanel();
      if (flashT > 0) {
        g.fillStyle = 'rgba(255,60,90,' + (flashT * 0.3) + ')';
        g.fillRect(0, 0, W, H);
      }
      if (screen === 'done') {
        g.fillStyle = 'rgba(5,13,18,.55)';
        g.fillRect(0, 0, W, H);
      }
    }

    var me = players ? Math.round(owned(0) / (N * N) * 100) : 0;
    scoreEl.textContent = players ? String(me) + '%' : '0%';
    levelEl.textContent = Math.max(0, Math.ceil(timeLeft)) + 's';
    bestEl.textContent = String(best);

    if (K) { K.update(dt); K.draw(g); }
    requestAnimationFrame(frame);
  }

  K.wireSound();
  requestAnimationFrame(frame);

  window.MDN = {
    start: reset,
    turn: turn,
    state: function () {
      if (!players) return { screen: screen };
      return {
        screen: screen, time: round(timeLeft),
        mine: round(owned(0) / (N * N) * 100),
        rivals: [1, 2, 3].map(function (i) { return round(owned(i) / (N * N) * 100); }),
        kills: players[0].kills, deaths: players[0].deaths,
        pos: { c: players[0].c, r: players[0].r },
        trail: players[0].trail.length
      };
    },
    tick: function (n) { for (var i = 0; i < (n || 30); i++) stepGame(TICK); },
    owner: function (c, r) { return grid ? grid[idx(c, r)] : -2; },
    paint: function (c0, r0, c1, r1, who) {
      for (var r = r0; r <= r1; r++) for (var c = c0; c <= c1; c++) if (inside(c, r)) grid[idx(c, r)] = who || 0;
    }
  };

  function round(v) { return Math.round(v * 10) / 10; }
})();
