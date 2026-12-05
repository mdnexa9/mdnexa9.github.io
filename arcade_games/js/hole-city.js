/* Hole City — you are the hole. Three minutes to swallow a city block.
 *
 * Drag anywhere (or use the arrow keys / WASD) and the hole follows. Anything
 * smaller than you falls in: people, trees, cars, kiosks, then the buildings
 * themselves. Every swallow widens the hole and feeds a combo, and the big
 * buildings only open up once you are wide enough to take them.
 *
 * Two endings: eat every last object and you win with the clear time, or run
 * out of clock and the run is scored on points.
 */
(function () {
  'use strict';

  var K = window.Kit;
  var cv = document.getElementById('c'), x = cv.getContext('2d');
  var W = 720, H = 1180;
  cv.width = W; cv.height = H;

  var scoreEl = document.getElementById('score');
  var timeEl = document.getElementById('lives');
  var bestEl = document.getElementById('best');
  var ov = document.getElementById('ov'), ovScore = document.getElementById('ovScore');
  var ovTitle = document.getElementById('ovTitle');
  var ovNote = document.getElementById('ovNote');
  var again = document.getElementById('again');

  var WORLD_W = 2100, WORLD_H = 2700;
  var RUN = 180;

  var hole, items, cam, target, keys, score, best, timeLeft, streak, comboT, phase;
  var lastEat, flashRim, milestone, elapsed, bestTime;

  best = 0;
  try { best = parseInt(localStorage.getItem('mdn:hole:best') || '0', 10) || 0; } catch (e) { best = 0; }
  bestTime = 0;
  try { bestTime = parseFloat(localStorage.getItem('mdn:hole:time') || '0') || 0; } catch (e) { bestTime = 0; }

  function rnd(a, b) { return a + Math.random() * (b - a); }
  function pick(a) { return a[Math.floor(Math.random() * a.length)]; }

  /* ---------------- city generation ---------------- */
  var ROAD = 72, BLOCK = 300;

  function buildCity() {
    items = [];
    var props = ['tree', 'person', 'bench', 'hydrant', 'kiosk'];
    var roofs = ['#3b2f70', '#2d3d72', '#47316e', '#26495e', '#4a2b50', '#2f3f62',
                 '#3d4a63', '#513a63', '#2b4a55', '#5a4230'];

    function addProp(t, px, py) {
      var it = { kind: t, x: px, y: py, w: 0, h: 0, rot: rnd(-0.4, 0.4), value: 6, mass: 60 };
      if (t === 'tree') { it.w = it.h = rnd(28, 42); it.value = 8; it.mass = 260; }
      else if (t === 'person') { it.w = 10; it.h = 18; it.value = 5; it.mass = 30;
        it.color = pick(['#ff8fa3', '#8fd3ff', '#ffd166', '#c8b6ff']); }
      else if (t === 'bench') { it.w = 28; it.h = 11; it.value = 7; it.mass = 110; }
      else if (t === 'hydrant') { it.w = 11; it.h = 13; it.value = 4; it.mass = 50; }
      else { it.w = it.h = 24; it.value = 13; it.mass = 200; }
      it.mov = t === 'person' ? rnd(9, 24) : 0;
      it.dir = rnd(0, 6.28);
      items.push(it);
    }

    function addBuilding(bxp, byp, bw, bh) {
      if (bw < 34 || bh < 34) return;
      var big = Math.max(bw, bh) > 118;
      items.push({
        kind: 'building', x: bxp, y: byp, w: bw, h: bh,
        tall: big ? rnd(60, 110) : rnd(26, 62),
        color: pick(roofs),
        win: pick(['#ffd98a', '#8fe8ff', '#ffb3c7', '#c8b6ff', '#ffe6a8']),
        value: big ? 130 : 46,
        mass: bw * bh
      });
    }

    for (var by = 0; by < WORLD_H; by += BLOCK) {
      for (var bx = 0; bx < WORLD_W; bx += BLOCK) {
        var m = ROAD / 2 + 12;
        var x0 = bx + m, y0 = by + m;
        var inner = BLOCK - 2 * m;

        if (Math.random() < 0.32) {
          /* a single tower with a wide yard */
          var w1 = inner * rnd(0.62, 0.82), h1 = inner * rnd(0.6, 0.8);
          addBuilding(x0 + rnd(0, inner - w1), y0 + rnd(0, inner - h1), w1, h1);
        } else {
          /* four lots, two or three of them built up */
          var q = inner / 2 - 5;
          var lots = [[0, 0], [1, 0], [0, 1], [1, 1]];
          for (var q2 = lots.length - 1; q2 > 0; q2--) {
            var j2 = Math.floor(Math.random() * (q2 + 1)), tmp = lots[q2];
            lots[q2] = lots[j2]; lots[j2] = tmp;
          }
          var n = Math.random() < 0.35 ? 2 : 3;
          for (var q3 = 0; q3 < n; q3++) {
            var gw = q * rnd(0.78, 0.96), gh = q * rnd(0.78, 0.96);
            addBuilding(x0 + lots[q3][0] * (q + 10) + rnd(0, q - gw + 8),
                        y0 + lots[q3][1] * (q + 10) + rnd(0, q - gh + 8), gw, gh);
          }
        }

        /* street furniture along the block edge */
        var pn = 3 + Math.floor(Math.random() * 4);
        for (var p = 0; p < pn; p++) {
          var edge = Math.floor(Math.random() * 4);
          var t = pick(props);
          var ex, ey;
          if (edge === 0) { ex = x0 + rnd(0, inner); ey = y0 - 8; }
          else if (edge === 1) { ex = x0 + inner + 8; ey = y0 + rnd(0, inner); }
          else if (edge === 2) { ex = x0 + rnd(0, inner); ey = y0 + inner + 8; }
          else { ex = x0 - 8; ey = y0 + rnd(0, inner); }
          addProp(t, ex, ey);
        }

        /* parked cars */
        if (Math.random() < 0.75) {
          items.push({ kind: 'car', x: x0 + rnd(0, inner), y: y0 - 26, w: 32, h: 56, rot: 0,
            value: 26, mass: 960, color: pick(['#ff5f7a', '#38e8ff', '#ffd166', '#8ef0c0', '#b48cff']) });
        }
        if (Math.random() < 0.5) {
          items.push({ kind: 'car', x: x0 - 26, y: y0 + rnd(0, inner), w: 32, h: 56, rot: Math.PI / 2,
            value: 26, mass: 960, color: pick(['#ff5f7a', '#38e8ff', '#ffd166', '#8ef0c0', '#b48cff']) });
        }
      }
    }

    /* a few cars driving the main roads, for life */
    for (var c = 0; c < 10; c++) {
      var hor = Math.random() < 0.5;
      items.push({
        kind: 'car', x: hor ? rnd(0, WORLD_W) : ROAD * (1 + Math.floor(rnd(0, 6))),
        y: hor ? ROAD * (1 + Math.floor(rnd(0, 8))) : rnd(0, WORLD_H),
        w: 32, h: 56, rot: hor ? Math.PI / 2 : 0,
        value: 28, mass: 960, drive: hor ? rnd(80, 170) * (Math.random() < 0.5 ? -1 : 1) : 0,
        driveY: hor ? 0 : rnd(80, 170) * (Math.random() < 0.5 ? -1 : 1),
        color: pick(['#ff5f7a', '#38e8ff', '#ffd166', '#8ef0c0'])
      });
    }
  }

  function reset() {
    buildCity();
    hole = { x: WORLD_W / 2, y: WORLD_H / 2, r: 34, vx: 0, vy: 0 };
    cam = { x: hole.x - W / 2, y: hole.y - H / 2 };
    target = { x: hole.x, y: hole.y };
    keys = {};
    score = 0; timeLeft = RUN; streak = 0; comboT = 0; lastEat = 0;
    elapsed = 0;
    flashRim = 0; milestone = 0; phase = 'run';
    ov.classList.add('hide');
    if (ovTitle) ovTitle.textContent = 'Time up';
    K.reset();
    hud();
  }

  function hud() {
    scoreEl.textContent = String(score);
    timeEl.textContent = String(Math.max(0, Math.ceil(timeLeft)));
    bestEl.textContent = String(best);
  }

  /* ---------------- swallowing ---------------- */
  function swallow(it) {
    var mult = 1 + Math.min(4, Math.floor(streak / 4));
    var gain = Math.round(it.value * mult);
    score += gain;
    streak += 1; comboT = 2.0;
    var area = Math.max(120, (it.w * it.h) || 120);
    var grow = it.kind === 'building' ? 0.11 : 0.30;
    hole.r = Math.min(220, Math.sqrt(hole.r * hole.r + area * grow));
    it.falling = 0;
    it.eaten = true;
    it.gain = gain;

    K.fx('eat');
    if (gain >= 60) K.shake(8); else if (gain >= 20) K.shake(3);
    K.haptic(gain >= 60 ? 18 : 6);
    K.burst(it.x, it.y, gain >= 60 ? 16 : 8, {
      color: it.kind === 'building' ? '#ffd166' : '#8ef0c0', speed: 5, life: 0.5
    });
    if (mult > 1) K.pop(it.x, it.y - 20, '+' + gain + ' x' + mult, '#ffd166', 22);
    else K.pop(it.x, it.y - 20, '+' + gain, '#ffffff', 20);
    hud();
  }

  function canEat(it) {
    var size = Math.max(it.w, it.h) || 14;
    return hole.r * 2 > size * 1.12;
  }

  /* ---------------- update ---------------- */
  function step(dt) {
    if (phase !== 'run') return;

    timeLeft -= dt;
    elapsed += dt;
    if (timeLeft <= 0) { timeLeft = 0; finish(); return; }
    if (comboT > 0) { comboT -= dt; if (comboT <= 0) streak = 0; }
    if (flashRim > 0) flashRim = Math.max(0, flashRim - dt);

    /* steering */
    var ax = 0, ay = 0;
    if (target) {
      ax = (target.x - hole.x) * 11;
      ay = (target.y - hole.y) * 11;
    }
    if (keys.left) ax -= 1500;
    if (keys.right) ax += 1500;
    if (keys.up) ay -= 1500;
    if (keys.down) ay += 1500;
    hole.vx += ax * dt;
    hole.vy += ay * dt;
    var damp = Math.exp(-7 * dt);
    hole.vx *= damp; hole.vy *= damp;
    var sp = Math.hypot(hole.vx, hole.vy), max = 560;
    if (sp > max) { hole.vx = hole.vx / sp * max; hole.vy = hole.vy / sp * max; }
    hole.x += hole.vx * dt;
    hole.y += hole.vy * dt;
    hole.x = Math.max(hole.r * 0.4, Math.min(WORLD_W - hole.r * 0.4, hole.x));
    hole.y = Math.max(hole.r * 0.4, Math.min(WORLD_H - hole.r * 0.4, hole.y));

    /* camera */
    var cx = Math.max(0, Math.min(WORLD_W - W, hole.x - W / 2));
    var cy = Math.max(0, Math.min(WORLD_H - H, hole.y - H / 2));
    var cf = 1 - Math.exp(-6 * dt);
    cam.x += (cx - cam.x) * cf;
    cam.y += (cy - cam.y) * cf;

    /* items */
    for (var i = 0; i < items.length; i++) {
      var it = items[i];
      if (it.eaten) {
        it.falling += dt * 2.6;
        if (it.falling >= 1) it.dead = true;
        continue;
      }

      if (it.drive || it.driveY) {
        if (it.drive) { it.x += it.drive * dt; it.rot = it.drive > 0 ? Math.PI / 2 : -Math.PI / 2; if (it.x > WORLD_W) it.x = 0; if (it.x < 0) it.x = WORLD_W; }
        if (it.driveY) { it.y += it.driveY * dt; it.rot = it.driveY > 0 ? 0 : Math.PI; if (it.y > WORLD_H) it.y = 0; if (it.y < 0) it.y = WORLD_H; }
      }
      if (it.mov) {
        it.dir += (Math.random() - 0.5) * dt * 3;
        var nx = it.x + Math.cos(it.dir) * it.mov * dt;
        var ny = it.y + Math.sin(it.dir) * it.mov * dt;
        if (nx > 20 && nx < WORLD_W - 20) it.x = nx;
        if (ny > 20 && ny < WORLD_H - 20) it.y = ny;
      }

      var dx = hole.x - it.x, dy = hole.y - it.y;
      var d = Math.hypot(dx, dy);
      var size = Math.max(it.w, it.h) || 14;

      /* pull toward the rim */
      if (d < hole.r * 1.9) {
        var pull = (1 - d / (hole.r * 1.9)) * 90 * (it.kind === 'building' ? 0.15 : 1);
        it.x += (dx / (d || 1)) * pull * dt;
        it.y += (dy / (d || 1)) * pull * dt;
      }

      if (canEat(it) && d < hole.r * 0.94) swallow(it);
    }
    items = items.filter(function (it) { return !it.dead; });

    /* the whole city is gone: that is a win, and the clock is the score */
    if (!items.some(function (it) { return !it.eaten; })) { win(); return; }

    /* milestone glow */
    var tiers = [50, 80, 120, 170, 220];
    if (milestone < tiers.length && hole.r > tiers[milestone]) {
      milestone += 1;
      flashRim = 1;
      K.fx('perfect');
      K.pop(hole.x, hole.y - 60, 'WIDER', '#38e8ff', 30);
    }

    hud();
  }

  function win() {
    phase = 'over';
    var record = !bestTime || elapsed < bestTime;
    if (record) {
      bestTime = elapsed;
      try { localStorage.setItem('mdn:hole:time', elapsed.toFixed(2)); } catch (e) {}
    }
    if (score > best) {
      best = score;
      try { localStorage.setItem('mdn:hole:best', String(best)); } catch (e) {}
    }
    hud();
    K.fx('perfect'); K.fx('point');
    K.shake(10);
    K.burst(hole.x, hole.y, 40, { color: '#ffd166', speed: 10, life: 1.1, gravity: 4 });
    if (ovTitle) ovTitle.textContent = 'City devoured';
    if (ovScore) ovScore.textContent = elapsed.toFixed(1) + 's';
    if (ovNote) {
      ovNote.textContent = record
        ? 'new fastest clear — every street, every tower'
        : 'fastest clear ' + bestTime.toFixed(1) + 's — beat it';
    }
    ov.classList.remove('hide');
  }

  function finish() {
    phase = 'over';
    if (score > best) {
      best = score;
      try { localStorage.setItem('mdn:hole:best', String(best)); } catch (e) {}
    }
    hud();
    ovTitle.textContent = 'Time up';
    if (ovNote) ovNote.textContent = 'points — the clock beat you to the last tower';
    ovScore.textContent = String(score);
    ov.classList.remove('hide');
  }

  /* ---------------- drawing ---------------- */
  function shade(hex, f) {
    var n = parseInt(hex.slice(1), 16);
    var r = Math.round(((n >> 16) & 255) * f), g = Math.round(((n >> 8) & 255) * f), b = Math.round((n & 255) * f);
    return 'rgb(' + r + ',' + g + ',' + b + ')';
  }

  function drawGround() {
    x.fillStyle = '#100e1c';
    x.fillRect(0, 0, W, H);

    var ox = -cam.x, oy = -cam.y;

    /* blocks (pavement) */
    x.fillStyle = '#171428';
    for (var by = 0; by < WORLD_H; by += BLOCK) {
      for (var bx = 0; bx < WORLD_W; bx += BLOCK) {
        var sx = bx + ox, sy = by + oy;
        if (sx > W || sy > H || sx + BLOCK < 0 || sy + BLOCK < 0) continue;
        x.fillStyle = '#191631';
        x.fillRect(sx + ROAD / 2, sy + ROAD / 2, BLOCK - ROAD, BLOCK - ROAD);
        x.strokeStyle = 'rgba(120,100,200,.10)';
        x.lineWidth = 1;
        x.strokeRect(sx + ROAD / 2 + 6, sy + ROAD / 2 + 6, BLOCK - ROAD - 12, BLOCK - ROAD - 12);
      }
    }

    /* roads */
    for (var rx = 0; rx < WORLD_W; rx += BLOCK) {
      var sxp = rx + ox;
      if (sxp < -ROAD || sxp > W) continue;
      x.fillStyle = '#0c0a18';
      x.fillRect(sxp - ROAD / 2, 0, ROAD, H);
      x.fillStyle = 'rgba(255,209,102,.28)';
      for (var yy = (oy % 60 + 60) % 60 - 60; yy < H; yy += 60) x.fillRect(sxp - 1, yy, 2, 24);
    }
    for (var ry = 0; ry < WORLD_H; ry += BLOCK) {
      var syp = ry + oy;
      if (syp < -ROAD || syp > H) continue;
      x.fillStyle = '#0c0a18';
      x.fillRect(0, syp - ROAD / 2, W, ROAD);
      x.fillStyle = 'rgba(255,209,102,.28)';
      for (var xx = (ox % 60 + 60) % 60 - 60; xx < W; xx += 60) x.fillRect(xx, syp - 1, 24, 2);
    }
  }

  function drawHole() {
    var sx = hole.x - cam.x, sy = hole.y - cam.y, r = hole.r;

    /* the earth thrown up around the rim */
    x.save();
    x.fillStyle = '#2b2138';
    x.beginPath(); x.ellipse(sx, sy + r * 0.06, r * 1.1, r * 0.99, 0, 0, 6.2832); x.fill();
    x.fillStyle = '#3a2c4e';
    x.beginPath(); x.ellipse(sx, sy + r * 0.02, r * 1.04, r * 0.94, 0, 0, 6.2832); x.fill();

    /* the shaft: near wall lit, far side black */
    var v = x.createRadialGradient(sx, sy - r * 0.35, r * 0.1, sx, sy, r);
    v.addColorStop(0, '#05030a');
    v.addColorStop(0.55, '#070510');
    v.addColorStop(0.88, '#120c22');
    v.addColorStop(1, '#1c1330');
    x.fillStyle = v;
    x.beginPath(); x.ellipse(sx, sy, r * 0.94, r * 0.86, 0, 0, 6.2832); x.fill();

    /* depth: a second offset ellipse swallows the far edge */
    var d = x.createRadialGradient(sx, sy + r * 0.2, r * 0.2, sx, sy + r * 0.12, r * 0.8);
    d.addColorStop(0, '#000000');
    d.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = d;
    x.beginPath(); x.ellipse(sx, sy - r * 0.06, r * 0.8, r * 0.68, 0, 0, 6.2832); x.fill();

    /* thin lit lip */
    x.strokeStyle = 'rgba(198,178,255,' + (0.34 + 0.5 * flashRim) + ')';
    x.lineWidth = 2.5 + 3 * flashRim;
    x.beginPath(); x.ellipse(sx, sy, r * 0.97, r * 0.89, 0, 0, 6.2832); x.stroke();
    x.restore();
  }

  function drawBuilding(it) {
    var sx = it.x - cam.x, sy = it.y - cam.y;
    if (sx > W + 220 || sy > H + 300 || sx + it.w < -220 || sy + it.h < -80) return;
    var e = it.eaten ? it.falling : 0;
    var sc = 1 - e;
    var ox = (hole.x - it.x) * e * 0.8, oy = (hole.y - it.y) * e * 0.8;

    /* a building standing over the hole must not hide it */
    var nx = Math.max(it.x, Math.min(hole.x, it.x + it.w));
    var ny = Math.max(it.y, Math.min(hole.y, it.y + it.h));
    var over = Math.hypot(hole.x - nx, hole.y - ny) < hole.r * 1.02;
    var alpha = (1 - Math.max(0, e - 0.6) / 0.4) * (over ? 0.3 : 1);

    x.save();
    x.translate(sx + ox, sy + oy);
    x.scale(sc, sc);
    x.globalAlpha = alpha;

    var wall = it.tall;

    /* cast shadow */
    x.fillStyle = 'rgba(0,0,0,.34)';
    x.fillRect(it.w * 0.18, it.h * 0.16, it.w, it.h);

    /* the facade */
    var wg = x.createLinearGradient(0, it.h, 0, it.h + wall);
    wg.addColorStop(0, shade(it.color, 0.72));
    wg.addColorStop(1, shade(it.color, 0.32));
    x.fillStyle = wg;
    x.fillRect(0, it.h - 1, it.w, wall);
    x.fillStyle = 'rgba(0,0,0,.35)';
    x.fillRect(0, it.h + wall - 3, it.w, 3);

    /* lit windows in the facade */
    if (wall > 18) {
      var rows = Math.max(1, Math.floor((wall - 10) / 16));
      var cols = Math.max(1, Math.floor((it.w - 8) / 18));
      var ww = Math.min(9, (it.w - 8) / cols - 6);
      for (var r = 0; r < rows; r++) {
        for (var c = 0; c < cols; c++) {
          x.globalAlpha = alpha * 0.8;
          x.fillStyle = ((r * 5 + c * 3 + Math.round(it.w)) % 4 === 0) ? '#1a1730' : it.win;
          x.fillRect(8 + c * ((it.w - 8) / cols), it.h + 6 + r * 16, ww, 8);
        }
      }
      x.globalAlpha = alpha;
    }

    /* roof */
    x.fillStyle = it.color;
    x.fillRect(0, 0, it.w, it.h);
    var rg = x.createLinearGradient(0, 0, it.w, it.h);
    rg.addColorStop(0, 'rgba(255,255,255,.12)');
    rg.addColorStop(1, 'rgba(0,0,0,.22)');
    x.fillStyle = rg;
    x.fillRect(0, 0, it.w, it.h);
    x.strokeStyle = shade(it.color, 1.7);
    x.lineWidth = 1.5;
    x.strokeRect(0.75, 0.75, it.w - 1.5, it.h - 1.5);

    /* roof clutter: AC units and a parapet */
    x.fillStyle = 'rgba(255,255,255,.10)';
    x.fillRect(6, 6, it.w - 12, 3);
    x.fillStyle = shade(it.color, 1.25);
    x.fillRect(it.w * 0.2, it.h * 0.25, Math.min(18, it.w * 0.25), Math.min(12, it.h * 0.2));
    x.restore();
  }

  function drawProp(it) {
    var sx = it.x - cam.x, sy = it.y - cam.y;
    if (sx < -80 || sy < -80 || sx > W + 80 || sy > H + 80) return;
    var e = it.eaten ? it.falling : 0;
    var sc = 1 - e;
    var ox = (hole.x - it.x) * e * 0.9, oy = (hole.y - it.y) * e * 0.9;
    x.save();
    x.translate(sx + ox, sy + oy);
    x.rotate(it.rot || 0);
    x.scale(sc, sc);
    x.globalAlpha = 1 - Math.max(0, e - 0.55) / 0.45;

    if (it.kind === 'tree') {
      x.fillStyle = 'rgba(0,0,0,.42)';
      x.beginPath(); x.ellipse(5, 8, it.w * 0.55, it.w * 0.32, 0, 0, 6.2832); x.fill();
      x.fillStyle = '#164a35';
      x.beginPath(); x.arc(0, 0, it.w / 2, 0, 6.2832); x.fill();
      x.fillStyle = '#1f6f4a';
      x.beginPath(); x.arc(-it.w * 0.06, -it.w * 0.06, it.w * 0.42, 0, 6.2832); x.fill();
      x.fillStyle = '#39a86f';
      x.beginPath(); x.arc(-it.w * 0.16, -it.w * 0.16, it.w * 0.22, 0, 6.2832); x.fill();
    } else if (it.kind === 'person') {
      x.fillStyle = pick(['#ff8fa3', '#8fd3ff', '#ffd166', '#c8b6ff']);
      x.beginPath(); x.arc(0, -4, 4, 0, 6.2832); x.fill();
      x.fillRect(-2.5, 0, 5, 8);
    } else if (it.kind === 'bench') {
      x.fillStyle = '#6b4a2f'; x.fillRect(-it.w / 2, -3, it.w, 6);
      x.fillStyle = '#4a3320'; x.fillRect(-it.w / 2, 3, it.w, 3);
    } else if (it.kind === 'hydrant') {
      x.fillStyle = '#ff5f7a'; x.fillRect(-3, -6, 6, 10);
      x.beginPath(); x.arc(0, -6, 4, 0, 6.2832); x.fill();
    } else if (it.kind === 'kiosk') {
      x.fillStyle = '#3a2a52'; x.fillRect(-it.w / 2, -it.h / 2, it.w, it.h);
      x.fillStyle = '#ffd166'; x.fillRect(-it.w / 2 + 3, -it.h / 2 + 3, it.w - 6, 5);
    } else if (it.kind === 'car') {
      x.fillStyle = 'rgba(0,0,0,.4)'; x.fillRect(-it.w / 2 + 3, -it.h / 2 + 4, it.w, it.h);
      x.fillStyle = it.color;
      x.beginPath();
      if (x.roundRect) { x.roundRect(-it.w / 2, -it.h / 2, it.w, it.h, 6); x.fill(); }
      else x.fillRect(-it.w / 2, -it.h / 2, it.w, it.h);
      /* windscreen and back window */
      x.fillStyle = 'rgba(10,12,28,.82)';
      x.fillRect(-it.w / 2 + 4, -it.h / 2 + 9, it.w - 8, 11);
      x.fillRect(-it.w / 2 + 4, it.h / 2 - 18, it.w - 8, 9);
      /* roof highlight */
      x.fillStyle = 'rgba(255,255,255,.15)';
      x.fillRect(-it.w / 2 + 6, -it.h / 2 + 22, it.w - 12, it.h - 46);
      /* lights */
      x.fillStyle = 'rgba(255,240,190,.9)';
      x.fillRect(-it.w / 2 + 3, -it.h / 2 + 2, 5, 3);
      x.fillRect(it.w / 2 - 8, -it.h / 2 + 2, 5, 3);
    }
    x.restore();
  }

  function drawRim() {
    var sx = hole.x - cam.x, sy = hole.y - cam.y, r = hole.r;
    x.save();
    x.strokeStyle = 'rgba(160,107,255,' + (0.6 + 0.4 * flashRim) + ')';
    x.lineWidth = 5 + 6 * flashRim;
    x.shadowColor = '#a06bff';
    x.shadowBlur = 24 + 30 * flashRim;
    x.beginPath(); x.ellipse(sx, sy, r, r * 0.9, 0, 0, 6.2832); x.stroke();
    x.restore();
  }

  function drawHudOnCanvas() {
    /* combo */
    if (streak > 3 && comboT > 0) {
      x.save();
      var mult = 1 + Math.min(4, Math.floor(streak / 4));
      x.globalAlpha = Math.min(1, comboT * 2);
      x.fillStyle = '#ffd166';
      x.font = '900 34px -apple-system,Segoe UI,Roboto,sans-serif';
      x.textAlign = 'center';
      x.shadowColor = '#ff7a3d'; x.shadowBlur = 18;
      x.fillText('x' + mult, W / 2, 120);
      x.restore();
    }
  }

  function draw() {
    drawGround();
    drawHole();
    for (var i = 0; i < items.length; i++) if (items[i].kind !== 'building') drawProp(items[i]);
    var tall = items.filter(function (it) { return it.kind === 'building'; });
    tall.sort(function (a, b) { return (a.y + a.h) - (b.y + b.h); });
    for (var j = 0; j < tall.length; j++) drawBuilding(tall[j]);

    /* vignette */
    var vig = x.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.82);
    vig.addColorStop(0, 'rgba(0,0,0,0)');
    vig.addColorStop(1, 'rgba(0,0,0,.62)');
    x.fillStyle = vig; x.fillRect(0, 0, W, H);

    drawHudOnCanvas();
    K.draw(x);

    if (timeLeft < 10 && phase === 'run') {
      x.save();
      x.fillStyle = 'rgba(255,77,109,' + (0.06 + 0.06 * Math.sin(performance.now() / 160)) + ')';
      x.fillRect(0, 0, W, H);
      x.restore();
    }
  }

  function loop(ts) {
    if (!loop.last) loop.last = ts;
    var dt = Math.min(ts - loop.last, 46) / 1000;
    loop.last = ts;
    step(dt);
    draw();
    K.update(dt);
    requestAnimationFrame(loop);
  }

  /* ---------------- input ---------------- */
  function pos(e) {
    var r = cv.getBoundingClientRect();
    return {
      x: (e.clientX - r.left) / r.width * W,
      y: (e.clientY - r.top) / r.height * H
    };
  }
  function aim(p) {
    target.x = cam.x + p.x;
    target.y = cam.y + p.y;
  }

  cv.addEventListener('pointerdown', function (e) {
    if (phase !== 'run') return;
    try { cv.setPointerCapture(e.pointerId); } catch (err) {}
    aim(pos(e));
  });
  cv.addEventListener('pointermove', function (e) {
    if (phase !== 'run' || e.buttons === 0) return;
    aim(pos(e));
  });
  cv.addEventListener('pointerup', function (e) { if (phase === 'run') aim(pos(e)); });

  document.addEventListener('keydown', function (e) {
    var k = e.key.toLowerCase();
    if (k === 'arrowleft' || k === 'a') { keys.left = true; e.preventDefault(); }
    if (k === 'arrowright' || k === 'd') { keys.right = true; e.preventDefault(); }
    if (k === 'arrowup' || k === 'w') { keys.up = true; e.preventDefault(); }
    if (k === 'arrowdown' || k === 's') { keys.down = true; e.preventDefault(); }
    if (k === 'enter' && phase === 'over') reset();
  });
  document.addEventListener('keyup', function (e) {
    var k = e.key.toLowerCase();
    if (k === 'arrowleft' || k === 'a') keys.left = false;
    if (k === 'arrowright' || k === 'd') keys.right = false;
    if (k === 'arrowup' || k === 'w') keys.up = false;
    if (k === 'arrowdown' || k === 's') keys.down = false;
  });

  again.addEventListener('click', reset);
  window.MDN = { restart: reset };
  K.wireSound();

  var hintEl = document.querySelector('.phint');
  if (hintEl) hintEl.textContent = 'Drag anywhere — the hole follows · arrow keys or WASD on a keyboard · eat everything smaller than you';

  reset();
  requestAnimationFrame(loop);
})();
