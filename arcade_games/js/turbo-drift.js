/* Turbo Drift — a top-down night racer. Steer with the pointer or the arrow
 * keys, thread through traffic, and grab the nitro coins to launch a boost.
 * All art and sound are generated in the page. */
(function () {
  'use strict';

  var K = window.Kit;
  var cv = document.getElementById('c'), x = cv.getContext('2d');
  var W = 720, H = 1180;
  cv.width = W; cv.height = H;

  var scoreEl = document.getElementById('score');
  var livesEl = document.getElementById('lives');
  var bestEl = document.getElementById('best');
  var ov = document.getElementById('ov'), ovScore = document.getElementById('ovScore');
  var again = document.getElementById('again');
  var KEY = 'mdn:best:turbo-drift';

  var best = 0;
  try { best = parseInt(localStorage.getItem(KEY) || '0', 10) || 0; } catch (e) {}
  bestEl.textContent = best;

  var ROAD = 470;              // road width in px
  var LANES = [-150, 0, 150];  // lane offsets from the road centre
  var PLAYER_Y = H - 300;

  var p, cars, coins, deco, dist, speed, score, lives, alive, nitro, boostT, hurtT, combo, spawnT;

  function roadX(d) { return W / 2 + Math.sin(d * 0.0021) * 92 + Math.sin(d * 0.0007) * 66; }

  function reset() {
    p = { x: W / 2, tilt: 0 };
    cars = []; coins = []; deco = [];
    for (var i = 0; i < 46; i++) deco.push({ x: Math.random() * W, y: Math.random() * H, s: Math.random() * 1.6 + 0.4 });
    dist = 0; speed = 430; score = 0; lives = 3; alive = true;
    nitro = 0; boostT = 0; hurtT = 0; combo = 0; spawnT = 0.6;
    scoreEl.textContent = '0';
    livesEl.textContent = '3';
    ov.classList.add('hide');
    K.reset();
  }

  function spawn() {
    var lane = Math.floor(Math.random() * 3);
    var off = LANES[lane];
    cars.push({ off: off, y: -190, v: 120 + Math.random() * 130, col: Math.floor(Math.random() * 4) });
    // a coin line in a free lane now and then
    if (Math.random() < 0.55) {
      var free = [0, 1, 2].filter(function (i) { return i !== lane; });
      var pick = free[Math.floor(Math.random() * free.length)];
      for (var i = 0; i < 3; i++) coins.push({ off: LANES[pick], y: -420 - i * 90, got: false });
    }
  }

  function crash() {
    if (hurtT > 0 || !alive) return;
    lives -= 1;
    livesEl.textContent = String(Math.max(0, lives));
    hurtT = 1.4;
    speed *= 0.55;
    K.fx('hit'); K.shake(16); K.haptic(30);
    K.burst(p.x, PLAYER_Y + 40, 18, { color: '#ff8a00', speed: 8, life: 0.6, size: 4 });
    if (lives <= 0) over();
  }

  function over() {
    alive = false;
    K.fx('lose');
    K.shake(20);
    if (score > best) {
      best = score;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
      bestEl.textContent = best;
    }
    ovScore.textContent = Math.floor(score);
    ov.classList.remove('hide');
  }

  function loop(ts) {
    if (!loop.last) loop.last = ts;
    var dt = Math.min(ts - loop.last, 46) / 1000;
    loop.last = ts;

    if (alive) {
      // boost timer and speed
      if (boostT > 0) boostT = Math.max(0, boostT - dt);
      var target = 430 + Math.min(360, dist * 0.006) * 1;
      speed += (target * (boostT > 0 ? 1.75 : 1) - speed) * Math.min(1, dt * 2.4);
      dist += speed * dt;
      score += speed * dt * (boostT > 0 ? 0.1 : 0.05);
      scoreEl.textContent = String(Math.floor(score));

      if (hurtT > 0) hurtT = Math.max(0, hurtT - dt);

      // steering: keys, with the pointer adjusting by dragging
      var cx = roadX(dist);
      var steer = 0;
      if (keys.left) steer -= 1;
      if (keys.right) steer += 1;
      if (boat) { steer = Math.max(-1, Math.min(1, (pointerX - p.x) / 90)); }
      p.x += steer * 720 * dt;
      p.tilt += (steer * 0.22 - p.tilt) * Math.min(1, dt * 9);

      // keep the car on the road
      var edgeL = cx - ROAD / 2 + 34, edgeR = cx + ROAD / 2 - 34;
      if (p.x < edgeL) { p.x = edgeL; if (speed > 300) { speed *= 0.985; } }
      if (p.x > edgeR) { p.x = edgeR; if (speed > 300) { speed *= 0.985; } }

      // traffic
      spawnT -= dt;
      if (spawnT <= 0) {
        spawn();
        spawnT = Math.max(0.34, 0.95 - dist * 0.000012);
      }

      for (var i = cars.length - 1; i >= 0; i--) {
        var c = cars[i];
        c.y += (speed - c.v) * dt;
        c.x = roadX(dist) + c.off;
        if (c.y > H + 220) { cars.splice(i, 1); continue; }
        if (c.y > PLAYER_Y + 60 && !c.passed && hurtT <= 0) {
          c.passed = true;
          combo = Math.min(9, combo + 1);
          score += 20 + combo * 10;
          K.pop(p.x, PLAYER_Y - 40, '+' + (20 + combo * 10), '#7ef0c0', 22);
        }
        if (hurtT <= 0 && Math.abs(c.x - p.x) < 62 && Math.abs(c.y - (PLAYER_Y + 30)) < 96) crash();
      }

      // coins
      for (var j = coins.length - 1; j >= 0; j--) {
        var m = coins[j];
        m.y += speed * dt;
        m.x = roadX(dist) + m.off;
        if (m.y > H + 80) { coins.splice(j, 1); continue; }
        if (Math.abs(m.x - p.x) < 52 && Math.abs(m.y - (PLAYER_Y + 20)) < 70) {
          coins.splice(j, 1);
          score += 15;
          nitro += 1;
          K.fx('point');
          K.burst(m.x, m.y, 10, { color: '#ffd166', speed: 5, life: 0.45, size: 3 });
          if (nitro >= 5) {
            nitro = 0;
            boostT = 2.4;
            K.fx('perfect');
            K.pop(p.x, PLAYER_Y - 70, 'NITRO!', '#38e8ff', 30);
            K.shake(6);
          }
        }
      }

      // scenery scroll
      for (var k = 0; k < deco.length; k++) {
        var s = deco[k];
        s.y += speed * dt * s.s * 0.5;
        if (s.y > H) { s.y = -10; s.x = Math.random() * W; }
      }
      if (combo > 0) combo = Math.max(0, combo - dt * 0.4);
    }

    draw();
    K.update(dt);
    requestAnimationFrame(loop);
  }

  function car(x0, y0, w, h, body, tilt, glow) {
    x.save();
    x.translate(x0, y0);
    if (tilt) x.rotate(tilt);
    var gd = x.createLinearGradient(-w / 2, 0, w / 2, 0);
    gd.addColorStop(0, body[0]);
    gd.addColorStop(0.5, body[1]);
    gd.addColorStop(1, body[0]);
    x.shadowColor = glow; x.shadowBlur = 22;
    x.fillStyle = gd;
    roundRect(-w / 2, -h / 2, w, h, 16);
    x.fill();
    x.shadowBlur = 0;
    // windscreen
    x.fillStyle = 'rgba(180,230,255,.55)';
    roundRect(-w / 2 + 9, -h / 2 + 20, w - 18, 26, 7); x.fill();
    x.fillStyle = 'rgba(120,170,255,.32)';
    roundRect(-w / 2 + 9, h / 2 - 42, w - 18, 20, 6); x.fill();
    // lights
    x.fillStyle = 'rgba(255,255,255,.9)';
    x.fillRect(-w / 2 + 8, -h / 2 + 4, 12, 5);
    x.fillRect(w / 2 - 20, -h / 2 + 4, 12, 5);
    x.fillStyle = 'rgba(255,80,90,.85)';
    x.fillRect(-w / 2 + 8, h / 2 - 9, 12, 5);
    x.fillRect(w / 2 - 20, h / 2 - 9, 12, 5);
    x.restore();
  }

  function roundRect(rx, ry, rw, rh, r) {
    x.beginPath();
    x.moveTo(rx + r, ry);
    x.arcTo(rx + rw, ry, rx + rw, ry + rh, r);
    x.arcTo(rx + rw, ry + rh, rx, ry + rh, r);
    x.arcTo(rx, ry + rh, rx, ry, r);
    x.arcTo(rx, ry, rx + rw, ry, r);
    x.closePath();
  }

  var BODIES = [['#ff2d55', '#ff8a4c', '#ff2d55'], ['#38e8ff', '#4f7dff', '#38e8ff'],
                ['#b06bff', '#e26bff', '#b06bff'], ['#8ef0c0', '#4ade80', '#8ef0c0']];

  function draw() {
    var cx = roadX(dist);

    // night sky
    var bg = x.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#07051a');
    bg.addColorStop(0.45, '#0a0826');
    bg.addColorStop(1, '#04030c');
    x.fillStyle = bg; x.fillRect(0, 0, W, H);

    // distant city glow
    var glow = x.createRadialGradient(W / 2, H * 0.1, 40, W / 2, H * 0.1, 700);
    glow.addColorStop(0, 'rgba(120,80,255,.22)');
    glow.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = glow; x.fillRect(0, 0, W, H);

    // stars / debris
    x.fillStyle = 'rgba(190,200,255,.5)';
    for (var i = 0; i < deco.length; i++) {
      var s = deco[i];
      x.fillRect(s.x, s.y, 2, 2 + s.s * 6);
    }

    // road body
    var l = cx - ROAD / 2, r = cx + ROAD / 2;
    var rg = x.createLinearGradient(l, 0, r, 0);
    rg.addColorStop(0, '#0d0b22');
    rg.addColorStop(0.5, '#151233');
    rg.addColorStop(1, '#0d0b22');
    x.fillStyle = rg;
    x.beginPath();
    x.moveTo(l, 0); x.lineTo(r, 0); x.lineTo(r, H); x.lineTo(l, H); x.closePath(); x.fill();

    // kerb stripes
    var step = 90, off = dist % step;
    for (var y = -step + (off % step); y < H; y += step) {
      x.fillStyle = ((Math.floor(y / step) + Math.floor(dist / step)) % 2) ? 'rgba(255,95,210,.5)' : 'rgba(255,255,255,.14)';
      x.fillRect(l - 10, y, 10, step * 0.6);
      x.fillRect(r, y, 10, step * 0.6);
    }

    // lane dashes
    x.fillStyle = 'rgba(160,200,255,.28)';
    for (var lane = 0; lane < 2; lane++) {
      var lx = cx - ROAD / 4 + lane * ROAD / 2;
      for (var yy = -step; yy < H; yy += step) {
        x.fillRect(lx - 3, yy + (dist % step), 6, step * 0.45);
      }
    }

    // road edge glow
    x.strokeStyle = 'rgba(56,232,255,.35)';
    x.lineWidth = 3;
    x.beginPath(); x.moveTo(l, 0); x.lineTo(l, H); x.stroke();
    x.beginPath(); x.moveTo(r, 0); x.lineTo(r, H); x.stroke();

    // coins
    for (var c = 0; c < coins.length; c++) {
      var m = coins[c];
      x.save();
      x.translate(m.x, m.y);
      x.shadowColor = '#ffd166'; x.shadowBlur = 22;
      x.fillStyle = '#ffd166';
      x.beginPath(); x.arc(0, 0, 20, 0, 6.2832); x.fill();
      x.fillStyle = '#a87400';
      x.beginPath(); x.arc(0, 0, 9, 0, 6.2832); x.fill();
      x.restore();
    }

    // traffic
    for (var i2 = 0; i2 < cars.length; i2++) {
      var car0 = cars[i2];
      var b = BODIES[car0.col];
      car(car0.x, car0.y, 70, 126, b, 0, b[2]);
    }

    // player
    if (alive || hurtT > 0) {
      var flick = hurtT > 0 && Math.floor(hurtT * 12) % 2 === 0;
      if (!flick) {
        if (boostT > 0) {
          for (var t = 1; t <= 3; t++) {
            x.fillStyle = 'rgba(56,232,255,' + (0.24 / t) + ')';
            roundRect(p.x - 32, PLAYER_Y + 40 + t * 26, 64, 40, 14); x.fill();
          }
        }
        car(p.x, PLAYER_Y + 20, 76, 138, ['#e6f7ff', '#9fe9ff', '#38e8ff'], p.tilt, '#38e8ff');
      }
    }

    // speed lines
    if (speed > 500) {
      x.globalAlpha = Math.min(0.5, (speed - 500) / 500);
      x.strokeStyle = 'rgba(200,230,255,.5)';
      x.lineWidth = 2;
      for (var q = 0; q < 12; q++) {
        var qx = (q * 97 + dist * 0.3) % W;
        var qy = (q * 173 + dist * 2) % H;
        x.beginPath(); x.moveTo(qx, qy); x.lineTo(qx, qy + 60); x.stroke();
      }
      x.globalAlpha = 1;
    }

    // boost meter
    if (boostT > 0 || nitro > 0) {
      var pw = 220, px = W / 2 - pw / 2, py = H - 96;
      x.fillStyle = 'rgba(255,255,255,.12)';
      roundRect(px, py, pw, 14, 7); x.fill();
      var fill = boostT > 0 ? boostT / 2.4 : nitro / 5;
      var g2 = x.createLinearGradient(px, 0, px + pw, 0);
      g2.addColorStop(0, '#38e8ff'); g2.addColorStop(1, '#b06bff');
      x.fillStyle = g2;
      roundRect(px, py, pw * Math.max(0.02, fill), 14, 7); x.fill();
      x.fillStyle = 'rgba(220,235,255,.75)';
      x.font = '700 18px -apple-system,Segoe UI,Roboto,sans-serif';
      x.textAlign = 'center';
      x.fillText(boostT > 0 ? 'BOOST' : 'NITRO ' + nitro + '/5', W / 2, py - 10);
    }

    K.draw(x);
  }

  /* ---------- input ---------- */
  var keys = { left: false, right: false }, pointerX = W / 2, boat = false;

  function setX(ev) {
    var r = cv.getBoundingClientRect();
    pointerX = (ev.clientX - r.left) / r.width * W;
  }
  cv.addEventListener('pointerdown', function (e) { boat = true; setX(e); try { cv.setPointerCapture(e.pointerId); } catch (err) {} });
  cv.addEventListener('pointermove', function (e) { if (boat) setX(e); });
  cv.addEventListener('pointerup', function () { boat = false; });
  cv.addEventListener('pointercancel', function () { boat = false; });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowLeft' || e.key === 'a') keys.left = true;
    if (e.key === 'ArrowRight' || e.key === 'd') keys.right = true;
    if (e.key === 'Enter' && !alive) reset();
    if (e.key === ' ' && !alive) { e.preventDefault(); reset(); }
  });
  document.addEventListener('keyup', function (e) {
    if (e.key === 'ArrowLeft' || e.key === 'a') keys.left = false;
    if (e.key === 'ArrowRight' || e.key === 'd') keys.right = false;
  });

  again.addEventListener('click', reset);
  if (K) K.wireSound();
  reset();
  requestAnimationFrame(loop);
})();
