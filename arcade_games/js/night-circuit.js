/* Night Circuit — a pseudo-3D racer in a canvas.
 *
 * The road is a looping ribbon of segments projected one behind the other, so
 * curves and hills come free: each segment is a trapezoid pushed sideways by
 * the curve and up by the hill. Three laps, traffic to pass, grass that eats
 * your speed, and points for drifting.
 */
(function () {
  'use strict';

  var K = window.Kit;
  var cv = document.getElementById('c'), x = cv.getContext('2d');
  var W = 720, H = 1180;
  cv.width = W; cv.height = H;

  var scoreEl = document.getElementById('score');
  var lapEl = document.getElementById('lives');
  var bestEl = document.getElementById('best');
  var ov = document.getElementById('ov'), ovScore = document.getElementById('ovScore');
  var ovTitle = document.getElementById('ovTitle');
  var again = document.getElementById('again');

  /* ---------------- constants ---------------- */
  var SEG = 200, RUMBLE = 3, ROAD = 2000, DRAW = 260, LANES = 3;
  var CAM_H = 1050, FOV = 100;
  var camDepth = 1 / Math.tan((FOV / 2) * Math.PI / 180);
  var playerZ = CAM_H * camDepth;
  var MAX_SPEED = SEG * 62;
  var ACCEL = MAX_SPEED / 5.2;
  var BRAKE = -MAX_SPEED / 1.8;
  var DECEL = -MAX_SPEED / 9;
  var OFF_DECEL = -MAX_SPEED / 1.9;
  var OFF_LIMIT = MAX_SPEED / 3.2;
  var CENTRIFUGAL = 0.34;
  var LAPS = 3;
  var TRACK_LEN = 0;
  var BEST_KEY = 'mdn:night:bestlap';

  /* ---------------- track ---------------- */
  var segments = [];

  function easeIn(a, b, p) { return a + (b - a) * Math.pow(p, 2); }
  function easeInOut(a, b, p) { return a + (b - a) * ((-Math.cos(p * Math.PI) / 2) + 0.5); }
  function lastY() { return segments.length === 0 ? 0 : segments[segments.length - 1].p2.world.y; }

  function addSegment(curve, y) {
    var n = segments.length;
    segments.push({
      index: n,
      p1: { world: { y: lastY(), z: n * SEG }, camera: {}, screen: {} },
      p2: { world: { y: y, z: (n + 1) * SEG }, camera: {}, screen: {} },
      curve: curve,
      dark: Math.floor(n / RUMBLE) % 2 === 0,
      shown: false
    });
  }

  function addRoad(enter, hold, leave, curve, hill) {
    var startY = lastY(), endY = startY + hill * SEG, total = enter + hold + leave, i;
    for (i = 0; i < enter; i++) addSegment(easeIn(0, curve, i / enter), easeInOut(startY, endY, i / total));
    for (i = 0; i < hold; i++) addSegment(curve, easeInOut(startY, endY, (enter + i) / total));
    for (i = 0; i < leave; i++) addSegment(easeInOut(curve, 0, i / leave), easeInOut(startY, endY, (enter + hold + i) / total));
  }

  function buildTrack() {
    segments = [];
    addRoad(40, 60, 40, 0, 0);
    addRoad(30, 60, 30, 3, 24);
    addRoad(30, 60, 30, 0, -18);
    addRoad(30, 50, 30, -4, 30);
    addRoad(30, 60, 30, 0, 0);
    addRoad(24, 40, 24, 5.5, -20);
    addRoad(24, 60, 24, 0, 12);
    addRoad(30, 50, 30, -3, 0);
    addRoad(30, 40, 30, 0, -26);
    addRoad(26, 50, 26, 2.5, 20);
    addRoad(30, 60, 30, 0, 0);
    addRoad(26, 40, 26, -5, -14);
    addRoad(30, 60, 30, 4, 26);
    addRoad(30, 50, 30, 0, -12);
    addRoad(40, 80, 40, 0, 0);
    TRACK_LEN = segments.length * SEG;
    /* close the loop: the last segment comes back down to the first */
    segments[segments.length - 1].p2.world.y = segments[0].p1.world.y;
  }

  function findSegment(z) {
    var i = Math.floor(z / SEG);
    i = ((i % segments.length) + segments.length) % segments.length;
    return segments[i];
  }

  /* ---------------- state ---------------- */
  var pos, playerX, speed, steer, lap, score, best, raceTime, lapStart;
  var phase, drift, carTilt, shake, countdown;
  var traffic = [], particles = [], frameId = 0;

  best = 0;
  try { best = parseFloat(localStorage.getItem(BEST_KEY) || '0') || 0; } catch (e) { best = 0; }

  function makeTraffic() {
    traffic = [];
    var colors = ['#ff5f7a', '#38e8ff', '#ffd166', '#8ef0c0', '#b48cff', '#ff8f4d'];
    for (var i = 0; i < 60; i++) {
      var lane = Math.floor(Math.random() * LANES);
      traffic.push({
        z: 1400 + i * (TRACK_LEN / 60) + Math.random() * 900,
        offset: (lane - 1) * 0.62 + (Math.random() - 0.5) * 0.16,
        speed: 0.42 + Math.random() * 0.24,
        color: colors[Math.floor(Math.random() * colors.length)],
        hit: 0
      });
    }
  }

  function reset() {
    buildTrack();
    makeTraffic();
    pos = 0; playerX = 0; speed = 0;
    steer = 0; lap = 1; score = 0; raceTime = 0; lapStart = 0;
    drift = 0; carTilt = 0; shake = 0; countdown = 3.4;
    particles = [];
    phase = 'run';
    ov.classList.add('hide');
    K.reset();
    hud();
  }

  /* ---------------- hud ---------------- */
  function fmtTime(ms) {
    var s = ms / 1000, m = Math.floor(s / 60), r = s - m * 60;
    return m + ':' + (r < 10 ? '0' : '') + r.toFixed(1);
  }

  function hud() {
    scoreEl.textContent = String(Math.floor(score));
    lapEl.textContent = lap + '/' + LAPS;
    bestEl.textContent = best ? fmtTime(best) : '—';
  }

  /* ---------------- simulation ---------------- */
  function update(dt) {
    if (phase !== 'run') return;

    if (countdown > 0) {
      countdown -= dt;
      if (countdown <= 0) K.fx('go');
      hud();
      return;
    }

    var playerSeg = findSegment(pos + playerZ);
    var speedPct = speed / MAX_SPEED;
    var dx = dt * 2.6 * speedPct;

    var want = 0;
    if (keys.left) want -= 1;
    if (keys.right) want += 1;
    if (want === 0 && Math.abs(steer) > 0.16) want = steer > 0 ? 1 : -1;

    playerX += dx * want;
    playerX -= dx * speedPct * playerSeg.curve * CENTRIFUGAL;

    var sliding = Math.abs(want) > 0 && speedPct > 0.55 && Math.abs(playerX) > 0.62;
    drift = sliding ? Math.min(1, drift + dt * 1.4) : Math.max(0, drift - dt * 2.6);
    carTilt += ((want * 0.55) - carTilt) * Math.min(1, dt * 7);

    if (sliding) {
      var gain = Math.round(46 * speedPct * dt * (1 + drift * 1.6));
      if (gain > 0) {
        score += gain;
        if (drift > 0.45 && Math.random() < dt * 12) {
          K.pop(W * 0.5 + (Math.random() - 0.5) * 120, H * 0.7, '+' + gain, '#38e8ff', 18);
        }
      }
      if (Math.random() < dt * 26) {
        particles.push({ x: W / 2 + playerX * 110 + (Math.random() - 0.5) * 90, y: H * 0.87,
          vx: (Math.random() - 0.5) * 130 - playerX * 200, vy: -40 - Math.random() * 70,
          life: 0.45 + Math.random() * 0.3, color: 'rgba(180,200,255,.5)' });
      }
    }

    if (speed < MAX_SPEED) speed += ACCEL * dt;
    if (keys.brake) speed += BRAKE * dt;
    else if (speed > MAX_SPEED) speed += DECEL * dt;

    var offRoad = Math.abs(playerX) > 1.04;
    if (offRoad) {
      if (speed > OFF_LIMIT) speed += OFF_DECEL * dt;
      if (Math.random() < dt * 20) {
        particles.push({ x: W / 2 + playerX * 120, y: H * 0.88, vx: (Math.random() - 0.5) * 110,
          vy: -50 - Math.random() * 90, life: 0.4, color: 'rgba(120,96,70,.55)' });
      }
    }
    if (playerX > 1.45) playerX = 1.45;
    if (playerX < -1.45) playerX = -1.45;
    if (speed < 0) speed = 0;

    /* traffic: they drive forward slowly; you catch them up */
    for (var i = 0; i < traffic.length; i++) {
      var c = traffic[i];
      c.z += speed * c.speed * dt * 0.9;
      if (c.z > TRACK_LEN) c.z -= TRACK_LEN;
      c.hit = Math.max(0, c.hit - dt * 2.2);

      var rel = c.z - pos;
      if (rel < -TRACK_LEN / 2) rel += TRACK_LEN;
      if (rel > TRACK_LEN / 2) rel -= TRACK_LEN;
      if (rel > 0 && rel < 1500 && Math.abs(c.offset - playerX) < 0.62 && speed > MAX_SPEED * 0.35) {
        speed *= 0.58;
        shake = 16;
        c.hit = 1;
        K.fx('crash');
        K.haptic(30);
        K.burst(W / 2 + (c.offset - playerX) * 120, H * 0.76, 12, { color: '#ffb347', speed: 7, life: 0.45 });
      }
    }

    pos += speed * dt;
    score += (speed * dt) / 90;
    raceTime += dt;
    shake = Math.max(0, shake - dt * 45);

    var lapNow = 1 + Math.floor(pos / TRACK_LEN);
    if (lapNow > lap) {
      var lapMs = (raceTime - lapStart) * 1000;
      if (!best || lapMs < best) {
        best = lapMs;
        try { localStorage.setItem(BEST_KEY, String(best)); } catch (e) {}
        K.fx('perfect');
        K.pop(W / 2, H * 0.42, 'BEST LAP', '#ffd166', 30);
      }
      lap = Math.min(lapNow, LAPS);
      lapStart = raceTime;
      if (lap > 1) K.fx('lap');
    }
    if (pos >= TRACK_LEN * LAPS) { finish(); return; }

    for (var p = 0; p < particles.length; p++) {
      var pt = particles[p];
      pt.x += pt.vx * dt; pt.y += pt.vy * dt; pt.vy += 90 * dt; pt.life -= dt;
    }
    particles = particles.filter(function (m) { return m.life > 0; });

    hud();
  }

  function finish() {
    phase = 'over';
    ovTitle.textContent = 'Finish';
    ovScore.textContent = String(Math.floor(score));
    ov.classList.remove('hide');
    K.fx('finish');
    hud();
  }

  /* ---------------- projection ---------------- */
  function project(p, camX, camZ) {
    p.camera.x = (p.world.x || 0) - camX;
    p.camera.y = (p.world.y || 0) - CAM_H;
    p.camera.z = (p.world.z || 0) - camZ;
    p.screen.scale = camDepth / p.camera.z;
    p.screen.x = Math.round((W / 2) + (p.screen.scale * p.camera.x * W / 2));
    p.screen.y = Math.round((H / 2) - (p.screen.scale * p.camera.y * H / 2));
    p.screen.w = Math.round(p.screen.scale * ROAD * W / 2);
  }

  /* ---------------- drawing ---------------- */
  function poly(x1, y1, x2, y2, x3, y3, x4, y4, color) {
    x.fillStyle = color;
    x.beginPath();
    x.moveTo(x1, y1); x.lineTo(x2, y2); x.lineTo(x3, y3); x.lineTo(x4, y4);
    x.closePath(); x.fill();
  }

  function drawSky() {
    var g = x.createLinearGradient(0, 0, 0, H * 0.58);
    g.addColorStop(0, '#080416');
    g.addColorStop(0.5, '#1e0d38');
    g.addColorStop(1, '#4a1c4b');
    x.fillStyle = g;
    x.fillRect(0, 0, W, H * 0.58);

    x.fillStyle = '#ffffff';
    for (var i = 0; i < 70; i++) {
      var sx = (i * 137.5) % W, sy = (i * 47.3) % (H * 0.36);
      x.globalAlpha = 0.18 + ((i * 31) % 10) / 16;
      x.fillRect(sx, sy, 2, 2);
    }
    x.globalAlpha = 1;

    var mg = x.createRadialGradient(W * 0.74, H * 0.15, 20, W * 0.74, H * 0.15, 190);
    mg.addColorStop(0, 'rgba(255,225,190,.5)');
    mg.addColorStop(0.35, 'rgba(255,140,110,.13)');
    mg.addColorStop(1, 'rgba(255,120,90,0)');
    x.fillStyle = mg;
    x.fillRect(W * 0.4, 0, W * 0.6, H * 0.4);
    x.fillStyle = '#ffeccd';
    x.beginPath(); x.arc(W * 0.74, H * 0.15, 44, 0, 6.2832); x.fill();
    x.fillStyle = 'rgba(206,168,144,.4)';
    x.beginPath(); x.arc(W * 0.74 - 13, H * 0.15 - 7, 11, 0, 6.2832); x.fill();
    x.beginPath(); x.arc(W * 0.74 + 15, H * 0.15 + 12, 7, 0, 6.2832); x.fill();

    /* skyline */
    var horizon = H * 0.5;
    var shift = (pos * 0.0007) % 400;
    for (var b = -3; b < 16; b++) {
      var bx = b * 88 - shift;
      var bh = 46 + ((b * 53) % 7) * 20;
      x.fillStyle = '#140b26';
      x.fillRect(bx, horizon - bh, 64, bh);
      for (var wy = 0; wy < 3; wy++) {
        for (var wx = 0; wx < 3; wx++) {
          if (((b + wx + wy) % 3) === 0) {
            x.fillStyle = 'rgba(255,209,102,.45)';
            x.fillRect(bx + 8 + wx * 17, horizon - bh + 10 + wy * 15, 6, 6);
          }
        }
      }
    }
    x.fillStyle = '#180e2c';
    x.fillRect(0, horizon - 4, W, 6);
  }

  function segColor(seg, part) {
    if (part === 'grass') return seg.dark ? '#0b1a19' : '#0e211f';
    if (part === 'rumble') return seg.dark ? '#ff4d6d' : '#f2eeff';
    if (part === 'shoulder') return seg.dark ? '#241a3c' : '#2c2148';
    return seg.dark ? '#171427' : '#1c1830';
  }

  function renderSegment(seg) {
    var p1 = seg.p1.screen, p2 = seg.p2.screen;

    poly(0, p2.y, W, p2.y, W, p1.y, 0, p1.y, segColor(seg, 'grass'));

    var r1 = p1.w * 1.13, r2 = p2.w * 1.13;
    poly(p1.x - r1, p1.y, p1.x - p1.w, p1.y, p2.x - p2.w, p2.y, p2.x - r2, p2.y, segColor(seg, 'rumble'));
    poly(p1.x + p1.w, p1.y, p1.x + r1, p1.y, p2.x + r2, p2.y, p2.x + p2.w, p2.y, segColor(seg, 'rumble'));

    poly(p1.x - p1.w, p1.y, p1.x + p1.w, p1.y, p2.x + p2.w, p2.y, p2.x - p2.w, p2.y, segColor(seg, 'road'));

    if (seg.dark) {
      var l1 = (p1.w * 2) / LANES, l2 = (p2.w * 2) / LANES;
      for (var l = 1; l < LANES; l++) {
        var lx1 = p1.x - p1.w + l1 * l, lx2 = p2.x - p2.w + l2 * l;
        var lw1 = Math.max(0.6, p1.w * 0.014), lw2 = Math.max(0.3, p2.w * 0.014);
        poly(lx1 - lw1, p1.y, lx1 + lw1, p1.y, lx2 + lw2, p2.y, lx2 - lw2, p2.y, 'rgba(255,255,255,.5)');
      }
    }
  }

  function drawCarSprite(sx, sy, w, color, lit) {
    if (w < 2) return;
    var h = w * 0.74;
    x.fillStyle = 'rgba(0,0,0,.45)';
    x.fillRect(sx - w / 2 + 3, sy - h / 2 + 5, w, h);
    x.fillStyle = color;
    x.beginPath();
    if (x.roundRect) { x.roundRect(sx - w / 2, sy - h / 2, w, h, Math.max(1, w * 0.12)); x.fill(); }
    else x.fillRect(sx - w / 2, sy - h / 2, w, h);
    x.fillStyle = 'rgba(8,10,24,.85)';
    x.fillRect(sx - w * 0.32, sy - h * 0.34, w * 0.64, h * 0.28);
    x.fillStyle = lit ? '#ff3b52' : '#ffd9de';
    x.fillRect(sx - w * 0.4, sy + h * 0.14, w * 0.18, Math.max(1, h * 0.12));
    x.fillRect(sx + w * 0.22, sy + h * 0.14, w * 0.18, Math.max(1, h * 0.12));
  }

  function drawPlayer() {
    var bob = Math.sin(performance.now() / 95) * (1 + speed / MAX_SPEED * 2);
    var cx = W / 2 + playerX * 118;
    var cy = H * 0.845 + bob;
    var w = 168 + (speed / MAX_SPEED) * 12;
    var h = w * 0.5;

    x.fillStyle = 'rgba(0,0,0,.5)';
    x.beginPath(); x.ellipse(cx, cy + h * 0.44, w * 0.5, h * 0.16, 0, 0, 6.2832); x.fill();

    x.save();
    x.translate(cx, cy);
    x.rotate(carTilt * 0.06);

    x.fillStyle = '#241a3a';
    x.fillRect(-w * 0.46, -h * 0.5, w * 0.92, h * 0.12);
    x.fillRect(-w * 0.34, -h * 0.5, w * 0.06, h * 0.2);
    x.fillRect(w * 0.28, -h * 0.5, w * 0.06, h * 0.2);

    var bg = x.createLinearGradient(0, -h * 0.36, 0, h * 0.5);
    bg.addColorStop(0, '#49eeff');
    bg.addColorStop(1, '#16588a');
    x.fillStyle = bg;
    x.beginPath();
    if (x.roundRect) x.roundRect(-w * 0.44, -h * 0.36, w * 0.88, h * 0.86, 12);
    else x.rect(-w * 0.44, -h * 0.36, w * 0.88, h * 0.86);
    x.fill();

    x.fillStyle = 'rgba(6,10,22,.92)';
    x.beginPath();
    x.moveTo(-w * 0.3, -h * 0.3); x.lineTo(w * 0.3, -h * 0.3);
    x.lineTo(w * 0.22, -h * 0.04); x.lineTo(-w * 0.22, -h * 0.04);
    x.closePath(); x.fill();

    x.fillStyle = '#ff2d4f';
    x.fillRect(-w * 0.4, h * 0.06, w * 0.24, h * 0.12);
    x.fillRect(w * 0.16, h * 0.06, w * 0.24, h * 0.12);
    x.fillStyle = 'rgba(255,90,120,.4)';
    x.fillRect(-w * 0.38, h * 0.05, w * 0.2, h * 0.04);

    x.fillStyle = '#e8e6ff';
    x.fillRect(-w * 0.08, h * 0.1, w * 0.16, h * 0.09);

    if (speed > MAX_SPEED * 0.8 && phase === 'run') {
      x.fillStyle = 'rgba(56,232,255,' + (0.3 + Math.random() * 0.35) + ')';
      var fl = 12 + Math.random() * 26;
      x.beginPath();
      x.moveTo(-w * 0.16, h * 0.42); x.lineTo(w * 0.16, h * 0.42);
      x.lineTo(0, h * 0.42 + fl); x.closePath(); x.fill();
    }
    x.restore();
  }

  function render() {
    frameId++;
    x.save();
    if (shake > 0) x.translate((Math.random() - 0.5) * shake, (Math.random() - 0.5) * shake);

    drawSky();

    var base = findSegment(pos);
    var basePct = (pos % SEG) / SEG;
    var playerSeg = findSegment(pos + playerZ);
    var playerPct = ((pos + playerZ) % SEG) / SEG;
    var playerY = playerSeg.p1.world.y + (playerSeg.p2.world.y - playerSeg.p1.world.y) * playerPct;
    var maxy = H;
    var curveX = 0, curveDx = -(base.curve * basePct);
    var camY = playerY + CAM_H;

    for (var n = 0; n < DRAW; n++) {
      var seg = segments[(base.index + n) % segments.length];
      var looped = seg.index < base.index;
      seg.shown = false;

      project(seg.p1, playerX * ROAD - curveX, pos - (looped ? TRACK_LEN : 0));
      project(seg.p2, playerX * ROAD - curveX - curveDx, pos - (looped ? TRACK_LEN : 0));
      seg.p1.camera.y += CAM_H;
      seg.p2.camera.y += CAM_H;
      seg.p1.screen.y = Math.round((H / 2) - (seg.p1.screen.scale * (seg.p1.world.y - camY) * H / 2));
      seg.p2.screen.y = Math.round((H / 2) - (seg.p2.screen.scale * (seg.p2.world.y - camY) * H / 2));

      curveX += curveDx;
      curveDx += seg.curve;

      if (seg.p1.camera.z <= camDepth || seg.p2.screen.y >= seg.p1.screen.y || seg.p2.screen.y >= maxy) continue;

      renderSegment(seg);
      seg.shown = true;
      maxy = seg.p2.screen.y;
    }

    /* traffic, far to near, using the projection of the segment it sits on */
    var sorted = traffic.slice().sort(function (a, b) {
      var ra = a.z - pos; if (ra < -TRACK_LEN / 2) ra += TRACK_LEN;
      var rb = b.z - pos; if (rb < -TRACK_LEN / 2) rb += TRACK_LEN;
      return rb - ra;
    });
    for (var i = 0; i < sorted.length; i++) {
      var c = sorted[i];
      var rel = c.z - pos;
      if (rel < -TRACK_LEN / 2) rel += TRACK_LEN;
      if (rel < 200 || rel > DRAW * SEG * 0.92) continue;
      var cs = findSegment(c.z);
      if (!cs.shown) continue;
      var sc = camDepth / rel;
      var sx = W / 2 + sc * (c.offset * ROAD - (playerX * ROAD - 0)) * W / 2;
      var sy = H / 2 - sc * (cs.p1.world.y - camY) * H / 2;
      var sw = sc * ROAD * W / 2 * 0.34;
      if (sw < 2 || sy > H * 0.92) continue;
      drawCarSprite(sx, sy, sw, c.hit > 0 ? '#ffffff' : c.color, true);
    }

    for (var p = 0; p < particles.length; p++) {
      var pt = particles[p];
      x.globalAlpha = Math.max(0, Math.min(1, pt.life * 1.8));
      x.fillStyle = pt.color;
      x.beginPath(); x.arc(pt.x, pt.y, 7 + (1 - pt.life) * 14, 0, 6.2832); x.fill();
    }
    x.globalAlpha = 1;

    drawPlayer();

    /* speed streaks */
    if (speed > MAX_SPEED * 0.62) {
      x.strokeStyle = 'rgba(255,255,255,' + ((speed / MAX_SPEED - 0.62) * 0.6) + ')';
      x.lineWidth = 2;
      for (var s = 0; s < 12; s++) {
        var ang = (s / 12) * 6.2832 + performance.now() / 1100;
        var r0 = 240 + (s % 4) * 46;
        x.beginPath();
        x.moveTo(W / 2 + Math.cos(ang) * r0, H * 0.52 + Math.sin(ang) * r0 * 0.75);
        x.lineTo(W / 2 + Math.cos(ang) * (r0 + 80), H * 0.52 + Math.sin(ang) * (r0 + 80) * 0.75);
        x.stroke();
      }
    }

    if (countdown > 0 && phase === 'run') {
      x.save();
      x.textAlign = 'center';
      x.font = '900 140px -apple-system,Segoe UI,Roboto,sans-serif';
      x.fillStyle = countdown <= 0.9 ? '#8ef0c0' : '#ffd166';
      x.shadowColor = '#ff4d6d'; x.shadowBlur = 28;
      var label = countdown <= 0.9 ? 'GO' : String(Math.min(3, Math.ceil(countdown) - 1));
      x.fillText(label, W / 2, H * 0.46);
      x.restore();
    }
    x.restore();
    K.draw(x);
  }

  function loop(ts) {
    if (!loop.last) loop.last = ts;
    var dt = Math.min(ts - loop.last, 50) / 1000;
    loop.last = ts;
    update(dt);
    render();
    K.update(dt);
    requestAnimationFrame(loop);
  }

  /* ---------------- input ---------------- */
  var keys = { left: false, right: false, brake: false };

  function posX(e) {
    var r = cv.getBoundingClientRect();
    return ((e.clientX - r.left) / r.width) * W;
  }
  cv.addEventListener('pointerdown', function (e) {
    steer = (posX(e) - W / 2) / (W / 2);
    try { cv.setPointerCapture(e.pointerId); } catch (err) {}
  });
  cv.addEventListener('pointermove', function (e) {
    if (e.buttons === 0) return;
    steer = (posX(e) - W / 2) / (W / 2);
  });
  cv.addEventListener('pointerup', function () { steer = 0; });

  document.addEventListener('keydown', function (e) {
    var k = e.key.toLowerCase();
    if (k === 'arrowleft' || k === 'a') { keys.left = true; e.preventDefault(); }
    if (k === 'arrowright' || k === 'd') { keys.right = true; e.preventDefault(); }
    if (k === 'arrowdown' || k === 's') { keys.brake = true; e.preventDefault(); }
    if (k === 'enter' && phase === 'over') reset();
  });
  document.addEventListener('keyup', function (e) {
    var k = e.key.toLowerCase();
    if (k === 'arrowleft' || k === 'a') keys.left = false;
    if (k === 'arrowright' || k === 'd') keys.right = false;
    if (k === 'arrowdown' || k === 's') keys.brake = false;
  });

  again.addEventListener('click', reset);
  K.wireSound();

  var hintEl = document.querySelector('.phint');
  if (hintEl) hintEl.textContent = 'Drag left or right to steer · arrow keys on a keyboard · hold ↓ to brake';

  reset();
  requestAnimationFrame(loop);
})();
