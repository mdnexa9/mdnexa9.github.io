/* Void Patrol — a vertical space shooter. Drag anywhere to fly, the ship fires
 * on its own, and the waves keep getting meaner. Green pickups upgrade the
 * guns, blue ones give a shield. */
(function () {
  'use strict';

  var K = window.Kit;
  var cv = document.getElementById('c'), x = cv.getContext('2d');
  var W = 720, H = 1180;
  cv.width = W; cv.height = H;

  var scoreEl = document.getElementById('score');
  var livesEl = document.getElementById('lives');
  var waveEl = document.getElementById('wave');
  var ov = document.getElementById('ov'), ovScore = document.getElementById('ovScore');
  var ovTitle = document.getElementById('ovTitle');
  var again = document.getElementById('again');

  var ship, bullets, foes, shots, pickups, stars, parts, t, score, lives, wave, alive,
      fireT, spawnT, hurt, triple, shield, killCount, waveT;

  function reset() {
    ship = { x: W / 2, y: H - 220, tx: W / 2, ty: H - 220 };
    bullets = []; foes = []; shots = []; pickups = [];
    parts = [];
    stars = [];
    for (var i = 0; i < 90; i++) stars.push({ x: Math.random() * W, y: Math.random() * H, s: Math.random() * 2 + 0.4 });
    t = 0; score = 0; lives = 3; wave = 1; alive = true;
    fireT = 0; spawnT = 0.8; hurt = 0; triple = 0; shield = 0; killCount = 0; waveT = 0;
    scoreEl.textContent = '0';
    livesEl.textContent = '3';
    waveEl.textContent = '1';
    ovTitle.textContent = 'Run over';
    ov.classList.add('hide');
    K.reset();
  }

  function spawn() {
    var r = Math.random();
    var type = r < 0.62 ? 'drone' : (r < 0.9 ? 'zig' : 'gunner');
    var hp = type === 'drone' ? 1 : 2;
    foes.push({
      type: type, hp: hp, r: type === 'gunner' ? 34 : 28,
      x: 90 + Math.random() * (W - 180),
      y: -70, vy: 90 + Math.random() * 60 + wave * 8,
      ph: Math.random() * 6.28, amp: type === 'zig' ? 70 + Math.random() * 70 : 0,
      fireT: 1.2 + Math.random()
    });
  }

  function kill(f) {
    killCount += 1;
    score += f.type === 'gunner' ? 40 : (f.type === 'zig' ? 25 : 12);
    scoreEl.textContent = String(score);
    K.burst(f.x, f.y, 14, { color: f.type === 'gunner' ? '#ff5fd2' : '#b06bff', speed: 6, life: 0.55, size: 3 });
    K.fx('break');
    K.shake(4);
    if (Math.random() < 0.13) {
      pickups.push({ x: f.x, y: f.y, kind: Math.random() < 0.72 ? 'gun' : 'shield', t: 0 });
    }
  }

  function hitShip() {
    if (hurt > 0 || !alive) return;
    if (shield > 0) {
      shield = 0;
      hurt = 0.7;
      K.fx('perfect');
      K.pop(ship.x, ship.y - 60, 'SHIELD', '#38e8ff', 26);
      K.burst(ship.x, ship.y, 20, { color: '#38e8ff', speed: 7, life: 0.6 });
      K.shake(10);
      return;
    }
    lives -= 1;
    livesEl.textContent = String(Math.max(0, lives));
    hurt = 1.6;
    K.fx('hit'); K.shake(18); K.haptic(35);
    K.burst(ship.x, ship.y, 22, { color: '#ff5f6d', speed: 8, life: 0.7, size: 4 });
    if (lives <= 0) over();
  }

  function over() {
    alive = false;
    K.fx('lose');
    K.shake(22);
    ovTitle.textContent = 'Ship down';
    ovScore.textContent = score;
    ov.classList.remove('hide');
  }

  function loop(ts) {
    if (!loop.last) loop.last = ts;
    var dt = Math.min(ts - loop.last, 46) / 1000;
    loop.last = ts;

    if (alive) {
      t += dt;
      waveT += dt;

      // waves every 22 seconds, more enemies as the wave climbs
      if (waveT > 22) { waveT = 0; wave += 1; waveEl.textContent = String(wave); K.fx('perfect'); }

      // ship follows the pointer with a little lag
      ship.x += (ship.tx - ship.x) * Math.min(1, dt * 12);
      ship.y += (ship.ty - ship.y) * Math.min(1, dt * 12);

      // steer with keys as well
      if (keys.left) ship.tx -= 620 * dt;
      if (keys.right) ship.tx += 620 * dt;
      if (keys.up) ship.ty -= 620 * dt;
      if (keys.down) ship.ty += 620 * dt;
      ship.tx = Math.max(40, Math.min(W - 40, ship.tx));
      ship.ty = Math.max(120, Math.min(H - 120, ship.ty));

      // auto fire
      if (triple > 0) triple = Math.max(0, triple - dt);
      fireT -= dt;
      if (fireT <= 0) {
        fireT = triple > 0 ? 0.1 : 0.15;
        var spread = triple > 0 ? [-0.22, 0, 0.22] : [0];
        for (var s = 0; s < spread.length; s++) {
          bullets.push({ x: ship.x + spread[s] * 46, y: ship.y - 34, vx: spread[s] * 260, vy: -1080 });
        }
        K.tone(triple > 0 ? 900 : 760, 0.04, { type: 'square', vol: 0.06 });
      }

      spawnT -= dt;
      if (spawnT <= 0) {
        spawn();
        spawnT = Math.max(0.28, 1.15 - wave * 0.09);
      }

      // bullets
      for (var b = bullets.length - 1; b >= 0; b--) {
        var bl = bullets[b];
        bl.x += bl.vx * dt;
        bl.y += bl.vy * dt;
        if (bl.y < -40) { bullets.splice(b, 1); continue; }
        for (var f = foes.length - 1; f >= 0; f--) {
          var fo = foes[f];
          if (Math.abs(bl.x - fo.x) < fo.r && Math.abs(bl.y - fo.y) < fo.r) {
            bullets.splice(b, 1);
            fo.hp -= 1;
            fo.hitT = 0.12;
            if (fo.hp <= 0) { kill(fo); foes.splice(f, 1); }
            else { K.burst(bl.x, bl.y, 5, { color: '#fff', speed: 4, life: 0.25, size: 2 }); }
            break;
          }
        }
      }

      // enemies
      for (var i = foes.length - 1; i >= 0; i--) {
        var e = foes[i];
        e.y += e.vy * dt;
        e.ph += dt * 2;
        if (e.hitT > 0) e.hitT = Math.max(0, e.hitT - dt);
        if (e.amp) e.x = Math.max(50, Math.min(W - 50, e.x + Math.cos(e.ph) * e.amp * dt));
        if (e.type === 'gunner') {
          e.fireT -= dt;
          if (e.fireT <= 0 && e.y > 60 && e.y < H * 0.7) {
            e.fireT = 1.6 + Math.random();
            shots.push({ x: e.x, y: e.y + 26, vy: 420, r: 9 });
          }
        }
        if (e.y > H + 90) { foes.splice(i, 1); continue; }
        if (Math.hypot(e.x - ship.x, e.y - ship.y) < e.r + 26) {
          foes.splice(i, 1);
          K.burst(e.x, e.y, 16, { color: '#ff5f6d', speed: 7, life: 0.6 });
          hitShip();
        }
      }

      // enemy shots
      for (var k = shots.length - 1; k >= 0; k--) {
        var sh = shots[k];
        sh.y += sh.vy * dt;
        if (sh.y > H + 40) { shots.splice(k, 1); continue; }
        if (Math.hypot(sh.x - ship.x, sh.y - ship.y) < 30) {
          shots.splice(k, 1);
          hitShip();
        }
      }

      // pickups
      for (var p = pickups.length - 1; p >= 0; p--) {
        var pu = pickups[p];
        pu.y += 210 * dt;
        pu.t += dt;
        if (pu.y > H + 40) { pickups.splice(p, 1); continue; }
        if (Math.hypot(pu.x - ship.x, pu.y - ship.y) < 44) {
          pickups.splice(p, 1);
          K.fx('point');
          if (pu.kind === 'gun') {
            triple = 12;
            K.pop(ship.x, ship.y - 70, 'TRIPLE', '#8ef0c0', 26);
          } else {
            shield = 1;
            K.pop(ship.x, ship.y - 70, 'SHIELD', '#38e8ff', 26);
          }
        }
      }

      // stars + engine particles
      for (var st = 0; st < stars.length; st++) {
        var sr = stars[st];
        sr.y += (60 + sr.s * 220) * dt;
        if (sr.y > H) { sr.y = -8; sr.x = Math.random() * W; }
      }
      for (var pp = parts.length - 1; pp >= 0; pp--) {
        parts[pp].age += dt;
        if (parts[pp].age > parts[pp].life) parts.splice(pp, 1);
      }
      if (Math.random() < 0.6) parts.push({ x: ship.x + (Math.random() - 0.5) * 16, y: ship.y + 34, age: 0, life: 0.3, c: Math.random() < 0.5 ? '#38e8ff' : '#b06bff' });

      if (hurt > 0) hurt = Math.max(0, hurt - dt);
      score += dt * 6;
      scoreEl.textContent = String(Math.floor(score));
    }

    draw();
    K.update(dt);
    requestAnimationFrame(loop);
  }

  function draw() {
    var bg = x.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#050418');
    bg.addColorStop(0.6, '#0a0722');
    bg.addColorStop(1, '#03020a');
    x.fillStyle = bg; x.fillRect(0, 0, W, H);

    // nebula
    var neb = x.createRadialGradient(W * 0.3, H * 0.3, 30, W * 0.3, H * 0.3, 620);
    neb.addColorStop(0, 'rgba(120,60,255,.20)');
    neb.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = neb; x.fillRect(0, 0, W, H);

    // stars
    for (var i = 0; i < stars.length; i++) {
      var s = stars[i];
      x.fillStyle = 'rgba(200,215,255,' + (0.25 + s.s * 0.3) + ')';
      x.fillRect(s.x, s.y, s.s, s.s * 2.4);
    }

    // pickups
    for (var p = 0; p < pickups.length; p++) {
      var pu = pickups[p];
      var col = pu.kind === 'gun' ? '#8ef0c0' : '#38e8ff';
      x.save();
      x.translate(pu.x, pu.y);
      x.rotate(pu.t * 2);
      x.shadowColor = col; x.shadowBlur = 22;
      x.strokeStyle = col; x.lineWidth = 4;
      x.strokeRect(-16, -16, 32, 32);
      x.fillStyle = col;
      if (pu.kind === 'gun') { x.fillRect(-10, -3, 20, 6); x.fillRect(-3, -10, 6, 20); }
      else { x.beginPath(); x.arc(0, 0, 9, 0, 6.2832); x.fill(); }
      x.restore();
    }

    // enemy shots
    x.fillStyle = '#ff7ba6';
    for (var k = 0; k < shots.length; k++) {
      var sh = shots[k];
      x.shadowColor = '#ff5f6d'; x.shadowBlur = 16;
      x.beginPath(); x.arc(sh.x, sh.y, 8, 0, 6.2832); x.fill();
    }
    x.shadowBlur = 0;

    // enemies
    for (var f = 0; f < foes.length; f++) {
      var e = foes[f];
      var base = e.type === 'gunner' ? '#ff5fd2' : (e.type === 'zig' ? '#ffb454' : '#ff5f6d');
      x.save();
      x.translate(e.x, e.y);
      x.shadowColor = base; x.shadowBlur = 22;
      x.fillStyle = e.hitT > 0 ? '#ffffff' : base;
      x.beginPath();
      if (e.type === 'zig') {
        x.moveTo(0, e.r); x.lineTo(-e.r, -e.r * 0.7); x.lineTo(0, -e.r * 0.2); x.lineTo(e.r, -e.r * 0.7);
      } else if (e.type === 'gunner') {
        x.arc(0, 0, e.r, Math.PI, 0);
        x.lineTo(e.r, e.r * 0.4);
        x.lineTo(-e.r, e.r * 0.4);
      } else {
        x.moveTo(0, e.r); x.lineTo(-e.r, -e.r * 0.8); x.lineTo(e.r, -e.r * 0.8);
      }
      x.closePath(); x.fill();
      // eye
      x.fillStyle = 'rgba(6,5,17,.85)';
      x.beginPath(); x.arc(0, 0, e.r * 0.3, 0, 6.2832); x.fill();
      x.restore();
    }

    // player bullets
    for (var b = 0; b < bullets.length; b++) {
      var bl = bullets[b];
      x.strokeStyle = triple > 0 ? '#8ef0c0' : '#38e8ff';
      x.shadowColor = x.strokeStyle; x.shadowBlur = 18;
      x.lineWidth = 6;
      x.beginPath(); x.moveTo(bl.x, bl.y); x.lineTo(bl.x - bl.vx * 0.012, bl.y + 34); x.stroke();
    }
    x.shadowBlur = 0;

    // engine trail
    for (var t2 = 0; t2 < parts.length; t2++) {
      var pt = parts[t2];
      var a = 1 - pt.age / pt.life;
      x.globalAlpha = a;
      x.fillStyle = pt.c;
      x.fillRect(pt.x - 3, pt.y, 6, 12 * a);
    }
    x.globalAlpha = 1;

    // ship
    var flick = hurt > 0 && Math.floor(hurt * 14) % 2 === 0;
    if (!flick && alive) {
      x.save();
      x.translate(ship.x, ship.y);
      if (shield > 0) {
        x.strokeStyle = 'rgba(56,232,255,.85)';
        x.lineWidth = 3;
        x.shadowColor = '#38e8ff'; x.shadowBlur = 26;
        x.beginPath(); x.arc(0, 0, 52 + Math.sin(t * 6) * 3, 0, 6.2832); x.stroke();
        x.shadowBlur = 0;
      }
      x.shadowColor = '#38e8ff'; x.shadowBlur = 26;
      var hull = x.createLinearGradient(0, -46, 0, 44);
      hull.addColorStop(0, '#e8fbff');
      hull.addColorStop(0.5, '#4ed5ff');
      hull.addColorStop(1, '#7b4dff');
      x.fillStyle = hull;
      x.beginPath();
      x.moveTo(0, -48);
      x.lineTo(34, 30);
      x.lineTo(12, 20);
      x.lineTo(0, 40);
      x.lineTo(-12, 20);
      x.lineTo(-34, 30);
      x.closePath(); x.fill();
      x.shadowBlur = 0;
      x.fillStyle = '#06121f';
      x.beginPath(); x.ellipse(0, -8, 9, 15, 0, 0, 6.2832); x.fill();
      x.fillStyle = '#8ef0c0';
      x.beginPath(); x.arc(0, -8, 5, 0, 6.2832); x.fill();
      x.restore();
    }

    // corner vignette
    var vig = x.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.75);
    vig.addColorStop(0, 'rgba(0,0,0,0)');
    vig.addColorStop(1, 'rgba(0,0,0,.55)');
    x.fillStyle = vig; x.fillRect(0, 0, W, H);

    K.draw(x);
  }

  /* ---------- input ---------- */
  var keys = { left: false, right: false, up: false, down: false };
  function move(ev) {
    var r = cv.getBoundingClientRect();
    ship.tx = (ev.clientX - r.left) / r.width * W;
    ship.ty = (ev.clientY - r.top) / r.height * H + 60;
  }
  cv.addEventListener('pointerdown', function (e) { if (!alive) return; try { cv.setPointerCapture(e.pointerId); } catch (err) {} move(e); });
  cv.addEventListener('pointermove', function (e) { if (e.buttons || e.pointerType === 'touch') move(e); });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowLeft' || e.key === 'a') keys.left = true;
    if (e.key === 'ArrowRight' || e.key === 'd') keys.right = true;
    if (e.key === 'ArrowUp' || e.key === 'w') keys.up = true;
    if (e.key === 'ArrowDown' || e.key === 's') keys.down = true;
    if (e.key === 'Enter' && !alive) reset();
    if (e.key === ' ') { e.preventDefault(); if (!alive) reset(); }
  });
  document.addEventListener('keyup', function (e) {
    if (e.key === 'ArrowLeft' || e.key === 'a') keys.left = false;
    if (e.key === 'ArrowRight' || e.key === 'd') keys.right = false;
    if (e.key === 'ArrowUp' || e.key === 'w') keys.up = false;
    if (e.key === 'ArrowDown' || e.key === 's') keys.down = false;
  });

  again.addEventListener('click', reset);
  if (K) K.wireSound();
  reset();
  requestAnimationFrame(loop);
})();
