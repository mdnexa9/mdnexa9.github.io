/* Node Nine — a tower defence on a circuit board.
 *
 * The last node in the network is still answering, and something is crawling
 * down the trace towards it. Build sentries on the free cells of the board,
 * upgrade them, and hold nine waves of processes with nothing but the credits
 * they drop. Everything is drawn and sounded in this file: no images, no
 * models, no audio files.
 *
 * Computer: mouse, 1-4 to pick a sentry, U to upgrade, X to sell, Space to
 * send the next wave early. Phone: tap the card, tap a cell.
 */
(function () {
  'use strict';

  var K = window.Kit;
  var cv = document.getElementById('c'), x = cv.getContext('2d');
  var W = 720, H = 1280;
  cv.width = W; cv.height = H;

  var scoreEl = document.getElementById('score'),
      waveEl = document.getElementById('time'),
      bestEl = document.getElementById('best'),
      ov = document.getElementById('ov'),
      ovScore = document.getElementById('ovScore');

  var KEY = 'mdn:best:node-nine', best = 0;
  try { best = parseInt(localStorage.getItem(KEY) || '0', 10) || 0; } catch (e) {}
  if (bestEl) bestEl.textContent = best;
  K.wireSound();

  /* ------------------------------------------------------------ the board */
  var CELL = 72, COLS = 9, ROWS = 11, BX = 36, BY = 90;
  var BOARD_B = BY + ROWS * CELL;                       // 882
  var BAR = { x: 24, y: 902, w: 672, h: 60 };
  var CARD_Y = 978, CARD_H = 172, CARD_W = 156, CARD_X0 = 36, CARD_GAP = 8;

  function cellX(c) { return BX + (c + 0.5) * CELL; }
  function cellY(r) { return BY + (r + 0.5) * CELL; }

  // A single serpentine trace, in cells. The first point is off the board so
  // the swarm walks in from the edge.
  var WAY = [[-1.2, 1], [7, 1], [7, 4], [1, 4], [1, 7], [7, 7], [7, 9], [4, 9]];

  var PTS = [], LEN = 0;
  (function () {
    for (var i = 0; i < WAY.length; i++) PTS.push({ c: WAY[i][0], r: WAY[i][1], d: 0 });
    for (i = 1; i < PTS.length; i++) {
      var a = PTS[i - 1], b = PTS[i];
      PTS[i].d = PTS[i - 1].d + Math.hypot(cellX(b.c) - cellX(a.c), cellY(b.r) - cellY(a.r));
    }
    LEN = PTS[PTS.length - 1].d;
  })();

  var CORE = { x: cellX(4), y: cellY(9) };

  function posAt(d) {
    if (d <= 0) d = 0;
    if (d >= LEN) d = LEN;
    var i = 1;
    while (i < PTS.length - 1 && PTS[i].d < d) i++;
    var a = PTS[i - 1], b = PTS[i];
    var seg = b.d - a.d || 1, t = (d - a.d) / seg;
    var ax = cellX(a.c), ay = cellY(a.r), bx = cellX(b.c), by = cellY(b.r);
    var dx = (bx - ax) / seg, dy = (by - ay) / seg;
    return { x: ax + (bx - ax) * t, y: ay + (by - ay) * t, dx: dx, dy: dy };
  }

  /* Cells the trace runs through are not buildable. */
  var blocked = [], gridTowers = [];
  (function () {
    for (var r = 0; r < ROWS; r++) {
      blocked.push([]); gridTowers.push([]);
      for (var c = 0; c < COLS; c++) {
        blocked[r].push(false); gridTowers[r].push(null);
        var px = cellX(c), py = cellY(r);
        for (var i = 1; i < PTS.length; i++) {
          var ax = cellX(PTS[i - 1].c), ay = cellY(PTS[i - 1].r);
          var bx = cellX(PTS[i].c), by = cellY(PTS[i].r);
          var vx = bx - ax, vy = by - ay, wx = px - ax, wy = py - ay;
          var t = Math.max(0, Math.min(1, (wx * vx + wy * vy) / (vx * vx + vy * vy || 1)));
          var dx = px - (ax + vx * t), dy = py - (ay + vy * t);
          if (Math.hypot(dx, dy) < 50) { blocked[r][c] = true; break; }
        }
      }
    }
  })();

  /* ------------------------------------------------------------ sentries */
  var TOWERS = {
    pulse: { name: 'PULSE', cost: 40, col: '#38e8ff',
             dmg: 7, rate: 2.4, range: 2.7 * CELL, kind: 'bolt', role: 'single target' },
    arc:   { name: 'ARC', cost: 70, col: '#a06bff',
             dmg: 6, rate: 1.05, range: 2.2 * CELL, kind: 'chain', chain: 3, role: 'chains to 3' },
    frost: { name: 'FROST', cost: 55, col: '#8fb8ff',
             dmg: 3, rate: 1.25, range: 2.3 * CELL, kind: 'ring', role: 'slows the pack' },
    rail:  { name: 'RAIL', cost: 95, col: '#ffb347',
             dmg: 26, rate: 0.42, range: 4.6 * CELL, kind: 'beam', pierce: 3, role: 'long pierce' }
  };
  var ORDER = ['pulse', 'arc', 'frost', 'rail'];

  function stats(t) {
    var b = TOWERS[t.type], lv = t.lv;
    return {
      dmg: b.dmg * Math.pow(1.72, lv - 1),
      rate: b.rate * Math.pow(1.14, lv - 1),
      range: b.range * Math.pow(1.06, lv - 1)
    };
  }
  function upCost(t) { return Math.round(TOWERS[t.type].cost * (t.lv === 1 ? 0.9 : 1.6)); }
  function sellValue(t) { return Math.floor(t.spent * 0.6); }

  /* ------------------------------------------------------------ enemies */
  var TYPES = {
    bit:      { hp: 10,  sp: 118, r: 10, col: '#7ef0c0', reward: 3,  dmg: 1, armor: 0, shape: 'tri' },
    crawler:  { hp: 26,  sp: 78,  r: 13, col: '#38e8ff', reward: 6,  dmg: 1, armor: 0, shape: 'hex' },
    bulk:     { hp: 100, sp: 46,  r: 18, col: '#ffb347', reward: 14, dmg: 1, armor: 3, shape: 'square' },
    splitter: { hp: 46,  sp: 68,  r: 15, col: '#ff5fd2', reward: 9,  dmg: 1, armor: 0, shape: 'diamond', split: 2 },
    boss:     { hp: 520, sp: 40,  r: 26, col: '#ff4d6d', reward: 70, dmg: 5, armor: 4, shape: 'boss' }
  };

  /* ------------------------------------------------------------ state */
  var S = null;
  var phase = 'prep';           // prep | wave | over
  var wave = 1, credits = 0, integrity = 20, score = 0;
  var prepLeft = 0, spawnList = [], spawnT = 0;
  var enemies = [], bolts = [], beams = [], rings = [], ghosts = [];
  var build = null, sel = null, hoverCell = null;
  var t = 0;

  function reset() {
    phase = 'prep';
    wave = 1; credits = 110; integrity = 20; score = 0;
    prepLeft = 20; spawnList = []; spawnT = 0;
    enemies = []; bolts = []; beams = []; rings = []; ghosts = [];
    build = null; sel = null; hoverCell = null;
    S = { killed: 0, placed: 0 };
    for (var r = 0; r < ROWS; r++) for (var c = 0; c < COLS; c++) gridTowers[r][c] = null;
    if (ov) ov.classList.add('hide');
    K.reset();
    syncHud();
  }

  function syncHud() {
    if (scoreEl) scoreEl.textContent = score;
    if (waveEl) waveEl.textContent = wave + '/' + (wave > 20 ? '∞' : '20');
    if (bestEl) bestEl.textContent = best;
  }

  /* ------------------------------------------------------------ waves */
  function waveList(n) {
    var list = [];
    function add(type, count, gap) {
      for (var i = 0; i < count; i++) list.push({ type: type, gap: gap });
    }
    var tight = Math.max(0.55, 1 - n * 0.015);
    add('crawler', 5 + Math.floor(n * 1.4), 0.9 * tight);
    if (n >= 2) add('bit', Math.floor(n * 1.1), 0.55 * tight);
    if (n >= 4) add('bulk', Math.floor(1 + n / 3), 1.6 * tight);
    if (n >= 5) add('splitter', Math.floor(n / 3), 1.25 * tight);
    if (n % 10 === 0) add('boss', Math.floor(n / 20) + 1, 3.2);
    return list;
  }

  function startWave() {
    if (phase !== 'prep') return;
    if (prepLeft > 0.5) {
      var bonus = Math.ceil(prepLeft) * 4;
      credits += bonus;
      K.pop(360, 948, '+' + bonus, '#7ef0c0', 26);
    }
    phase = 'wave';
    spawnList = waveList(wave);
    spawnT = 0.6;
    K.tone(300, 0.1, { type: 'square', vol: 0.25 });
    K.tone(450, 0.14, { type: 'square', vol: 0.18, to: 600 });
  }

  function spawn(type) {
    var T = TYPES[type];
    var scale = Math.pow(1.22, wave - 1);
    var e = {
      type: type, mode: T, hp: Math.round(T.hp * scale), max: Math.round(T.hp * scale),
      d: 0, lane: (Math.random() - 0.5) * 16, slowT: 0, hitT: 0, dead: false,
      armor: T.armor * (1 + (wave - 1) * 0.03), r: T.r
    };
    enemies.push(e);
  }

  /* ------------------------------------------------------------ combat */
  function hurt(e, dmg) {
    if (e.dead) return;
    var d = Math.max(1, dmg - e.armor);
    e.hp -= d;
    e.hitT = 0.12;
    if (e.hp <= 0) kill(e);
  }

  function kill(e) {
    if (e.dead) return;
    e.dead = true;
    var p = posAt(e.d);
    credits += e.mode.reward;
    score += e.mode.reward * 6;
    S.killed++;
    K.pop(p.x, p.y - 12, '+' + e.mode.reward, e.mode.col, 22);
    K.burst(p.x, p.y, e.type === 'boss' ? 30 : 9,
            { color: e.mode.col, speed: e.type === 'boss' ? 9 : 5, life: 0.5, size: e.type === 'boss' ? 4 : 2.5 });
    if (e.mode.split) {
      for (var i = 0; i < e.mode.split; i++) {
        var b = TYPES.bit, scale = Math.pow(1.22, wave - 1);
        enemies.push({
          type: 'bit', mode: b, hp: Math.round(b.hp * scale), max: Math.round(b.hp * scale),
          d: Math.max(0, e.d - 6 + i * 12), lane: (i ? 10 : -10), slowT: 0, hitT: 0,
          dead: false, armor: 0, r: b.r
        });
      }
    }
    if (e.type === 'boss') { K.shake(14); K.fx('bomb'); }
  }

  function leak(e) {
    e.dead = true;
    integrity -= e.mode.dmg;
    K.shake(e.type === 'boss' ? 20 : 10);
    K.fx('hit');
    K.pop(CORE.x, CORE.y - 30, '-' + e.mode.dmg, '#ff4d6d', 26);
    if (integrity <= 0) { integrity = 0; gameOver(); }
    syncHud();
  }

  function gameOver() {
    phase = 'over';
    if (score > best) {
      best = score;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
    }
    if (ovScore) ovScore.textContent = score;
    if (ov) ov.classList.remove('hide');
    if (bestEl) bestEl.textContent = best;
    K.fx('lose');
  }

  function pickTarget(tw, st) {
    var bestE = null, bestD = -1;
    for (var i = 0; i < enemies.length; i++) {
      var e = enemies[i];
      if (e.dead) continue;
      var p = posAt(e.d);
      if (Math.hypot(p.x - tw.x, p.y - tw.y) <= st.range + e.r && e.d > bestD) {
        bestD = e.d; bestE = e;
      }
    }
    return bestE;
  }

  function towerTick(tw, dt) {
    var st = stats(tw), b = TOWERS[tw.type];
    tw.cd -= dt;
    var target = pickTarget(tw, st);
    if (target) {
      var tp = posAt(target.d);
      tw.ang = Math.atan2(tp.y - tw.y, tp.x - tw.x);
    }
    if (target && tw.cd <= 0) {
      tw.cd = 1 / st.rate;
      tw.shots++;
      var p = posAt(target.d);
      if (b.kind === 'bolt') {
        bolts.push({ x: tw.x, y: tw.y, tx: p.x, ty: p.y, e: target, sp: 780, col: b.col, dmg: st.dmg });
        if (tw.shots % 3 === 0) K.tone(680, 0.05, { type: 'square', vol: 0.12, to: 900 });
      } else if (b.kind === 'chain') {
        var hitList = [], from = { x: tw.x, y: tw.y }, cur = target, mul = 1;
        for (var i = 0; i < b.chain; i++) {
          if (!cur) break;
          var q = posAt(cur.d);
          beams.push({ x1: from.x, y1: from.y, x2: q.x, y2: q.y, life: 0.16, max: 0.16, col: b.col, w: 3 });
          hurt(cur, st.dmg * mul);
          hitList.push(cur);
          from = q; mul *= 0.6;
          cur = nearest(from, hitList, 1.7 * CELL, st.range + 60);
        }
        K.tone(880, 0.07, { type: 'sawtooth', vol: 0.1, to: 520 });
      } else if (b.kind === 'ring') {
        rings.push({ x: tw.x, y: tw.y, r: 10, max: st.range, life: 0.45, col: b.col, dmg: st.dmg, done: false });
        K.tone(420, 0.16, { type: 'sine', vol: 0.16, to: 260 });
      } else if (b.kind === 'beam') {
        var ang = Math.atan2(p.y - tw.y, p.x - tw.x);
        var ex = tw.x + Math.cos(ang) * st.range, ey = tw.y + Math.sin(ang) * st.range;
        beams.push({ x1: tw.x, y1: tw.y, x2: ex, y2: ey, life: 0.22, max: 0.22, col: b.col, w: 5 });
        var done = 0;
        for (var j = 0; j < enemies.length && done < b.pierce; j++) {
          var en = enemies[j];
          if (en.dead) continue;
          if (segClose(tw.x, tw.y, ex, ey, posAt(en.d), 20)) { hurt(en, st.dmg); done++; }
        }
        K.tone(240, 0.14, { type: 'sawtooth', vol: 0.18, to: 120 });
        K.shake(2);
      }
    }
  }

  function segClose(x1, y1, x2, y2, p, lim) {
    var vx = x2 - x1, vy = y2 - y1, t = ((p.x - x1) * vx + (p.y - y1) * vy) / (vx * vx + vy * vy || 1);
    t = Math.max(0, Math.min(1, t));
    return Math.hypot(p.x - (x1 + vx * t), p.y - (y1 + vy * t)) <= lim;
  }

  function nearest(from, skip, radius, limit) {
    var bst = null, bd = radius;
    for (var i = 0; i < enemies.length; i++) {
      var e = enemies[i];
      if (e.dead || skip.indexOf(e) >= 0) continue;
      var p = posAt(e.d);
      var d = Math.hypot(p.x - from.x, p.y - from.y);
      if (d < bd && Math.hypot(p.x - from.x, p.y - from.y) <= limit) { bd = d; bst = e; }
    }
    return bst;
  }

  /* ------------------------------------------------------------ update */
  function update(dt) {
    t += dt;
    K.update(dt);
    var i, j, r;

    for (i = 0; i < beams.length; i++) beams[i].life -= dt;
    for (i = 0; i < rings.length; i++) {
      var rg = rings[i];
      rg.life -= dt;
      rg.r += (rg.max - rg.r) * Math.min(1, dt * 9) + 80 * dt;
      if (!rg.done && rg.r >= rg.max * 0.35) {
        rg.done = true;
        for (j = 0; j < enemies.length; j++) {
          var en = enemies[j];
          if (en.dead) continue;
          if (Math.hypot(posAt(en.d).x - rg.x, posAt(en.d).y - rg.y) <= rg.max) {
            hurt(en, rg.dmg);
            en.slowT = 1.35;
          }
        }
      }
    }
    beams = beams.filter(function (b) { return b.life > 0; });
    rings = rings.filter(function (r) { return r.life > 0; });

    for (i = 0; i < ghosts.length; i++) ghosts[i].life -= dt;
    ghosts = ghosts.filter(function (g) { return g.life > 0; });

    for (i = 0; i < enemies.length; i++) {
      var e = enemies[i];
      if (e.dead) continue;
      if (e.hitT > 0) e.hitT -= dt;
      if (e.slowT > 0) e.slowT -= dt;
      var mul = e.slowT > 0 ? 0.48 : 1;
      e.d += e.mode.sp * mul * dt;
      if (e.d >= LEN) leak(e);
    }

    for (r = 0; r < ROWS; r++) {
      for (var c = 0; c < COLS; c++) {
        var tw = gridTowers[r][c];
        if (tw) towerTick(tw, dt);
      }
    }

    for (i = 0; i < bolts.length; i++) {
      var bo = bolts[i];
      var tx = bo.tx, ty = bo.ty;
      if (bo.e && !bo.e.dead) { var pp = posAt(bo.e.d); tx = pp.x; ty = pp.y; bo.tx = tx; bo.ty = ty; }
      var dx = tx - bo.x, dy = ty - bo.y, dl = Math.hypot(dx, dy);
      if (dl < 12) {
        if (bo.e && !bo.e.dead) hurt(bo.e, bo.dmg);
        bo.done = true;
      } else {
        bo.x += dx / dl * bo.sp * dt;
        bo.y += dy / dl * bo.sp * dt;
      }
    }
    bolts = bolts.filter(function (b) { return !b.done; });

    enemies = enemies.filter(function (e) { return !e.dead; });

    if (phase === 'wave') {
      if (spawnList.length) {
        spawnT -= dt;
        while (spawnT <= 0 && spawnList.length) {
          var s = spawnList.shift();
          spawn(s.type);
          spawnT += s.gap;
        }
      } else if (!enemies.length) {
        credits += 18 + 4 * wave;
        score += 60 * wave;
        K.fx('point');
        K.pop(CORE.x, CORE.y - 46, 'WAVE CLEAR', '#7ef0c0', 28);
        wave++;
        phase = 'prep';
        prepLeft = 12;
        syncHud();
      }
    } else if (phase === 'prep') {
      prepLeft -= dt;
      if (prepLeft <= 0) { prepLeft = 0; startWave(); }
    }
    syncHud();
  }

  /* ------------------------------------------------------------ drawing */
  function round(g, x0, y0, w, h, r) {
    g.beginPath();
    g.moveTo(x0 + r, y0);
    g.arcTo(x0 + w, y0, x0 + w, y0 + h, r);
    g.arcTo(x0 + w, y0 + h, x0, y0 + h, r);
    g.arcTo(x0, y0 + h, x0, y0, r);
    g.arcTo(x0, y0, x0 + w, y0, r);
    g.closePath();
  }

  function drawTrace() {
    x.save();
    x.lineCap = 'round'; x.lineJoin = 'round';
    for (var pass = 0; pass < 2; pass++) {
      x.beginPath();
      for (var i = 0; i < PTS.length; i++) {
        var px = cellX(PTS[i].c), py = cellY(PTS[i].r);
        if (i) x.lineTo(px, py); else x.moveTo(px, py);
      }
      x.lineWidth = pass ? 40 : 58;
      x.strokeStyle = pass ? '#101a33' : 'rgba(56,232,255,.12)';
      if (!pass) { x.shadowColor = 'rgba(56,232,255,.55)'; x.shadowBlur = 26; }
      else x.shadowBlur = 0;
      x.stroke();
    }
    x.shadowBlur = 0;
    // flowing packets
    x.setLineDash([14, 26]);
    x.lineDashOffset = -(t * 66) % 40;
    x.strokeStyle = 'rgba(126,240,192,.5)';
    x.lineWidth = 3;
    x.beginPath();
    for (i = 0; i < PTS.length; i++) {
      px = cellX(PTS[i].c); py = cellY(PTS[i].r);
      if (i) x.lineTo(px, py); else x.moveTo(px, py);
    }
    x.stroke();
    x.setLineDash([]);
    x.restore();
  }

  function drawCellMarks() {
    x.save();
    for (var r = 0; r < ROWS; r++) {
      for (var c = 0; c < COLS; c++) {
        if (blocked[r][c] || gridTowers[r][c]) continue;
        var px = BX + c * CELL, py = BY + r * CELL;
        x.strokeStyle = 'rgba(120,160,255,.17)';
        x.lineWidth = 1;
        round(x, px + 8, py + 8, CELL - 16, CELL - 16, 12);
        x.stroke();
      }
    }
    x.restore();
  }

  function drawCore() {
    var pulse = 1 + Math.sin(t * 2.2) * 0.06;
    x.save();
    x.translate(CORE.x, CORE.y);
    x.strokeStyle = 'rgba(126,240,192,.28)';
    x.lineWidth = 2;
    x.beginPath(); x.arc(0, 0, 34 * pulse, 0, Math.PI * 2); x.stroke();
    x.fillStyle = '#0b1926';
    round(x, -24, -24, 48, 48, 10); x.fill();
    x.strokeStyle = integrity > 6 ? '#7ef0c0' : '#ff4d6d';
    x.lineWidth = 3; x.shadowColor = x.strokeStyle; x.shadowBlur = 18;
    round(x, -18, -18, 36, 36, 7); x.stroke();
    x.shadowBlur = 0;
    x.fillStyle = integrity > 6 ? '#7ef0c0' : '#ff4d6d';
    x.font = '800 15px -apple-system,Segoe UI,Roboto,sans-serif';
    x.textAlign = 'center'; x.textBaseline = 'middle';
    x.fillText('N9', 0, 1);
    x.restore();
  }

  function towerShape(g, tw, ang) {
    var b = TOWERS[tw.type];
    g.save();
    g.translate(tw.x, tw.y);
    g.fillStyle = '#101a2e';
    g.strokeStyle = 'rgba(120,160,255,.35)';
    g.lineWidth = 2;
    round(g, -28, -28, 56, 56, 14); g.fill(); g.stroke();
    g.rotate(ang || 0);
    g.fillStyle = b.col;
    g.shadowColor = b.col; g.shadowBlur = 16;
    if (tw.type === 'pulse') {
      round(g, 2, -6, 24, 12, 5); g.fill();
      g.beginPath(); g.arc(-6, 0, 9, 0, Math.PI * 2); g.fill();
    } else if (tw.type === 'arc') {
      g.beginPath();
      for (var i = 0; i < 6; i++) {
        var a = i / 6 * Math.PI * 2;
        g.lineTo(Math.cos(a) * 14, Math.sin(a) * 14);
      }
      g.closePath(); g.fill();
      g.strokeStyle = '#f0e8ff'; g.lineWidth = 2;
      g.beginPath(); g.moveTo(2, 0); g.lineTo(22, 0); g.stroke();
    } else if (tw.type === 'frost') {
      for (var k = 0; k < 3; k++) {
        g.rotate(Math.PI / 3);
        g.fillRect(-4, -16, 8, 32);
      }
    } else {
      g.fillRect(-4, -4, 30, 8);
      g.fillRect(18, -9, 8, 18);
    }
    g.restore();
    g.save();
    g.translate(tw.x, tw.y + 34);
    for (var p = 0; p < tw.lv; p++) {
      g.fillStyle = b.col;
      g.beginPath(); g.arc(-6 + p * 6, 0, 2.2, 0, Math.PI * 2); g.fill();
    }
    g.restore();
  }

  function enemyShape(e, p) {
    var T = e.mode, col = e.hitT > 0 ? '#ffffff' : T.col;
    x.save();
    x.translate(p.x + p.dy * e.lane, p.y - p.dx * e.lane);
    var ang = Math.atan2(p.dy, p.dx);
    x.rotate(ang);
    x.fillStyle = col;
    x.strokeStyle = col;
    x.shadowColor = col; x.shadowBlur = 12;
    x.lineWidth = 2;
    if (T.shape === 'tri') {
      x.beginPath(); x.moveTo(e.r, 0); x.lineTo(-e.r * 0.8, -e.r * 0.72); x.lineTo(-e.r * 0.8, e.r * 0.72);
      x.closePath(); x.fill();
    } else if (T.shape === 'hex') {
      x.beginPath();
      for (var i = 0; i < 6; i++) {
        var a = i / 6 * Math.PI * 2;
        x.lineTo(Math.cos(a) * e.r, Math.sin(a) * e.r);
      }
      x.closePath(); x.stroke();
      x.globalAlpha = 0.35; x.fill(); x.globalAlpha = 1;
    } else if (T.shape === 'square') {
      x.fillRect(-e.r * 0.8, -e.r * 0.8, e.r * 1.6, e.r * 1.6);
    } else if (T.shape === 'diamond') {
      x.beginPath(); x.moveTo(e.r, 0); x.lineTo(0, -e.r); x.lineTo(-e.r, 0); x.lineTo(0, e.r);
      x.closePath(); x.fill();
    } else {
      x.beginPath();
      for (i = 0; i < 8; i++) {
        a = i / 8 * Math.PI * 2;
        var rr2 = i % 2 ? e.r * 0.62 : e.r;
        x.lineTo(Math.cos(a) * rr2, Math.sin(a) * rr2);
      }
      x.closePath(); x.stroke();
      x.globalAlpha = 0.3; x.fill(); x.globalAlpha = 1;
    }
    x.restore();

    if (e.slowT > 0) {
      x.strokeStyle = 'rgba(143,184,255,.75)'; x.lineWidth = 2;
      x.beginPath(); x.arc(p.x, p.y, e.r + 4, 0, Math.PI * 2); x.stroke();
    }
    if (e.hp < e.max) {
      var w = e.r * 2.2, hb = p.y - e.r - 12;
      x.fillStyle = 'rgba(4,8,18,.85)';
      x.fillRect(p.x - w / 2, hb, w, 5);
      x.fillStyle = e.hp / e.max > 0.4 ? '#7ef0c0' : '#ff5f6d';
      x.fillRect(p.x - w / 2, hb, w * Math.max(0, e.hp / e.max), 5);
    }
  }

  function drawBoard() {
    x.save();
    x.fillStyle = '#050a14';
    x.fillRect(0, 0, W, BOARD_B + 6);
    var grd = x.createRadialGradient(360, 420, 60, 360, 420, 700);
    grd.addColorStop(0, 'rgba(24,50,92,.55)');
    grd.addColorStop(1, 'rgba(4,7,16,0)');
    x.fillStyle = grd;
    x.fillRect(0, 0, W, BOARD_B + 6);
    x.fillStyle = 'rgba(90,130,220,.13)';
    for (var gy = BY; gy < BOARD_B; gy += 36) {
      for (var gx = BX; gx < BX + COLS * CELL; gx += 36) {
        x.fillRect(gx, gy, 2, 2);
      }
    }
    drawCellMarks();
    drawTrace();
    drawCore();
    x.restore();
  }

  function drawFX() {
    var i;
    for (i = 0; i < rings.length; i++) {
      var rg = rings[i];
      x.save();
      x.strokeStyle = rg.col;
      x.globalAlpha = Math.max(0, rg.life / 0.45) * 0.7;
      x.lineWidth = 4;
      x.beginPath(); x.arc(rg.x, rg.y, rg.r, 0, Math.PI * 2); x.stroke();
      x.restore();
    }
    for (i = 0; i < beams.length; i++) {
      var b = beams[i];
      x.save();
      x.globalAlpha = Math.max(0, b.life / b.max);
      x.strokeStyle = b.col; x.shadowColor = b.col; x.shadowBlur = 14;
      x.lineWidth = b.w; x.lineCap = 'round';
      x.beginPath(); x.moveTo(b.x1, b.y1); x.lineTo(b.x2, b.y2); x.stroke();
      x.restore();
    }
    for (i = 0; i < bolts.length; i++) {
      var bo = bolts[i];
      x.save();
      x.fillStyle = bo.col; x.shadowColor = bo.col; x.shadowBlur = 12;
      x.beginPath(); x.arc(bo.x, bo.y, 4.5, 0, Math.PI * 2); x.fill();
      x.restore();
    }
  }

  function drawRange(px, py, rad, col) {
    x.save();
    x.fillStyle = 'rgba(120,200,255,.06)';
    x.strokeStyle = col || 'rgba(120,200,255,.4)';
    x.lineWidth = 2;
    x.beginPath(); x.arc(px, py, rad, 0, Math.PI * 2); x.fill(); x.stroke();
    x.restore();
  }

  function drawHUD() {
    x.save();
    x.fillStyle = 'rgba(5,10,20,.92)';
    x.fillRect(0, 0, W, BY - 4);
    x.textBaseline = 'middle';

    x.fillStyle = '#6f86b8';
    x.font = '700 16px -apple-system,Segoe UI,Roboto,sans-serif';
    x.textAlign = 'left';
    x.fillText('INTEGRITY', 30, 28);
    x.fillStyle = 'rgba(20,32,58,.9)';
    round(x, 30, 42, 190, 20, 10); x.fill();
    var frac = Math.max(0, integrity / 20);
    x.fillStyle = frac > 0.3 ? '#7ef0c0' : '#ff4d6d';
    x.shadowColor = x.fillStyle; x.shadowBlur = 12;
    round(x, 30, 42, Math.max(6, 190 * frac), 20, 10); x.fill();
    x.shadowBlur = 0;
    x.fillStyle = '#e9f2ff';
    x.font = '800 20px -apple-system,Segoe UI,Roboto,sans-serif';
    x.fillText(integrity + '/20', 232, 52);

    x.fillStyle = '#6f86b8';
    x.font = '700 16px -apple-system,Segoe UI,Roboto,sans-serif';
    x.fillText('CREDITS', 340, 28);
    x.fillStyle = '#ffb347';
    x.font = '800 30px -apple-system,Segoe UI,Roboto,sans-serif';
    x.fillText(String(credits), 340, 56);

    x.fillStyle = '#6f86b8';
    x.font = '700 16px -apple-system,Segoe UI,Roboto,sans-serif';
    x.fillText('WAVE', 470, 28);
    x.fillStyle = '#e9f2ff';
    x.font = '800 30px -apple-system,Segoe UI,Roboto,sans-serif';
    x.fillText(String(wave), 470, 56);
    x.fillStyle = '#6f86b8';
    x.font = '700 18px -apple-system,Segoe UI,Roboto,sans-serif';
    x.fillText(wave > 20 ? 'endless' : '/ 20', 500, 58);

    x.textAlign = 'right';
    x.fillStyle = '#6f86b8';
    x.font = '700 16px -apple-system,Segoe UI,Roboto,sans-serif';
    x.fillText('SCORE', 690, 28);
    x.fillStyle = '#e9f2ff';
    x.font = '800 26px -apple-system,Segoe UI,Roboto,sans-serif';
    x.fillText(String(score), 690, 58);
    x.restore();
  }

  function drawBar() {
    x.save();
    x.fillStyle = 'rgba(10,18,34,.92)';
    x.strokeStyle = 'rgba(90,130,220,.3)';
    x.lineWidth = 2;
    round(x, BAR.x, BAR.y, BAR.w, BAR.h, 16); x.fill(); x.stroke();

    x.textBaseline = 'middle'; x.textAlign = 'center';
    if (phase === 'prep') {
      var bonus = Math.ceil(prepLeft) * 4;
      x.fillStyle = '#7ef0c0';
      x.shadowColor = '#7ef0c0'; x.shadowBlur = 14;
      x.font = '800 26px -apple-system,Segoe UI,Roboto,sans-serif';
      x.fillText('SEND WAVE ' + wave, 360, BAR.y + 24);
      x.shadowBlur = 0;
      x.fillStyle = '#9fb4d8';
      x.font = '600 19px -apple-system,Segoe UI,Roboto,sans-serif';
      x.fillText('auto in ' + Math.ceil(prepLeft) + 's   ·   +' + bonus + ' credits for sending now', 360, BAR.y + 46);
    } else if (phase === 'wave') {
      var left = enemies.length + spawnList.length;
      x.fillStyle = '#ffb347';
      x.font = '800 24px -apple-system,Segoe UI,Roboto,sans-serif';
      x.fillText('WAVE ' + wave + ' INCOMING', 360, BAR.y + 22);
      x.fillStyle = '#9fb4d8';
      x.font = '600 19px -apple-system,Segoe UI,Roboto,sans-serif';
      x.fillText(left + ' process' + (left === 1 ? '' : 'es') + ' still on the trace', 360, BAR.y + 44);
    } else {
      x.fillStyle = '#ff5f6d';
      x.font = '800 24px -apple-system,Segoe UI,Roboto,sans-serif';
      x.fillText('NODE DOWN', 360, BAR.y + 30);
    }
    x.restore();
  }

  function drawCards() {
    for (var i = 0; i < ORDER.length; i++) {
      var key = ORDER[i], b = TOWERS[key];
      var r = { x: CARD_X0 + i * (CARD_W + CARD_GAP), y: CARD_Y, w: CARD_W, h: CARD_H };
      var on = build === key;
      var afford = credits >= b.cost;
      x.save();
      x.globalAlpha = afford ? 1 : 0.42;
      x.fillStyle = on ? 'rgba(30,50,90,.95)' : 'rgba(12,20,38,.92)';
      x.strokeStyle = on ? b.col : 'rgba(90,130,220,.3)';
      x.lineWidth = on ? 3 : 2;
      if (on) { x.shadowColor = b.col; x.shadowBlur = 18; }
      round(x, r.x, r.y, r.w, r.h, 16); x.fill(); x.stroke();
      x.shadowBlur = 0;

      x.textAlign = 'center'; x.textBaseline = 'middle';
      x.fillStyle = b.col;
      x.font = '800 20px -apple-system,Segoe UI,Roboto,sans-serif';
      x.fillText(b.name, r.x + r.w / 2, r.y + 26);

      // little icon
      x.save();
      x.translate(r.x + r.w / 2, r.y + 66);
      x.strokeStyle = b.col; x.fillStyle = b.col; x.lineWidth = 2.5;
      if (key === 'pulse') {
        x.beginPath(); x.arc(0, 0, 12, 0, Math.PI * 2); x.fill();
        x.fillRect(10, -4, 20, 8);
      } else if (key === 'arc') {
        x.beginPath();
        for (var k = 0; k < 6; k++) {
          var a = k / 6 * Math.PI * 2 - Math.PI / 2;
          x.lineTo(Math.cos(a) * 13, Math.sin(a) * 13);
        }
        x.closePath(); x.fill();
      } else if (key === 'frost') {
        for (k = 0; k < 3; k++) { x.rotate(Math.PI / 3); x.fillRect(-3, -14, 6, 28); }
      } else {
        x.fillRect(-22, -3, 44, 6);
        x.fillRect(16, -8, 6, 16);
      }
      x.restore();

      x.fillStyle = afford ? '#e9f2ff' : '#8b98b8';
      x.font = '800 19px -apple-system,Segoe UI,Roboto,sans-serif';
      x.fillText(b.cost + ' cr', r.x + r.w / 2, r.y + 104);
      x.fillStyle = '#7d8db0';
      x.font = '600 15px -apple-system,Segoe UI,Roboto,sans-serif';
      x.fillText(b.role, r.x + r.w / 2, r.y + 130);
      x.fillStyle = 'rgba(120,160,240,.18)';
      x.font = '700 13px -apple-system,Segoe UI,Roboto,sans-serif';
      x.fillText('KEY ' + (i + 1), r.x + r.w / 2, r.y + 154);
      x.restore();
    }
  }

  function drawPanel() {
    var tw = gridTowers[sel.r][sel.c];
    if (!tw) { sel = null; return; }
    var b = TOWERS[tw.type], st = stats(tw);
    x.save();
    x.fillStyle = 'rgba(12,20,38,.96)';
    x.strokeStyle = b.col; x.lineWidth = 2;
    x.shadowColor = b.col; x.shadowBlur = 16;
    round(x, 36, CARD_Y, 648, CARD_H, 18); x.fill(); x.stroke();
    x.shadowBlur = 0;

    x.textBaseline = 'middle'; x.textAlign = 'left';
    x.fillStyle = b.col;
    x.font = '800 24px -apple-system,Segoe UI,Roboto,sans-serif';
    x.fillText(b.name + '  ·  LEVEL ' + tw.lv + (tw.lv === 3 ? '  (MAX)' : ''), 62, CARD_Y + 34);
    x.fillStyle = '#9fb4d8';
    x.font = '600 17px -apple-system,Segoe UI,Roboto,sans-serif';
    x.fillText('damage ' + Math.round(st.dmg) + '   ·   ' + (st.rate).toFixed(2) + ' shots/s   ·   range ' +
               Math.round(st.range / CELL * 10) / 10 + ' cells', 62, CARD_Y + 66);

    var uc = upCost(tw), canUp = tw.lv < 3 && credits >= uc;
    x.globalAlpha = canUp ? 1 : 0.45;
    x.fillStyle = canUp ? b.col : '#26324c';
    round(x, 62, CARD_Y + 92, 276, 60, 14); x.fill();
    x.fillStyle = canUp ? '#04101a' : '#8b98b8';
    x.textAlign = 'center';
    x.font = '800 21px -apple-system,Segoe UI,Roboto,sans-serif';
    x.fillText(tw.lv === 3 ? 'FULLY UPGRADED' : 'UPGRADE  ' + uc + ' cr', 200, CARD_Y + 123);
    x.globalAlpha = 1;

    x.fillStyle = '#26324c';
    round(x, 352, CARD_Y + 92, 180, 60, 14); x.fill();
    x.fillStyle = '#c9d6f0';
    x.font = '800 20px -apple-system,Segoe UI,Roboto,sans-serif';
    x.fillText('SELL  ' + sellValue(tw) + ' cr', 442, CARD_Y + 123);

    x.fillStyle = '#26324c';
    round(x, 546, CARD_Y + 92, 112, 60, 14); x.fill();
    x.fillStyle = '#c9d6f0';
    x.font = '800 20px -apple-system,Segoe UI,Roboto,sans-serif';
    x.fillText('CLOSE', 602, CARD_Y + 123);

    x.fillStyle = '#7d8db0';
    x.font = '600 16px -apple-system,Segoe UI,Roboto,sans-serif';
    x.textAlign = 'left';
    x.fillText(b.role + '  ·  tap an empty cell to build another sentry', 62, CARD_Y + 168);
    x.restore();
  }

  function drawFooter() {
    x.save();
    x.textAlign = 'center'; x.textBaseline = 'middle';
    x.fillStyle = '#6b7c9e';
    x.font = '600 17px -apple-system,Segoe UI,Roboto,sans-serif';
    if (sel && gridTowers[sel.r] && gridTowers[sel.r][sel.c]) {
      x.fillText('U upgrade  ·  X sell  ·  tap a cell to build  ·  ESC close', 360, 1188);
    } else if (build) {
      x.fillStyle = TOWERS[build].col;
      x.fillText('Tap a free cell to place ' + TOWERS[build].name, 360, 1188);
    } else {
      x.fillText('Pick a sentry, then tap a cell beside the trace', 360, 1188);
    }
    x.fillStyle = '#4f5f7d';
    x.font = '600 16px -apple-system,Segoe UI,Roboto,sans-serif';
    x.fillText('Sentry shots fire on their own · waves auto-start between rounds', 360, 1222);
    x.restore();
  }

  function drawHover() {
    if (!hoverCell) return;
    var c = hoverCell.c, r = hoverCell.r;
    if (c < 0 || r < 0 || c >= COLS || r >= ROWS) return;
    var tw = gridTowers[r][c];
    if (build && !blocked[r][c] && !tw) {
      var ok = credits >= TOWERS[build].cost;
      var px = cellX(c), py = cellY(r);
      drawRange(px, py, TOWERS[build].range, ok ? 'rgba(126,240,192,.55)' : 'rgba(255,95,109,.6)');
      x.save();
      x.strokeStyle = ok ? '#7ef0c0' : '#ff5f6d';
      x.fillStyle = ok ? 'rgba(126,240,192,.12)' : 'rgba(255,95,109,.12)';
      x.lineWidth = 2;
      round(x, BX + c * CELL + 6, BY + r * CELL + 6, CELL - 12, CELL - 12, 12);
      x.fill(); x.stroke();
      x.restore();
    }
  }

  function draw() {
    x.setTransform(1, 0, 0, 1, 0, 0);
    x.clearRect(0, 0, W, H);
    x.fillStyle = '#04070f';
    x.fillRect(0, 0, W, H);

    x.save();
    x.translate(K.shakeX, K.shakeY);
    drawBoard();
    drawHover();

    for (var i = 0; i < enemies.length; i++) {
      var e = enemies[i];
      if (e.dead) continue;
      enemyShape(e, posAt(e.d));
    }
    for (var r = 0; r < ROWS; r++) {
      for (var c = 0; c < COLS; c++) {
        var tw = gridTowers[r][c];
        if (!tw) continue;
        if (sel && sel.c === c && sel.r === r) {
          x.save();
          x.strokeStyle = TOWERS[tw.type].col; x.lineWidth = 3;
          round(x, BX + c * CELL + 5, BY + r * CELL + 5, CELL - 10, CELL - 10, 14); x.stroke();
          x.restore();
          drawRange(tw.x, tw.y, stats(tw).range, TOWERS[tw.type].col);
        }
        towerShape(x, tw, tw.ang);
      }
    }
    drawFX();
    K.draw(x);
    drawHUD();
    x.restore();

    drawBar();
    if (sel && gridTowers[sel.r] && gridTowers[sel.r][sel.c]) drawPanel(); else drawCards();
    drawFooter();
  }

  /* ------------------------------------------------------------ input */
  function local(ev) {
    var rect = cv.getBoundingClientRect();
    return {
      x: (ev.clientX - rect.left) * W / rect.width,
      y: (ev.clientY - rect.top) * H / rect.height
    };
  }

  function cellAt(p) {
    var c = Math.floor((p.x - BX) / CELL), r = Math.floor((p.y - BY) / CELL);
    if (c < 0 || r < 0 || c >= COLS || r >= ROWS) return null;
    return { c: c, r: r };
  }

  function place(c, r) {
    if (!build) return;
    if (blocked[r][c] || gridTowers[r][c]) { K.tone(180, 0.08, { type: 'square', vol: 0.18, to: 120 }); return; }
    var b = TOWERS[build];
    if (credits < b.cost) { K.tone(180, 0.08, { type: 'square', vol: 0.18, to: 120 }); return; }
    credits -= b.cost;
    var tw = { type: build, c: c, r: r, x: cellX(c), y: cellY(r), lv: 1, cd: 0,
               ang: -Math.PI / 2, spent: b.cost, shots: 0 };
    gridTowers[r][c] = tw;
    S.placed++;
    K.fx('place');
    K.burst(tw.x, tw.y, 12, { color: b.col, speed: 4, life: 0.4, size: 2 });
    K.haptic(8);
    if (credits < b.cost) build = null;
    syncHud();
  }

  function upgrade() {
    if (!sel) return;
    var tw = gridTowers[sel.r][sel.c];
    if (!tw || tw.lv >= 3) return;
    var cost = upCost(tw);
    if (credits < cost) { K.tone(180, 0.08, { type: 'square', vol: 0.18, to: 120 }); return; }
    credits -= cost;
    tw.spent += cost;
    tw.lv++;
    K.fx('perfect');
    K.pop(tw.x, tw.y - 34, 'LV ' + tw.lv, TOWERS[tw.type].col, 24);
    K.burst(tw.x, tw.y, 14, { color: TOWERS[tw.type].col, speed: 5, life: 0.5, size: 2.5 });
    syncHud();
  }

  function sell() {
    if (!sel) return;
    var tw = gridTowers[sel.r][sel.c];
    if (!tw) return;
    credits += sellValue(tw);
    gridTowers[sel.r][sel.c] = null;
    K.pop(tw.x, tw.y - 20, '+' + sellValue(tw), '#c9d6f0', 22);
    K.fx('break');
    sel = null;
    syncHud();
  }

  function panelRects() {
    return {
      upgrade: { x: 62, y: CARD_Y + 92, w: 276, h: 60 },
      sell: { x: 352, y: CARD_Y + 92, w: 180, h: 60 },
      close: { x: 546, y: CARD_Y + 92, w: 112, h: 60 }
    };
  }

  function inside(p, r) {
    return p.x >= r.x && p.x <= r.x + r.w && p.y >= r.y && p.y <= r.y + r.h;
  }

  cv.addEventListener('pointerdown', function (ev) {
    ev.preventDefault();
    var p = local(ev);

    if (p.y >= BAR.y && p.y <= BAR.y + BAR.h && p.x >= BAR.x && p.x <= BAR.x + BAR.w) {
      if (phase === 'prep') startWave();
      return;
    }

    var selectedTower = sel && gridTowers[sel.r] && gridTowers[sel.r][sel.c];
    if (selectedTower && p.y >= CARD_Y && p.y <= CARD_Y + CARD_H) {
      var pr = panelRects();
      if (inside(p, pr.upgrade)) { upgrade(); return; }
      if (inside(p, pr.sell)) { sell(); return; }
      if (inside(p, pr.close)) { sel = null; return; }
      // Tapping the footer of the panel does nothing.
      if (p.y < CARD_Y + 92) return;
    } else if (!selectedTower && p.y >= CARD_Y && p.y <= CARD_Y + CARD_H) {
      for (var i = 0; i < ORDER.length; i++) {
        var rx = CARD_X0 + i * (CARD_W + CARD_GAP);
        if (p.x >= rx && p.x <= rx + CARD_W) {
          build = build === ORDER[i] ? null : ORDER[i];
          sel = null;
          K.tone(build ? 620 : 320, 0.05, { type: 'triangle', vol: 0.16 });
          return;
        }
      }
    }

    if (p.y > BOARD_B) { return; }
    var cell = cellAt(p);
    if (!cell) { sel = null; return; }
    var tw = gridTowers[cell.r][cell.c];
    if (build && !tw) { place(cell.c, cell.r); return; }
    if (tw) {
      if (sel && sel.c === cell.c && sel.r === cell.r) { sel = null; return; }
      sel = { c: cell.c, r: cell.r };
      build = null;
      K.tone(520, 0.05, { type: 'triangle', vol: 0.14 });
    } else {
      sel = null;
    }
  });

  cv.addEventListener('pointermove', function (ev) {
    var p = local(ev);
    hoverCell = cellAt(p);
  });
  cv.addEventListener('pointerleave', function () { hoverCell = null; });

  document.addEventListener('keydown', function (ev) {
    var k = ev.key.toLowerCase();
    if (k >= '1' && k <= '4') {
      var key = ORDER[+k - 1];
      build = build === key ? null : key;
      sel = null;
      ev.preventDefault();
    } else if (k === ' ') {
      if (phase === 'prep') startWave();
      ev.preventDefault();
    } else if (k === 'escape') {
      sel = null; build = null;
    } else if (k === 'u') {
      upgrade();
    } else if (k === 'x') {
      sell();
    }
  });

  /* ------------------------------------------------------------ loop */
  var last = 0, acc = 0;
  function frame(now) {
    if (!last) last = now;
    var dt = Math.min(0.05, (now - last) / 1000);
    last = now;
    if (document.hidden) { requestAnimationFrame(frame); return; }
    if (phase !== 'over') update(dt);
    else { t += dt; K.update(dt); }
    draw();
    requestAnimationFrame(frame);
  }

  window.MDN = Object.assign(window.MDN || {}, {
    restart: function () { reset(); },
    state: function () {
      return {
        phase: phase, wave: wave, credits: credits, integrity: integrity,
        score: score, towers: S ? S.placed : 0, kills: S ? S.killed : 0,
        enemies: enemies.length, prep: Math.round(prepLeft),
        build: build, selected: sel
      };
    }
  });

  reset();
  requestAnimationFrame(frame);
})();
