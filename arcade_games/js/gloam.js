/* Gloam — a top-down stealth game.
 *
 * Three floors of a dark house. Two sigils per floor, a lantern-lit guard on
 * every corridor, and shadows that shorten what a guard can see. Collect both
 * sigils to open the door, reach it unseen, and the next floor is deeper.
 *
 * Everything is drawn per frame and every sound is synthesised with WebAudio:
 * no images, no audio files, no third-party code.
 *
 * Computer: WASD or the arrow keys, Shift to creep, P to pause, R to restart.
 * Phone: drag anywhere on the board — the finger is a stick, the player follows.
 */
(function () {
  'use strict';

  var K = window.Kit;
  var cv = document.getElementById('c'), g = cv.getContext('2d');
  var W = 720, H = 1280;
  cv.width = W; cv.height = H;

  var scoreEl = document.getElementById('score'),
      floorEl = document.getElementById('time'),
      relicEl = document.getElementById('best'),
      ov = document.getElementById('ov'),
      ovTitle = document.getElementById('ovTitle'),
      ovScore = document.getElementById('ovScore'),
      ovNote = document.getElementById('ovNote');

  var KEY = 'mdn:best:gloam', best = 0;
  try { best = parseInt(localStorage.getItem(KEY) || '0', 10) || 0; } catch (e) {}
  K.wireSound();

  /* --------------------------------------------------------------- layout */
  var TILE = 64, COLS = 11, ROWS = 15, OX = 8, OY = 196;
  var BW = COLS * TILE, BH = ROWS * TILE;
  var FONT = '"Sora","Segoe UI",system-ui,sans-serif';
  var SIGILS = 2;

  function cx(t) { return OX + t * TILE; }
  function cy(t) { return OY + t * TILE; }

  /* ---------------------------------------------------------------- levels */
  var LEVELS = [
    {
      name: 'The Cellars',
      map: [
        '###########',
        '#P...#....#',
        '#.##.#.##.#',
        '#....#....#',
        '#.#.###.#.#',
        '#.#..*..#.#',
        '#.#~###~#.#',
        '#......*..#',
        '#.#~###~#.#',
        '#.#.....#.#',
        '#.#.###.#.#',
        '#....#....#',
        '#.##.#.##.#',
        '#....E....#',
        '###########'
      ],
      guards: [
        { path: [[3.5, 1.5], [3.5, 5.2]], speed: 1.55 },
        { path: [[1.5, 7.2], [9.2, 7.2]], speed: 1.7 },
        { path: [[9.5, 9.4], [9.5, 13.3]], speed: 1.5 }
      ],
      extra: { path: [[6.5, 1.5], [9.3, 1.5]], speed: 1.6 }
    },
    {
      name: 'The Gallery',
      map: [
        '###########',
        '#P..#.....#',
        '#.#.#.###.#',
        '#.#...#...#',
        '#.#.###.#.#',
        '#...#*#...#',
        '#.#.#.#.#.#',
        '#.#.~~~.#.#',
        '#.#.#.#.#.#',
        '#...#*#...#',
        '#.#.###.#.#',
        '#.#...#...#',
        '#.#.#.###.#',
        '#.....#..E#',
        '###########'
      ],
      guards: [
        { path: [[3.5, 3.4], [3.5, 12.5]], speed: 1.7 },
        { path: [[9.5, 1.5], [9.5, 12.4]], speed: 1.75 },
        { path: [[1.4, 13.4], [5.4, 13.4]], speed: 1.6 }
      ],
      extra: { path: [[3.4, 7.5], [7.4, 7.5]], speed: 1.5 }
    },
    {
      name: 'The Vault',
      map: [
        '###########',
        '#P...#...E#',
        '#.##.#.##.#',
        '#....#....#',
        '#.#.###.#.#',
        '#.#*...*#.#',
        '#.#.~#~.#.#',
        '#.....#....#',
        '#.#.~#~.#.#',
        '#.#.....#.#',
        '#.#.###.#.#',
        '#....#....#',
        '#.##.#.##.#',
        '#.........#',
        '###########'
      ],
      guards: [
        { path: [[1.4, 3.5], [4.5, 3.5]], speed: 1.65 },
        { path: [[9.5, 1.4], [9.5, 13.3]], speed: 1.85 },
        { path: [[1.4, 13.4], [9.4, 13.4]], speed: 1.8 },
        { path: [[1.5, 5.4], [1.5, 11.5]], speed: 1.55 }
      ],
      extra: { path: [[3.4, 5.5], [7.4, 5.5]], speed: 1.6 }
    }
  ];

  var NORMAL = {
    range: 4.5, half: 0.30, speed: 1, fill: 0.95, decay: 0.85,
    shadowRange: 0.42, pause: 1.35
  };
  var EXPERT = {
    range: 5.6, half: 0.34, speed: 1.28, fill: 1.3, decay: 0.62,
    shadowRange: 0.5, pause: 0.9
  };

  /* ----------------------------------------------------------------- state */
  var diff = 'normal';
  var screen = 'menu';            /* menu | play | caught | clear | win | pause */
  var level = 0;
  var walls = [], shadows = [], sigils = [], exitT = null, startT = null;
  var guards = [];
  var hero = { x: 1.5, y: 1.5, r: 0.27, dx: 0, dy: 1, moving: 0, step: 0, hidden: false };
  var input = { x: 0, y: 0 }, keys = {}, stick = null, pointerId = null;
  var score = 0, sigilCount = 0, detect = 0, seenBy = 0, floorTime = 0,
      runTime = 0, caughtCount = 0, banner = 0, flash = 0, shake = 0;
  var caughtTimer = 0, clearTimer = 0, particles = [], time = 0;

  function rule() { return diff === 'expert' ? EXPERT : NORMAL; }

  function parseLevel(i) {
    var L = LEVELS[i];
    walls = []; shadows = []; sigils = [];
    exitT = null; startT = null;
    for (var y = 0; y < ROWS; y++) {
      var row = L.map[y] || '';
      if (row.length !== COLS) console.warn('Gloam: bad row', i, y, row.length);
      walls[y] = []; shadows[y] = [];
      for (var x = 0; x < COLS; x++) {
        var ch = row.charAt(x);
        walls[y][x] = (ch === '#') ? 1 : 0;
        shadows[y][x] = (ch === '~') ? 1 : 0;
        if (ch === '*') sigils.push({ x: x + 0.5, y: y + 0.5, got: false, ph: Math.random() * 6.28 });
        if (ch === 'E') exitT = { x: x + 0.5, y: y + 0.5 };
        if (ch === 'P') startT = { x: x + 0.5, y: y + 0.5 };
      }
    }
    if (!startT) startT = { x: 1.5, y: 1.5 };
    if (!exitT) exitT = { x: COLS - 2.5, y: ROWS - 2.5 };
    sigilCount = 0;
    placeHero();
    guards = [];
    var list = L.guards.slice();
    if (diff === 'expert') list.push(L.extra);
    for (var k = 0; k < list.length; k++) {
      var def = list[k], p = def.path;
      guards.push({
        path: p, seg: 0, dir: 1, x: p[0][0], y: p[0][1],
        angle: Math.atan2(p[1][1] - p[0][1], p[1][0] - p[0][0]),
        wait: 0, sweep: 0, speed: def.speed, seeing: 0, alert: 0, ph: k * 1.7
      });
    }
    detect = 0;
    floorTime = 0;
    particles = [];
  }

  function placeHero() {
    hero.x = startT.x; hero.y = startT.y;
    hero.dx = 0; hero.dy = 1; hero.moving = 0; hero.step = 0;
  }

  function startRun(which) {
    if (which === 'expert' || which === 'normal') diff = which;
    screen = 'play';
    level = 0; score = 0; caughtCount = 0; runTime = 0; banner = 0;
    if (ov) ov.classList.add('hide');
    parseLevel(0);
    tickHud();
    sound('start');
  }

  function restartFloor() {
    var keepScore = score;
    parseLevel(level);
    score = keepScore;
    detect = 0;
    screen = 'play';
  }

  function restartRun() {
    startRun(null);
  }

  function tickHud() {
    if (scoreEl) scoreEl.textContent = String(Math.round(score));
    if (floorEl) floorEl.textContent = Math.min(level + 1, LEVELS.length) + ' / ' + LEVELS.length;
    if (relicEl) relicEl.textContent = sigilCount + ' / ' + SIGILS;
  }

  /* ----------------------------------------------------------------- audio */
  function muted() {
    try { return localStorage.getItem('mdn:mute') === '1'; } catch (e) { return false; }
  }

  function sound(name) {
    if (muted()) return;
    if (name === 'start') { K.tone(220, 0.22, { type: 'triangle', to: 440, vol: 0.22 }); K.tone(330, 0.3, { vol: 0.14 }); }
    else if (name === 'step') { K.noise(0.035, { vol: 0.07, freq: 900, q: 0.7 }); }
    else if (name === 'sigil') { K.tone(740, 0.1, { type: 'triangle', vol: 0.28 }); K.tone(1110, 0.22, { type: 'triangle', vol: 0.2 }); }
    else if (name === 'open') { K.tone(330, 0.12, { type: 'triangle', to: 660, vol: 0.24 }); K.tone(880, 0.26, { vol: 0.15 }); }
    else if (name === 'clear') { K.tone(440, 0.12, { vol: 0.24 }); K.tone(660, 0.12, { vol: 0.2 }); K.tone(880, 0.3, { vol: 0.18 }); }
    else if (name === 'caught') { K.tone(180, 0.5, { type: 'sawtooth', to: 60, vol: 0.32 }); K.noise(0.3, { vol: 0.28, freq: 420, q: 0.6 }); }
    else if (name === 'win') { [523, 659, 784, 1046].forEach(function (f, i) { K.tone(f, 0.3, { vol: 0.22, at: null }); }); }
    else if (name === 'near') { K.tone(1200, 0.05, { vol: 0.09 }); }
    else if (name === 'door') { K.tone(190, 0.18, { type: 'square', vol: 0.16 }); }
  }

  /* ---------------------------------------------------------------- physics */
  function solid(tx, ty) {
    if (tx < 0 || ty < 0 || tx >= COLS || ty >= ROWS) return true;
    return !!walls[ty][tx];
  }

  function shadowAt(px, py) {
    var tx = Math.floor(px), ty = Math.floor(py);
    if (tx < 0 || ty < 0 || tx >= COLS || ty >= ROWS) return false;
    return !!shadows[ty][tx];
  }

  function hitsWall(px, py, r) {
    var x0 = Math.floor(px - r), x1 = Math.floor(px + r);
    var y0 = Math.floor(py - r), y1 = Math.floor(py + r);
    for (var ty = y0; ty <= y1; ty++) {
      for (var tx = x0; tx <= x1; tx++) {
        if (!solid(tx, ty)) continue;
        var nx = Math.max(tx, Math.min(px, tx + 1));
        var ny = Math.max(ty, Math.min(py, ty + 1));
        if ((px - nx) * (px - nx) + (py - ny) * (py - ny) < r * r) return true;
      }
    }
    return false;
  }

  function moveHero(dt) {
    var vx = input.x, vy = input.y;
    var len = Math.sqrt(vx * vx + vy * vy);
    if (len > 1) { vx /= len; vy /= len; len = 1; }
    var speed = 3.5;
    hero.moving = len > 0.12 ? len : 0;
    if (len > 0.12) {
      hero.dx = vx / len; hero.dy = vy / len;
      var mx = vx * speed * dt, my = vy * speed * dt;
      if (!hitsWall(hero.x + mx, hero.y, hero.r)) hero.x += mx;
      if (!hitsWall(hero.x, hero.y + my, hero.r)) hero.y += my;
      hero.step += len * speed * dt;
      if (hero.step > 1.1) { hero.step = 0; sound('step'); }
    }
    hero.hidden = shadowAt(hero.x, hero.y);

    var tx = Math.floor(hero.x), ty = Math.floor(hero.y);
    if (tx >= 0 && ty >= 0 && tx < COLS && ty < ROWS && shadows[ty][tx]) {
      /* nothing: standing in a shadow is the whole trick */
    }
  }

  function los(ax, ay, bx, by, maxD) {
    var dx = bx - ax, dy = by - ay;
    var d = Math.sqrt(dx * dx + dy * dy);
    if (d > maxD) return false;
    var steps = Math.ceil(d / 0.1);
    for (var i = 1; i < steps; i++) {
      var t = i / steps;
      if (solid(Math.floor(ax + dx * t), Math.floor(ay + dy * t))) return false;
    }
    return true;
  }

  function guardVision(gd) {
    var R = rule().range;
    var pdx = hero.x - gd.x, pdy = hero.y - gd.y;
    var d = Math.sqrt(pdx * pdx + pdy * pdy);
    if (hero.hidden) R *= rule().shadowRange;
    if (d > R || d < 0.001) return 0;
    var ang = Math.atan2(pdy, pdx);
    var diffA = Math.abs(((ang - gd.angle + Math.PI * 3) % (Math.PI * 2)) - Math.PI);
    if (diffA > rule().half) return 0;
    if (!los(gd.x, gd.y, hero.x, hero.y, R)) return 0;
    return 1 - 0.55 * (d / R);
  }

  function updateGuards(dt) {
    var r = rule();
    for (var i = 0; i < guards.length; i++) {
      var gd = guards[i];
      if (gd.frozen) {
        gd.seeing = guardVision(gd);
        gd.alert += ((gd.seeing > 0 ? 1 : 0) - gd.alert) * Math.min(1, dt * 8);
        continue;
      }
      var target = gd.path[gd.seg];
      if (gd.wait > 0) {
        gd.wait -= dt;
        gd.sweep += dt;
        gd.angle += Math.sin(gd.sweep * 2.1 + gd.ph) * dt * 0.55;
      } else {
        var dx = target[0] - gd.x, dy = target[1] - gd.y;
        var d = Math.sqrt(dx * dx + dy * dy);
        var want = Math.atan2(dy, dx);
        gd.angle = turn(gd.angle, want, dt * 3.4);
        var sp = gd.speed * r.speed;
        if (d <= sp * dt + 0.01) {
          gd.x = target[0]; gd.y = target[1];
          gd.wait = r.pause * (0.7 + 0.6 * ((gd.ph * 7) % 1));
          if (gd.wait > 0) gd.sweep = 0;
          /* ping-pong along the waypoint list */
          var next = gd.seg + gd.dir;
          if (next < 0 || next >= gd.path.length) { gd.dir *= -1; next = gd.seg + gd.dir; }
          gd.seg = next;
        } else {
          gd.x += Math.cos(gd.angle) * sp * dt;
          gd.y += Math.sin(gd.angle) * sp * dt;
        }
      }
      gd.seeing = guardVision(gd);
      gd.alert += ((gd.seeing > 0 ? 1 : 0) - gd.alert) * Math.min(1, dt * 8);
    }
  }

  function turn(a, b, max) {
    var d = ((b - a + Math.PI * 3) % (Math.PI * 2)) - Math.PI;
    if (Math.abs(d) <= max) return b;
    return a + Math.sign(d) * max;
  }

  function updateDetection(dt) {
    var best = 0;
    for (var i = 0; i < guards.length; i++) best = Math.max(best, guards[i].seeing);
    seenBy = best;
    if (best > 0) {
      detect += rule().fill * best * dt;
      if (detect > 0.62 && Math.floor(detect * 6) !== Math.floor((detect - rule().fill * best * dt) * 6)) sound('near');
    } else {
      detect -= rule().decay * dt;
    }
    detect = Math.max(0, Math.min(1.02, detect));
    if (detect >= 1) busted();
  }

  function busted() {
    if (screen !== 'play') return;
    screen = 'caught';
    caughtTimer = 1.25;
    caughtCount++;
    shake = 1;
    flash = 1;
    score = Math.max(0, score - 250);
    sound('caught');
    K.haptic && K.haptic(60);
    if (ov) ov.classList.add('hide');
  }

  function collect() {
    for (var i = 0; i < sigils.length; i++) {
      var s = sigils[i];
      if (s.got) continue;
      if (Math.abs(s.x - hero.x) < 0.62 && Math.abs(s.y - hero.y) < 0.62) {
        s.got = true; sigilCount++; score += 250;
        sound('sigil');
        for (var p = 0; p < 18; p++) {
          particles.push({ x: s.x, y: s.y, vx: (Math.random() - 0.5) * 4, vy: (Math.random() - 0.5) * 4, life: 1, c: '#38e8ff' });
        }
        if (sigilCount >= SIGILS) sound('open');
        tickHud();
      }
    }
    return sigilCount >= SIGILS;
  }

  function updateParticles(dt) {
    for (var i = particles.length - 1; i >= 0; i--) {
      var p = particles[i];
      p.x += p.vx * dt; p.y += p.vy * dt;
      p.vx *= 0.94; p.vy *= 0.94;
      p.life -= dt * 1.4;
      if (p.life <= 0) particles.splice(i, 1);
    }
  }

  function tick(dt) {
    time += dt;
    if (shake > 0) shake = Math.max(0, shake - dt * 3.2);
    if (flash > 0) flash = Math.max(0, flash - dt * 2.2);
    if (screen === 'menu' || screen === 'win' || screen === 'pause') {
      updateParticles(dt);
      return;
    }
    updateParticles(dt);
    if (screen === 'caught') {
      caughtTimer -= dt;
      updateGuards(dt * 0.35);
      if (caughtTimer <= 0) {
        restartFloor();
      }
      return;
    }
    if (screen === 'clear') {
      clearTimer -= dt;
      updateGuards(dt * 0.3);
      if (clearTimer <= 0) nextFloor();
      return;
    }
    if (banner > 0) banner -= dt;
    floorTime += dt;
    runTime += dt;
    moveHero(dt);
    updateGuards(dt);
    updateDetection(dt);
    if (screen !== 'play') return;
    var open = collect();
    if (open && Math.abs(exitT.x - hero.x) < 0.6 && Math.abs(exitT.y - hero.y) < 0.6) cleared();
  }

  function cleared() {
    screen = 'clear';
    clearTimer = 1.1;
    score += 700 + Math.max(0, 360 - Math.round(floorTime * 12));
    sound('clear');
  }

  function nextFloor() {
    level++;
    if (level >= LEVELS.length) { winRun(); return; }
    parseLevel(level);
    screen = 'play';
    banner = 1.6;
    tickHud();
  }

  function winRun() {
    screen = 'win';
    banner = 0;
    var clean = caughtCount === 0;
    var bonus = clean ? 1500 : Math.max(0, 600 - caughtCount * 150);
    score += bonus;
    if (score > best) {
      best = Math.round(score);
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
    }
    if (ov) ov.classList.remove('hide');
    if (ovTitle) ovTitle.textContent = clean ? 'Ghost' : 'House cleared';
    if (ovScore) ovScore.textContent = String(Math.round(score));
    if (ovNote) {
      var secs = Math.round(runTime);
      ovNote.textContent = (clean ? 'never spotted' : caughtCount + ' time' + (caughtCount === 1 ? '' : 's') + ' spotted') +
        ' · ' + Math.floor(secs / 60) + ':' + ('0' + (secs % 60)).slice(-2) + ' · best ' + best;
    }
    sound('win');
    tickHud();
  }

  /* ------------------------------------------------------------------ draw */
  function roundRect(c, x0, y0, w, h, r) {
    c.beginPath();
    c.moveTo(x0 + r, y0);
    c.arcTo(x0 + w, y0, x0 + w, y0 + h, r);
    c.arcTo(x0 + w, y0 + h, x0, y0 + h, r);
    c.arcTo(x0, y0 + h, x0, y0, r);
    c.arcTo(x0, y0, x0 + w, y0, r);
    c.closePath();
  }

  function draw() {
    var sx = shake > 0 ? (Math.random() - 0.5) * 10 * shake : 0;
    var sy = shake > 0 ? (Math.random() - 0.5) * 10 * shake : 0;
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.fillStyle = '#070b14';
    g.fillRect(0, 0, W, H);
    g.save();
    g.translate(sx, sy);

    if (screen === 'menu') { drawMenu(); g.restore(); return; }

    drawBoard();
    drawExit();
    drawSigils();
    drawGuards();
    drawHero();
    drawParticles();
    drawVignette();

    g.restore();
    drawHud();
    if (banner > 0) drawBanner();
    if (screen === 'caught') drawCaught();
    if (screen === 'clear') drawClear();
    if (screen === 'pause') drawPause();
    if (stick) drawStick();
    if (flash > 0) {
      g.fillStyle = 'rgba(255,80,90,' + (flash * 0.28).toFixed(3) + ')';
      g.fillRect(0, 0, W, H);
    }
  }

  function drawBoard() {
    g.fillStyle = '#0a1120';
    g.fillRect(OX, OY, BW, BH);
    for (var y = 0; y < ROWS; y++) {
      for (var x = 0; x < COLS; x++) {
        var px = cx(x), py = cy(y);
        if (walls[y][x]) {
          g.fillStyle = '#050810';
          g.fillRect(px, py, TILE, TILE);
          g.fillStyle = '#1b2a46';
          g.fillRect(px + 1, py + 1, TILE - 2, TILE - 2);
          g.fillStyle = '#26395c';
          g.fillRect(px + 1, py + 1, TILE - 2, TILE - 14);
          g.fillStyle = '#3a5480';
          g.fillRect(px + 1, py + 1, TILE - 2, 4);
          g.fillStyle = 'rgba(0,0,0,0.45)';
          g.fillRect(px + 1, py + TILE - 13, TILE - 2, 12);
        } else {
          g.fillStyle = (x + y) % 2 ? '#0a111d' : '#0b1321';
          g.fillRect(px, py, TILE, TILE);
          g.strokeStyle = 'rgba(80,120,175,0.10)';
          g.lineWidth = 1;
          g.strokeRect(px + 0.5, py + 0.5, TILE - 1, TILE - 1);
          if (shadows[y][x]) {
            g.fillStyle = 'rgba(1,3,7,0.86)';
            g.fillRect(px, py, TILE, TILE);
            g.strokeStyle = 'rgba(56,232,255,0.10)';
            g.setLineDash([5, 7]);
            g.strokeRect(px + 5.5, py + 5.5, TILE - 11, TILE - 11);
            g.setLineDash([]);
            g.fillStyle = 'rgba(56,232,255,0.10)';
            for (var d = 0; d < 5; d++) {
              var dx = px + 8 + ((x * 31 + d * 17 + y * 13) % (TILE - 16));
              var dy = py + 8 + ((y * 29 + d * 11 + x * 7) % (TILE - 16));
              g.fillRect(dx, dy, 3, 3);
            }
          }
        }
      }
    }
    g.strokeStyle = 'rgba(90,150,220,0.35)';
    g.lineWidth = 3;
    g.strokeRect(OX + 1.5, OY + 1.5, BW - 3, BH - 3);
  }

  function drawExit() {
    var open = sigilCount >= SIGILS;
    var px = cx(exitT.x), py = cy(exitT.y);
    var pulse = 0.5 + 0.5 * Math.sin(time * 3);
    g.save();
    g.translate(px, py);
    if (open) {
      g.shadowColor = '#38e8ff';
      g.shadowBlur = 26 + pulse * 14;
    }
    g.fillStyle = open ? 'rgba(56,232,255,0.16)' : 'rgba(255,95,120,0.10)';
    roundRect(g, -26, -30, 52, 60, 8);
    g.fill();
    g.shadowBlur = 0;
    g.strokeStyle = open ? '#7ff0ff' : '#81405a';
    g.lineWidth = 3;
    roundRect(g, -26, -30, 52, 60, 8);
    g.stroke();
    g.fillStyle = open ? 'rgba(127,240,255,0.75)' : 'rgba(129,64,90,0.7)';
    g.fillRect(-13, -16, 26, 44);
    g.fillStyle = open ? '#38e8ff' : '#a2546f';
    g.beginPath();
    g.arc(12, 6, 3, 0, 6.283);
    g.fill();
    g.fillStyle = 'rgba(210,240,255,0.8)';
    g.font = '600 12px ' + FONT;
    g.textAlign = 'center';
    g.fillText(open ? 'OPEN' : SIGILS - sigilCount + ' SEALED', 0, -40);
    g.restore();
  }

  function drawSigils() {
    for (var i = 0; i < sigils.length; i++) {
      var s = sigils[i];
      if (s.got) continue;
      var px = cx(s.x), py = cy(s.y);
      var bob = Math.sin(time * 3 + s.ph) * 4;
      var pulse = 0.6 + 0.4 * Math.sin(time * 4 + s.ph);
      g.save();
      g.translate(px, py + bob);
      var grd = g.createRadialGradient(0, 0, 2, 0, 0, 30);
      grd.addColorStop(0, 'rgba(120,250,255,' + (0.45 * pulse).toFixed(2) + ')');
      grd.addColorStop(1, 'rgba(56,232,255,0)');
      g.fillStyle = grd;
      g.beginPath(); g.arc(0, 0, 30, 0, 6.283); g.fill();
      g.rotate(time * 1.6);
      g.fillStyle = '#a9fbff';
      g.beginPath();
      g.moveTo(0, -14); g.lineTo(9, 0); g.lineTo(0, 14); g.lineTo(-9, 0);
      g.closePath(); g.fill();
      g.strokeStyle = '#38e8ff'; g.lineWidth = 2; g.stroke();
      g.restore();
    }
  }

  function guardCone(gd) {
    var R = rule().range;
    var half = rule().half;
    var steps = 22;
    var pts = [[gd.x, gd.y]];
    for (var i = 0; i <= steps; i++) {
      var a = gd.angle - half + (half * 2) * (i / steps);
      var ca = Math.cos(a), sa = Math.sin(a);
      var d = 0;
      while (d < R) {
        d += 0.12;
        var px = gd.x + ca * d, py = gd.y + sa * d;
        if (solid(Math.floor(px), Math.floor(py))) break;
      }
      pts.push([gd.x + ca * d, gd.y + sa * d]);
    }
    var alert = gd.alert;
    var col = alert > 0.5 ? '255,86,96' : '255,196,110';
    g.beginPath();
    g.moveTo(cx(pts[0][0]), cy(pts[0][1]));
    for (var j = 1; j < pts.length; j++) g.lineTo(cx(pts[j][0]), cy(pts[j][1]));
    g.closePath();
    var grd = g.createRadialGradient(cx(gd.x), cy(gd.y), 6, cx(gd.x), cy(gd.y), R * TILE);
    grd.addColorStop(0, 'rgba(' + col + ',' + (0.28 + alert * 0.14).toFixed(2) + ')');
    grd.addColorStop(0.55, 'rgba(' + col + ',0.16)');
    grd.addColorStop(1, 'rgba(' + col + ',0.01)');
    g.fillStyle = grd;
    g.fill();
    g.strokeStyle = 'rgba(' + col + ',' + (0.24 + alert * 0.3).toFixed(2) + ')';
    g.lineWidth = 1.4;
    g.stroke();
  }

  function drawGuards() {
    for (var i = 0; i < guards.length; i++) {
      var gd = guards[i];
      guardCone(gd);
    }
    for (var k = 0; k < guards.length; k++) {
      var g2 = guards[k];
      var px = cx(g2.x), py = cy(g2.y);
      g.save();
      g.translate(px, py);
      /* lantern */
      var glow = g.createRadialGradient(16, 6, 2, 16, 6, 34);
      glow.addColorStop(0, 'rgba(255,205,130,0.55)');
      glow.addColorStop(1, 'rgba(255,180,90,0)');
      g.fillStyle = glow;
      g.beginPath(); g.arc(16, 6, 34, 0, 6.283); g.fill();
      /* body */
      g.fillStyle = 'rgba(0,0,0,0.45)';
      g.beginPath(); g.ellipse(0, 8, 16, 9, 0, 0, 6.283); g.fill();
      g.fillStyle = '#241a28';
      g.beginPath(); g.arc(0, 0, 14, 0, 6.283); g.fill();
      g.strokeStyle = g2.alert > 0.5 ? '#ff5660' : '#6b4b3a';
      g.lineWidth = 2.4;
      g.beginPath(); g.arc(0, 0, 14, 0, 6.283); g.stroke();
      g.fillStyle = '#ffcf8a';
      g.beginPath(); g.arc(16, 6, 5, 0, 6.283); g.fill();
      g.strokeStyle = 'rgba(255,207,138,0.5)';
      g.lineWidth = 1.5;
      g.beginPath(); g.moveTo(5, 2); g.lineTo(16, 6); g.stroke();
      /* facing tick */
      g.strokeStyle = '#ffb347';
      g.lineWidth = 2;
      g.beginPath();
      g.moveTo(Math.cos(g2.angle) * 9, Math.sin(g2.angle) * 9);
      g.lineTo(Math.cos(g2.angle) * 15, Math.sin(g2.angle) * 15);
      g.stroke();
      if (g2.alert > 0.35) {
        g.fillStyle = 'rgba(255,86,96,' + Math.min(1, g2.alert).toFixed(2) + ')';
        g.font = '800 26px ' + FONT;
        g.textAlign = 'center';
        g.fillText('!', 0, -20);
      }
      g.restore();
    }
  }

  function drawHero() {
    var px = cx(hero.x), py = cy(hero.y);
    g.save();
    g.translate(px, py);
    /* shadow pool */
    g.fillStyle = 'rgba(0,0,0,0.5)';
    g.beginPath(); g.ellipse(0, 8, 15, 8, 0, 0, 6.283); g.fill();
    /* cloak */
    var wob = Math.sin(time * 6) * (hero.moving > 0 ? 2.4 : 0.6);
    g.fillStyle = hero.hidden ? '#1e6f74' : '#2b8f8a';
    g.beginPath();
    g.moveTo(0, -13 + wob * 0.2);
    g.quadraticCurveTo(15, -2, 11 + wob, 11);
    g.quadraticCurveTo(0, 16, -11 + wob, 11);
    g.quadraticCurveTo(-15, -2, 0, -13 + wob * 0.2);
    g.closePath(); g.fill();
    g.strokeStyle = hero.hidden ? 'rgba(120,250,255,0.5)' : 'rgba(190,255,238,0.65)';
    g.lineWidth = 2;
    g.stroke();
    /* hood */
    g.fillStyle = '#0b1220';
    g.beginPath(); g.arc(0, -5, 6.6, 0, 6.283); g.fill();
    g.fillStyle = '#a9fbff';
    g.beginPath(); g.arc(-2.4, -5, 1.5, 0, 6.283); g.fill();
    g.beginPath(); g.arc(2.4, -5, 1.5, 0, 6.283); g.fill();
    if (hero.hidden) {
      g.strokeStyle = 'rgba(120,250,255,0.35)';
      g.lineWidth = 2;
      g.beginPath(); g.arc(0, 0, 20 + Math.sin(time * 4) * 2, 0, 6.283); g.stroke();
    }
    g.restore();
  }

  function drawParticles() {
    for (var i = 0; i < particles.length; i++) {
      var p = particles[i];
      g.globalAlpha = Math.max(0, p.life);
      g.fillStyle = p.c;
      g.fillRect(cx(p.x) - 2.5, cy(p.y) - 2.5, 5, 5);
    }
    g.globalAlpha = 1;
  }

  function drawVignette() {
    var grd = g.createRadialGradient(W / 2, H * 0.5, H * 0.18, W / 2, H * 0.5, H * 0.72);
    grd.addColorStop(0, 'rgba(0,0,0,0)');
    grd.addColorStop(1, 'rgba(0,0,0,0.62)');
    g.fillStyle = grd;
    g.fillRect(0, 0, W, H);
  }

  function drawHud() {
    g.textAlign = 'left';
    g.fillStyle = 'rgba(190,235,255,0.9)';
    g.font = '700 17px ' + FONT;
    var lv = LEVELS[level] || LEVELS[LEVELS.length - 1];
    g.fillText('FLOOR ' + Math.min(level + 1, LEVELS.length) + ' · ' + lv.name.toUpperCase(), OX + 2, OY - 44);
    g.font = '600 13px ' + FONT;
    g.textAlign = 'right';
    g.fillStyle = seenBy > 0 ? '#ff8a92' : 'rgba(140,190,230,0.75)';
    g.fillText((diff === 'expert' ? 'EXPERT' : 'NORMAL') + ' · ' + (seenBy > 0 ? 'SEEN' : 'HIDDEN'),
               OX + BW - 2, OY - 44);
    g.textAlign = 'left';

    /* detection bar */
    var bx = OX, bw = BW, by = OY - 26;
    g.fillStyle = 'rgba(12,22,38,0.95)';
    roundRect(g, bx, by, bw, 11, 5.5); g.fill();
    g.strokeStyle = 'rgba(90,140,190,0.25)';
    g.lineWidth = 1;
    roundRect(g, bx + 0.5, by + 0.5, bw - 1, 10, 5); g.stroke();
    var frac = Math.min(1, detect);
    if (frac > 0) {
      var col = frac > 0.65 ? '#ff5660' : (frac > 0.32 ? '#ffb347' : '#7ef0c0');
      g.fillStyle = col;
      roundRect(g, bx + 2, by + 2, Math.max(4, (bw - 4) * frac), 7, 3.5); g.fill();
      if (frac > 0.65) {
        g.globalAlpha = 0.35 + 0.35 * Math.sin(time * 12);
        g.fillStyle = '#ff5660';
        roundRect(g, bx + 2, by + 2, (bw - 4) * frac, 7, 3.5); g.fill();
        g.globalAlpha = 1;
      }
    }
  }

  function drawBanner() {
    var lv = LEVELS[level];
    if (!lv) return;
    var a = Math.min(1, banner * 1.6);
    g.globalAlpha = a;
    g.textAlign = 'center';
    g.fillStyle = 'rgba(190,240,255,0.95)';
    g.font = '800 34px ' + FONT;
    g.fillText('FLOOR ' + (level + 1), W / 2, H * 0.42);
    g.fillStyle = 'rgba(150,210,240,0.8)';
    g.font = '500 18px ' + FONT;
    g.fillText(lv.name, W / 2, H * 0.42 + 32);
    g.globalAlpha = 1;
  }

  function drawCaught() {
    g.fillStyle = 'rgba(20,2,8,0.55)';
    g.fillRect(0, 0, W, H);
    g.textAlign = 'center';
    g.fillStyle = '#ff5660';
    g.font = '800 54px ' + FONT;
    g.fillText('SPOTTED', W / 2, H * 0.45);
    g.fillStyle = 'rgba(255,190,200,0.85)';
    g.font = '500 19px ' + FONT;
    g.fillText('back to the start of the floor', W / 2, H * 0.45 + 36);
  }

  function drawClear() {
    g.fillStyle = 'rgba(4,14,22,0.45)';
    g.fillRect(0, 0, W, H);
    g.textAlign = 'center';
    g.fillStyle = '#7ef0c0';
    g.font = '800 46px ' + FONT;
    g.fillText('DOOR CLEARED', W / 2, H * 0.45);
    g.fillStyle = 'rgba(190,255,235,0.85)';
    g.font = '500 18px ' + FONT;
    g.fillText('+' + (700 + Math.max(0, 360 - Math.round(floorTime * 12))) + ' points', W / 2, H * 0.45 + 34);
  }

  function drawPause() {
    g.fillStyle = 'rgba(4,8,16,0.7)';
    g.fillRect(0, 0, W, H);
    g.textAlign = 'center';
    g.fillStyle = '#d8f4ff';
    g.font = '800 44px ' + FONT;
    g.fillText('PAUSED', W / 2, H * 0.44);
    g.fillStyle = 'rgba(160,210,240,0.8)';
    g.font = '500 18px ' + FONT;
    g.fillText('P or Esc to keep going · R to restart', W / 2, H * 0.44 + 34);
  }

  function drawMenu() {
    var grd = g.createLinearGradient(0, 0, 0, H);
    grd.addColorStop(0, '#081120');
    grd.addColorStop(1, '#04070e');
    g.fillStyle = grd;
    g.fillRect(0, 0, W, H);
    /* moonlit wall */
    g.fillStyle = 'rgba(30,48,76,0.35)';
    for (var i = 0; i < 9; i++) {
      g.fillRect(0, 250 + i * 96, W, 3);
    }
    g.textAlign = 'center';
    g.shadowColor = '#38e8ff';
    g.shadowBlur = 26;
    g.fillStyle = '#d9fbff';
    g.font = '800 96px ' + FONT;
    g.fillText('GLOAM', W / 2, 300);
    g.shadowBlur = 0;
    g.fillStyle = 'rgba(150,205,235,0.85)';
    g.font = '500 21px ' + FONT;
    g.fillText('three floors · two sigils · no footsteps', W / 2, 344);

    /* little scene strip */
    g.save();
    g.translate(W / 2 - 168, 400);
    g.fillStyle = 'rgba(14,26,44,0.9)';
    roundRect(g, 0, 0, 336, 132, 14); g.fill();
    g.strokeStyle = 'rgba(90,150,220,0.35)'; g.lineWidth = 2;
    roundRect(g, 0, 0, 336, 132, 14); g.stroke();
    /* cone */
    var cg = g.createLinearGradient(96, 66, 300, 66);
    cg.addColorStop(0, 'rgba(255,196,110,0.5)');
    cg.addColorStop(1, 'rgba(255,196,110,0)');
    g.fillStyle = cg;
    g.beginPath(); g.moveTo(96, 66); g.lineTo(300, 18); g.lineTo(300, 114); g.closePath(); g.fill();
    g.fillStyle = '#241a28'; g.beginPath(); g.arc(96, 66, 15, 0, 6.283); g.fill();
    g.fillStyle = '#ffcf8a'; g.beginPath(); g.arc(110, 62, 5, 0, 6.283); g.fill();
    g.fillStyle = '#2b8f8a'; g.beginPath(); g.arc(252, 88, 13, 0, 6.283); g.fill();
    g.fillStyle = '#a9fbff'; g.beginPath();
    g.moveTo(60, 62); g.lineTo(67, 76); g.lineTo(60, 90); g.lineTo(53, 76); g.closePath(); g.fill();
    g.restore();

    /* difficulty */
    var bw = 240, bh = 62, bx = W / 2 - bw - 12, by = 590;
    box(bx, by, bw, bh, diff === 'normal', 'NORMAL', 'patrols · forgiving');
    box(bx + bw + 24, by, bw, bh, diff === 'expert', 'EXPERT', 'faster · longer sight');
    menuBoxes = [
      { x: bx, y: by, w: bw, h: bh, d: 'normal' },
      { x: bx + bw + 24, y: by, w: bw, h: bh, d: 'expert' }
    ];

    g.fillStyle = 'rgba(170,215,240,0.9)';
    g.font = '600 19px ' + FONT;
    g.fillText('WASD / arrows to move · drag on a phone', W / 2, 712);
    g.fillText('Two sigils open the door. Lanterns cannot see into shadow.', W / 2, 742);
    g.fillText('P pauses · R starts over · best score is saved here', W / 2, 772);

    var pulse = 0.6 + 0.4 * Math.sin(time * 3.2);
    g.globalAlpha = pulse;
    g.fillStyle = '#7ef0c0';
    g.font = '800 26px ' + FONT;
    g.fillText('TAP TO BEGIN', W / 2, H - 150);
    g.globalAlpha = 1;
    g.fillStyle = 'rgba(140,190,230,0.6)';
    g.font = '500 15px ' + FONT;
    g.fillText('or press Space', W / 2, H - 118);
    if (best > 0) {
      g.fillStyle = 'rgba(255,214,120,0.85)';
      g.font = '600 16px ' + FONT;
      g.fillText('BEST ' + best, W / 2, H - 76);
    }
  }

  var menuBoxes = [];

  function box(bx, by, bw, bh, on, title, sub) {
    g.fillStyle = on ? 'rgba(56,232,255,0.16)' : 'rgba(16,28,46,0.85)';
    roundRect(g, bx, by, bw, bh, 12); g.fill();
    g.strokeStyle = on ? '#38e8ff' : 'rgba(90,140,190,0.4)';
    g.lineWidth = on ? 2.6 : 1.6;
    roundRect(g, bx, by, bw, bh, 12); g.stroke();
    g.fillStyle = on ? '#d9fbff' : 'rgba(160,205,235,0.85)';
    g.font = '700 22px ' + FONT;
    g.fillText(title, bx + bw / 2, by + 28);
    g.fillStyle = on ? 'rgba(160,240,255,0.8)' : 'rgba(130,175,210,0.65)';
    g.font = '500 13px ' + FONT;
    g.fillText(sub, bx + bw / 2, by + 48);
  }

  function drawStick() {
    g.globalAlpha = 0.5;
    g.strokeStyle = 'rgba(160,235,255,0.65)';
    g.lineWidth = 3;
    g.beginPath(); g.arc(stick.ox, stick.oy, 52, 0, 6.283); g.stroke();
    var tx = stick.ox + stick.dx * 34, ty = stick.oy + stick.dy * 34;
    g.fillStyle = 'rgba(126,240,192,0.55)';
    g.beginPath(); g.arc(tx, ty, 22, 0, 6.283); g.fill();
    g.globalAlpha = 1;
  }

  /* ----------------------------------------------------------------- input */
  function keyVec() {
    var x = 0, y = 0;
    if (keys.ArrowLeft || keys.KeyA) x -= 1;
    if (keys.ArrowRight || keys.KeyD) x += 1;
    if (keys.ArrowUp || keys.KeyW) y -= 1;
    if (keys.ArrowDown || keys.KeyS) y += 1;
    return { x: x, y: y };
  }

  function blendInput() {
    var k = keyVec();
    if (stick && (stick.dx || stick.dy)) {
      input.x = stick.dx; input.y = stick.dy;
    } else {
      input.x = k.x; input.y = k.y;
    }
  }

  window.addEventListener('keydown', function (e) {
    if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space'].indexOf(e.code) >= 0) e.preventDefault();
    keys[e.code] = true;
    if (e.code === 'Space' || e.code === 'Enter') {
      if (screen === 'menu') startRun(null);
    }
    if (e.code === 'KeyP' || e.code === 'Escape') {
      if (screen === 'play') screen = 'pause';
      else if (screen === 'pause') screen = 'play';
    }
    if (e.code === 'KeyR') {
      if (screen !== 'menu') restartRun();
    }
    if (screen === 'menu') {
      if (e.code === 'Digit1') diff = 'normal';
      if (e.code === 'Digit2') diff = 'expert';
    }
    blendInput();
  });
  window.addEventListener('keyup', function (e) {
    keys[e.code] = false;
    blendInput();
  });

  function canvasPoint(e) {
    var r = cv.getBoundingClientRect();
    return { x: (e.clientX - r.left) / r.width * W, y: (e.clientY - r.top) / r.height * H };
  }

  cv.addEventListener('pointerdown', function (e) {
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    var p = canvasPoint(e);
    if (screen === 'menu') {
      for (var i = 0; i < menuBoxes.length; i++) {
        var b = menuBoxes[i];
        if (p.x >= b.x && p.x <= b.x + b.w && p.y >= b.y && p.y <= b.y + b.h) {
          diff = b.d;
          return;
        }
      }
      startRun(null);
      return;
    }
    if (screen === 'win' || screen === 'pause') return;
    pointerId = e.pointerId;
    try { cv.setPointerCapture(e.pointerId); } catch (err) {}
    stick = { ox: p.x, oy: p.y, dx: 0, dy: 0 };
    e.preventDefault();
  }, { passive: false });

  cv.addEventListener('pointermove', function (e) {
    if (stick == null || e.pointerId !== pointerId) return;
    var p = canvasPoint(e);
    var dx = p.x - stick.ox, dy = p.y - stick.oy;
    var d = Math.sqrt(dx * dx + dy * dy);
    var lim = 54;
    if (d > lim) { dx = dx / d * lim; dy = dy / d * lim; d = lim; }
    stick.dx = d > 8 ? dx / lim : 0;
    stick.dy = d > 8 ? dy / lim : 0;
    if (d > 78) { stick.ox += dx * 0.35; stick.oy += dy * 0.35; }
    blendInput();
    e.preventDefault();
  }, { passive: false });

  function endPointer(e) {
    if (pointerId !== null && e.pointerId !== pointerId) return;
    pointerId = null; stick = null;
    input.x = 0; input.y = 0; blendInput();
  }
  cv.addEventListener('pointerup', endPointer);
  cv.addEventListener('pointercancel', endPointer);
  cv.addEventListener('pointerleave', endPointer);

  /* overlay button */
  var ag = document.getElementById('again');
  if (ag) ag.addEventListener('click', function (e) { e.preventDefault(); startRun(null); });

  /* ------------------------------------------------------------------ loop */
  var last = 0;
  function frame(ts) {
    if (!last) last = ts;
    var dt = Math.min(0.05, (ts - last) / 1000);
    last = ts;
    tick(dt);
    draw();
    requestAnimationFrame(frame);
  }

  /* -------------------------------------------------------------- test API */
  var wins = 0;
  window.MDN = {
    state: function () {
      return {
        screen: screen, diff: diff, floor: level,
        floorName: (LEVELS[level] || LEVELS[LEVELS.length - 1]).name,
        sigils: sigilCount, total: SIGILS, score: Math.round(score),
        detect: Math.round(detect * 1000) / 1000, seen: seenBy,
        time: Math.round(floorTime * 100) / 100, runTime: Math.round(runTime * 100) / 100,
        caught: caughtCount, best: best, wins: wins,
        px: Math.round(hero.x * 100) / 100, py: Math.round(hero.y * 100) / 100,
        hidden: hero.hidden, guards: guards.length
      };
    },
    guards: function () {
      return guards.map(function (g2) {
        return { x: Math.round(g2.x * 100) / 100, y: Math.round(g2.y * 100) / 100,
                 angle: Math.round(g2.angle * 1000) / 1000, seeing: g2.seeing };
      });
    },
    start: function (d) { wins = 0; startRun(d || diff); },
    restart: function () { startRun(null); },
    setDiff: function (d) { diff = d; },
    placeGuard: function (i, x, y, a, freeze) {
      var gd = guards[i];
      if (!gd) return null;
      gd.x = x; gd.y = y;
      if (a != null) gd.angle = a;
      if (freeze) { gd.frozen = true; gd.speed = 0; gd.wait = 1e6; }
      return { x: gd.x, y: gd.y, angle: gd.angle };
    },
    warp: function (x, y) { hero.x = x; hero.y = y; },
    sigil: function (i) { var s = sigils[i]; s.got = true; sigilCount++; score += 250; tickHud(); },
    openExit: function () { return sigilCount >= SIGILS; },
    sim: function (sec, ix, iy) {
      input.x = ix || 0; input.y = iy || 0;
      var steps = Math.max(1, Math.round(sec * 60));
      for (var i = 0; i < steps; i++) tick(1 / 60);
      draw();
      return this.state();
    },
    map: function () {
      return { map: LEVELS[level].map, start: startT, exit: exitT,
               sigils: sigils.map(function (s) { return { x: s.x, y: s.y, got: s.got }; }) };
    },
    reach: function () {
      var seen = {}, q = [[Math.floor(startT.x), Math.floor(startT.y)]];
      seen[q[0][0] + ',' + q[0][1]] = 1;
      while (q.length) {
        var c = q.shift();
        for (var d = 0; d < 4; d++) {
          var nx = c[0] + (d === 0 ? 1 : d === 1 ? -1 : 0);
          var ny = c[1] + (d === 2 ? 1 : d === 3 ? -1 : 0);
          if (nx < 0 || ny < 0 || nx >= COLS || ny >= ROWS) continue;
          if (walls[ny][nx] || seen[nx + ',' + ny]) continue;
          seen[nx + ',' + ny] = 1;
          q.push([nx, ny]);
        }
      }
      var bad = [];
      for (var i = 0; i < sigils.length; i++) {
        var key = Math.floor(sigils[i].x) + ',' + Math.floor(sigils[i].y);
        if (!seen[key]) bad.push('sigil' + i);
      }
      if (!seen[Math.floor(exitT.x) + ',' + Math.floor(exitT.y)]) bad.push('exit');
      return { ok: bad.length === 0, bad: bad, reachable: Object.keys(seen).length };
    },
    next: function () { level = Math.min(LEVELS.length - 1, level + 1); parseLevel(level); tickHud(); },
    win: function () { winRun(); }
  };

  parseLevel(0);
  tickHud();
  requestAnimationFrame(frame);
})();
