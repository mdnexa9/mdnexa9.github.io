/* Neon Runner — a rooftop runner over a city drawn in perspective.
 *
 * The runner never stops. Tap to jump, tap again in the air to double jump,
 * hold a little longer to clear a high ledge. Gaps, neon spikes and hovering
 * drones cost one of three hearts. Distance is the score, coins are the bonus.
 *
 * Wide 1600x900 canvas so the game fills a laptop screen, and the city behind
 * the rooftops is projected toward a moving vanishing point, so the run has
 * depth instead of scrolling flat.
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
  var KEY = 'mdn:best:neon-runner';

  var best = 0;
  try { best = parseInt(localStorage.getItem(KEY) || '0', 10) || 0; } catch (e) {}
  if (bestEl) bestEl.textContent = best;

  var FLOOR = 700;          // base rooftop height
  var PX = 340;             // the runner stays at this screen x
  var VP = { x: 800, y: 430 };

  var pl, plats, coins, spikes, drones, trail, cam, speed, score, bonus,
      lives, alive, genX, hurt, run, combo, comboT, shakeHit;

  /* ---------------- world ---------------- */
  function reset() {
    pl = { y: FLOOR, vy: 0, onGround: true, jumps: 0, rot: 0, squash: 0 };
    plats = []; coins = []; spikes = []; drones = []; trail = [];
    plats.push({ x: -600, y: FLOOR, w: 1150, h: 26 });
    genX = 550;
    cam = 0; speed = 430; score = 0; bonus = 0; lives = 3; alive = true;
    hurt = 0; run = 0; combo = 0; comboT = 0; shakeHit = 0;
    if (scoreEl) scoreEl.textContent = '0';
    if (livesEl) livesEl.textContent = '3';
    if (ov) ov.classList.add('hide');
    if (ovTitle) ovTitle.textContent = 'Run over';
    if (ovNote) ovNote.textContent = 'distance';
    K.reset();
    generate();
  }

  function generate() {
    while (genX < cam + W * 1.6) {
      var last = plats[plats.length - 1];
      var rise = (Math.random() - 0.5) * 230;
      var y = Math.max(FLOOR - 250, Math.min(FLOOR + 70, last.y + rise));
      var gap = 110 + Math.random() * (120 + Math.min(190, speed * 0.16));
      var w = 250 + Math.random() * 330;
      var x0 = last.x + last.w + gap;
      plats.push({ x: x0, y: y, w: w, h: 26 + Math.random() * 16 });

      // a coin arc over the gap, so the safest line is also the rich one
      if (Math.random() < 0.72) {
        var n = 3;
        var topY = Math.min(y, last.y) - 150;
        for (var i = 0; i < n; i++) {
          coins.push({ x: x0 - gap * 0.55 + (gap * 1.1 / (n - 1)) * i,
                       y: topY - Math.sin(i / (n - 1) * Math.PI) * 46, got: false });
        }
      }
      // coins riding the new roof
      if (Math.random() < 0.5) {
        coins.push({ x: x0 + w * 0.45, y: y - 96, got: false });
        coins.push({ x: x0 + w * 0.45 + 54, y: y - 96, got: false });
      }
      // spikes on the back half of some roofs
      if (w > 340 && Math.random() < 0.42 && x0 > 1400) {
        spikes.push({ x: x0 + w * 0.52, y: y, w: 110 });
      }
      // a hover drone over some roofs
      if (Math.random() < 0.3 && x0 > 2600) {
        drones.push({ x: x0 + w * 0.4, y: y - 210, base: y - 210,
                      phase: Math.random() * 6.28, amp: 26 + Math.random() * 40 });
      }
      genX = x0 + w;
    }
    while (plats.length > 4 && plats[0].x + plats[0].w < cam - 900) plats.shift();
  }

  /* ---------------- damage ---------------- */
  function loseHeart() {
    if (hurt > 0) return;
    lives -= 1;
    if (livesEl) livesEl.textContent = String(Math.max(0, lives));
    hurt = 1.35; shakeHit = 1;
    combo = 0;
    K.fx('hit'); K.shake(16); K.haptic(35);
    K.burst(PX, pl.y - 40, 22, { color: '#ff4d9d', speed: 8, life: 0.7, square: true });
    if (lives <= 0) { over(); return; }

    // put the runner back down on the next roof ahead
    var target = null;
    for (var i = 0; i < plats.length; i++) {
      if (plats[i].x + plats[i].w * 0.5 > cam + PX) { target = plats[i]; break; }
    }
    if (!target) target = plats[plats.length - 1];
    cam = target.x + target.w * 0.5 - PX;
    pl.y = target.y - 120; pl.vy = 0; pl.jumps = 0; pl.onGround = false;
  }

  function over() {
    alive = false;
    K.fx('lose'); K.shake(20);
    if (score > best) {
      best = score;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
      if (bestEl) bestEl.textContent = best;
    }
    if (ovScore) ovScore.textContent = score;
    if (ovTitle) ovTitle.textContent = score >= best && best > 0 ? 'New best' : 'Run over';
    if (ovNote) ovNote.textContent = 'distance · best ' + best;
    if (ov) ov.classList.remove('hide');
  }

  function jump() {
    if (!alive) return;
    if (pl.onGround) {
      pl.vy = -880; pl.onGround = false; pl.jumps = 1; pl.squash = 1;
      K.fx('jump'); K.haptic(8);
      K.burst(PX, pl.y, 10, { color: '#4ed5ff', speed: 4, life: 0.35, size: 2.5, up: 2 });
    } else if (pl.jumps < 2) {
      pl.vy = -790; pl.jumps = 2; pl.squash = 1;
      K.tone(720, 0.09, { type: 'triangle', to: 1180, vol: 0.22 });
      K.burst(PX, pl.y - 30, 14, { color: '#b06bff', speed: 5.5, life: 0.45, size: 3 });
    }
  }
  function cutJump() { if (pl.vy < -300) pl.vy = -300; }

  /* ---------------- loop ---------------- */
  function loop(ts) {
    if (!loop.last) loop.last = ts;
    var dt = Math.min(ts - loop.last, 46) / 1000;
    loop.last = ts;

    if (alive) {
      speed = 430 + Math.min(430, cam * 0.018);
      cam += speed * dt;
      run += dt;
      if (hurt > 0) hurt = Math.max(0, hurt - dt);
      if (comboT > 0) { comboT -= dt; if (comboT <= 0) combo = 0; }

      pl.vy += 2450 * dt;
      if (pl.vy > 1900) pl.vy = 1900;
      pl.y += pl.vy * dt;
      pl.rot = Math.max(-0.26, Math.min(0.34, pl.vy / 3000));
      pl.squash = Math.max(0, pl.squash - dt * 5);

      var wasAir = !pl.onGround;
      pl.onGround = false;
      for (var i = 0; i < plats.length; i++) {
        var pf = plats[i];
        var sx = pf.x - cam;
        if (PX + 24 < sx || PX - 24 > sx + pf.w) continue;
        if (pl.y >= pf.y && pl.y - pl.vy * dt <= pf.y + 30 && pl.vy >= 0) {
          pl.y = pf.y; pl.vy = 0; pl.onGround = true; pl.jumps = 0;
          if (wasAir) {
            pl.squash = 0.7;
            K.burst(PX, pf.y, 8, { color: '#7ef0c0', speed: 4, life: 0.3, size: 2.5, up: 1.6 });
          }
        }
      }

      // trail
      trail.push({ x: PX - 26, y: pl.y - 46, life: 0.4, age: 0 });
      for (var t = trail.length - 1; t >= 0; t--) {
        trail[t].age += dt;
        if (trail[t].age > trail[t].life) trail.splice(t, 1);
      }

      // coins
      for (var c = coins.length - 1; c >= 0; c--) {
        var m = coins[c];
        if (m.x - cam < -120) { coins.splice(c, 1); continue; }
        if (Math.abs(m.x - cam - PX) < 52 && Math.abs(m.y - (pl.y - 50)) < 74) {
          coins.splice(c, 1);
          combo += 1; comboT = 1.6;
          bonus += 10 + Math.min(40, (combo - 1) * 5);
          K.fx('point');
          K.pop(m.x - cam, m.y - 20, '+' + (10 + Math.min(40, (combo - 1) * 5)), '#ffd166', 22);
          K.burst(m.x - cam, m.y, 8, { color: '#ffd166', speed: 4.5, life: 0.4, size: 2.5 });
        }
      }

      // spikes
      for (var s = 0; s < spikes.length; s++) {
        var sp = spikes[s], sx2 = sp.x - cam;
        if (sx2 < -240 || sx2 > W + 240) continue;
        if (PX + 20 > sx2 && PX - 20 < sx2 + sp.w && pl.y > sp.y - 54 && pl.y < sp.y + 22) {
          loseHeart(); break;
        }
      }

      // drones
      for (var d = 0; d < drones.length; d++) {
        var dr = drones[d];
        dr.phase += dt * 1.6;
        dr.y = dr.base + Math.sin(dr.phase) * dr.amp;
        var dx = dr.x - cam;
        if (dx < -240 || dx > W + 240) continue;
        if (Math.abs(dx - PX) < 54 && Math.abs(dr.y - (pl.y - 46)) < 60) loseHeart();
      }

      // fell into the canyon
      if (pl.y > H + 260) loseHeart();

      score = Math.floor(cam / 26) + bonus;
      if (scoreEl) scoreEl.textContent = String(score);
      generate();
    }

    if (shakeHit > 0) shakeHit = Math.max(0, shakeHit - dt * 3);
    draw(dt);
    K.update(dt);
    requestAnimationFrame(loop);
  }

  /* ---------------- the city ---------------- */
  var far = [], mid = [], stars = [], rain = [];
  for (var i = 0; i < 70; i++) {
    far.push({ w: 50 + Math.random() * 90, h: 90 + Math.random() * 260, seed: Math.random() });
  }
  for (var j = 0; j < 26; j++) {
    mid.push({ w: 110 + Math.random() * 170, h: 190 + Math.random() * 330,
               seed: Math.random(), sign: Math.random() < 0.4 });
  }
  for (var sN = 0; sN < 90; sN++) {
    stars.push({ x: Math.random() * W, y: Math.random() * (VP.y - 40),
                 r: 0.6 + Math.random() * 1.5, t: Math.random() * 6.28 });
  }
  for (var rN = 0; rN < 60; rN++) {
    rain.push({ x: Math.random() * W, y: Math.random() * H,
                l: 10 + Math.random() * 26, s: 0.3 + Math.random() * 0.8 });
  }

  function bevel(ax, ay, bx, by, cx, cy, dx2, dy2, fill) {
    x.beginPath();
    x.moveTo(ax, ay); x.lineTo(bx, by); x.lineTo(cx, cy); x.lineTo(dx2, dy2);
    x.closePath(); x.fillStyle = fill; x.fill();
  }

  function draw(dt) {
    x.save();
    x.translate(K.shakeX, K.shakeY);

    /* sky */
    var sky = x.createLinearGradient(0, 0, 0, H);
    sky.addColorStop(0, '#07061c');
    sky.addColorStop(0.38, '#161037');
    sky.addColorStop(0.62, '#2a1240');
    sky.addColorStop(1, '#06040f');
    x.fillStyle = sky; x.fillRect(-40, -40, W + 80, H + 80);

    VP.x = W * 0.5 + Math.sin(cam * 0.00003) * 90;
    var glowX = VP.x + 220, glowY = VP.y - 100;
    var sun = x.createRadialGradient(glowX, glowY, 20, glowX, glowY, 620);
    sun.addColorStop(0, 'rgba(255,80,200,.34)');
    sun.addColorStop(0.45, 'rgba(130,60,255,.16)');
    sun.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = sun; x.fillRect(0, 0, W, H);

    for (var st = 0; st < stars.length; st++) {
      var s = stars[st];
      x.globalAlpha = 0.35 + Math.sin(run * 1.4 + s.t) * 0.2;
      x.fillStyle = '#d9d2ff';
      x.fillRect(s.x, s.y, s.r, s.r);
    }
    x.globalAlpha = 1;

    /* far skyline */
    var span = 2400;
    for (var f = 0; f < far.length; f++) {
      var b = far[f];
      var bx = ((b.w + 30) * f - cam * 0.07) % span;
      if (bx < -span / 2) bx += span;
      if (bx > W + 120) continue;
      bx -= 200;
      var bh = b.h * (0.8 + 0.4 * Math.sin(f));
      x.fillStyle = 'rgba(72,44,138,.55)';
      x.fillRect(bx, VP.y - bh, b.w, bh + 60);
      x.fillStyle = 'rgba(255,196,255,.16)';
      for (var wy = VP.y - bh + 16; wy < VP.y - 10; wy += 30) {
        for (var wx = 8; wx < b.w - 12; wx += 20) {
          if ((wx * 3 + wy + f) % 7 < 2) x.fillRect(bx + wx, wy, 6, 9);
        }
      }
    }

    /* mid towers with depth: tops recede, edges lean to the vanishing point */
    for (var mI = 0; mI < mid.length; mI++) {
      var m = mid[mI];
      var mx = ((m.w + 120) * mI - cam * 0.22) % (mid.length * 190);
      if (mx < -400) mx += mid.length * 190;
      mx -= 300;
      if (mx > W + 200) continue;

      var top = VP.y - m.h;
      var lean = (VP.x - mx) * 0.035;
      bevel(mx, top, mx + m.w, top,
            mx + m.w + lean, VP.y + 90, mx + lean, VP.y + 90,
            'rgba(18,14,44,.94)');
      // lit face toward the vanishing point
      bevel(mx + m.w, top, mx + m.w, VP.y + 90,
            mx + m.w + lean, VP.y + 90, mx + m.w + lean, top,
            'rgba(32,24,74,.85)');
      // crown light
      x.fillStyle = m.seed > 0.5 ? 'rgba(78,213,255,.85)' : 'rgba(255,77,157,.85)';
      x.shadowColor = x.fillStyle; x.shadowBlur = 16;
      x.fillRect(mx, top, m.w, 3);
      x.shadowBlur = 0;

      // windows
      for (var wy2 = top + 20; wy2 < VP.y + 40; wy2 += 26) {
        for (var wx2 = 12; wx2 < m.w - 14; wx2 += 26) {
          if ((wx2 + wy2 + mI) % 4 === 0) {
            x.fillStyle = 'rgba(255,214,120,.35)';
            x.fillRect(mx + wx2, wy2, 7, 11);
          }
        }
      }
      if (m.sign) {
        x.fillStyle = 'rgba(255,77,157,.7)';
        x.shadowColor = '#ff4d9d'; x.shadowBlur = 22;
        x.fillRect(mx + m.w * 0.24, top + 70, m.w * 0.4, 8);
        x.shadowBlur = 0;
      }
    }

    /* canyon haze under the rooftops */
    var haze = x.createLinearGradient(0, VP.y, 0, H);
    haze.addColorStop(0, 'rgba(90,40,160,.18)');
    haze.addColorStop(1, 'rgba(6,4,16,.95)');
    x.fillStyle = haze; x.fillRect(0, VP.y, W, H - VP.y);

    /* the roofs, drawn as slabs with a top face aimed at the vanishing point */
    for (var p = 0; p < plats.length; p++) {
      var pf = plats[p];
      var sx = pf.x - cam;
      if (sx > W + 120 || sx + pf.w < -120) continue;

      var depth = 48;
      var inset = 10;
      // top face, receding toward the vanishing point
      bevel(sx, pf.y, sx + pf.w, pf.y,
            sx + pf.w - inset * 3, pf.y - depth, sx + inset * 3, pf.y - depth,
            '#2a2258');
      x.strokeStyle = 'rgba(160,107,255,.5)';
      x.lineWidth = 2;
      x.beginPath();
      x.moveTo(sx + inset * 3, pf.y - depth);
      x.lineTo(sx + pf.w - inset * 3, pf.y - depth);
      x.stroke();
      // front face
      var front = x.createLinearGradient(sx, pf.y, sx, pf.y + 150);
      front.addColorStop(0, '#2d2468');
      front.addColorStop(0.45, '#191238');
      front.addColorStop(1, '#0a0818');
      x.fillStyle = front;
      x.fillRect(sx, pf.y, pf.w, 170);
      // left edge catches the city light
      x.fillStyle = 'rgba(78,213,255,.35)';
      x.fillRect(sx, pf.y, 3, 170);
      x.fillStyle = 'rgba(255,77,157,.5)';
      x.fillRect(sx, pf.y + 150, pf.w, 2);
      // support pillars fading into the canyon
      x.fillStyle = 'rgba(10,8,24,.9)';
      x.fillRect(sx + 18, pf.y + 60, 26, H);
      x.fillRect(sx + pf.w - 44, pf.y + 60, 26, H);

      // neon lip
      x.fillStyle = '#38e8ff';
      x.shadowColor = '#38e8ff'; x.shadowBlur = 26;
      x.fillRect(sx, pf.y - 2, pf.w, 4);
      x.shadowBlur = 0;
      x.fillStyle = 'rgba(255,255,255,.55)';
      x.fillRect(sx, pf.y - 2, pf.w, 1.5);

      // rooftop light strips
      x.fillStyle = 'rgba(160,107,255,.5)';
      for (var ls = sx + 24; ls < sx + pf.w - 24; ls += 74) x.fillRect(ls, pf.y + 22, 34, 3);
    }

    /* spikes */
    for (var spI = 0; spI < spikes.length; spI++) {
      var spx = spikes[spI], sx3 = spx.x - cam;
      if (sx3 > W + 120 || sx3 + spx.w < -120) continue;
      var count = Math.floor(spx.w / 22);
      for (var q = 0; q < count; q++) {
        var bx3 = sx3 + q * 22;
        x.fillStyle = '#ff3d7f';
        x.shadowColor = '#ff3d7f'; x.shadowBlur = 16;
        x.beginPath();
        x.moveTo(bx3, spx.y);
        x.lineTo(bx3 + 11, spx.y - 48);
        x.lineTo(bx3 + 22, spx.y);
        x.closePath(); x.fill();
        x.fillStyle = 'rgba(255,190,220,.7)';
        x.beginPath();
        x.moveTo(bx3 + 8, spx.y);
        x.lineTo(bx3 + 11, spx.y - 34);
        x.lineTo(bx3 + 14, spx.y);
        x.closePath(); x.fill();
      }
      x.shadowBlur = 0;
    }

    /* drones */
    for (var dI = 0; dI < drones.length; dI++) {
      var dr = drones[dI], dx2 = dr.x - cam;
      if (dx2 < -160 || dx2 > W + 160) continue;
      x.save();
      x.translate(dx2, dr.y);
      var eye = 0.6 + Math.sin(run * 8 + dI) * 0.4;
      x.fillStyle = 'rgba(255,77,157,' + (0.12 * eye) + ')';
      x.beginPath(); x.arc(0, 0, 62, 0, 6.2832); x.fill();
      x.fillStyle = '#1b1436';
      x.strokeStyle = '#ff4d9d';
      x.lineWidth = 3;
      x.beginPath();
      for (var v = 0; v < 6; v++) {
        var a = v / 6 * 6.2832 + Math.PI / 6;
        var vx = Math.cos(a) * 30, vy = Math.sin(a) * 22;
        if (v) x.lineTo(vx, vy); else x.moveTo(vx, vy);
      }
      x.closePath(); x.fill(); x.stroke();
      x.fillStyle = 'rgba(255,77,157,' + eye + ')';
      x.shadowColor = '#ff4d9d'; x.shadowBlur = 20;
      x.beginPath(); x.arc(0, 0, 7, 0, 6.2832); x.fill();
      x.shadowBlur = 0;
      x.restore();
    }

    /* coins: a spinning disc, squashed to fake rotation */
    for (var cI = 0; cI < coins.length; cI++) {
      var m = coins[cI], cx2 = m.x - cam;
      if (cx2 < -80 || cx2 > W + 80) continue;
      var bob = Math.sin(run * 4 + m.x * 0.01) * 7;
      var squash = Math.abs(Math.cos(run * 3 + cI));
      x.save();
      x.translate(cx2, m.y + bob);
      x.shadowColor = '#ffd166'; x.shadowBlur = 24;
      x.fillStyle = '#ffd166';
      x.beginPath(); x.ellipse(0, 0, 15 * (0.35 + squash * 0.65), 16, 0, 0, 6.2832); x.fill();
      x.fillStyle = '#8a5f00';
      x.beginPath(); x.ellipse(0, 0, 6 * (0.35 + squash * 0.65), 7, 0, 0, 6.2832); x.fill();
      x.restore();
    }

    /* trail */
    x.globalCompositeOperation = 'lighter';
    for (var tI = 0; tI < trail.length; tI++) {
      var tr = trail[tI], a = 1 - tr.age / tr.life;
      x.globalAlpha = a * 0.3;
      x.fillStyle = '#4ed5ff';
      x.beginPath(); x.arc(tr.x, tr.y, 16 * a, 0, 6.2832); x.fill();
    }
    x.globalAlpha = 1;
    x.globalCompositeOperation = 'source-over';

    /* runner */
    var flick = hurt > 0 && Math.floor(hurt * 16) % 2 === 0;
    if (!flick) {
      // shadow on the roof below
      var groundY = null;
      for (var gI = 0; gI < plats.length; gI++) {
        var gp = plats[gI], gsx = gp.x - cam;
        if (PX >= gsx && PX <= gsx + gp.w && gp.y >= pl.y - 6) { groundY = gp.y; break; }
      }
      if (groundY) {
        x.fillStyle = 'rgba(78,213,255,.18)';
        x.beginPath(); x.ellipse(PX, groundY + 4, 34, 9, 0, 0, 6.2832); x.fill();
      }

      x.save();
      x.translate(PX, pl.y - 52);
      x.rotate(pl.rot);
      var sq = 1 - pl.squash * 0.22;
      x.scale(1 / sq, sq);

      x.shadowColor = '#4ed5ff'; x.shadowBlur = 30;
      var body = x.createLinearGradient(-30, -40, 30, 44);
      body.addColorStop(0, '#c8f8ff');
      body.addColorStop(0.5, '#4ed5ff');
      body.addColorStop(1, '#a06bff');
      x.fillStyle = body;
      x.beginPath();
      if (x.roundRect) x.roundRect(-30, -42, 60, 84, 22); else x.rect(-30, -42, 60, 84);
      x.fill();
      x.shadowBlur = 0;

      // visor
      x.fillStyle = '#04101c';
      x.beginPath();
      if (x.roundRect) x.roundRect(-19, -26, 42, 20, 9); else x.rect(-19, -26, 42, 20);
      x.fill();
      x.fillStyle = '#8ef0c0';
      x.fillRect(-12, -21, 9, 10);
      x.fillRect(6, -21, 9, 10);

      // scarf trailing behind
      x.strokeStyle = 'rgba(255,77,157,.9)';
      x.lineWidth = 9; x.lineCap = 'round';
      x.beginPath();
      x.moveTo(-26, -14);
      x.quadraticCurveTo(-64, -26 + Math.sin(run * 14) * 10, -96, 4 + Math.sin(run * 14) * 12);
      x.stroke();

      // legs
      x.strokeStyle = '#4ed5ff';
      x.lineWidth = 8;
      var swing = pl.onGround ? Math.sin(run * 20) * 14 : 10;
      x.beginPath(); x.moveTo(-9, 40); x.lineTo(-9 - swing, 60); x.stroke();
      x.beginPath(); x.moveTo(9, 40); x.lineTo(9 + swing, 60); x.stroke();
      x.restore();
    }

    /* speed streaks at the edges */
    x.globalCompositeOperation = 'lighter';
    for (var rI = 0; rI < rain.length; rI++) {
      var rn = rain[rI];
      rn.x -= (speed * 0.55 + rn.s * 260) * dt;
      if (rn.x < -30) { rn.x = W + Math.random() * 80; rn.y = Math.random() * H; }
      x.globalAlpha = 0.1 + rn.s * 0.14;
      x.strokeStyle = rn.s > 0.7 ? '#ff6fd0' : '#7fe8ff';
      x.lineWidth = 1 + rn.s * 1.4;
      x.beginPath(); x.moveTo(rn.x, rn.y); x.lineTo(rn.x + rn.l * (1 + speed / 500), rn.y + 2); x.stroke();
    }
    x.globalAlpha = 1;
    x.globalCompositeOperation = 'source-over';

    /* hurt vignette */
    if (hurt > 0) {
      x.fillStyle = 'rgba(255,40,110,' + (hurt * 0.16) + ')';
      x.fillRect(0, 0, W, H);
    }

    K.draw(x);
    x.restore();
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
    if (e.key === ' ' || e.key === 'ArrowUp' || e.key === 'w' || e.key === 'W') {
      e.preventDefault();
      if (!e.repeat) press();
    }
    if ((e.key === 'Enter' || e.key === 'r' || e.key === 'R') && !alive) reset();
  });
  document.addEventListener('keyup', function (e) {
    if (e.key === ' ' || e.key === 'ArrowUp' || e.key === 'w' || e.key === 'W') release();
  });
  window.addEventListener('blur', release);

  if (again) again.addEventListener('click', reset);
  if (K) K.wireSound();

  window.MDN = {
    restart: reset,
    state: function () {
      return { score: score, lives: lives, alive: alive, best: best, speed: speed };
    }
  };

  reset();
  requestAnimationFrame(loop);
})();
