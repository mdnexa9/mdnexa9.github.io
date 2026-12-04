/* Gravity Well — aim the orb, let the planet bend its path, and reach the
 * portal. Every launch is one try: bounce off the planet on purpose, use the
 * moon's pull, and never let the orb come to rest. */
(function () {
  'use strict';

  var K = window.Kit;
  var cv = document.getElementById('c'), x = cv.getContext('2d');
  var W = 720, H = 1180;
  cv.width = W; cv.height = H;

  var scoreEl = document.getElementById('score');
  var livesEl = document.getElementById('lives');
  var levelEl = document.getElementById('wave');
  var ov = document.getElementById('ov'), ovScore = document.getElementById('ovScore');
  var ovTitle = document.getElementById('ovTitle');
  var again = document.getElementById('again');

  var G = 9.4e7;
  var level, score, attempts, best, phase, planet, moon, portal, orb, trail, aim, stars;
  var restT, flash, t, moonPos, winT;

  best = 0;
  try { best = parseInt(localStorage.getItem('mdn:gravity:best') || '0', 10) || 0; } catch (e) { best = 0; }

  function hud() {
    scoreEl.textContent = String(score);
    livesEl.textContent = String(attempts);
    levelEl.textContent = String(level);
    if (best > 0) scoreEl.title = 'Best ' + best;
  }

  function buildLevel(n) {
    planet = { x: 360, y: 640 - ((n - 1) % 3) * 74, r: 96 };
    var px = (n % 2) ? 96 + ((n * 53) % 60) : 624 - ((n * 53) % 60);
    var py = 150 + ((n * 91) % 130);
    portal = { x: px, y: py, r: 36, a: 0 };
    moon = null;
    if (n >= 3) {
      moon = { r: 34, orbit: 170 + ((n * 43) % 120), a: (n * 1.9) % 6.283, speed: 0.65 + (n % 4) * 0.16 };
      moonPos = { x: planet.x, y: planet.y };
    } else {
      moonPos = null;
    }
    resetOrb();
    trail = [];
  }

  function resetOrb() {
    orb = { x: 360, y: 1072, vx: 0, vy: 0, launched: false };
    restT = 0;
    phase = 'aim';
  }

  function reset() {
    level = 1; score = 0; attempts = 5; t = 0; flash = 0; winT = 0;
    buildLevel(1);
    aim = { on: false, sx: 0, sy: 0, px: 360, py: 1072 };
    stars = [];
    for (var i = 0; i < 110; i++) {
      stars.push({ x: Math.random() * W, y: Math.random() * H, s: Math.random() * 1.8 + 0.4, a: Math.random() });
    }
    ov.classList.add('hide');
    hud();
    K.reset();
  }

  function accel(px, py) {
    var ax = 0, ay = 0;
    function pull(bx, by, rad, m) {
      var dx = bx - px, dy = by - py;
      var d2 = Math.max(rad * rad * 0.8, dx * dx + dy * dy);
      var a = Math.min(2500, G * m / d2);
      var d = Math.sqrt(dx * dx + dy * dy) || 1;
      ax += (dx / d) * a;
      ay += (dy / d) * a;
    }
    pull(planet.x, planet.y, planet.r, 1);
    if (moon && moonPos) pull(moonPos.x, moonPos.y, moon.r, 0.22);
    return { ax: ax, ay: ay };
  }

  function collide(body, rad) {
    var dx = orb.x - body.x, dy = orb.y - body.y;
    var d = Math.hypot(dx, dy);
    var min = body.r + rad;
    if (d < min) {
      var nx = dx / (d || 1), ny = dy / (d || 1);
      orb.x = body.x + nx * min;
      orb.y = body.y + ny * min;
      var dot = orb.vx * nx + orb.vy * ny;
      if (dot < 0) {
        orb.vx -= 2 * dot * nx;
        orb.vy -= 2 * dot * ny;
        orb.vx *= 0.82; orb.vy *= 0.82;
        K.burst(orb.x, orb.y, 10, { color: '#38b6ff', speed: 5, life: 0.45 });
        K.fx('place');
        flash = 0.12;
      }
    }
  }

  function launch() {
    var dx = aim.px - orb.x, dy = aim.py - orb.y;
    var d = Math.hypot(dx, dy);
    if (d < 30) { aim.on = false; return; }
    var power = Math.min(1, d / 320);
    var speed = 300 + power * 700;
    orb.vx = dx / d * speed;
    orb.vy = dy / d * speed;
    orb.launched = true;
    phase = 'fly';
    aim.on = false;
    K.fx('jump');
    K.burst(orb.x, orb.y, 14, { color: '#5ef2c0', speed: 5, life: 0.4 });
  }

  function miss() {
    attempts -= 1;
    hud();
    K.fx('hit');
    K.shake(8);
    if (attempts <= 0) { over(); return; }
    resetOrb();
    trail = [];
  }

  function won() {
    score += 100 + attempts * 15;
    level += 1;
    attempts = 5;
    K.fx('perfect');
    K.shake(10);
    K.burst(portal.x, portal.y, 26, { color: '#5ef2c0', speed: 8, life: 0.7 });
    K.pop(portal.x, portal.y + 40, 'PORTAL', '#5ef2c0', 34);
    buildLevel(level);
    aim.on = false;
    hud();
  }

  function over() {
    phase = 'over';
    if (score > best) {
      best = score;
      try { localStorage.setItem('mdn:gravity:best', String(best)); } catch (e) {}
    }
    hud();
    ovTitle.textContent = 'Out of tries';
    ovScore.textContent = String(score);
    ov.classList.remove('hide');
    K.fx('lose');
  }

  function step(dt) {
    t += dt;
    if (flash > 0) flash = Math.max(0, flash - dt);
    if (portal) portal.a += dt * 1.6;

    if (moon) {
      moon.a += dt * moon.speed;
      moonPos = {
        x: planet.x + Math.cos(moon.a) * moon.orbit,
        y: planet.y + Math.sin(moon.a) * moon.orbit * 0.62
      };
    }
    if (orb.launched) {
      var a = accel(orb.x, orb.y);
      orb.vx += a.ax * dt;
      orb.vy += a.ay * dt;
      orb.vx *= 0.9994;
      orb.vy *= 0.9994;
      orb.x += orb.vx * dt;
      orb.y += orb.vy * dt;

      if (orb.x < 28) { orb.x = 28; orb.vx = Math.abs(orb.vx) * 0.78; }
      if (orb.x > W - 28) { orb.x = W - 28; orb.vx = -Math.abs(orb.vx) * 0.78; }
      if (orb.y < 34) { orb.y = 34; orb.vy = Math.abs(orb.vy) * 0.78; }
      if (orb.y > H - 26) { orb.y = H - 26; orb.vy = -Math.abs(orb.vy) * 0.78; }

      collide(planet, 17);
      if (moon && moonPos) collide({ x: moonPos.x, y: moonPos.y, r: moon.r }, 17);

      trail.push({ x: orb.x, y: orb.y, a: 1 });
      if (trail.length > 46) trail.shift();
      for (var i = 0; i < trail.length; i++) trail[i].a *= 0.965;

      if (Math.hypot(orb.x - portal.x, orb.y - portal.y) < portal.r + 10) {
        won();
        return;
      }

      var sp = Math.hypot(orb.vx, orb.vy);
      if (sp < 36) restT += dt; else restT = 0;
      if (restT > 0.75 || orb.y > H + 40) miss();
    }

    // star twinkle
    for (var s = 0; s < stars.length; s++) stars[s].a += dt * 0.8;
  }

  /* ---------- drawing ---------- */
  function drawSpace() {
    var bg = x.createLinearGradient(0, 0, W, H);
    bg.addColorStop(0, '#050417');
    bg.addColorStop(0.55, '#090527');
    bg.addColorStop(1, '#03020c');
    x.fillStyle = bg; x.fillRect(0, 0, W, H);

    for (var i = 0; i < stars.length; i++) {
      var st = stars[i];
      x.globalAlpha = 0.25 + Math.abs(Math.sin(st.a)) * 0.65;
      x.fillStyle = i % 7 === 0 ? '#8fd8ff' : '#cfcbe8';
      x.fillRect(st.x, st.y, st.s, st.s);
    }
    x.globalAlpha = 1;

    var neb = x.createRadialGradient(W * 0.75, H * 0.2, 20, W * 0.75, H * 0.2, 460);
    neb.addColorStop(0, 'rgba(94,242,192,.10)');
    neb.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = neb; x.fillRect(0, 0, W, H);
  }

  function drawPlanet() {
    var halo = x.createRadialGradient(planet.x, planet.y, planet.r * 0.6, planet.x, planet.y, planet.r * 2.1);
    halo.addColorStop(0, 'rgba(84,110,255,.34)');
    halo.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = halo;
    x.fillRect(planet.x - planet.r * 2.2, planet.y - planet.r * 2.2, planet.r * 4.4, planet.r * 4.4);

    var pg = x.createRadialGradient(planet.x - planet.r * 0.35, planet.y - planet.r * 0.4, 8, planet.x, planet.y, planet.r);
    pg.addColorStop(0, '#7ad7ff');
    pg.addColorStop(0.55, '#3556e0');
    pg.addColorStop(1, '#140a3a');
    x.save();
    x.shadowColor = '#4d7bff'; x.shadowBlur = 34;
    x.fillStyle = pg;
    x.beginPath(); x.arc(planet.x, planet.y, planet.r, 0, 6.2832); x.fill();
    x.restore();

    x.save();
    x.strokeStyle = 'rgba(140,200,255,.4)';
    x.lineWidth = 2;
    for (var i = 1; i <= 3; i++) {
      x.beginPath();
      x.ellipse(planet.x, planet.y, planet.r + 16 * i, (planet.r + 16 * i) * 0.34, -0.4, 0, 6.2832);
      x.stroke();
    }
    x.restore();

    if (moon && moonPos) {
      x.save();
      x.shadowColor = '#b06bff'; x.shadowBlur = 18;
      var mg = x.createRadialGradient(moonPos.x - 8, moonPos.y - 8, 3, moonPos.x, moonPos.y, moon.r);
      mg.addColorStop(0, '#ffd6ff');
      mg.addColorStop(1, '#7b4dff');
      x.fillStyle = mg;
      x.beginPath(); x.arc(moonPos.x, moonPos.y, moon.r, 0, 6.2832); x.fill();
      x.restore();
    }
  }

  function drawPortal() {
    x.save();
    x.translate(portal.x, portal.y);
    var pg = x.createRadialGradient(0, 0, 2, 0, 0, portal.r * 1.6);
    pg.addColorStop(0, 'rgba(200,255,235,.95)');
    pg.addColorStop(0.45, 'rgba(94,242,192,.55)');
    pg.addColorStop(1, 'rgba(94,242,192,0)');
    x.fillStyle = pg;
    x.beginPath(); x.arc(0, 0, portal.r * 1.6, 0, 6.2832); x.fill();

    x.strokeStyle = '#5ef2c0';
    x.lineWidth = 4;
    x.shadowColor = '#5ef2c0'; x.shadowBlur = 22;
    for (var i = 0; i < 3; i++) {
      x.beginPath();
      x.arc(0, 0, portal.r - i * 8, portal.a + i * 2.1, portal.a + i * 2.1 + 4.1);
      x.stroke();
    }
    x.restore();
  }

  function drawOrb() {
    for (var i = 0; i < trail.length; i++) {
      var tr = trail[i];
      x.globalAlpha = tr.a * 0.55;
      x.fillStyle = '#5ef2c0';
      x.beginPath(); x.arc(tr.x, tr.y, 3 + tr.a * 4, 0, 6.2832); x.fill();
    }
    x.globalAlpha = 1;

    x.save();
    x.shadowColor = '#8ef0c0'; x.shadowBlur = 26;
    var g = x.createRadialGradient(orb.x - 5, orb.y - 6, 2, orb.x, orb.y, 18);
    g.addColorStop(0, '#ffffff');
    g.addColorStop(0.5, '#8ef0c0');
    g.addColorStop(1, '#1fae86');
    x.fillStyle = g;
    x.beginPath(); x.arc(orb.x, orb.y, 17, 0, 6.2832); x.fill();
    x.restore();
  }

  function drawAim() {
    // launch pad
    x.save();
    x.strokeStyle = 'rgba(94,242,192,.45)';
    x.lineWidth = 2;
    x.setLineDash([8, 8]);
    x.beginPath(); x.arc(360, 1072, 30, 0, 6.2832); x.stroke();
    x.setLineDash([]);
    x.restore();

    if (!aim.on || phase !== 'aim') return;
    var dx = aim.px - orb.x, dy = aim.py - orb.y;
    var d = Math.hypot(dx, dy) || 1;
    var power = Math.min(1, d / 320);
    var ex = orb.x + dx / d * (90 + power * 150);
    var ey = orb.y + dy / d * (90 + power * 150);

    // short gravity preview: a dotted hint, not the whole flight
    var vx = dx / d * (300 + power * 700), vy = dy / d * (300 + power * 700);
    var sx = orb.x, sy = orb.y;
    x.fillStyle = 'rgba(142,240,192,.42)';
    for (var i = 0; i < 26; i++) {
      var aa = accel(sx, sy);
      vx += aa.ax * 0.016; vy += aa.ay * 0.016;
      sx += vx * 0.016; sy += vy * 0.016;
      if (sx < 0 || sx > W || sy < 0 || sy > H) break;
      x.beginPath(); x.arc(sx, sy, i % 4 === 0 ? 4 : 2, 0, 6.2832); x.fill();
    }

    x.save();
    x.strokeStyle = 'rgba(142,240,192,.8)';
    x.lineWidth = 4;
    x.setLineDash([14, 12]);
    x.beginPath(); x.moveTo(orb.x, orb.y); x.lineTo(ex, ey); x.stroke();
    x.setLineDash([]);
    x.fillStyle = '#8ef0c0';
    x.beginPath();
    x.moveTo(ex + dx / d * 16, ey + dy / d * 16);
    x.lineTo(ex - dy / d * 11, ey + dx / d * 11);
    x.lineTo(ex + dy / d * 11, ey - dx / d * 11);
    x.closePath(); x.fill();

    x.fillStyle = 'rgba(255,255,255,.14)';
    x.fillRect(150, 1136, 180, 12);
    var pg = x.createLinearGradient(150, 0, 330, 0);
    pg.addColorStop(0, '#8ef0c0'); pg.addColorStop(1, '#ff9d3d');
    x.fillStyle = pg;
    x.fillRect(150, 1136, 180 * power, 12);
    x.restore();
  }

  function draw() {
    drawSpace();
    drawPlanet();
    drawPortal();
    drawAim();
    if (phase !== 'over') drawOrb();

    if (flash > 0) {
      x.fillStyle = 'rgba(140,220,255,' + flash * 2.2 + ')';
      x.fillRect(0, 0, W, H);
    }

    var vig = x.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 0.8);
    vig.addColorStop(0, 'rgba(0,0,0,0)');
    vig.addColorStop(1, 'rgba(0,0,0,.65)');
    x.fillStyle = vig; x.fillRect(0, 0, W, H);

    K.draw(x);
  }

  function loop(ts) {
    if (!loop.last) loop.last = ts;
    var dt = Math.min(ts - loop.last, 28) / 1000;
    loop.last = ts;
    step(dt);
    draw();
    K.update(dt);
    requestAnimationFrame(loop);
  }

  /* ---------- input ---------- */
  function pos(e) {
    var r = cv.getBoundingClientRect();
    return {
      x: (e.clientX - r.left) / r.width * W,
      y: (e.clientY - r.top) / r.height * H
    };
  }

  cv.addEventListener('pointerdown', function (e) {
    if (phase !== 'aim') return;
    var p = pos(e);
    aim.on = true;
    aim.px = p.x; aim.py = p.y;
    try { cv.setPointerCapture(e.pointerId); } catch (err) {}
  });
  cv.addEventListener('pointermove', function (e) {
    if (!aim.on) return;
    var p = pos(e);
    aim.px = p.x; aim.py = p.y;
  });
  cv.addEventListener('pointerup', function () {
    if (aim.on) launch();
  });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Enter') {
      if (phase === 'over') reset();
      else if (phase === 'aim' && orb.x === 360) {
        aim.on = true; aim.px = 360; aim.py = 520;
      }
    }
  });

  again.addEventListener('click', reset);
  if (K) K.wireSound();
  reset();
  requestAnimationFrame(loop);
})();
