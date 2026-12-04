(function () {
  'use strict';

  var K = window.Kit;
  var cv = document.getElementById('c');
  var x = cv.getContext('2d');
  var W = 720, H = 1180;
  cv.width = W; cv.height = H;

  var scoreEl = document.getElementById('score');
  var bestEl = document.getElementById('best');
  var livesEl = document.getElementById('lives');
  var ov = document.getElementById('ov');
  var ovScore = document.getElementById('ovScore');
  var again = document.getElementById('again');
  var KEY = 'mdn:best:slice-rush';

  var best = 0;
  try { best = parseInt(localStorage.getItem(KEY) || '0', 10) || 0; } catch (e) {}
  bestEl.textContent = best;

  var FRUIT = [
    { c1: '#ff7a59', c2: '#ff2e63', r: 46, leaf: '#4ade80' },
    { c1: '#ffe066', c2: '#ffb300', r: 42, leaf: '#4ade80' },
    { c1: '#a3ff6b', c2: '#22c55e', r: 44, leaf: '#16a34a' },
    { c1: '#8ec5ff', c2: '#3b82f6', r: 43, leaf: '#22c55e' },
    { c1: '#f0a6ff', c2: '#a855f7', r: 45, leaf: '#22c55e' }
  ];

  var fruits = [], halves = [], trail = [], score = 0, lives = 3;
  var alive = true, t = 0, spawnT = 0, combo = 0, comboT = 0, flash = 0;
  var lastSlice = 0;

  function reset() {
    fruits = []; halves = []; trail = [];
    score = 0; lives = 3; alive = true; t = 0; spawnT = 0.4;
    combo = 0; comboT = 0; flash = 0; lastSlice = 0;
    scoreEl.textContent = '0';
    livesEl.textContent = '3';
    ov.classList.add('hide');
    K.reset();
  }

  function spawn() {
    var bomb = Math.random() < Math.min(0.24, 0.06 + score * 0.004);
    var f = FRUIT[(Math.random() * FRUIT.length) | 0];
    var x0 = 90 + Math.random() * (W - 180);
    var target = W / 2 + (Math.random() - 0.5) * W * 0.55;
    var vy = -(1380 + Math.random() * 260);
    var vx = (target - x0) / 1.5;
    fruits.push({ x: x0, y: H + 70, vx: vx, vy: vy, rot: Math.random() * 6.28, vr: (Math.random() - 0.5) * 4, f: f, bomb: bomb });
  }

  function over() {
    alive = false;
    K.fx('lose');
    K.shake(18);
    K.haptic(40);
    if (score > best) {
      best = score;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
      bestEl.textContent = best;
    }
    ovScore.textContent = score;
    ov.classList.remove('hide');
  }

  function sliceFruit(o) {
    if (o.bomb) {
      K.fx('bomb');
      K.burst(o.x, o.y, 40, { color: '#ff5f6d', speed: 13, life: 0.9, size: 5 });
      K.burst(o.x, o.y, 20, { color: '#ffd166', speed: 9, life: 0.7, size: 3 });
      flash = 1;
      return over();
    }
    var now = performance.now();
    if (now - lastSlice < 420) combo += 1; else combo = 0;
    lastSlice = now;
    comboT = 0.9;

    var pts = 10 + combo * 5;
    score += pts;
    scoreEl.textContent = score;
    K.fx('slice');
    K.shake(4);
    K.haptic(8);
    K.burst(o.x, o.y, 18, { color: o.f.c1, speed: 9, life: 0.6, size: 4 });
    K.burst(o.x, o.y, 10, { color: o.f.c2, speed: 7, life: 0.5, size: 3 });
    if (combo > 0) K.pop(o.x, o.y - 20, 'Combo ×' + (combo + 1) + ' +' + pts, '#ffd166', 26);
    else K.pop(o.x, o.y - 20, '+' + pts, '#eafcff', 24);

    var ang = Math.atan2(o.vy, o.vx) + Math.PI / 2;
    for (var s = -1; s <= 1; s += 2) {
      halves.push({
        x: o.x, y: o.y, r: o.f.r, rot: o.rot, f: o.f,
        cut: ang, side: s,
        vx: Math.cos(ang) * s * 3.4 + (Math.random() - 0.5) * 2,
        vy: Math.sin(ang) * s * 3.4 - 2.2,
        vr: s * 3.2, age: 0
      });
    }
  }

  function segCircle(x1, y1, x2, y2, cx, cy, r) {
    var dx = x2 - x1, dy = y2 - y1;
    var len = dx * dx + dy * dy;
    if (!len) return Math.hypot(cx - x1, cy - y1) <= r;
    var u = Math.max(0, Math.min(1, ((cx - x1) * dx + (cy - y1) * dy) / len));
    return Math.hypot(cx - (x1 + u * dx), cy - (y1 + u * dy)) <= r;
  }

  var last = 0;
  function loop(ts) {
    if (!last) last = ts;
    var dt = Math.min(ts - last, 48) / 1000;
    last = ts;
    t += dt;

    if (alive) {
      spawnT -= dt;
      if (spawnT <= 0) {
        spawn();
        if (Math.random() < 0.22) spawn();
        spawnT = Math.max(0.42, 1.05 - score * 0.0016);
      }

      for (var i = fruits.length - 1; i >= 0; i--) {
        var o = fruits[i];
        o.vy += 1500 * dt;
        o.x += o.vx * dt;
        o.y += o.vy * dt;
        o.rot += o.vr * dt;

        if (o.y - o.f.r > H + 40) {
          fruits.splice(i, 1);
          if (!o.bomb && alive) {
            lives -= 1;
            livesEl.textContent = Math.max(0, lives);
            K.tone(200, 0.16, { type: 'triangle', to: 120, vol: 0.24 });
            flash = Math.max(flash, 0.35);
            if (lives <= 0) return over();
          }
        }
      }

      for (var h = halves.length - 1; h >= 0; h--) {
        var p = halves[h];
        p.age += dt;
        p.vy += 1200 * dt;
        p.x += p.vx * dt * 60;
        p.y += p.vy * dt * 60;
        p.rot += p.vr * dt * 3;
        if (p.y > H + 120) halves.splice(h, 1);
      }

      if (comboT > 0) { comboT -= dt; if (comboT <= 0) combo = 0; }
    }

    var now = performance.now();
    while (trail.length && now - trail[0].t > 260) trail.shift();

    if (flash > 0) flash = Math.max(0, flash - dt * 2.2);

    draw(ts);
    K.update(dt);
    requestAnimationFrame(loop);
  }

  function drawFruit(g, o) {
    g.save();
    g.translate(o.x, o.y);
    g.rotate(o.rot);
    var f = o.f;
    if (o.bomb) {
      g.shadowColor = '#ff2e63'; g.shadowBlur = 26;
      var bg = g.createRadialGradient(-10, -10, 4, 0, 0, f.r);
      bg.addColorStop(0, '#4a4a63'); bg.addColorStop(0.6, '#161622'); bg.addColorStop(1, '#05050a');
      g.fillStyle = bg;
      g.beginPath(); g.arc(0, 0, f.r, 0, 6.2832); g.fill();
      g.shadowBlur = 0;
      g.strokeStyle = '#ff5f6d'; g.lineWidth = 4;
      g.beginPath(); g.arc(0, 0, f.r - 4, 0, 6.2832); g.stroke();
      g.fillStyle = '#ffd166';
      g.save(); g.rotate(-0.5);
      g.fillRect(-4, -f.r - 22, 8, 26);
      g.restore();
      g.fillStyle = '#fff3b0';
      g.beginPath(); g.arc(0, -f.r - 24, 6 + Math.sin(t * 22) * 2, 0, 6.2832); g.fill();
    } else {
      g.shadowColor = f.c2; g.shadowBlur = 22;
      var fg = g.createRadialGradient(-f.r * 0.3, -f.r * 0.35, 6, 0, 0, f.r);
      fg.addColorStop(0, '#ffffff'); fg.addColorStop(0.18, f.c1); fg.addColorStop(1, f.c2);
      g.fillStyle = fg;
      g.beginPath(); g.arc(0, 0, f.r, 0, 6.2832); g.fill();
      g.shadowBlur = 0;
      g.fillStyle = 'rgba(255,255,255,0.4)';
      g.beginPath(); g.ellipse(-f.r * 0.32, -f.r * 0.34, f.r * 0.24, f.r * 0.16, -0.6, 0, 6.2832); g.fill();
      g.fillStyle = f.leaf;
      g.beginPath(); g.ellipse(f.r * 0.22, -f.r * 0.9, f.r * 0.3, f.r * 0.12, -0.5, 0, 6.2832); g.fill();
    }
    g.restore();
  }

  function drawHalf(g, p) {
    g.save();
    g.translate(p.x, p.y);
    g.rotate(p.rot);
    g.beginPath();
    g.arc(0, 0, p.r, p.cut, p.cut + Math.PI);
    g.closePath();
    g.clip();
    g.fillStyle = p.f.c1;
    g.beginPath(); g.arc(0, 0, p.r, 0, 6.2832); g.fill();
    g.fillStyle = '#fff1d6';
    g.beginPath(); g.arc(0, 0, p.r * 0.78, 0, 6.2832); g.fill();
    g.fillStyle = p.f.c2;
    for (var i = 0; i < 5; i++) {
      var a = i * 1.25 + p.side;
      g.beginPath(); g.ellipse(Math.cos(a) * p.r * 0.4, Math.sin(a) * p.r * 0.4, 4, 7, a, 0, 6.2832); g.fill();
    }
    g.restore();
  }

  function drawTrail(g) {
    if (trail.length < 2) return;
    g.save();
    g.lineCap = 'round'; g.lineJoin = 'round';
    g.shadowColor = '#7ef0ff'; g.shadowBlur = 24;
    var now = performance.now();
    for (var i = 1; i < trail.length; i++) {
      var age = (now - trail[i].t) / 260;
      var a = Math.max(0, 1 - age);
      if (a <= 0) continue;
      g.strokeStyle = 'rgba(180,250,255,' + (a * 0.8).toFixed(3) + ')';
      g.lineWidth = 2 + a * 14;
      g.beginPath();
      g.moveTo(trail[i - 1].x, trail[i - 1].y);
      g.lineTo(trail[i].x, trail[i].y);
      g.stroke();
    }
    g.restore();
  }

  function draw(ts) {
    var bg = x.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#150a2e');
    bg.addColorStop(0.55, '#0b0a22');
    bg.addColorStop(1, '#05050f');
    x.fillStyle = bg;
    x.fillRect(0, 0, W, H);

    var glow = x.createRadialGradient(W / 2, H * 0.95, 30, W / 2, H * 0.95, 700);
    glow.addColorStop(0, 'rgba(160,90,255,0.30)');
    glow.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = glow;
    x.fillRect(0, 0, W, H);

    x.strokeStyle = 'rgba(126,240,255,0.05)';
    x.lineWidth = 1;
    for (var i = 1; i < 9; i++) { x.beginPath(); x.moveTo(i * 80, 0); x.lineTo(i * 80, H); x.stroke(); }

    for (var h = 0; h < halves.length; h++) drawHalf(x, halves[h]);
    for (var f = 0; f < fruits.length; f++) drawFruit(x, fruits[f]);
    drawTrail(x);
    K.draw(x);

    if (flash > 0) { x.fillStyle = 'rgba(255,60,110,' + (flash * 0.35).toFixed(3) + ')'; x.fillRect(0, 0, W, H); }
  }

  /* ---------- input: swipe = slice ---------- */
  function pos(ev) {
    var r = cv.getBoundingClientRect();
    return { x: (ev.clientX - r.left) / r.width * W, y: (ev.clientY - r.top) / r.height * H };
  }
  var swiping = false;

  // Cut on the event itself, not on the next frame: a quick flick can cross
  // three fruit between two frames and must still count.
  function cut(x1, y1, x2, y2) {
    if (!alive) return;
    for (var i = fruits.length - 1; i >= 0; i--) {
      var o = fruits[i];
      if (segCircle(x1, y1, x2, y2, o.x, o.y, o.f.r * 0.92)) {
        fruits.splice(i, 1);
        sliceFruit(o);
      }
    }
  }

  function addPoint(p, cutFrom) {
    p.t = performance.now();
    trail.push(p);
    if (trail.length > 18) trail.shift();
    if (cutFrom) cut(cutFrom.x, cutFrom.y, p.x, p.y);
  }

  cv.addEventListener('pointerdown', function (ev) {
    swiping = true;
    trail = [];
    addPoint(pos(ev), null);
    try { cv.setPointerCapture(ev.pointerId); } catch (e) {}
  });
  cv.addEventListener('pointermove', function (ev) {
    if (!swiping) return;
    var p = pos(ev);
    var prev = trail[trail.length - 1];
    addPoint(p, prev || null);
  });
  function stop() {
    swiping = false;
  }
  cv.addEventListener('pointerup', stop);
  cv.addEventListener('pointercancel', stop);
  cv.addEventListener('pointerleave', stop);
  cv.addEventListener('touchmove', function (ev) { ev.preventDefault(); }, { passive: false });

  again.addEventListener('click', reset);
  if (window.Kit) Kit.wireSound();
  reset();
  requestAnimationFrame(loop);
})();
