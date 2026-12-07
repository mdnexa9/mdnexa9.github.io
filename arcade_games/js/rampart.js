/* Rampart — a tower defence game with one road and twelve waves.
 *
 * Enemies walk a fixed road from the top of the map to the gate at the bottom.
 * Three towers answer them: arrows for cheap steady damage, frost to slow a
 * column down, and a cannon for the packs. Towers upgrade twice, waves pay a
 * bonus if you call them early, and the twelfth wave is a boss with four
 * thousand hit points.
 *
 * Everything is drawn per frame and every sound is synthesised with WebAudio:
 * no images, no audio files, no third-party code.
 *
 * Computer: 1-3 pick a tower, arrows move, Enter places or upgrades, Space
 * starts the wave, S toggles speed.
 * Phone: tap a tower card, then tap a tile. Tap a built tower to upgrade it.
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

  var BEST = 'mdn:best:rampart';
  var FONT = '"Sora","Segoe UI",system-ui,sans-serif';
  var PAPER = '#f2ece1';
  var COLS = 12, ROWS = 15, CELL = 54, X0 = 36, Y0 = 214;

  var WAY = [[1, 0], [1, 3], [10, 3], [10, 7], [1, 7], [1, 11], [10, 11], [10, 14]];

  var TOWERS = [
    { key: 'arrow', name: 'Archer', cost: 40, dmg: 8, range: 2.5, cd: 0.5, color: '#8ef0c0', proj: '#c8ffe6', note: 'fast, cheap' },
    { key: 'frost', name: 'Frost', cost: 70, dmg: 3, range: 2.2, cd: 0.75, color: '#6fd8ff', proj: '#bff2ff', slow: 0.45, note: 'slows the column' },
    { key: 'cannon', name: 'Cannon', cost: 110, dmg: 30, range: 2.3, cd: 1.5, color: '#ffa04a', proj: '#ffd9a8', splash: 1.15, note: 'hurts the pack' }
  ];

  var WAVES = [
    { grunt: 6, gap: 0.9, hp: 46, speed: 52 },
    { grunt: 8, gap: 0.8, hp: 60, speed: 54 },
    { grunt: 6, runner: 4, gap: 0.7, hp: 74, speed: 56 },
    { grunt: 10, gap: 0.7, hp: 92, speed: 58 },
    { grunt: 6, brute: 2, gap: 0.8, hp: 120, speed: 58 },
    { runner: 12, gap: 0.5, hp: 86, speed: 62 },
    { grunt: 14, gap: 0.55, hp: 160, speed: 62 },
    { brute: 4, grunt: 8, gap: 0.7, hp: 190, speed: 62 },
    { runner: 16, gap: 0.42, hp: 150, speed: 68 },
    { brute: 6, grunt: 10, gap: 0.6, hp: 260, speed: 64 },
    { grunt: 12, runner: 8, brute: 3, gap: 0.45, hp: 330, speed: 66 },
    { boss: 1, grunt: 8, gap: 0.7, hp: 420, speed: 60, bossHp: 4200 }
  ];

  var TYPE = {
    grunt: { hp: 1, speed: 1, gold: 5, r: 15, color: '#e2506a', dark: '#8f1f37' },
    runner: { hp: 0.8, speed: 1.9, gold: 6, r: 11, color: '#ffcf5c', dark: '#96700f' },
    brute: { hp: 4.2, speed: 0.7, gold: 22, r: 23, color: '#a98bff', dark: '#4d2fa8' },
    boss: { hp: 1, speed: 0.72, gold: 180, r: 34, color: '#ff5b7f', dark: '#6d0f24' }
  };

  /* ------------------------------------------------------------------ path */
  var pathCells = {}, road = [];
  (function () {
    for (var i = 0; i < WAY.length - 1; i++) {
      var a = WAY[i], b = WAY[i + 1];
      var dc = Math.sign(b[0] - a[0]), dr = Math.sign(b[1] - a[1]);
      var c = a[0], r = a[1];
      while (c !== b[0] || r !== b[1]) {
        pathCells[c + ',' + r] = 1;
        c += dc; r += dr;
      }
      pathCells[b[0] + ',' + b[1]] = 1;
    }
    for (var i = 0; i < WAY.length; i++) road.push(pt(WAY[i][0], WAY[i][1]));
  })();

  function pt(c, r) { return { x: X0 + c * CELL + CELL / 2, y: Y0 + r * CELL + CELL / 2 }; }
  function cx(c) { return X0 + c * CELL + CELL / 2; }
  function cy(r) { return Y0 + r * CELL + CELL / 2; }
  function onPath(c, r) { return !!pathCells[c + ',' + r]; }

  function roadPos(d) {
    /* distance in pixels along the road, from the first waypoint */
    var left = d;
    for (var i = 0; i < road.length - 1; i++) {
      var a = road[i], b = road[i + 1];
      var len = Math.hypot(b.x - a.x, b.y - a.y);
      if (left <= len || i === road.length - 2) {
        var f = Math.min(1, left / len);
        return { x: a.x + (b.x - a.x) * f, y: a.y + (b.y - a.y) * f, a: Math.atan2(b.y - a.y, b.x - a.x) };
      }
      left -= len;
    }
    return { x: road[0].x, y: road[0].y, a: 0 };
  }
  var ROAD_LEN = 0;
  for (var i = 0; i < road.length - 1; i++) ROAD_LEN += Math.hypot(road[i + 1].x - road[i].x, road[i + 1].y - road[i].y);

  /* ---------------------------------------------------------------- state */
  var S = null, screen = 'menu', t = 0, best = 0, speed = 1;
  var buttons = [], selected = 0, cursor = { c: 5, r: 8 }, hoverCell = null;
  try { best = parseInt(localStorage.getItem(BEST) || '0', 10) || 0; } catch (e) {}

  function reset() {
    S = {
      gold: 130, lives: 20, wave: 0, score: 0, kills: 0,
      enemies: [], towers: {}, shots: [], fx: [],
      spawning: null, between: 0, over: false, won: false, leak: 0
    };
    screen = 'run';
    ov.classList.add('hide');
  }

  function towerAt(c, r) { return S.towers[c + ',' + r]; }

  function place(c, r) {
    if (c < 0 || r < 0 || c >= COLS || r >= ROWS) return false;
    if (onPath(c, r)) return false;
    if (towerAt(c, r)) return upgrade(c, r);
    var def = TOWERS[selected];
    if (S.gold < def.cost) { K.tone(150, 0.1, { type: 'square', vol: 0.2 }); return false; }
    S.gold -= def.cost;
    S.towers[c + ',' + r] = { type: selected, level: 1, cd: 0, angle: -Math.PI / 2, spent: def.cost };
    K.fx('place');
    K.burst(cx(c), cy(r), 12, { color: def.color, speed: 5, life: 0.5 });
    return true;
  }

  function upCost(tw) { return Math.round(TOWERS[tw.type].cost * (tw.level === 1 ? 0.9 : 1.6)); }

  function upgrade(c, r) {
    var tw = towerAt(c, r);
    if (!tw || tw.level >= 3) return false;
    var cost = upCost(tw);
    if (S.gold < cost) { K.tone(150, 0.1, { type: 'square', vol: 0.2 }); return false; }
    S.gold -= cost; tw.level++; tw.spent += cost;
    K.fx('perfect');
    K.pop(cx(c), cy(r) - 20, 'Lv ' + tw.level, TOWERS[tw.type].color, 22);
    return true;
  }

  function towerRange(tw) {
    var d = TOWERS[tw.type];
    return (d.range + (tw.level - 1) * 0.22) * CELL;
  }
  function towerDmg(tw) {
    var d = TOWERS[tw.type];
    return d.dmg * (1 + (tw.level - 1) * 0.75);
  }

  /* ---------------------------------------------------------------- waves */
  function waveList(n) {
    var w = WAVES[n - 1], out = [];
    ['grunt', 'runner', 'brute', 'boss'].forEach(function (k) {
      if (!w[k]) return;
      for (var i = 0; i < w[k]; i++) out.push(k);
    });
    /* shuffle so a wave is not a queue of identical things */
    for (var i = out.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var tmp = out[i]; out[i] = out[j]; out[j] = tmp;
    }
    return out;
  }

  function startWave() {
    if (!S || S.over || S.spawning) return;
    if (S.wave >= WAVES.length) return;
    S.wave++;
    var list = waveList(S.wave);
    S.spawning = { list: list, i: 0, timer: 0, gap: WAVES[S.wave - 1].gap };
    K.tone(280, 0.14, { type: 'triangle', to: 420, vol: 0.3 });
    K.pop(W / 2, 190, 'WAVE ' + S.wave, '#ffd9a8', 30);
  }

  function spawnOne(kind) {
    var w = WAVES[S.wave - 1], base = TYPE[kind];
    var hp = kind === 'boss' ? w.bossHp : w.hp * base.hp;
    S.enemies.push({
      kind: kind, hp: hp, max: hp, d: 0, speed: w.speed * base.speed,
      slow: 0, r: base.r, gold: base.gold, x: road[0].x, y: road[0].y, a: 0
    });
  }

  function damage(e, dmg, slow, slowT) {
    e.hp -= dmg;
    if (slow) { e.slow = Math.max(e.slow, slowT); e.slowAmt = slow; }
    if (e.hp <= 0) {
      e.dead = true;
      S.kills++;
      S.gold += e.gold;
      S.score += e.gold * 2;
      K.fx('hit');
      K.burst(e.x, e.y, e.kind === 'boss' ? 40 : 12, { color: TYPE[e.kind].color, speed: 6, life: 0.6 });
      K.pop(e.x, e.y - 10, '+' + e.gold, '#ffd9a8', 20);
    }
  }

  /* ----------------------------------------------------------------- loop */
  var last = 0, saveAt = 0;

  function step(dt) {
    if (!S || S.over) return;

    /* spawn */
    if (S.spawning) {
      S.spawning.timer -= dt;
      if (S.spawning.timer <= 0 && S.spawning.i < S.spawning.list.length) {
        spawnOne(S.spawning.list[S.spawning.i]);
        S.spawning.i++;
        S.spawning.timer = S.spawning.gap;
      }
      if (S.spawning.i >= S.spawning.list.length) {
        var finished = S.spawning;
        S.spawning = finished === S.spawning ? null : S.spawning;
        S.between = 4.5;
        if (S.wave >= WAVES.length) S.finalClear = true;
      }
    }

    /* between waves: pay the clear bonus once the map is quiet */
    if (!S.spawning && S.enemies.length === 0 && S.wave > 0 && !S.over) {
      if (S.between > 0) {
        S.between -= dt;
        if (S.between <= 0) {
          var bonus = 28 + S.wave * 9;
          S.gold += bonus; S.score += 120;
          if (S.wave >= WAVES.length) { win(); return; }
          K.pop(W / 2, 190, 'clear +' + bonus, '#8ef0c0', 26);
          K.fx('point');
        }
      }
    }

    /* enemies */
    for (var i = S.enemies.length - 1; i >= 0; i--) {
      var e = S.enemies[i];
      if (e.dead) { S.enemies.splice(i, 1); continue; }
      var sp = e.speed * (e.slow > 0 ? (1 - (e.slowAmt || 0.4)) : 1);
      if (e.slow > 0) e.slow -= dt;
      e.d += sp * dt;
      var p = roadPos(e.d);
      e.x = p.x; e.y = p.y; e.a = p.a;
      if (e.d >= ROAD_LEN) {
        S.enemies.splice(i, 1);
        S.lives -= e.kind === 'boss' ? 8 : 1;
        S.leak = 0.7;
        K.fx('lose'); K.shake(8);
        if (S.lives <= 0) { lose(); return; }
      }
    }

    /* towers */
    for (var key in S.towers) {
      var tw = S.towers[key];
      var def = TOWERS[tw.type];
      tw.cd -= dt;
      var parts = key.split(','), tc = +parts[0], tr = +parts[1];
      var tx = cx(tc), ty = cy(tr);
      var range = towerRange(tw), target = null, bestD = -1;
      for (var k = 0; k < S.enemies.length; k++) {
        var en = S.enemies[k];
        if (en.dead) continue;
        if (Math.hypot(en.x - tx, en.y - ty) <= range && en.d > bestD) { bestD = en.d; target = en; }
      }
      if (target) tw.angle = Math.atan2(target.y - ty, target.x - tx);
      if (target && tw.cd <= 0) {
        tw.cd = def.cd;
        S.shots.push({
          x: tx + Math.cos(tw.angle) * 18, y: ty + Math.sin(tw.angle) * 18,
          target: target, dmg: towerDmg(tw), type: tw.type,
          speed: tw.type === 'cannon' ? 420 : 700, splash: def.splash, slow: def.slow,
          color: def.proj
        });
        K.tone(tw.type === 'cannon' ? 160 : tw.type === 'frost' ? 880 : 620, 0.05, { type: 'square', vol: 0.16 });
      }
    }

    /* projectiles */
    for (var i = S.shots.length - 1; i >= 0; i--) {
      var s = S.shots[i];
      var tgt = s.target;
      if (!tgt || tgt.dead) { S.shots.splice(i, 1); continue; }
      var dx = tgt.x - s.x, dy = tgt.y - s.y, dist = Math.hypot(dx, dy);
      var move = s.speed * dt;
      if (dist <= move + 6) {
        damage(tgt, s.dmg, s.slow, s.slow ? 1.8 : 0);
        if (s.splash) {
          for (var m = 0; m < S.enemies.length; m++) {
            var o = S.enemies[m];
            if (o === tgt || o.dead) continue;
            if (Math.hypot(o.x - tgt.x, o.y - tgt.y) <= s.splash * CELL) damage(o, s.dmg * 0.6, 0, 0);
          }
          K.burst(tgt.x, tgt.y, 18, { color: '#ffb27a', speed: 8, life: 0.5 });
          K.shake(4);
        }
        S.shots.splice(i, 1);
        continue;
      }
      s.x += dx / dist * move; s.y += dy / dist * move;
    }
  }

  function win() {
    S.over = true; S.won = true;
    S.score += 600 + S.lives * 60;
    finish('The wall holds', 'twelve waves and a boss');
  }
  function lose() {
    S.over = true;
    if (S.lives < 0) S.lives = 0;
    finish('The gate falls', 'you held ' + Math.max(0, S.wave - 1) + ' of 12 waves');
  }
  function finish(title, note) {
    if (S.score > best) { best = S.score; try { localStorage.setItem(BEST, String(best)); } catch (e) {} }
    ovTitle.textContent = title;
    ovScore.textContent = String(Math.round(S.score));
    ovNote.textContent = note;
    ov.classList.remove('hide');
    K.tone(S.won ? 880 : 220, 0.3, { type: 'triangle', to: S.won ? 1200 : 120, vol: 0.3 });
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

  function drawGround() {
    var grd = g.createLinearGradient(0, Y0, 0, Y0 + ROWS * CELL);
    grd.addColorStop(0, '#0f1a1c');
    grd.addColorStop(1, '#0a1214');
    g.fillStyle = grd; g.fillRect(X0 - 10, Y0 - 10, COLS * CELL + 20, ROWS * CELL + 20);

    /* buildable tiles */
    for (var r = 0; r < ROWS; r++) {
      for (var c = 0; c < COLS; c++) {
        if (onPath(c, r)) continue;
        var x = X0 + c * CELL, y = Y0 + r * CELL;
        g.fillStyle = ((c + r) % 2) ? 'rgba(255,255,255,.018)' : 'rgba(255,255,255,.032)';
        g.fillRect(x + 1, y + 1, CELL - 2, CELL - 2);
      }
    }

    /* road */
    g.lineCap = 'round'; g.lineJoin = 'round';
    g.strokeStyle = '#1b2a2c'; g.lineWidth = CELL - 4;
    g.beginPath();
    for (var i = 0; i < road.length; i++) { if (i) g.lineTo(road[i].x, road[i].y); else g.moveTo(road[i].x, road[i].y); }
    g.stroke();
    g.strokeStyle = '#243a3d'; g.lineWidth = CELL - 18;
    g.stroke();
    g.setLineDash([10, 16]);
    g.strokeStyle = 'rgba(140,220,200,.16)'; g.lineWidth = 3;
    g.stroke();
    g.setLineDash([]);

    /* gate at the end */
    var end = road[road.length - 1];
    g.fillStyle = 'rgba(226,80,106,.18)';
    g.fillRect(X0, Y0 + ROWS * CELL - 16, COLS * CELL, 16);
    g.fillStyle = '#e2506a';
    g.font = '800 13px ' + FONT; g.textAlign = 'center';
    g.fillText('GATE', end.x, Y0 + ROWS * CELL - 24);
    g.textAlign = 'left';

    /* entrance marker */
    g.fillStyle = 'rgba(142,240,192,.5)';
    g.font = '800 12px ' + FONT; g.textAlign = 'center';
    g.fillText('IN', road[0].x, Y0 - 6);
    g.textAlign = 'left';

    if (S && S.leak > 0) {
      g.fillStyle = 'rgba(226,80,106,' + (S.leak * 0.5) + ')';
      g.fillRect(X0, Y0, COLS * CELL, ROWS * CELL);
    }
  }

  function drawEnemy(e) {
    var col = TYPE[e.kind].color, dark = TYPE[e.kind].dark;
    g.save();
    g.translate(e.x, e.y);
    var bob = Math.sin(t * 8 + e.d * 0.05) * 2;
    g.fillStyle = 'rgba(0,0,0,.35)';
    g.beginPath(); g.ellipse(0, e.r * 0.8, e.r * 0.9, e.r * 0.35, 0, 0, 6.2832); g.fill();
    g.fillStyle = e.slow > 0 ? '#9fd8ff' : col;
    g.beginPath();
    g.arc(0, bob, e.r, 0, 6.2832); g.fill();
    g.fillStyle = dark;
    g.beginPath(); g.arc(0, bob, e.r * 0.62, 0, 6.2832); g.fill();
    /* eyes look down the road */
    g.fillStyle = '#fff';
    g.beginPath(); g.arc(-e.r * 0.24, bob - e.r * 0.16, e.r * 0.17, 0, 6.2832); g.fill();
    g.beginPath(); g.arc(e.r * 0.24, bob - e.r * 0.16, e.r * 0.17, 0, 6.2832); g.fill();
    g.fillStyle = '#101010';
    g.beginPath(); g.arc(-e.r * 0.24, bob - e.r * 0.13, e.r * 0.07, 0, 6.2832); g.fill();
    g.beginPath(); g.arc(e.r * 0.24, bob - e.r * 0.13, e.r * 0.07, 0, 6.2832); g.fill();

    if (e.kind === 'boss') {
      g.strokeStyle = '#ffd9a8'; g.lineWidth = 3;
      g.beginPath(); g.arc(0, bob, e.r + 6, 0, 6.2832); g.stroke();
    }
    g.restore();

    /* hp bar */
    var w = e.r * 2.2, f = Math.max(0, e.hp / e.max);
    g.fillStyle = 'rgba(0,0,0,.55)';
    g.fillRect(e.x - w / 2, e.y - e.r - 12, w, 5);
    g.fillStyle = f > 0.5 ? '#8ef0c0' : f > 0.22 ? '#ffcf5c' : '#e2506a';
    g.fillRect(e.x - w / 2, e.y - e.r - 12, w * f, 5);
  }

  function drawTower(tw, c, r) {
    var def = TOWERS[tw.type];
    var x = cx(c), y = cy(r);
    g.save();
    g.translate(x, y);
    g.fillStyle = 'rgba(0,0,0,.3)';
    g.beginPath(); g.ellipse(0, 14, 20, 8, 0, 0, 6.2832); g.fill();
    g.fillStyle = '#1d2b2e';
    g.beginPath(); g.arc(0, 0, 19, 0, 6.2832); g.fill();
    g.strokeStyle = def.color; g.lineWidth = 2;
    g.beginPath(); g.arc(0, 0, 19, 0, 6.2832); g.stroke();

    g.rotate(tw.angle);
    g.fillStyle = def.color;
    if (tw.type === 'cannon') { rrect(-6, -7, 24, 14, 4); g.fill(); }
    else if (tw.type === 'frost') {
      g.beginPath();
      for (var i = 0; i < 6; i++) {
        var a = i / 6 * 6.2832, rr = 13;
        if (i) g.lineTo(Math.cos(a) * rr, Math.sin(a) * rr);
        else g.moveTo(Math.cos(a) * rr, Math.sin(a) * rr);
      }
      g.closePath(); g.fill();
    } else { rrect(-6, -4, 22, 8, 3); g.fill(); }
    g.restore();

    /* level pips */
    for (var i = 0; i < tw.level; i++) {
      g.fillStyle = def.color;
      g.beginPath(); g.arc(x - 8 + i * 8, y + 24, 2.4, 0, 6.2832); g.fill();
    }
  }

  function drawHud() {
    /* top plate */
    g.fillStyle = '#0b1214';
    g.fillRect(0, 0, W, 196);
    g.strokeStyle = 'rgba(140,220,200,.16)'; g.lineWidth = 2;
    g.beginPath(); g.moveTo(0, 196); g.lineTo(W, 196); g.stroke();

    var stats = [
      ['GOLD', S ? String(S.gold) : '0', '#ffd166'],
      ['LIVES', S ? String(S.lives) : '20', '#8ef0c0'],
      ['WAVE', S ? S.wave + '/' + WAVES.length : '0/12', '#6fd8ff'],
      ['SCORE', S ? String(Math.round(S.score)) : '0', '#f2ece1']
    ];
    for (var i = 0; i < 4; i++) {
      var x = 24 + i * 172;
      g.fillStyle = 'rgba(255,255,255,.035)';
      rrect(x, 22, 156, 84, 14); g.fill();
      g.fillStyle = '#71858a'; g.font = '700 14px ' + FONT;
      g.fillText(stats[i][0], x + 16, 48);
      g.fillStyle = stats[i][2]; g.font = '900 34px ' + FONT;
      g.fillText(stats[i][1], x + 16, 88);
    }

    /* next wave preview */
    if (S) {
      g.fillStyle = '#5f7377'; g.font = '600 15px ' + FONT;
      var txt;
      if (S.over) txt = '';
      else if (S.spawning) txt = 'Wave ' + S.wave + ' arriving \u2014 ' + S.enemies.length + ' on the road';
      else if (S.wave >= WAVES.length) txt = 'The last wave is done.';
      else txt = 'Next: wave ' + (S.wave + 1) + ' of ' + WAVES.length + (S.wave === WAVES.length - 1 ? ' \u2014 the boss' : '');
      g.fillText(txt, 26, 142);
      if (S.wave > 0 && !S.spawning && S.between > 0) {
        g.fillStyle = '#8ef0c0';
        g.textAlign = 'right';
        g.fillText('clear bonus in ' + S.between.toFixed(1) + 's', W - 26, 142);
        g.textAlign = 'left';
      }
    }
  }

  function towerCard(i, x, y, w, h) {
    var d = TOWERS[i], on = selected === i, can = S && S.gold >= d.cost;
    g.fillStyle = on ? 'rgba(255,255,255,.10)' : 'rgba(255,255,255,.04)';
    g.strokeStyle = on ? d.color : 'rgba(255,255,255,.12)';
    g.lineWidth = on ? 3 : 1.6;
    rrect(x, y, w, h, 14); g.fill(); g.stroke();
    g.fillStyle = d.color;
    g.beginPath(); g.arc(x + 26, y + 30, 12, 0, 6.2832); g.fill();
    g.fillStyle = on ? '#fff' : PAPER; g.font = '800 20px ' + FONT;
    g.fillText(d.name, x + 46, y + 30);
    g.fillStyle = '#8b9a9c'; g.font = '600 14px ' + FONT;
    g.fillText(d.note, x + 46, y + 50);
    g.fillStyle = can ? '#ffd166' : 'rgba(255,209,102,.4)';
    g.font = '800 19px ' + FONT;
    g.fillText(d.cost + 'g', x + 18, y + h - 14);
    g.fillStyle = '#6c7d80'; g.font = '600 13px ' + FONT;
    g.textAlign = 'right';
    g.fillText('key ' + (i + 1), x + w - 16, y + h - 14);
    g.textAlign = 'left';
  }

  function drawPanel() {
    g.fillStyle = '#080f11';
    g.fillRect(0, 1040, W, H - 1040);
    buttons = [];

    for (var i = 0; i < 3; i++) {
      var bx = 24 + i * 226, by = 1058, bw = 210, bh = 80;
      towerCard(i, bx, by, bw, bh);
      (function (k) {
        buttons.push({ x: bx, y: by, w: bw, h: bh, fn: function () { selected = k; K.tone(500 + k * 90, 0.06, { vol: 0.2 }); } });
      })(i);
    }

    var canStart = S && !S.spawning && !S.over && S.wave < WAVES.length && S.between <= 0;
    var label = S && S.wave >= WAVES.length ? 'ALL WAVES SENT' :
      S && S.spawning ? 'WAVE ' + S.wave + ' INCOMING' :
      S && S.wave > 0 && S.between > 0 ? 'NEXT IN ' + Math.ceil(S.between) : 'START WAVE ' + (S ? S.wave + 1 : 1);
    g.fillStyle = canStart ? 'rgba(142,240,192,.16)' : 'rgba(255,255,255,.04)';
    g.strokeStyle = canStart ? '#8ef0c0' : 'rgba(255,255,255,.12)';
    g.lineWidth = 2;
    rrect(24, 1152, 380, 76, 14); g.fill(); g.stroke();
    g.fillStyle = canStart ? '#b6ffdf' : '#6c7d80';
    g.font = '800 22px ' + FONT; g.textAlign = 'center';
    g.fillText(label, 214, 1198);
    g.textAlign = 'left';
    if (canStart) buttons.push({ x: 24, y: 1152, w: 380, h: 76, fn: startWave });

    /* speed */
    g.fillStyle = 'rgba(255,255,255,.04)';
    g.strokeStyle = 'rgba(255,255,255,.12)'; g.lineWidth = 2;
    rrect(418, 1152, 130, 76, 14); g.fill(); g.stroke();
    g.fillStyle = speed > 1 ? '#ffd166' : '#9fb0b2';
    g.font = '800 24px ' + FONT; g.textAlign = 'center';
    g.fillText(speed > 1 ? '2\u00d7' : '1\u00d7', 483, 1190);
    g.fillStyle = '#6c7d80'; g.font = '600 13px ' + FONT;
    g.fillText('speed', 483, 1212);
    g.textAlign = 'left';
    buttons.push({ x: 418, y: 1152, w: 130, h: 76, fn: function () { speed = speed > 1 ? 1 : 2; speed2 = true; } });

    /* selected info / restart */
    g.fillStyle = 'rgba(255,255,255,.04)';
    g.strokeStyle = 'rgba(255,255,255,.12)'; g.lineWidth = 2;
    rrect(562, 1152, 134, 76, 14); g.fill(); g.stroke();
    g.fillStyle = '#9fb0b2'; g.font = '800 18px ' + FONT; g.textAlign = 'center';
    g.fillText('RESTART', 629, 1186);
    g.fillStyle = '#6c7d80'; g.font = '600 13px ' + FONT;
    g.fillText('from wave 1', 629, 1208);
    g.textAlign = 'left';
    buttons.push({ x: 562, y: 1152, w: 134, h: 76, fn: function () { reset(); } });

    g.fillStyle = '#5a6b6e'; g.font = '600 14px ' + FONT; g.textAlign = 'center';
    g.fillText('Tap a card, then a tile. Tap a built tower to upgrade it \u2014 three levels each.', W / 2, 1262);
    g.textAlign = 'left';
  }

  var speed2 = false;

  function drawMenu() {
    buttons = [];
    g.textAlign = 'center';
    g.fillStyle = '#6fd8ff'; g.font = '800 16px ' + FONT;
    g.fillText('MD NEXA ARCADE', W / 2, 150);
    g.fillStyle = '#f2ece1'; g.font = '900 88px ' + FONT;
    g.fillText('RAMPART', W / 2, 260);
    g.fillStyle = '#8ef0c0'; g.font = '700 22px ' + FONT;
    g.fillText('ONE ROAD \u00b7 TWELVE WAVES \u00b7 THREE TOWERS', W / 2, 306);

    /* little diorama */
    g.save();
    g.translate(W / 2, 700);
    g.strokeStyle = '#243a3d'; g.lineWidth = 46; g.lineCap = 'round';
    g.beginPath(); g.moveTo(-220, -180); g.lineTo(-220, -60); g.lineTo(60, -60); g.lineTo(60, 40); g.lineTo(-160, 40); g.lineTo(-160, 180); g.stroke();
    g.strokeStyle = 'rgba(140,220,200,.2)'; g.lineWidth = 3; g.setLineDash([8, 14]);
    g.stroke(); g.setLineDash([]);
    var demo = [[-140, -120, '#8ef0c0'], [20, -120, '#6fd8ff'], [-240, 90, '#ffa04a']];
    for (var i = 0; i < demo.length; i++) {
      g.fillStyle = '#1d2b2e'; g.beginPath(); g.arc(demo[i][0], demo[i][1], 22, 0, 6.2832); g.fill();
      g.strokeStyle = demo[i][2]; g.lineWidth = 3; g.stroke();
      g.fillStyle = demo[i][2]; g.beginPath(); g.arc(demo[i][0], demo[i][1], 8, 0, 6.2832); g.fill();
    }
    for (var e = 0; e < 4; e++) {
      g.fillStyle = e === 3 ? '#a98bff' : '#e2506a';
      g.beginPath(); g.arc(-220 + e * 12, -40 + e * 22, e === 3 ? 15 : 10, 0, 6.2832); g.fill();
    }
    g.restore();

    g.fillStyle = '#9fb0b2'; g.font = '600 22px ' + FONT;
    g.fillText('Arrows, frost and cannon against forty-two tiles of road.', W / 2, 970);
    g.fillText('Every kill pays. Every early wave pays more.', W / 2, 1004);

    g.fillStyle = 'rgba(143,240,192,.16)'; g.strokeStyle = '#8ef0c0'; g.lineWidth = 2;
    rrect(150, 1050, 420, 88, 16); g.fill(); g.stroke();
    g.fillStyle = '#b6ffdf'; g.font = '800 27px ' + FONT;
    g.fillText('DEFEND THE GATE', W / 2, 1104);
    buttons.push({ x: 150, y: 1050, w: 420, h: 88, fn: function () { reset(); } });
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
    for (var i = 0; i < buttons.length; i++) {
      var b = buttons[i];
      if (p.x >= b.x && p.x <= b.x + b.w && p.y >= b.y && p.y <= b.y + b.h) { b.fn(); return; }
    }
    if (screen !== 'run' || !S || S.over) return;
    if (p.x < X0 || p.y < Y0 || p.x > X0 + COLS * CELL || p.y > Y0 + ROWS * CELL) return;
    var c = Math.floor((p.x - X0) / CELL), r = Math.floor((p.y - Y0) / CELL);
    cursor.c = c; cursor.r = r;
    place(c, r);
  }, { passive: false });

  window.addEventListener('keydown', function (ev) {
    if (screen === 'menu') { if (ev.key === 'Enter' || ev.key === ' ') reset(); return; }
    var n = parseInt(ev.key, 10);
    if (n >= 1 && n <= 3) selected = n - 1;
    if (ev.key === 'ArrowLeft') cursor.c = Math.max(0, cursor.c - 1);
    if (ev.key === 'ArrowRight') cursor.c = Math.min(COLS - 1, cursor.c + 1);
    if (ev.key === 'ArrowUp') cursor.r = Math.max(0, cursor.r - 1);
    if (ev.key === 'ArrowDown') cursor.r = Math.min(ROWS - 1, cursor.r + 1);
    if (ev.key === 'Enter') place(cursor.c, cursor.r);
    if (ev.code === 'Space') { ev.preventDefault(); startWave(); }
    if (ev.key.toLowerCase() === 's') speed = speed > 1 ? 1 : 2;
  });

  document.getElementById('again').addEventListener('click', function () { reset(); });

  /* ------------------------------------------------------------------- loop */
  function frame(now) {
    var dt = Math.min(0.05, (now - last) / 1000 || 0.016);
    last = now;
    t += dt;
    if (S && S.leak > 0) S.leak -= dt;
    if (speed2) { speed2 = false; }

    if (screen === 'run' && S && !S.over) {
      var steps = Math.min(2, Math.round(speed));
      for (var i = 0; i < steps; i++) step(Math.min(0.033, dt));
    }

    g.clearRect(0, 0, W, H);
    g.fillStyle = '#07100f'; g.fillRect(0, 0, W, H);
    if (screen === 'menu') drawMenu();
    else {
      drawGround();
      /* towers under enemies */
      for (var key in S.towers) {
        var parts = key.split(',');
        drawTower(S.towers[key], +parts[0], +parts[1]);
      }
      /* range ring + cursor */
      if (screen === 'run' && S) {
        g.strokeStyle = 'rgba(255,255,255,.16)'; g.lineWidth = 1.5;
        g.strokeRect(X0 + cursor.c * CELL + 2, Y0 + cursor.r * CELL + 2, CELL - 4, CELL - 4);
        var tw = towerAt(cursor.c, cursor.r);
        if (tw) {
          g.strokeStyle = TOWERS[tw.type].color + '44';
          g.beginPath(); g.arc(cx(cursor.c), cy(cursor.r), towerRange(tw), 0, 6.2832); g.stroke();
        }
      }
      for (var i = 0; i < S.enemies.length; i++) drawEnemy(S.enemies[i]);
      for (var i = 0; i < S.shots.length; i++) {
        var s = S.shots[i];
        g.fillStyle = s.color;
        g.shadowColor = s.color; g.shadowBlur = 10;
        g.beginPath(); g.arc(s.x, s.y, s.type === 'cannon' ? 6 : 4, 0, 6.2832); g.fill();
        g.shadowBlur = 0;
      }
      drawHud();
      drawPanel();
    }

    scoreEl.textContent = S ? String(Math.round(S.score)) : '0';
    levelEl.textContent = S ? 'Wave ' + Math.max(1, S.wave) : 'Wave 1';
    bestEl.textContent = String(best);

    if (K) { K.update(dt); K.draw(g); }
    requestAnimationFrame(frame);
  }

  K.wireSound();
  requestAnimationFrame(frame);

  window.MDN = {
    start: reset,
    startWave: startWave,
    place: place,
    upgrade: upgrade,
    state: function () {
      return {
        screen: screen, gold: S ? S.gold : 0, lives: S ? S.lives : 0,
        wave: S ? S.wave : 0, score: S ? Math.round(S.score) : 0,
        enemies: S ? S.enemies.length : 0,
        towers: S ? Object.keys(S.towers).map(function (k) { return { at: k, type: S.towers[k].type, level: S.towers[k].level }; }) : [],
        over: S ? S.over : false
      };
    },
    give: function (n) { if (S) S.gold += n; },
    tick: function (sec) { if (!S) return; for (var i = 0; i < sec * 30; i++) step(1 / 30); }
  };
})();
