/* Sky Hop — a paper glider over a sunset city.
 *
 * Tap (or click, or Space) to lift, let go and gravity takes you back. Thread
 * the gap between the shard towers, catch thermals to climb for free, and
 * collect the gold coins hanging in the gaps. Three hearts: a tower costs one,
 * and the run ends when they are gone.
 *
 * Wide 1600×900 canvas so the game fills a laptop screen.
 */
(function () {
  'use strict';

  var K = window.Kit;
  var cv = document.getElementById('c');
  var x = cv.getContext('2d');
  var W = 1600, H = 900;
  cv.width = W; cv.height = H;

  var scoreEl = document.getElementById('score');
  var livesEl = document.getElementById('lives');
  var bestEl = document.getElementById('best');
  var ov = document.getElementById('ov');
  var ovScore = document.getElementById('ovScore');
  var ovTitle = document.getElementById('ovTitle');
  var ovNote = document.getElementById('ovNote');
  var again = document.getElementById('again');
  var KEY = 'mdn:best:sky-hop';

  var best = 0;
  try { best = parseInt(localStorage.getItem(KEY) || '0', 10) || 0; } catch (e) {}
  if (bestEl) bestEl.textContent = best;

  var G = 1320, LIFT = -470, MAXFALL = 900;
  var glider, gates, coins, thermals, clouds, far, mid, near, birds;
  var score, hearts, alive, speed, gapH, spawnX, invuln, flash, hintT, lastMiss;

  /* ---------------- the world ---------------- */
  function makeSkyline(rows, colour, w) {
    var list = [], px = -w;
    while (px < W + w) {
      var bw = w * (0.55 + Math.random() * 0.9);
      list.push({
        x: px, w: bw, h: rows * (0.35 + Math.random() * 0.65),
        roof: Math.random() < 0.3 ? 'point' : 'flat',
        color: colour, win: Math.random() < 0.5
      });
      px += bw * (0.7 + Math.random() * 0.5);
    }
    return list;
  }

  function makeClouds() {
    clouds = [];
    for (var i = 0; i < 9; i++) {
      clouds.push({
        x: Math.random() * W, y: 60 + Math.random() * 380,
        s: 0.5 + Math.random() * 1.2, a: 0.06 + Math.random() * 0.12,
        d: 0.12 + Math.random() * 0.3
      });
    }
  }

  function makeBirds() {
    birds = [];
    for (var i = 0; i < 7; i++) {
      birds.push({ x: Math.random() * W, y: 120 + Math.random() * 220, p: Math.random() * 6.28, d: 0.25 + Math.random() * 0.4, s: 0.7 + Math.random() * 0.7 });
    }
  }

  function addGate(px) {
    var margin = 90;
    var top = margin + Math.random() * (H - gapH - margin * 2);
    gates.push({
      x: px, w: 148, gapY: top, gapH: gapH, passed: false, hit: false,
      seed: Math.random() * 100, hue: Math.random() < 0.5 ? 0 : 1
    });
    var n = 2 + Math.floor(Math.random() * 2);
    for (var i = 0; i < n; i++) {
      coins.push({
        x: px + 74, y: top + gapH * (0.25 + i * 0.5 + (Math.random() - 0.5) * 0.2),
        r: 17, got: false, spin: Math.random() * 6.28
      });
    }
    if (Math.random() < 0.42) {
      thermals.push({
        x: px + 210 + Math.random() * 180, y: 250 + Math.random() * 400,
        r: 86, life: 0, cool: 0
      });
    }
  }

  function reset() {
    glider = { x: 300, y: H * 0.46, vy: 0, rot: 0, trail: [] };
    gates = []; coins = []; thermals = [];
    score = 0; hearts = 3; alive = true;
    speed = 360; gapH = 330; spawnX = W + 220;
    invuln = 0; flash = 0; hintT = 3.4; lastMiss = 0;
    K.reset();
    if (scoreEl) scoreEl.textContent = '0';
    if (livesEl) livesEl.textContent = '3';
    if (ov) ov.classList.add('hide');
    far = makeSkyline(150, 'rgba(72,41,110,.85)', 150);
    mid = makeSkyline(205, 'rgba(45,26,78,.9)', 190);
    near = makeSkyline(170, 'rgba(23,13,44,.96)', 210);
    makeClouds(); makeBirds();
    for (var i = 0; i < 3; i++) addGate(W * 0.78 + i * 470);
    hintT = 3.4;
  }

  function syncHud() {
    if (scoreEl) scoreEl.textContent = String(score);
    if (livesEl) livesEl.textContent = String(hearts);
    if (bestEl) bestEl.textContent = String(best);
  }

  function over() {
    alive = false;
    K.fx('lose');
    K.shake(20);
    K.haptic(40);
    K.burst(glider.x, glider.y, 34, { color: '#ffb066', speed: 10, life: 0.9, gravity: 6 });
    flash = 1;
    if (score > best) {
      best = score;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
    }
    syncHud();
    if (ovTitle) ovTitle.textContent = 'Down';
    if (ovScore) ovScore.textContent = String(score);
    if (ovNote) ovNote.textContent = score === 1 ? 'gate cleared' : 'gates cleared';
    if (ov) ov.classList.remove('hide');
  }

  function hurt() {
    if (invuln > 0 || !alive) return;
    hearts -= 1;
    invuln = 1.9;
    K.fx('hit'); K.shake(16); K.haptic(28);
    K.burst(glider.x + 26, glider.y, 16, { color: '#ff5f7a', speed: 7, life: 0.6 });
    /* the glider keeps its lane: a hit costs a heart and a little height,
       never its place on the screen, or the gates could never be reached */
    glider.vy = -180;
    syncHud();
    if (hearts <= 0) over();
  }

  function flap() {
    if (!alive) return;
    glider.vy = LIFT;   /* every tap is the same lift, falling or rising */
    K.fx('jump');
    K.burst(glider.x - 24, glider.y + 10, 5, { color: '#ffd9a0', speed: 2.6, life: 0.35, size: 2.2, gravity: 2 });
    flap.t = 0;
    K.haptic(5);
  }
  flap.t = 1;

  /* ---------------- loop ---------------- */
  var last = 0;
  function loop(ts) {
    if (!last) last = ts;
    var dt = Math.min(ts - last, 46) / 1000;
    last = ts;
    step(dt);
    draw(ts);
    K.update(dt);
    if (flash > 0) flash = Math.max(0, flash - dt * 2.4);
    requestAnimationFrame(loop);
  }

  function step(dt) {
    var i, g;
    if (hintT > 0) hintT -= dt;
    if (invuln > 0) invuln = Math.max(0, invuln - dt);
    if (flap.t < 1) flap.t = Math.min(1, flap.t + dt * 3.2);

    /* scenery drifts even after a crash, so the sky never freezes */
    var drift = (alive ? speed : speed * 0.25) * dt;
    var layerSpeed = [0.06, 0.16, 0.42];
    var layers = [far, mid, near];
    for (var L = 0; L < 3; L++) {
      var arr = layers[L], sp = drift * layerSpeed[L];
      for (i = 0; i < arr.length; i++) {
        arr[i].x -= sp;
        if (arr[i].x + arr[i].w < -40) {
          var right = 0;
          for (var q = 0; q < arr.length; q++) right = Math.max(right, arr[q].x + arr[q].w);
          arr[i].x = right + 10;
          arr[i].w = arr[i].w;
          arr[i].h = (L === 0 ? 150 : L === 1 ? 205 : 170) * (0.35 + Math.random() * 0.65);
        }
      }
    }
    for (i = 0; i < clouds.length; i++) {
      clouds[i].x -= drift * clouds[i].d;
      if (clouds[i].x < -320) { clouds[i].x = W + 200; clouds[i].y = 60 + Math.random() * 380; }
    }
    for (i = 0; i < birds.length; i++) {
      birds[i].x -= drift * birds[i].d * 0.6;
      birds[i].p += dt * 6;
      if (birds[i].x < -60) { birds[i].x = W + 80; birds[i].y = 120 + Math.random() * 240; }
    }

    if (!alive) return;

    /* flight */
    glider.vy = Math.min(MAXFALL, glider.vy + G * dt);
    var lift = 0;
    for (i = 0; i < thermals.length; i++) {
      var th = thermals[i];
      th.x -= drift;
      th.life += dt;
      if (Math.hypot(glider.x - th.x, glider.y - th.y) < th.r) lift -= 1750;
    }
    glider.y += glider.vy * dt;
    if (lift) glider.y += lift * dt;
    glider.rot += ((glider.vy / 1400) - glider.rot) * Math.min(1, dt * 9);

    /* trail */
    glider.trail.push({ x: glider.x - 26, y: glider.y, a: 1 });
    if (glider.trail.length > 26) glider.trail.shift();
    for (i = 0; i < glider.trail.length; i++) glider.trail[i].a -= dt * 1.6;

    /* gates */
    for (i = gates.length - 1; i >= 0; i--) {
      g = gates[i];
      g.x -= speed * dt;
      if (!g.passed && g.x + g.w < glider.x) {
        g.passed = true;
        score += 1;
        K.fx('point');
        K.pop(glider.x + 40, glider.y - 26, '+' + score, '#ffd9a0', 24);
        syncHud();
        if (score % 5 === 0) {
          gapH = Math.max(232, gapH - 12);
          speed = Math.min(620, speed + 14);
        }
      }
      if (g.x + g.w < -60) gates.splice(i, 1);
    }
    var tail = gates.length ? gates[gates.length - 1].x : W;
    if (tail < W + 620) addGate(tail + 430 + Math.random() * 80);

    /* collisions with the shard towers */
    var rad = 21;
    for (i = 0; i < gates.length; i++) {
      g = gates[i];
      if (glider.x + rad > g.x && glider.x - rad < g.x + g.w) {
        if (glider.y - rad < g.gapY || glider.y + rad > g.gapY + g.gapH) {
          if (!g.hit) g.hit = true;
          hurt();
          break;
        }
      }
    }

    /* coins */
    for (i = coins.length - 1; i >= 0; i--) {
      var c = coins[i];
      c.x -= speed * dt;
      c.spin += dt * 4;
      if (!c.got && Math.hypot(glider.x - c.x, glider.y - c.y) < rad + c.r) {
        c.got = true;
        score += 1;
        K.fx('eat');
        K.pop(c.x, c.y - 18, '+1', '#ffcf5c', 20);
        syncHud();
      }
      if (c.x < -40 || (c.got && c.x < glider.x - 60)) coins.splice(i, 1);
    }

    /* thermals scroll out */
    for (i = thermals.length - 1; i >= 0; i--) if (thermals[i].x < -200) thermals.splice(i, 1);

    /* bounds */
    if (glider.y + rad > H - 10) {
      glider.y = H - 10 - rad; glider.vy = 0;
      var wasHurt = hearts;
      hurt();
      /* do not punish a low flight twice in a row: bounce back up to the middle */
      if (hearts > 0 && hearts < wasHurt) { glider.y = H * 0.66; glider.vy = -430; K.pop(glider.x, glider.y - 40, 'LIFT!', '#ffd9a0', 22); }
    }
    if (glider.y - rad < 12) { glider.y = 12 + rad; glider.vy = Math.max(glider.vy, 90); }
    if (glider.x < 150) glider.x += 40 * dt;

    if (Math.random() < 0.4) {
      K.spawn(glider.x - 20, glider.y + 6, { vx: -1.2, vy: 0.2, life: 0.5, size: 1.8, color: '#ffd9a0', gravity: 1 });
    }
  }

  /* ---------------- drawing ---------------- */
  function skylineRows(arr, baseY) {
    for (var i = 0; i < arr.length; i++) {
      var b = arr[i];
      x.fillStyle = b.color;
      x.fillRect(b.x, baseY - b.h, b.w, b.h + 4);
      if (b.roof === 'point') {
        x.beginPath();
        x.moveTo(b.x - 3, baseY - b.h);
        x.lineTo(b.x + b.w / 2, baseY - b.h - b.w * 0.28);
        x.lineTo(b.x + b.w + 3, baseY - b.h);
        x.closePath(); x.fill();
      }
      if (b.win) {
        x.fillStyle = 'rgba(255,196,120,.20)';
        for (var wy = baseY - b.h + 22; wy < baseY - 18; wy += 34) {
          for (var wx = b.x + 12; wx < b.x + b.w - 14; wx += 26) {
            if ((Math.round(wx + wy) % 7) < 2) x.fillRect(wx, wy, 7, 10);
          }
        }
      }
    }
  }

  function draw(ts) {
    var t = ts / 1000;

    /* dusk sky: deep indigo up top, molten horizon */
    var sky = x.createLinearGradient(0, 0, 0, H);
    sky.addColorStop(0, '#150c33');
    sky.addColorStop(0.28, '#37165a');
    sky.addColorStop(0.5, '#7c2a63');
    sky.addColorStop(0.66, '#cf4f53');
    sky.addColorStop(0.78, '#f7894a');
    sky.addColorStop(0.88, '#ffc98a');
    sky.addColorStop(1, '#3a1a35');
    x.fillStyle = sky;
    x.fillRect(0, 0, W, H);

    /* sun low over the horizon */
    var sunY = H * 0.8;
    var halo = x.createRadialGradient(W * 0.68, sunY, 30, W * 0.68, sunY, 430);
    halo.addColorStop(0, 'rgba(255,214,140,.85)');
    halo.addColorStop(0.35, 'rgba(255,150,90,.30)');
    halo.addColorStop(1, 'rgba(255,120,80,0)');
    x.fillStyle = halo;
    x.fillRect(0, 0, W, H);
    x.fillStyle = '#ffe0a3';
    x.beginPath(); x.arc(W * 0.68, sunY, 92, 0, 6.2832); x.fill();

    /* stars near the top */
    x.fillStyle = 'rgba(255,255,255,.55)';
    for (var s = 0; s < 40; s++) {
      var sx = (s * 173 + t * 6) % W, sy = 20 + ((s * 97) % 260);
      x.globalAlpha = 0.15 + ((s * 37) % 10) / 22;
      x.fillRect(sx, sy, 2, 2);
    }
    x.globalAlpha = 1;

    /* clouds */
    for (var c = 0; c < clouds.length; c++) {
      var cl = clouds[c];
      x.globalAlpha = cl.a;
      x.fillStyle = '#ffe6c4';
      x.beginPath();
      x.ellipse(cl.x, cl.y, 120 * cl.s, 26 * cl.s, 0, 0, 6.2832);
      x.ellipse(cl.x + 60 * cl.s, cl.y - 14 * cl.s, 80 * cl.s, 20 * cl.s, 0, 0, 6.2832);
      x.ellipse(cl.x - 70 * cl.s, cl.y + 6 * cl.s, 70 * cl.s, 16 * cl.s, 0, 0, 6.2832);
      x.fill();
    }
    x.globalAlpha = 1;

    /* birds */
    x.strokeStyle = 'rgba(40,18,44,.55)';
    x.lineWidth = 2.4;
    for (var b = 0; b < birds.length; b++) {
      var bd = birds[b], wing = Math.sin(bd.p) * 7 * bd.s;
      x.beginPath();
      x.moveTo(bd.x - 11 * bd.s, bd.y + wing);
      x.quadraticCurveTo(bd.x, bd.y - 5 * bd.s, bd.x + 11 * bd.s, bd.y + wing);
      x.stroke();
    }

    /* three layers of city, back to front */
    var haze = x.createLinearGradient(0, H * 0.55, 0, H);
    haze.addColorStop(0, 'rgba(255,170,110,0)');
    haze.addColorStop(0.55, 'rgba(255,158,104,.22)');
    haze.addColorStop(1, 'rgba(255,120,90,.34)');
    x.fillStyle = haze;
    x.fillRect(0, H * 0.55, W, H * 0.45);

    skylineRows(far, H * 0.86);
    skylineRows(mid, H * 0.94);

    /* thermals: warm rising spirals */
    for (var h = 0; h < thermals.length; h++) {
      var th = thermals[h];
      x.save();
      x.globalAlpha = 0.5 + 0.12 * Math.sin(th.life * 6);
      x.strokeStyle = '#ffd9a0';
      x.lineWidth = 3;
      for (var k = 0; k < 3; k++) {
        x.beginPath();
        x.ellipse(th.x, th.y + k * 26, th.r * (0.7 + k * 0.1), 18, 0, 0, 6.2832);
        x.stroke();
      }
      x.globalAlpha = 0.16;
      x.fillStyle = '#ffcf5c';
      x.beginPath(); x.ellipse(th.x, th.y + 26, th.r, 90, 0, 0, 6.2832); x.fill();
      x.restore();
    }

    /* shard towers */
    for (var i = 0; i < gates.length; i++) {
      var g = gates[i];
      drawTower(g.x, 0, g.w, g.gapY, g.seed, true);
      drawTower(g.x, g.gapY + g.gapH, g.w, H - g.gapY - g.gapH, g.seed, false);
      var glow = x.createLinearGradient(g.x, g.gapY, g.x, g.gapY + g.gapH);
      glow.addColorStop(0, 'rgba(255,196,120,.30)');
      glow.addColorStop(0.5, 'rgba(255,196,120,.05)');
      glow.addColorStop(1, 'rgba(255,196,120,.30)');
      x.fillStyle = glow;
      x.fillRect(g.x + 6, g.gapY, g.w - 12, g.gapH);
      /* gap rim light */
      x.strokeStyle = 'rgba(255,207,140,.85)';
      x.lineWidth = 4;
      x.beginPath(); x.moveTo(g.x + 4, g.gapY); x.lineTo(g.x + g.w - 4, g.gapY); x.stroke();
      x.beginPath(); x.moveTo(g.x + 4, g.gapY + g.gapH); x.lineTo(g.x + g.w - 4, g.gapY + g.gapH); x.stroke();
    }

    /* coins */
    for (var m = 0; m < coins.length; m++) {
      var co = coins[m];
      if (co.got) continue;
      var wob = Math.abs(Math.cos(co.spin)) * 0.85 + 0.15;
      x.save();
      x.translate(co.x, co.y + Math.sin(t * 3 + co.spin) * 4);
      x.shadowColor = '#ffc94d'; x.shadowBlur = 12;
      x.fillStyle = '#ffcf5c';
      x.beginPath(); x.ellipse(0, 0, co.r * wob, co.r, 0, 0, 6.2832); x.fill();
      x.shadowBlur = 0;
      x.fillStyle = '#fff3c4';
      x.beginPath(); x.ellipse(0, 0, co.r * wob * 0.5, co.r * 0.5, 0, 0, 6.2832); x.fill();
      x.restore();
    }

    fillSkylineNear();

    drawGlider(t);

    K.draw(x);

    if (hintT > 0) {
      x.save();
      x.globalAlpha = Math.min(1, hintT);
      x.fillStyle = 'rgba(20,10,32,.55)';
      x.beginPath(); x.roundRect ? x.roundRect(W / 2 - 250, H * 0.62, 500, 66, 33) : x.rect(W / 2 - 250, H * 0.62, 500, 66);
      x.fill();
      x.fillStyle = '#ffe9c9';
      x.font = '700 26px -apple-system,Segoe UI,Roboto,sans-serif';
      x.textAlign = 'center';
      x.fillText('Tap, click or press Space to lift', W / 2, H * 0.62 + 42);
      x.restore();
    }

    if (flash > 0) {
      x.fillStyle = 'rgba(255,90,110,' + (flash * 0.35).toFixed(3) + ')';
      x.fillRect(0, 0, W, H);
    }
  }

  function fillSkylineNear() {
    skylineRows(near, H + 6);
  }

  function drawTower(px, py, w, h, seed, top) {
    if (h <= 0) return;
    var g = x.createLinearGradient(px, 0, px + w, 0);
    g.addColorStop(0, '#2a1a3f');
    g.addColorStop(0.35, '#3b2450');
    g.addColorStop(0.75, '#241634');
    g.addColorStop(1, '#1a1029');
    x.fillStyle = g;
    x.beginPath();
    if (top) {
      x.moveTo(px, py + h);
      x.lineTo(px + 6, py + 26);
      x.lineTo(px + w * 0.5, py);
      x.lineTo(px + w - 6, py + 26);
      x.lineTo(px + w, py + h);
    } else {
      x.moveTo(px, py);
      x.lineTo(px + w, py);
      x.lineTo(px + w - 8, py + h);
      x.lineTo(px + 8, py + h);
    }
    x.closePath();
    x.fill();

    /* rim light on the sun side */
    x.strokeStyle = 'rgba(255,168,104,.55)';
    x.lineWidth = 2.5;
    x.beginPath();
    x.moveTo(px + w, py);
    x.lineTo(px + w - 8, py + h);
    x.stroke();

    /* few lit windows */
    x.fillStyle = 'rgba(255,205,140,.16)';
    for (var wy = py + 60; wy < py + h - 30; wy += 52) {
      if ((Math.round(wy + seed) % 3) === 0) continue;
      x.fillRect(px + w * 0.34, wy, 9, 16);
      x.fillRect(px + w * 0.56, wy, 9, 16);
    }
  }

  function drawGlider(t) {
    var blink = invuln > 0 && Math.floor(invuln * 12) % 2 === 0;

    /* ribbon trail */
    x.save();
    for (var i = 0; i < glider.trail.length; i++) {
      var p = glider.trail[i];
      if (p.a <= 0) continue;
      x.globalAlpha = Math.max(0, p.a) * 0.5;
      x.fillStyle = i % 4 === 0 ? '#ff5f7a' : '#ffd9a0';
      x.beginPath();
      x.arc(p.x, p.y + Math.sin(i * 0.7 + t * 6) * 6, 3.2, 0, 6.2832);
      x.fill();
    }
    x.restore();

    if (blink) return;

    x.save();
    x.translate(glider.x, glider.y);
    x.rotate(glider.rot * 0.5);
    x.scale(1.3, 1.3);
    x.shadowColor = '#ffd9a0';
    x.shadowBlur = 26;

    /* paper glider */
    x.fillStyle = '#fff7ec';
    x.beginPath();
    x.moveTo(-30, 0);
    x.lineTo(34, -15);
    x.lineTo(8, 2);
    x.lineTo(34, 15);
    x.closePath();
    x.fill();

    x.shadowBlur = 0;
    x.fillStyle = '#ffcf5c';
    x.beginPath();
    x.moveTo(6, 1);
    x.lineTo(20, -7);
    x.lineTo(12, 2);
    x.closePath();
    x.fill();

    /* little cockpit light */
    x.fillStyle = 'rgba(255,95,122,.9)';
    x.beginPath(); x.arc(-14, 0, 3.4, 0, 6.2832); x.fill();
    x.restore();
  }

  /* ---------------- input ---------------- */
  function press(ev) {
    if (ev && ev.preventDefault) ev.preventDefault();
    flap();
  }
  ['pointerdown', 'touchstart'].forEach(function (ev) {
    document.addEventListener(ev, function (e) {
      var el = e.target;
      if (el && el.closest && el.closest('a,button')) return;
      press(e);
    }, { passive: false });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === ' ' || e.key === 'ArrowUp' || e.key === 'w' || e.key === 'W') { e.preventDefault(); flap(); }
    else if ((e.key === 'Enter' || e.key === 'r' || e.key === 'R') && !alive) reset();
  });

  if (again) again.addEventListener('click', reset);
  window.MDN = { restart: reset, state: function () {
    return { score: score, hearts: hearts, alive: alive, speed: Math.round(speed),
      gateX: gates.map(function (g) { return Math.round(g.x); }), x: Math.round(glider.x), y: Math.round(glider.y), passed: gates.map(function (g) { return g.passed; }),
      next: (function () { for (var k = 0; k < gates.length; k++) if (gates[k].x + gates[k].w > glider.x) return { x: Math.round(gates[k].x), gapY: Math.round(gates[k].gapY), gapH: Math.round(gates[k].gapH) }; return null; })() };
  } };
  if (K) K.wireSound();

  reset();
  syncHud();
  requestAnimationFrame(loop);
})();
