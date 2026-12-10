/* Prism Reaper — a 2026 arena shooter from MD Nexa.
 *
 * A white prism craft sits in a dark grid. Enemies pour in from the edges and
 * your cannon fires on its own at the nearest one: you only steer, dash and
 * decide when the prism charge goes off. Every kill fills the charge bar; when
 * it is full the next hit unleashes a shockwave that clears the arena.
 *
 * Keys: WASD / arrows to move, Space or Shift to dash, P to pause.
 * Touch: drag anywhere to move — the ship follows your finger.
 */
(function () {
  'use strict';

  var K = window.Kit || { reset: function () {}, update: function () {}, draw: function () {},
    burst: function () {}, spawn: function () {}, pop: function () {}, fx: function () {},
    shake: function () {}, haptic: function () {}, tone: function () {} };

  var cv = document.getElementById('c');
  var x = cv.getContext('2d');
  var W = 1600, H = 900;
  cv.width = W; cv.height = H;

  /* The stage fills the screen, the world keeps 16:9: scale to fit and letterbox,
     so a portrait phone shows a smaller board instead of a stretched one. */
  var view = { s: 1, ox: 0, oy: 0 };
  function resize() {
    var rect = cv.getBoundingClientRect();
    var dpr = Math.min(2, window.devicePixelRatio || 1);
    var w = Math.max(1, Math.round(rect.width * dpr));
    var h = Math.max(1, Math.round(rect.height * dpr));
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
    view.s = Math.min(w / W, h / H);
    view.ox = (w - W * view.s) / 2;
    view.oy = (h - H * view.s) / 2;
  }
  window.addEventListener('resize', resize);
  window.addEventListener('orientationchange', resize);

  var scoreEl = document.getElementById('score');
  var waveEl = document.getElementById('wave');
  var bestEl = document.getElementById('best');
  var ov = document.getElementById('ov');
  var ovScore = document.getElementById('ovScore');
  var ovTitle = document.getElementById('ovTitle');
  var ovNote = document.getElementById('ovNote');
  var again = document.getElementById('again');
  var KEY = 'mdn:best:prism-reaper';

  var best = 0;
  try { best = parseInt(localStorage.getItem(KEY) || '0', 10) || 0; } catch (e) {}
  if (bestEl) bestEl.textContent = best;

  var COLORS = ['#ff4fd8', '#38e8ff', '#ffd166', '#7cff9b'];
  var player, shots, foes, sparks, stars, score, wave, hp, alive, time, spawnT, waveT,
      combo, comboT, charge, burstT, dashT, dashCd, invuln, hintT, paused, last, shakeFlash;

  function reset() {
    player = { x: W * 0.5, y: H * 0.5, r: 20, vx: 0, vy: 0, aim: 0, trail: [] };
    shots = []; foes = []; sparks = []; stars = [];
    score = 0; wave = 1; hp = 3; alive = true; time = 0;
    spawnT = 0.6; waveT = 0; combo = 1; comboT = 0; charge = 0; burstT = 0;
    dashT = 0; dashCd = 0; invuln = 0; hintT = 4.2; paused = false; shakeFlash = 0;
    K.reset();
    for (var i = 0; i < 90; i++) {
      stars.push({ x: Math.random() * W, y: Math.random() * H, z: 0.2 + Math.random() * 0.8, a: Math.random() });
    }
    syncHud();
    if (ov) ov.classList.add('hide');
  }

  function syncHud() {
    if (scoreEl) scoreEl.textContent = String(score);
    if (waveEl) waveEl.textContent = String(wave);
    if (bestEl) bestEl.textContent = String(best);
  }

  /* ------------------------------- enemies ------------------------------- */
  function spawnFoe() {
    var edge = Math.floor(Math.random() * 4);
    var px = edge === 0 ? -40 : edge === 1 ? W + 40 : Math.random() * W;
    var py = edge === 2 ? -40 : edge === 3 ? H + 40 : Math.random() * H;
    var roll = Math.random();
    var kind = roll < 0.52 ? 'drifter' : roll < 0.82 ? 'dart' : 'tank';
    if (wave < 3 && kind === 'tank') kind = 'drifter';
    var base = 62 + wave * 9;
    foes.push({
      x: px, y: py, kind: kind,
      r: kind === 'tank' ? 30 : kind === 'dart' ? 15 : 21,
      vx: 0, vy: 0, speed: base * (kind === 'dart' ? 1.45 : kind === 'tank' ? 0.7 : 1),
      hp: kind === 'tank' ? 3 + Math.floor(wave / 3) : 1,
      color: COLORS[(Math.random() * COLORS.length) | 0],
      spin: Math.random() * 6.28, born: time, chargeT: 0
    });
  }

  /* -------------------------------- combat ------------------------------- */
  function shoot(dt) {
    var target = null, bd = 1e9;
    for (var i = 0; i < foes.length; i++) {
      var d = (foes[i].x - player.x) * (foes[i].x - player.x) + (foes[i].y - player.y) * (foes[i].y - player.y);
      if (d < bd) { bd = d; target = foes[i]; }
    }
    if (!target) return;
    player.aim = Math.atan2(target.y - player.y, target.x - player.x);
    player.fireT = (player.fireT || 0) - dt;
    if (player.fireT > 0) return;
    player.fireT = Math.max(0.085, 0.19 - wave * 0.008);
    var sp = 1150;
    shots.push({
      x: player.x + Math.cos(player.aim) * 26, y: player.y + Math.sin(player.aim) * 26,
      vx: Math.cos(player.aim) * sp, vy: Math.sin(player.aim) * sp,
      life: 1.1, r: 6
    });
    K.tone(880, 0.035, { type: 'square', vol: 0.05, to: 660 });
  }

  function killFoe(f, big) {
    K.burst(f.x, f.y, big ? 26 : 14, { color: f.color, speed: big ? 620 : 420, life: 0.7, gravity: 40 });
    var gain = Math.round((f.kind === 'tank' ? 30 : f.kind === 'dart' ? 14 : 10) * combo);
    score += gain;
    K.pop(f.x, f.y - 8, '+' + gain, f.color, 26);
    K.fx('break');
    K.haptic(12);
    combo = Math.min(9, combo + 0.25);
    comboT = 2.4;
    charge = Math.min(1, charge + 0.055);
    if (charge >= 1 && burstT <= 0) {
      burstT = 0.45;
    }
    syncHud();
  }

  function prismBurst() {
    burstT = 0;
    charge = 0;
    K.shake(22);
    K.fx('bomb');
    K.haptic(60);
    shakeFlash = 1;
    for (var i = foes.length - 1; i >= 0; i--) {
      var f = foes[i];
      score += 20;
      K.burst(f.x, f.y, 22, { color: '#fff6c9', speed: 700, life: 0.8 });
      foes.splice(i, 1);
    }
    shots.length = 0;
    syncHud();
  }

  function hurt() {
    if (invuln > 0 || !alive) return;
    hp -= 1;
    invuln = 1.5;
    combo = 1;
    K.shake(18);
    K.fx('hit');
    K.haptic(45);
    K.burst(player.x, player.y, 18, { color: '#ff5f7a', speed: 460, life: 0.6 });
    if (hp <= 0) over();
    syncHud();
  }

  function over() {
    alive = false;
    K.fx('lose');
    K.shake(24);
    K.burst(player.x, player.y, 40, { color: '#38e8ff', speed: 700, life: 1 });
    if (score > best) {
      best = score;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
    }
    if (ovTitle) ovTitle.textContent = 'Overrun';
    if (ovScore) ovScore.textContent = String(score);
    if (ovNote) ovNote.textContent = 'wave ' + wave;
    if (ov) ov.classList.remove('hide');
    syncHud();
  }

  /* -------------------------------- input -------------------------------- */
  var keys = {}, pointer = null;
  document.addEventListener('keydown', function (e) {
    keys[e.key.toLowerCase()] = true;
    if (e.key === ' ') { e.preventDefault(); dash(); }
    if (e.key === 'Shift') dash();
    if ((e.key === 'p' || e.key === 'P') && alive) paused = !paused;
    if ((e.key === 'Enter' || e.key === 'r' || e.key === 'R') && !alive) reset();
  });
  document.addEventListener('keyup', function (e) { keys[e.key.toLowerCase()] = false; });

  function place(ev) {
    var rect = cv.getBoundingClientRect();
    pointer = {
      x: ((ev.clientX - rect.left) / rect.width * cv.width - view.ox) / view.s,
      y: ((ev.clientY - rect.top) / rect.height * cv.height - view.oy) / view.s
    };
  }
  cv.addEventListener('pointerdown', function (e) {
    if (e.target.closest && e.target.closest('a,button')) return;
    cv.setPointerCapture && cv.setPointerCapture(e.pointerId);
    place(e);
    if (evDevDouble()) dash();
  });
  cv.addEventListener('pointermove', function (e) { if (pointer && e.buttons !== undefined) place(e); });
  cv.addEventListener('pointerup', function () { pointer = null; });
  cv.addEventListener('pointerleave', function () { pointer = null; });

  var lastTap = 0;
  function evDevDouble() {
    var now = performance.now();
    var dbl = now - lastTap < 260;
    lastTap = now;
    if (dbl) dash();
    return false;
  }

  function dash() {
    if (!alive || dashCd > 0 || paused) return;
    var ax = 0, ay = 0;
    if (keys['a'] || keys['arrowleft']) ax -= 1;
    if (keys['d'] || keys['arrowright']) ax += 1;
    if (keys['w'] || keys['arrowup']) ay -= 1;
    if (keys['s'] || keys['arrowdown']) ay += 1;
    if (!ax && !ay && pointer) {
      ax = pointer.x - player.x; ay = pointer.y - player.y;
    }
    var m = Math.hypot(ax, ay) || 1;
    player.vx = ax / m * 2000;
    player.vy = ay / m * 2000;
    dashT = 0.16;
    dashCd = 0.85;
    invuln = Math.max(invuln, 0.28);
    K.fx('jump');
    K.haptic(14);
  }

  /* --------------------------------- loop -------------------------------- */
  function loop(ts) {
    if (!last) last = ts;
    var dt = Math.min(ts - last, 46) / 1000;
    last = ts;
    if (!paused) step(dt);
    draw();
    K.update(dt);
    requestAnimationFrame(loop);
  }

  function step(dt) {
    var i, f;
    time += dt;
    if (hintT > 0) hintT -= dt;
    if (shakeFlash > 0) shakeFlash = Math.max(0, shakeFlash - dt * 2.2);
    if (dashCd > 0) dashCd = Math.max(0, dashCd - dt);
    if (dashT > 0) dashT = Math.max(0, dashT - dt);
    if (invuln > 0) invuln = Math.max(0, invuln - dt);
    if (comboT > 0) { comboT -= dt; if (comboT <= 0) combo = 1; }
    if (!alive) { K.update(dt); return; }

    /* movement */
    var ax = 0, ay = 0;
    if (keys['a'] || keys['arrowleft']) ax -= 1;
    if (keys['d'] || keys['arrowright']) ax += 1;
    if (keys['w'] || keys['arrowup']) ay -= 1;
    if (keys['s'] || keys['arrowdown']) ay += 1;
    var accel = dashT > 0 ? 0 : 3400;
    if (ax || ay) {
      var m = Math.hypot(ax, ay);
      player.vx += ax / m * accel * dt;
      player.vy += ay / m * accel * dt;
    } else if (pointer) {
      var dx = pointer.x - player.x, dy = pointer.y - player.y;
      var dist = Math.hypot(dx, dy);
      if (dist > 8) {
        player.vx += dx / dist * accel * 1.15 * dt;
        player.vy += dy / dist * accel * 1.15 * dt;
      }
    }
    var damp = Math.pow(dashT > 0 ? 0.02 : 0.0012, dt);
    player.vx *= damp;
    player.vy *= damp;
    var sp = Math.hypot(player.vx, player.vy);
    var maxSp = dashT > 0 ? 2000 : 620;
    if (sp > maxSp) { player.vx = player.vx / sp * maxSp; player.vy = player.vy / sp * maxSp; }
    player.x += player.vx * dt;
    player.y += player.vy * dt;
    var pad = player.r + 6;
    if (player.x < pad) { player.x = pad; player.vx = Math.abs(player.vx) * 0.3; }
    if (player.x > W - pad) { player.x = W - pad; player.vx = -Math.abs(player.vx) * 0.3; }
    if (player.y < pad) { player.y = pad; player.vy = Math.abs(player.vy) * 0.3; }
    if (player.y > H - pad) { player.y = H - pad; player.vy = -Math.abs(player.vy) * 0.3; }

    player.trail.push({ x: player.x, y: player.y, a: 1 });
    if (player.trail.length > 14) player.trail.shift();
    for (i = 0; i < player.trail.length; i++) player.trail[i].a -= dt * 2.6;

    if (burstT > 0) { burstT -= dt; if (burstT <= 0) prismBurst(); }

    shoot(dt);

    /* shots */
    for (i = shots.length - 1; i >= 0; i--) {
      var s = shots[i];
      s.x += s.vx * dt; s.y += s.vy * dt; s.life -= dt;
      if (s.life <= 0 || s.x < -20 || s.x > W + 20 || s.y < -20 || s.y > H + 20) shots.splice(i, 1);
    }

    /* spawn */
    spawnT -= dt;
    var cap = Math.min(26, 6 + wave * 2);
    if (spawnT <= 0 && foes.length < cap) {
      spawnFoe();
      spawnT = Math.max(0.22, 1.05 - wave * 0.06);
    }
    waveT += dt;
    if (waveT > 18) { waveT = 0; wave += 1; syncHud(); K.fx('point'); }

    /* foes */
    for (i = foes.length - 1; i >= 0; i--) {
      f = foes[i];
      var tx = player.x - f.x, ty = player.y - f.y;
      var tm = Math.hypot(tx, ty) || 1;
      if (f.kind === 'dart') {
        f.chargeT += dt;
        var wob = Math.sin(f.chargeT * 5 + f.spin) * 0.6;
        f.vx += (tx / tm + -ty / tm * wob) * f.speed * 2.2 * dt;
        f.vy += (ty / tm + tx / tm * wob) * f.speed * 2.2 * dt;
      } else {
        f.vx += tx / tm * f.speed * 1.9 * dt;
        f.vy += ty / tm * f.speed * 1.9 * dt;
      }
      var fd = Math.pow(0.28, dt);
      f.vx *= fd; f.vy *= fd;
      var fm = Math.hypot(f.vx, f.vy);
      if (fm > f.speed) { f.vx = f.vx / fm * f.speed; f.vy = f.vy / fm * f.speed; }
      f.x += f.vx * dt; f.y += f.vy * dt;

      if (Math.hypot(f.x - player.x, f.y - player.y) < f.r + player.r) {
        hurt();
        if (f.kind !== 'tank') { foes.splice(i, 1); continue; }
      }

      for (var j = shots.length - 1; j >= 0; j--) {
        var sh = shots[j];
        if (Math.hypot(sh.x - f.x, sh.y - f.y) < f.r + sh.r) {
          shots.splice(j, 1);
          f.hp -= 1;
          K.spawn(sh.x, sh.y, { color: f.color, speed: 160, life: 0.3, size: 3 });
          if (f.hp <= 0) { killFoe(f, f.kind === 'tank'); foes.splice(i, 1); break; }
          else { K.fx('hit'); }
        }
      }
    }
  }

  /* -------------------------------- drawing ------------------------------ */
  function draw() {
    x.save();
    resize();
    x.setTransform(1, 0, 0, 1, 0, 0);
    x.clearRect(0, 0, cv.width, cv.height);
    x.fillStyle = '#04040c';
    x.fillRect(0, 0, cv.width, cv.height);
    x.setTransform(view.s, 0, 0, view.s, view.ox, view.oy);
    var g = x.createLinearGradient(0, 0, W, H);
    g.addColorStop(0, '#070a18');
    g.addColorStop(0.55, '#0a0a1e');
    g.addColorStop(1, '#120a24');
    x.fillStyle = g;
    x.fillRect(0, 0, W, H);

    /* faint grid */
    x.strokeStyle = 'rgba(120,140,255,.07)';
    x.lineWidth = 1;
    for (var gx = 0; gx < W; gx += 80) { x.beginPath(); x.moveTo(gx, 0); x.lineTo(gx, H); x.stroke(); }
    for (var gy = 0; gy < H; gy += 80) { x.beginPath(); x.moveTo(0, gy); x.lineTo(W, gy); x.stroke(); }

    for (var i = 0; i < stars.length; i++) {
      var st = stars[i];
      st.a += 0.02;
      x.fillStyle = 'rgba(190,210,255,' + (0.12 + 0.22 * Math.abs(Math.sin(st.a))) + ')';
      x.fillRect(st.x, st.y, st.z * 2.4, st.z * 2.4);
    }

    /* prism ring around the ship shows the charge */
    x.save();
    x.translate(player.x, player.y);
    x.rotate(time * 0.7);
    x.strokeStyle = 'rgba(255,255,255,' + (0.18 + charge * 0.6) + ')';
    x.lineWidth = 2 + charge * 5;
    x.beginPath();
    for (var k = 0; k < 3; k++) {
      var a0 = k * 2.0944;
      x.moveTo(Math.cos(a0) * 40, Math.sin(a0) * 40);
      x.lineTo(Math.cos(a0 + 2.0944) * 40, Math.sin(a0 + 2.0944) * 40);
    }
    x.stroke();
    x.restore();

    /* shots */
    for (i = 0; i < shots.length; i++) {
      var s = shots[i];
      x.save();
      x.strokeStyle = 'rgba(255,255,255,.9)';
      x.lineWidth = 4;
      x.shadowColor = '#38e8ff';
      x.shadowBlur = 16;
      x.beginPath();
      x.moveTo(s.x, s.y);
      x.lineTo(s.x - s.vx * 0.012, s.y - s.vy * 0.012);
      x.stroke();
      x.restore();
    }

    /* foes */
    for (i = 0; i < foes.length; i++) {
      var f = foes[i];
      x.save();
      x.translate(f.x, f.y);
      x.rotate(time * 1.4 + f.spin);
      x.shadowColor = f.color;
      x.shadowBlur = 22;
      x.strokeStyle = f.color;
      x.fillStyle = f.kind === 'tank' ? 'rgba(255,255,255,.10)' : 'rgba(255,255,255,.06)';
      x.lineWidth = 3;
      x.beginPath();
      if (f.kind === 'tank') {
        for (var h = 0; h < 6; h++) {
          var ang = h / 6 * 6.2832;
          x[h ? 'lineTo' : 'moveTo'](Math.cos(ang) * f.r, Math.sin(ang) * f.r);
        }
      } else if (f.kind === 'dart') {
        x.moveTo(f.r, 0); x.lineTo(-f.r * 0.7, f.r * 0.7); x.lineTo(-f.r * 0.7, -f.r * 0.7);
      } else {
        x.moveTo(0, -f.r); x.lineTo(f.r, 0); x.lineTo(0, f.r); x.lineTo(-f.r, 0);
      }
      x.closePath();
      x.fill();
      x.stroke();
      x.restore();
    }

    /* the ship */
    var blink = invuln > 0 && Math.floor(invuln * 14) % 2 === 0;
    if (!blink) {
      x.save();
      for (i = 0; i < player.trail.length; i++) {
        var t = player.trail[i];
        if (t.a <= 0) continue;
        x.globalAlpha = Math.max(0, t.a) * 0.35;
        x.fillStyle = '#7ff3ff';
        x.beginPath(); x.arc(t.x, t.y, 7, 0, 6.2832); x.fill();
      }
      x.globalAlpha = 1;
      x.translate(player.x, player.y);
      x.rotate(player.aim);
      x.shadowColor = '#9bfff2';
      x.shadowBlur = 24;
      x.fillStyle = '#f4ffff';
      x.beginPath();
      x.moveTo(24, 0); x.lineTo(-14, 15); x.lineTo(-6, 0); x.lineTo(-14, -15);
      x.closePath();
      x.fill();
      x.restore();
    }

    K.draw(x);

    /* combo + charge bars */
    x.save();
    var bw = 320, bh = 12, bx = W / 2 - bw / 2, by = H - 44;
    x.fillStyle = 'rgba(255,255,255,.10)';
    x.beginPath(); x.rect(bx, by, bw, bh); x.fill();
    var pg = x.createLinearGradient(bx, 0, bx + bw, 0);
    pg.addColorStop(0, '#38e8ff');
    pg.addColorStop(1, '#ff4fd8');
    x.fillStyle = pg;
    x.beginPath(); x.rect(bx, by, bw * charge, bh); x.fill();
    x.fillStyle = 'rgba(255,255,255,.7)';
    x.font = '600 15px -apple-system,Segoe UI,Roboto,sans-serif';
    x.textAlign = 'center';
    x.fillText(charge >= 1 ? 'PRISM READY' : 'PRISM', W / 2, by - 10);
    if (combo > 1.01) {
      x.fillStyle = '#ffd166';
      x.font = '800 30px -apple-system,Segoe UI,Roboto,sans-serif';
      x.textAlign = 'left';
      x.fillText('x' + combo.toFixed(1), 34, 64);
      x.fillStyle = 'rgba(255,209,102,.35)';
      x.fillRect(34, 76, 120 * (comboT / 2.4), 4);
    }
    x.restore();

    if (hintT > 0) {
      x.save();
      x.globalAlpha = Math.min(1, hintT);
      x.fillStyle = 'rgba(8,6,22,.7)';
      x.beginPath();
      if (x.roundRect) x.roundRect(W / 2 - 330, H * 0.72, 660, 96, 48); else x.rect(W / 2 - 330, H * 0.72, 660, 96);
      x.fill();
      x.fillStyle = '#e8f6ff';
      x.textAlign = 'center';
      x.font = '700 26px -apple-system,Segoe UI,Roboto,sans-serif';
      x.fillText('Move to survive. Your cannon aims itself.', W / 2, H * 0.72 + 40);
      x.font = '500 20px -apple-system,Segoe UI,Roboto,sans-serif';
      x.fillStyle = '#9fd8ff';
      x.fillText('Space or double-tap to dash. Fill the prism to clear the arena.', W / 2, H * 0.72 + 74);
      x.restore();
    }

    if (shakeFlash > 0) {
      x.fillStyle = 'rgba(255,255,255,' + (shakeFlash * 0.5).toFixed(3) + ')';
      x.fillRect(0, 0, W, H);
    }

    if (paused) {
      x.fillStyle = 'rgba(4,4,14,.7)';
      x.fillRect(0, 0, W, H);
      x.fillStyle = '#fff';
      x.textAlign = 'center';
      x.font = '800 54px -apple-system,Segoe UI,Roboto,sans-serif';
      x.fillText('Paused', W / 2, H / 2);
    }
    x.restore();
  }

  if (again) again.addEventListener('click', reset);
  window.MDN = {
    restart: reset,
    state: function () {
      return {
        score: score, wave: wave, hp: hp, alive: alive, charge: charge,
        foes: foes.length, x: Math.round(player.x), y: Math.round(player.y)
      };
    }
  };
  reset();
  requestAnimationFrame(loop);
})();
