(function () {
  'use strict';

  var K = window.Kit;
  var cv = document.getElementById('c');
  var x = cv.getContext('2d');
  var W = 720, H = 1040;
  cv.width = W; cv.height = H;

  var scoreEl = document.getElementById('score');
  var bestEl = document.getElementById('best');
  var livesEl = document.getElementById('lives');
  var levelEl = document.getElementById('level');
  var ov = document.getElementById('ov');
  var ovScore = document.getElementById('ovScore');
  var ovTitle = document.getElementById('ovTitle');
  var again = document.getElementById('again');
  var KEY = 'mdn:best:brick-breaker';

  var best = 0;
  try { best = parseInt(localStorage.getItem(KEY) || '0', 10) || 0; } catch (e) {}
  bestEl.textContent = best;

  var paddle = { x: W / 2, w: 150, h: 18, y: H - 84, wide: 0 };
  var balls = [], bricks = [], powerups = [];
  var score = 0, lives = 3, level = 1, running = true;
  var keys = { left: false, right: false };
  var combo = 0, comboT = 0, slow = 0, flash = 0;
  var COLORS = ['#38e8ff', '#8f7bff', '#c46bff', '#ff5fd2', '#ff9a4c'];

  function makeBricks() {
    bricks = [];
    var cols = 8, rows = 4 + Math.min(level, 3);
    var pad = 46, gap = 9;
    var bw = (W - pad * 2 - gap * (cols - 1)) / cols;
    var bh = 42;
    for (var r = 0; r < rows; r++) {
      for (var c = 0; c < cols; c++) {
        bricks.push({
          x: pad + c * (bw + gap), y: 108 + r * (bh + gap),
          w: bw, h: bh, hp: r < 2 && level > 1 ? 2 : 1,
          color: COLORS[r % COLORS.length], hits: 0
        });
      }
    }
  }

  function newBall(stuck) {
    return { x: paddle.x, y: paddle.y - 14, vx: 0, vy: 0, r: 12, stuck: stuck !== false, trail: [] };
  }

  function attach() {
    balls = [newBall(true)];
    powerups = [];
    paddle.w = 150;
    paddle.x = W / 2;
  }

  function launch() {
    var b = balls.find(function (o) { return o.stuck; });
    if (!running || !b) return;
    b.stuck = false;
    var sp = 8.2 + level * 0.55;
    var a = -Math.PI / 2 + (Math.random() - 0.5) * 0.7;
    b.vx = Math.cos(a) * sp;
    b.vy = Math.sin(a) * sp;
    K.tone(300, 0.1, { type: 'square', to: 620, vol: 0.24 });
  }

  function reset(full) {
    if (full) { score = 0; lives = 3; level = 1; scoreEl.textContent = '0'; }
    livesEl.textContent = lives;
    levelEl.textContent = level;
    makeBricks();
    running = true;
    slow = 0; combo = 0; comboT = 0; flash = 0;
    K.reset();
    ov.classList.add('hide');
    attach();
  }

  function gameOver(win) {
    running = false;
    K.fx(win ? 'perfect' : 'lose');
    K.shake(16);
    if (score > best) {
      best = score;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
      bestEl.textContent = best;
    }
    ovTitle.textContent = win ? 'All clear' : 'Out of lives';
    ovScore.textContent = score;
    ov.classList.remove('hide');
  }

  function dropPowerup(b) {
    var roll = Math.random();
    if (roll > 0.2) return;
    var type = roll < 0.07 ? 'multi' : roll < 0.11 ? 'life' : roll < 0.16 ? 'wide' : 'slow';
    powerups.push({ x: b.x + b.w / 2, y: b.y + b.h / 2, vy: 2.6, type: type, t: 0 });
  }

  function hitBrick(b, ball) {
    b.hp -= 1;
    b.hits += 1;
    combo = comboT > 0 ? combo + 1 : 1;
    comboT = 2.2;
    var mult = Math.min(combo, 5);
    var pts = (b.hp > 0 ? 5 : 10) * mult;
    score += pts;
    scoreEl.textContent = score;
    K.burst(ball.x, ball.y, 7, { color: b.color, speed: 5, life: 0.4, size: 2.6, square: true });
    K.fx('hit');
    K.shake(2.2);
    if (mult > 1) K.pop(b.x + b.w / 2, b.y, '×' + mult, '#ffd166', 22);
    if (b.hp <= 0) {
      dropPowerup(b);
      K.burst(b.x + b.w / 2, b.y + b.h / 2, 10, { color: b.color, speed: 7, life: 0.5 });
      K.fx('break');
    }
  }

  function expire(dt) {
    if (paddle.wide > 0) {
      paddle.wide -= dt;
      if (paddle.wide <= 0) paddle.w = 150;
    }
    if (slow > 0) slow -= dt;
    if (comboT > 0) { comboT -= dt; if (comboT <= 0) combo = 0; }
  }

  function moveBalls(k) {
    for (var bi = balls.length - 1; bi >= 0; bi--) {
      var ball = balls[bi];
      if (ball.stuck) { ball.x = paddle.x; ball.y = paddle.y - ball.r - 2; continue; }

      ball.trail.push({ x: ball.x, y: ball.y });
      if (ball.trail.length > 7) ball.trail.shift();

      ball.x += ball.vx * k;
      ball.y += ball.vy * k;

      if (ball.x - ball.r < 0) { ball.x = ball.r; ball.vx = Math.abs(ball.vx); }
      if (ball.x + ball.r > W) { ball.x = W - ball.r; ball.vx = -Math.abs(ball.vx); }
      if (ball.y - ball.r < 0) { ball.y = ball.r; ball.vy = Math.abs(ball.vy); }

      if (ball.y - ball.r > H) { balls.splice(bi, 1); continue; }

      var pl = paddle.x - paddle.w / 2, pr = paddle.x + paddle.w / 2;
      if (ball.vy > 0 && ball.y + ball.r >= paddle.y && ball.y - ball.r < paddle.y + paddle.h &&
          ball.x >= pl - ball.r && ball.x <= pr + ball.r) {
        var rel = Math.max(-1, Math.min(1, (ball.x - paddle.x) / (paddle.w / 2)));
        var ang = rel * 1.05;
        var sp = Math.sqrt(ball.vx * ball.vx + ball.vy * ball.vy);
        ball.vx = Math.sin(ang) * sp;
        ball.vy = -Math.abs(Math.cos(ang) * sp);
        ball.y = paddle.y - ball.r - 1;
        combo = 0;
        K.burst(ball.x, paddle.y, 6, { color: '#7b8cf8', speed: 4, life: 0.3, size: 2 });
      }

      for (var i = 0; i < bricks.length; i++) {
        var b = bricks[i];
        if (!b) continue;
        if (ball.x + ball.r < b.x || ball.x - ball.r > b.x + b.w) continue;
        if (ball.y + ball.r < b.y || ball.y - ball.r > b.y + b.h) continue;

        var oL = ball.x + ball.r - b.x, oR = b.x + b.w - (ball.x - ball.r);
        var oT = ball.y + ball.r - b.y, oB = b.y + b.h - (ball.y - ball.r);
        var m = Math.min(oL, oR, oT, oB);
        if (m === oL) { ball.vx = -Math.abs(ball.vx); ball.x = b.x - ball.r; }
        else if (m === oR) { ball.vx = Math.abs(ball.vx); ball.x = b.x + b.w + ball.r; }
        else if (m === oT) { ball.vy = -Math.abs(ball.vy); ball.y = b.y - ball.r; }
        else { ball.vy = Math.abs(ball.vy); ball.y = b.y + b.h + ball.r; }

        hitBrick(b, ball);
        if (b.hp <= 0) bricks[i] = null;
        break;
      }
    }

    if (!balls.length) {
      lives -= 1;
      livesEl.textContent = lives;
      if (lives <= 0) return gameOver(false);
      K.fx('lose');
      K.shake(10);
      attach();
      return;
    }

    if (bricks.length && bricks.every(function (b) { return !b; })) {
      level += 1;
      levelEl.textContent = level;
      score += 25;
      scoreEl.textContent = score;
      K.fx('perfect');
      K.pop(W / 2, H / 2, 'Level ' + level, '#8ef0c0', 40);
      makeBricks();
      attach();
    }
  }

  function movePowerups(k) {
    for (var i = powerups.length - 1; i >= 0; i--) {
      var p = powerups[i];
      p.y += p.vy * k;
      p.t += k;
      if (p.y > H + 30) { powerups.splice(i, 1); continue; }
      if (p.y > paddle.y - 16 && p.y < paddle.y + 30 && Math.abs(p.x - paddle.x) < paddle.w / 2 + 20) {
        powerups.splice(i, 1);
        K.fx('point');
        K.pop(p.x, p.y, p.type === 'life' ? '+1 life' : p.type === 'multi' ? 'Multi!' : p.type === 'wide' ? 'Wide paddle' : 'Slow ball', '#8ef0c0', 22);
        if (p.type === 'life') { lives = Math.min(5, lives + 1); livesEl.textContent = lives; }
        else if (p.type === 'wide') { paddle.w = 240; paddle.wide = 10; }
        else if (p.type === 'slow') slow = 8;
        else if (p.type === 'multi') {
          var src = balls[0];
          if (src && balls.length < 4) {
            for (var n = 0; n < 2; n++) {
              var nb = { x: src.x, y: src.y, vx: src.vx * 0.9 + (n ? 2.4 : -2.4), vy: src.vy, r: 12, stuck: false, trail: [] };
              balls.push(nb);
            }
          }
        }
      }
    }
  }

  function roundRect(g, px, py, w, h, r) {
    g.beginPath();
    g.moveTo(px + r, py);
    g.arcTo(px + w, py, px + w, py + h, r);
    g.arcTo(px + w, py + h, px, py + h, r);
    g.arcTo(px, py + h, px, py, r);
    g.arcTo(px, py, px + w, py, r);
    g.closePath();
  }

  function draw(ts) {
    var g = x.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#0b1030');
    g.addColorStop(0.55, '#070a18');
    g.addColorStop(1, '#04050c');
    x.fillStyle = g;
    x.fillRect(0, 0, W, H);

    x.strokeStyle = 'rgba(78,213,255,0.05)';
    x.lineWidth = 1;
    for (var i = 1; i < 9; i++) { x.beginPath(); x.moveTo(i * 80, 0); x.lineTo(i * 80, H); x.stroke(); }
    for (var j = 1; j < 13; j++) { x.beginPath(); x.moveTo(0, j * 80); x.lineTo(W, j * 80); x.stroke(); }

    for (var bi = 0; bi < bricks.length; bi++) {
      var b = bricks[bi];
      if (!b) continue;
      var grad = x.createLinearGradient(b.x, b.y, b.x + b.w, b.y + b.h);
      grad.addColorStop(0, b.color);
      grad.addColorStop(1, 'rgba(10,14,28,0.35)');
      x.fillStyle = grad;
      x.shadowColor = b.color;
      x.shadowBlur = 16;
      roundRect(x, b.x, b.y, b.w, b.h, 10);
      x.fill();
      x.shadowBlur = 0;
      x.fillStyle = 'rgba(255,255,255,0.22)';
      roundRect(x, b.x + 4, b.y + 4, b.w - 8, 8, 4);
      x.fill();
      if (b.hp > 1) {
        x.fillStyle = 'rgba(255,255,255,0.8)';
        x.beginPath(); x.arc(b.x + b.w / 2, b.y + b.h / 2, 5, 0, 6.2832); x.fill();
      }
    }

    for (var pi = 0; pi < powerups.length; pi++) {
      var p = powerups[pi];
      var pc = p.type === 'life' ? '#8ef0c0' : p.type === 'multi' ? '#ffd166' : p.type === 'wide' ? '#38e8ff' : '#c46bff';
      x.save();
      x.translate(p.x, p.y);
      x.rotate(Math.sin(p.t / 12) * 0.3);
      x.fillStyle = pc;
      x.shadowColor = pc; x.shadowBlur = 20;
      roundRect(x, -16, -16, 32, 32, 9);
      x.fill();
      x.shadowBlur = 0;
      x.fillStyle = '#06111b';
      x.font = '800 15px -apple-system,Segoe UI,Roboto,sans-serif';
      x.textAlign = 'center'; x.textBaseline = 'middle';
      x.fillText(p.type === 'life' ? '+' : p.type === 'multi' ? '3' : p.type === 'wide' ? 'W' : 'S', 0, 1);
      x.restore();
    }

    var pg = x.createLinearGradient(paddle.x - paddle.w / 2, 0, paddle.x + paddle.w / 2, 0);
    pg.addColorStop(0, '#38e8ff');
    pg.addColorStop(0.5, '#8f7bff');
    pg.addColorStop(1, '#ff5fd2');
    x.fillStyle = pg;
    x.shadowColor = '#7b8cf8';
    x.shadowBlur = 24;
    roundRect(x, paddle.x - paddle.w / 2, paddle.y, paddle.w, paddle.h, paddle.h / 2);
    x.fill();
    x.shadowBlur = 0;

    for (var k = 0; k < balls.length; k++) {
      var ball = balls[k];
      for (var t = 0; t < ball.trail.length; t++) {
        var tp = ball.trail[t];
        x.globalAlpha = (t + 1) / ball.trail.length * 0.28;
        x.fillStyle = '#38e8ff';
        x.beginPath(); x.arc(tp.x, tp.y, ball.r * 0.9, 0, 6.2832); x.fill();
      }
      x.globalAlpha = 1;
      x.fillStyle = '#ffffff';
      x.shadowColor = '#38e8ff'; x.shadowBlur = 28;
      x.beginPath(); x.arc(ball.x, ball.y, ball.r, 0, 6.2832); x.fill();
      x.shadowBlur = 0;
      x.fillStyle = '#bfefff';
      x.beginPath(); x.arc(ball.x - 3, ball.y - 3, ball.r * 0.4, 0, 6.2832); x.fill();
    }

    if (balls.some(function (b) { return b.stuck; }) && running) {
      x.fillStyle = 'rgba(238,241,249,0.72)';
      x.font = '600 26px -apple-system,Segoe UI,Roboto,sans-serif';
      x.textAlign = 'center';
      x.fillText('Tap or press Space to launch', W / 2, H - 176);
    }

    K.draw(x);
    if (flash > 0) { x.fillStyle = 'rgba(140,90,255,' + (flash * 0.3).toFixed(3) + ')'; x.fillRect(0, 0, W, H); }
  }

  var last = 0;
  function loop(ts) {
    if (!last) last = ts;
    var dt = Math.min(ts - last, 60) / 16.667;
    last = ts;

    if (running) {
      if (keys.left) paddle.x -= 11 * dt;
      if (keys.right) paddle.x += 11 * dt;
      paddle.x = Math.max(paddle.w / 2, Math.min(W - paddle.w / 2, paddle.x));
      expire(dt / 60);
      var k = dt * (slow > 0 ? 0.66 : 1);
      moveBalls(k);
      movePowerups(k);
    }
    if (flash > 0) flash = Math.max(0, flash - dt / 25);
    K.update(dt / 60);
    draw(ts);
    requestAnimationFrame(loop);
  }

  function point(clientX) {
    var r = cv.getBoundingClientRect();
    var rel = (clientX - r.left) / r.width;
    paddle.x = Math.max(paddle.w / 2, Math.min(W - paddle.w / 2, rel * W));
    balls.forEach(function (b) { if (b.stuck) { b.x = paddle.x; b.y = paddle.y - b.r - 2; } });
  }

  cv.addEventListener('pointermove', function (ev) { point(ev.clientX); });
  cv.addEventListener('pointerdown', function (ev) { point(ev.clientX); launch(); });
  cv.addEventListener('touchmove', function (ev) { ev.preventDefault(); }, { passive: false });

  document.addEventListener('keydown', function (ev) {
    if (ev.key === 'ArrowLeft' || ev.key === 'a' || ev.key === 'A') { keys.left = true; ev.preventDefault(); }
    else if (ev.key === 'ArrowRight' || ev.key === 'd' || ev.key === 'D') { keys.right = true; ev.preventDefault(); }
    else if (ev.key === ' ' || ev.key === 'Enter') {
      ev.preventDefault();
      if (!running) reset(true); else launch();
    }
  });
  document.addEventListener('keyup', function (ev) {
    if (ev.key === 'ArrowLeft' || ev.key === 'a' || ev.key === 'A') keys.left = false;
    else if (ev.key === 'ArrowRight' || ev.key === 'd' || ev.key === 'D') keys.right = false;
  });

  again.addEventListener('click', function () { reset(true); });
  if (window.Kit) Kit.wireSound();
  reset(true);
  requestAnimationFrame(loop);
})();
