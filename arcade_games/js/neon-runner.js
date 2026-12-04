/* Neon Runner — a side-scrolling auto-runner platformer. Tap to jump, tap
 * again in the air for a double jump, hold to jump higher, and keep off the
 * spikes. The city scrolls faster the longer you survive. */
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
  var KEY = 'mdn:best:neon-runner';

  var best = 0;
  try { best = parseInt(localStorage.getItem(KEY) || '0', 10) || 0; } catch (e) {}
  bestEl.textContent = best;

  var FLOOR = H - 250;       // base surface height
  var PX = 210;              // the runner stays at this screen x

  var pl, plats, coins, spikes, cam, speed, score, bonus, lives, alive, genX, hurt, run, dust;

  function reset() {
    pl = { y: FLOOR - 70, vy: 0, onGround: true, jumps: 0, rot: 0 };
    plats = []; coins = []; spikes = []; dust = [];
    // a safe starting run
    plats.push({ x: -200, y: FLOOR, w: 900 });
    genX = 700;
    cam = 0; speed = 360; score = 0; bonus = 0; lives = 3; alive = true; hurt = 0; run = 0;
    scoreEl.textContent = '0';
    livesEl.textContent = '3';
    ov.classList.add('hide');
    K.reset();
    generate();
  }

  function generate() {
    while (genX < cam + W * 3) {
      var last = plats[plats.length - 1];
      var gap = 70 + Math.random() * (120 + Math.min(150, speed * 0.28));
      var h = Math.min(230, Math.max(0, (Math.random() - 0.45) * 260));
      // a step up must be jumpable: cap the rise
      var y = Math.max(FLOOR - 260, Math.min(FLOOR + 40, last.y - (h - 60)));
      var w = 190 + Math.random() * 200;
      var startX = last.x + last.w + gap;
      plats.push({ x: startX, y: y, w: w });

      // coins over the middle of the platform
      if (Math.random() < 0.8) {
        var n = 1 + Math.floor(Math.random() * 3);
        for (var i = 0; i < n; i++) {
          coins.push({ x: startX + w * 0.3 + i * 62, y: y - 130 - Math.random() * 60, got: false });
        }
      }
      // spikes on the flat part of some longer platforms
      if (w > 260 && Math.random() < 0.34 && startX > 1200) {
        spikes.push({ x: startX + w * 0.55, y: y, w: 96 });
      }
      genX = startX + w;
    }
    while (plats.length > 3 && plats[0].x + plats[0].w < cam - 400) plats.shift();
  }

  function loseHeart() {
    lives -= 1;
    livesEl.textContent = String(Math.max(0, lives));
    hurt = 1.3;
    K.fx('hit'); K.shake(15); K.haptic(30);
    K.burst(PX, pl.y, 16, { color: '#ff5fd2', speed: 7, life: 0.6, square: true });
    if (lives <= 0) { over(); return; }
    // drop the runner back onto the next platform ahead
    var target = null;
    for (var i = 0; i < plats.length; i++) {
      if (plats[i].x + plats[i].w * 0.5 > cam + PX) { target = plats[i]; break; }
    }
    if (!target) target = plats[plats.length - 1];
    cam = target.x + target.w * 0.5 - PX;
    pl.y = target.y - 140;
    pl.vy = 0;
    pl.jumps = 0;
  }

  function over() {
    alive = false;
    K.fx('lose');
    K.shake(18);
    if (score > best) {
      best = score;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
      bestEl.textContent = best;
    }
    ovScore.textContent = score;
    ov.classList.remove('hide');
  }

  function jump() {
    if (!alive) return;
    if (pl.onGround) {
      pl.vy = -760; pl.onGround = false; pl.jumps = 1;
      K.fx('jump'); K.haptic(8);
      K.burst(PX, pl.y + 60, 8, { color: '#4ed5ff', speed: 4, life: 0.35, size: 2.5, up: 2 });
    } else if (pl.jumps < 2) {
      pl.vy = -700; pl.jumps = 2;
      K.tone(700, 0.09, { type: 'triangle', to: 1100, vol: 0.22 });
      K.burst(PX, pl.y + 30, 10, { color: '#b06bff', speed: 5, life: 0.4, size: 3 });
    }
  }
  function cutJump() { if (pl.vy < -260) pl.vy = -260; }

  function loop(ts) {
    if (!loop.last) loop.last = ts;
    var dt = Math.min(ts - loop.last, 46) / 1000;
    loop.last = ts;

    if (alive) {
      speed = 360 + Math.min(320, cam * 0.02);
      cam += speed * dt;
      run += dt;
      if (hurt > 0) hurt = Math.max(0, hurt - dt);

      // physics
      pl.vy += 2100 * dt;
      pl.y += pl.vy * dt;
      pl.rot = Math.max(-0.3, Math.min(0.3, pl.vy / 2600));

      // land on platforms
      var wasAir = !pl.onGround;
      pl.onGround = false;
      for (var i = 0; i < plats.length; i++) {
        var pf = plats[i];
        var sx = pf.x - cam;
        if (PX + 26 < sx || PX - 26 > sx + pf.w) continue;
        if (pl.y >= pf.y && pl.y - pl.vy * dt <= pf.y + 26 && pl.vy >= 0) {
          pl.y = pf.y;
          pl.vy = 0;
          pl.onGround = true;
          pl.jumps = 0;
          if (wasAir) {
            K.burst(PX, pf.y, 7, { color: '#7ef0c0', speed: 4, life: 0.3, size: 2.5, up: 1.5 });
          }
        }
      }

      // feet dust while grounded
      if (pl.onGround) {
        dust.push({ x: PX - 20, y: pl.y, life: 0.5, age: 0 });
      }
      for (var d = dust.length - 1; d >= 0; d--) {
        dust[d].age += dt;
        if (dust[d].age > dust[d].life) dust.splice(d, 1);
      }

      // coins
      for (var c = coins.length - 1; c >= 0; c--) {
        var m = coins[c];
        if (m.x - cam < -80) { coins.splice(c, 1); continue; }
        if (Math.abs(m.x - cam - PX) < 46 && Math.abs(m.y - (pl.y - 40)) < 70) {
          coins.splice(c, 1);
          bonus += 10;
          K.fx('point');
          K.burst(PX, m.y, 8, { color: '#ffd166', speed: 4.5, life: 0.4, size: 2.5 });
        }
      }

      // spikes
      for (var s = 0; s < spikes.length; s++) {
        var sp = spikes[s];
        var sx2 = sp.x - cam;
        if (sx2 < -200 || sx2 > W + 200) continue;
        if (PX + 22 > sx2 && PX - 22 < sx2 + sp.w && pl.y > sp.y - 56 && pl.y < sp.y + 20) {
          if (hurt <= 0) { loseHeart(); break; }
        }
      }

      // fell into a gap
      if (pl.y > H + 220) {
        if (hurt <= 0) loseHeart();
        pl.y = FLOOR - 260; pl.vy = 0;
      }

      // distance is the score; coins add a separate bonus that is never overwritten
      score = Math.floor(cam / 22) + bonus;
      scoreEl.textContent = String(score);
      generate();
    }

    draw();
    K.update(dt);
    requestAnimationFrame(loop);
  }

  var skyline = [];
  for (var i = 0; i < 60; i++) skyline.push({ w: 40 + Math.random() * 90, h: 120 + Math.random() * 320, g: Math.random() });

  function draw() {
    // sky
    var bg = x.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#08061f');
    bg.addColorStop(0.5, '#0d0a2c');
    bg.addColorStop(1, '#04030c');
    x.fillStyle = bg; x.fillRect(0, 0, W, H);

    var sun = x.createRadialGradient(W * 0.72, H * 0.22, 20, W * 0.72, H * 0.22, 420);
    sun.addColorStop(0, 'rgba(255,95,210,.4)');
    sun.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = sun; x.fillRect(0, 0, W, H);

    // parallax skyline
    for (var layer = 0; layer < 2; layer++) {
      var par = layer === 0 ? 0.18 : 0.42;
      var alpha = layer === 0 ? 0.22 : 0.35;
      var col = layer === 0 ? '120,90,255' : '80,180,255';
      var baseY = layer === 0 ? H * 0.62 : H * 0.72;
      for (var b = 0; b < skyline.length; b++) {
        var s = skyline[b];
        var bx = ((s.w + 26) * b - cam * par) % (skyline.length * 90);
        if (bx < -160) bx += skyline.length * 90;
        if (bx > W + 160) continue;
        x.fillStyle = 'rgba(' + col + ',' + alpha + ')';
        x.fillRect(bx, baseY - s.h, s.w, s.h);
        // windows
        x.fillStyle = 'rgba(255,225,140,' + (alpha * 0.6) + ')';
        for (var wy = baseY - s.h + 18; wy < baseY - 14; wy += 34) {
          for (var wx = 8; wx < s.w - 10; wx += 22) {
            if ((wx + wy + b) % 3 === 0) x.fillRect(bx + wx, wy, 7, 10);
          }
        }
      }
    }

    // platforms
    for (var p = 0; p < plats.length; p++) {
      var pf = plats[p];
      var sx = pf.x - cam;
      if (sx > W + 60 || sx + pf.w < -60) continue;
      var pg = x.createLinearGradient(sx, pf.y, sx, pf.y + 40);
      pg.addColorStop(0, '#38e8ff');
      pg.addColorStop(0.35, '#2b7bd6');
      pg.addColorStop(1, '#12102e');
      x.fillStyle = pg;
      x.fillRect(sx, pf.y, pf.w, 34);
      x.fillStyle = 'rgba(255,255,255,.5)';
      x.fillRect(sx, pf.y, pf.w, 3);
      x.shadowColor = '#38e8ff'; x.shadowBlur = 22;
      x.fillRect(sx, pf.y, pf.w, 3);
      x.shadowBlur = 0;
      // support block
      x.fillStyle = 'rgba(28,24,64,.85)';
      x.fillRect(sx + 14, pf.y + 34, pf.w - 28, H);
    }

    // spikes
    for (var s2 = 0; s2 < spikes.length; s2++) {
      var sp = spikes[s2];
      var sx3 = sp.x - cam;
      if (sx3 > W + 60 || sx3 + sp.w < -60) continue;
      var n = Math.floor(sp.w / 24);
      for (var q = 0; q < n; q++) {
        x.fillStyle = '#ff5f6d';
        x.shadowColor = '#ff5f6d'; x.shadowBlur = 14;
        x.beginPath();
        x.moveTo(sx3 + q * 24, sp.y);
        x.lineTo(sx3 + q * 24 + 12, sp.y - 46);
        x.lineTo(sx3 + q * 24 + 24, sp.y);
        x.closePath(); x.fill();
      }
      x.shadowBlur = 0;
    }

    // coins
    for (var c2 = 0; c2 < coins.length; c2++) {
      var m = coins[c2];
      var cx = m.x - cam;
      if (cx < -60 || cx > W + 60) continue;
      var bob = Math.sin(run * 4 + m.x * 0.01) * 6;
      x.save();
      x.translate(cx, m.y + bob);
      x.shadowColor = '#ffd166'; x.shadowBlur = 20;
      x.fillStyle = '#ffd166';
      x.beginPath(); x.arc(0, 0, 17, 0, 6.2832); x.fill();
      x.fillStyle = '#8a5f00';
      x.beginPath(); x.arc(0, 0, 7, 0, 6.2832); x.fill();
      x.restore();
    }

    // dust
    for (var d2 = 0; d2 < dust.length; d2++) {
      var du = dust[d2];
      var a = 1 - du.age / du.life;
      x.globalAlpha = a * 0.5;
      x.fillStyle = '#9fd8ff';
      x.fillRect(du.x - cam + Math.random() * 4, du.y - Math.random() * 10, 4, 4);
    }
    x.globalAlpha = 1;

    // runner
    var flick = hurt > 0 && Math.floor(hurt * 14) % 2 === 0;
    if (!flick) {
      x.save();
      x.translate(PX, pl.y - 34);
      x.rotate(pl.rot);
      x.shadowColor = '#4ed5ff'; x.shadowBlur = 26;
      var bodyG = x.createLinearGradient(-26, -34, 26, 34);
      bodyG.addColorStop(0, '#b8f4ff');
      bodyG.addColorStop(0.55, '#4ed5ff');
      bodyG.addColorStop(1, '#a06bff');
      x.fillStyle = bodyG;
      x.beginPath();
      if (x.roundRect) x.roundRect(-26, -34, 52, 68, 16); else x.rect(-26, -34, 52, 68);
      x.fill();
      x.shadowBlur = 0;
      // visor
      x.fillStyle = '#06121f';
      x.beginPath();
      if (x.roundRect) x.roundRect(-16, -20, 34, 16, 8); else x.rect(-16, -20, 34, 16);
      x.fill();
      x.fillStyle = '#8ef0c0';
      x.fillRect(-10, -16, 8, 8);
      x.fillRect(4, -16, 8, 8);
      // legs
      x.strokeStyle = '#4ed5ff';
      x.lineWidth = 6;
      var swing = pl.onGround ? Math.sin(run * 18) * 10 : 6;
      x.beginPath(); x.moveTo(-8, 32); x.lineTo(-8 - swing, 48); x.stroke();
      x.beginPath(); x.moveTo(8, 32); x.lineTo(8 + swing, 48); x.stroke();
      x.restore();
    }

    // speed glow at the bottom
    x.fillStyle = 'rgba(56,232,255,.10)';
    x.fillRect(0, H - 6, W, 6);

    K.draw(x);
  }

  /* ---------- input ---------- */
  var held = false;
  function press(e) {
    if (e && e.preventDefault) e.preventDefault();
    held = true;
    if (!alive) { reset(); return; }
    jump();
  }
  function release() { if (held) { held = false; cutJump(); } }

  cv.addEventListener('pointerdown', press);
  cv.addEventListener('pointerup', release);
  cv.addEventListener('pointercancel', release);
  cv.addEventListener('touchstart', function (e) { e.preventDefault(); }, { passive: false });

  document.addEventListener('keydown', function (e) {
    if (e.key === ' ' || e.key === 'ArrowUp' || e.key === 'w') {
      e.preventDefault();
      if (!e.repeat) press();
    }
    if (e.key === 'Enter' && !alive) reset();
  });
  document.addEventListener('keyup', function (e) {
    if (e.key === ' ' || e.key === 'ArrowUp' || e.key === 'w') release();
  });

  again.addEventListener('click', reset);
  if (K) K.wireSound();
  reset();
  requestAnimationFrame(loop);
})();
