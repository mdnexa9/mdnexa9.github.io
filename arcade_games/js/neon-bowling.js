/* Neon Bowling — ten frames, two rolls, pins that knock each other over.
 * Drag up from the ball to choose the angle and the power, let go to roll. */
(function () {
  'use strict';

  var K = window.Kit;
  var cv = document.getElementById('c'), x = cv.getContext('2d');
  var W = 720, H = 1180;
  cv.width = W; cv.height = H;

  var scoreEl = document.getElementById('score');
  var frameEl = document.getElementById('lives');
  var bestEl = document.getElementById('best');
  var ov = document.getElementById('ov'), ovScore = document.getElementById('ovScore');
  var ovTitle = document.getElementById('ovTitle');
  var again = document.getElementById('again');

  var LANE_L = 132, LANE_R = 588, BALL_Y = 1072;
  var pins, ball, score, frame, roll, frameDown, phase, timer, settle, aim;
  var best = 0;
  try { best = parseInt(localStorage.getItem('mdn:bowling:best') || '0', 10) || 0; } catch (e) { best = 0; }

  function setupPins() {
    pins = [];
    var rows = [1, 2, 3, 4];
    for (var r = 0; r < rows.length; r++) {
      var n = rows[r];
      for (var i = 0; i < n; i++) {
        pins.push({
          x: 360 + (i - (n - 1) / 2) * 64,
          y: 404 - r * 68,
          vx: 0, vy: 0, a: 0, spin: 0, down: false, r: 17
        });
      }
    }
  }

  function resetBall() {
    ball = { x: 360, y: BALL_Y, vx: 0, vy: 0, hook: 0, gutter: false };
    aim = { on: false, sx: 0, sy: 0, px: 360, py: BALL_Y };
  }

  function hud() {
    scoreEl.textContent = String(score);
    frameEl.textContent = Math.min(frame, 10) + '/10';
    bestEl.textContent = String(best);
  }

  function reset() {
    score = 0; frame = 1; roll = 0; frameDown = 0;
    phase = 'aim'; timer = 0; settle = 0;
    setupPins(); resetBall(); hud();
    ovTitle.textContent = 'Match over';
    ov.classList.add('hide');
    K.reset();
  }

  function aimValues() {
    var dx = aim.px - aim.sx, dy = aim.py - aim.sy;
    return {
      ang: Math.max(-0.34, Math.min(0.34, dx / 420)),
      power: Math.max(0.25, Math.min(1, (-dy) / 320))
    };
  }

  function shoot() {
    var v = aimValues();
    var speed = 900 + v.power * 620;
    ball.vx = Math.sin(v.ang) * speed;
    ball.vy = -Math.cos(v.ang) * speed;
    ball.hook = (aim.px - aim.sx) / 320 * 210;
    phase = 'roll'; timer = 0; aim.on = false;
    K.fx('jump');
    K.pop(360, BALL_Y - 70, Math.round(v.power * 100) + '%', '#ffd166', 24);
  }

  function knock(p, vx, vy) {
    if (p.down) return;
    p.down = true; p.vx = vx; p.vy = vy;
    p.spin = (Math.random() - 0.5) * 9;
    K.fx('hit');
    K.burst(p.x, p.y, 7, { color: '#ffd166', speed: 4.5, life: 0.4, size: 2.4 });
  }

  function step(dt) {
    if (phase === 'roll') {
      timer += dt;
      ball.vx += ball.hook * dt;
      ball.x += ball.vx * dt;
      ball.y += ball.vy * dt;
      if (ball.x < LANE_L + 12 || ball.x > LANE_R - 12) { ball.vx = 0; ball.gutter = true; }
      for (var i = 0; i < pins.length; i++) {
        var p = pins[i];
        if (p.down) continue;
        var dx = p.x - ball.x, dy = p.y - ball.y;
        var d = Math.hypot(dx, dy) || 1;
        if (d < 42) {
          knock(p, ball.vx * 0.42 + (dx / d) * 130, ball.vy * 0.35 + (dy / d) * 90);
          ball.vx += (dx / d) * 42;
          ball.vy *= 0.86;
          K.shake(3);
        }
      }
      if (ball.y < 140 || timer > 4.2 || (ball.gutter && ball.y < 320)) {
        phase = 'settle'; settle = 0;
      }
    }

    for (var a = 0; a < pins.length; a++) {
      var q = pins[a];
      if (!q.down) continue;
      q.x += q.vx * dt; q.y += q.vy * dt;
      q.vx *= 0.93; q.vy *= 0.93;
      q.a += q.spin * dt;
      if (q.x < LANE_L + 18) { q.x = LANE_L + 18; q.vx *= -0.5; }
      if (q.x > LANE_R - 18) { q.x = LANE_R - 18; q.vx *= -0.5; }
      if (q.vx * q.vx + q.vy * q.vy < 40) { q.vx = 0; q.vy = 0; q.spin = 0; }
      for (var b = 0; b < pins.length; b++) {
        var s = pins[b];
        if (s === q || s.down) continue;
        var ddx = s.x - q.x, ddy = s.y - q.y;
        if (Math.hypot(ddx, ddy) < 34) {
          knock(s, q.vx * 0.9 + ddx * 2, q.vy * 0.9 + ddy * 2);
        }
      }
    }

    if (phase === 'settle') {
      settle += dt;
      if (settle > 0.7) finishRoll();
    }
  }

  function finishRoll() {
    var down = 0;
    for (var i = 0; i < pins.length; i++) if (pins[i].down) down++;
    var gained = down - frameDown;
    frameDown = down;
    score += Math.max(0, gained);

    if (roll === 0 && down === 10) {
      score += 10;
      hud();
      K.pop(360, 300, 'STRIKE', '#ffd166', 42);
      K.fx('perfect'); K.shake(11);
      nextFrame();
    } else if (roll === 1) {
      if (down === 10) {
        score += 5;
        hud();
        K.pop(360, 300, 'SPARE', '#8ef0c0', 36);
        K.fx('point');
      }
      nextFrame();
    } else {
      roll = 1;
      hud();
      resetBall();
      phase = 'aim';
    }
  }

  function nextFrame() {
    frame += 1;
    hud();
    if (frame > 10) { over(); return; }
    roll = 0; frameDown = 0;
    setupPins(); resetBall();
    phase = 'aim';
  }

  function over() {
    phase = 'over';
    if (score > best) {
      best = score;
      try { localStorage.setItem('mdn:bowling:best', String(best)); } catch (e) {}
    }
    hud();
    ovTitle.textContent = score >= 100 ? 'Strike machine' : 'Match over';
    ovScore.textContent = String(score);
    ov.classList.remove('hide');
    K.fx('lose');
  }

  /* ---------- drawing ---------- */
  function drawLane() {
    var bg = x.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#070616');
    bg.addColorStop(0.55, '#0a0824');
    bg.addColorStop(1, '#05040f');
    x.fillStyle = bg; x.fillRect(0, 0, W, H);

    x.fillStyle = '#06051a';
    x.fillRect(0, 150, LANE_L, H - 150);
    x.fillRect(LANE_R, 150, W - LANE_R, H - 150);

    var lg = x.createLinearGradient(LANE_L, 0, LANE_R, 0);
    lg.addColorStop(0, '#131033');
    lg.addColorStop(0.5, '#1c1745');
    lg.addColorStop(1, '#131033');
    x.fillStyle = lg;
    x.fillRect(LANE_L, 150, LANE_R - LANE_L, H - 150);

    x.strokeStyle = 'rgba(130,120,220,.13)';
    x.lineWidth = 1;
    for (var i = 1; i < 10; i++) {
      var lx = LANE_L + (LANE_R - LANE_L) * i / 10;
      x.beginPath(); x.moveTo(lx, 150); x.lineTo(lx, H); x.stroke();
    }

    x.strokeStyle = '#38e8ff';
    x.shadowColor = '#38e8ff'; x.shadowBlur = 20; x.lineWidth = 3;
    x.beginPath();
    x.moveTo(LANE_L, 150); x.lineTo(LANE_L, H);
    x.moveTo(LANE_R, 150); x.lineTo(LANE_R, H);
    x.stroke();
    x.shadowBlur = 0;

    // guide arrows near the foul line
    x.fillStyle = 'rgba(160,107,255,.5)';
    for (var a = 0; a < 5; a++) {
      var ax = LANE_L + 60 + a * (LANE_R - LANE_L - 120) / 4;
      x.beginPath();
      x.moveTo(ax, 940); x.lineTo(ax - 10, 968); x.lineTo(ax + 10, 968);
      x.closePath(); x.fill();
    }
  }

  function drawPin(p) {
    x.save();
    x.translate(p.x, p.y);
    if (p.down) x.rotate(p.a);
    x.globalAlpha = p.down ? 0.55 : 1;
    if (!p.down) { x.shadowColor = '#ffd166'; x.shadowBlur = 16; }
    x.fillStyle = p.down ? '#6c6790' : '#ffeec4';
    x.beginPath(); x.arc(0, -10, 9, 0, 6.2832); x.fill();
    x.beginPath();
    x.moveTo(-8, -2);
    x.quadraticCurveTo(-13, 13, -10, 20);
    x.quadraticCurveTo(0, 25, 10, 20);
    x.quadraticCurveTo(13, 13, 8, -2);
    x.closePath(); x.fill();
    x.fillStyle = '#ff5f6d';
    x.fillRect(-10, -2, 20, 4);
    x.fillRect(-9, 9, 18, 3);
    x.restore();
  }

  function drawBall() {
    var g = x.createRadialGradient(ball.x - 9, ball.y - 11, 4, ball.x, ball.y, 26);
    g.addColorStop(0, '#eafcff');
    g.addColorStop(0.45, '#3ec9ff');
    g.addColorStop(1, '#5a2bff');
    x.save();
    x.shadowColor = '#38e8ff'; x.shadowBlur = 26;
    x.fillStyle = g;
    x.beginPath(); x.arc(ball.x, ball.y, 24, 0, 6.2832); x.fill();
    x.shadowBlur = 0;
    x.fillStyle = 'rgba(6,8,26,.75)';
    x.beginPath(); x.arc(ball.x - 6, ball.y - 7, 4, 0, 6.2832); x.fill();
    x.beginPath(); x.arc(ball.x + 5, ball.y - 9, 3.4, 0, 6.2832); x.fill();
    x.beginPath(); x.arc(ball.x - 1, ball.y + 5, 3.4, 0, 6.2832); x.fill();
    x.restore();
  }

  function drawAim() {
    if (phase !== 'aim' || !aim.on) return;
    var v = aimValues();
    var len = 150 + v.power * 190;
    var ex = 360 + Math.sin(v.ang) * len;
    var ey = BALL_Y - Math.cos(v.ang) * len;
    x.save();
    x.strokeStyle = 'rgba(255,209,102,.75)';
    x.lineWidth = 4;
    x.setLineDash([12, 12]);
    x.beginPath(); x.moveTo(360, BALL_Y); x.lineTo(ex, ey); x.stroke();
    x.setLineDash([]);
    x.fillStyle = '#ffd166';
    x.beginPath();
    x.arc(ex, ey, 9, 0, 6.2832); x.fill();
    // power bar
    x.fillStyle = 'rgba(255,255,255,.14)';
    x.fillRect(150, BALL_Y + 40, 140, 12);
    var pg = x.createLinearGradient(150, 0, 290, 0);
    pg.addColorStop(0, '#8ef0c0'); pg.addColorStop(1, '#ff5f6d');
    x.fillStyle = pg;
    x.fillRect(150, BALL_Y + 40, 140 * v.power, 12);
    x.restore();
  }

  function draw() {
    drawLane();

    // pin deck glow
    var deck = x.createRadialGradient(360, 300, 20, 360, 300, 260);
    deck.addColorStop(0, 'rgba(255,209,102,.14)');
    deck.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = deck; x.fillRect(0, 120, W, 460);

    for (var i = 0; i < pins.length; i++) drawPin(pins[i]);
    drawBall();
    drawAim();

    var vig = x.createRadialGradient(W / 2, H / 2, H * 0.34, W / 2, H / 2, H * 0.78);
    vig.addColorStop(0, 'rgba(0,0,0,0)');
    vig.addColorStop(1, 'rgba(0,0,0,.6)');
    x.fillStyle = vig; x.fillRect(0, 0, W, H);

    K.draw(x);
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
    aim.on = true; aim.sx = p.x; aim.sy = p.y; aim.px = p.x; aim.py = p.y;
    try { cv.setPointerCapture(e.pointerId); } catch (err) {}
  });
  cv.addEventListener('pointermove', function (e) {
    if (!aim.on) return;
    var p = pos(e);
    aim.px = p.x; aim.py = p.y;
    if (Math.random() < 0.35) {
      K.burst(360, BALL_Y, 1, { color: '#ffd166', speed: 2, life: 0.3, size: 2 });
    }
  });
  cv.addEventListener('pointerup', function () {
    if (!aim.on) return;
    if (aim.py - aim.sy < -30) shoot();
    else aim.on = false;
  });

  document.addEventListener('keydown', function (e) {
    if (e.key === ' ' || e.key === 'Enter') {
      e.preventDefault();
      if (phase === 'over') { reset(); return; }
      if (phase === 'aim') {
        aim.on = true; aim.sx = 360; aim.sy = BALL_Y + 300;
        aim.px = 360; aim.py = BALL_Y;
        shoot();
      }
    }
  });

  again.addEventListener('click', reset);
  if (K) K.wireSound();
  reset();
  requestAnimationFrame(loop);
})();
