(function () {
  'use strict';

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

  var paddle = { x: W / 2, w: 150, h: 16, y: H - 78 };
  var ball = { x: 0, y: 0, vx: 0, vy: 0, r: 13 };
  var bricks = [];
  var score = 0, lives = 3, level = 1, running = true, stuck = true;
  var keys = { left: false, right: false };
  var ballSpeed = 8;

  var COLORS = ['#4ed5ff', '#7b8cf8', '#9e6df7', '#ff5fd2', '#ff8a4c'];

  function makeBricks() {
    bricks = [];
    var cols = 8, rows = 4 + Math.min(level, 3);
    var pad = 46, gap = 9;
    var bw = (W - pad * 2 - gap * (cols - 1)) / cols;
    var bh = 40;
    for (var r = 0; r < rows; r++) {
      for (var c = 0; c < cols; c++) {
        bricks.push({
          x: pad + c * (bw + gap),
          y: 110 + r * (bh + gap),
          w: bw, h: bh,
          hp: r < 2 && level > 1 ? 2 : 1,
          color: COLORS[r % COLORS.length]
        });
      }
    }
  }

  function attach() {
    stuck = true;
    paddle.x = W / 2;
    ball.x = W / 2;
    ball.y = paddle.y - ball.r - 2;
    ball.vx = 0;
    ball.vy = 0;
  }

  function launch() {
    if (!stuck || !running) return;
    stuck = false;
    var a = -Math.PI / 2 + (Math.random() - 0.5) * 0.7;
    ballSpeed = 8 + level * 0.6;
    ball.vx = Math.cos(a) * ballSpeed;
    ball.vy = Math.sin(a) * ballSpeed;
  }

  function reset(full) {
    if (full) { score = 0; lives = 3; level = 1; scoreEl.textContent = '0'; }
    livesEl.textContent = lives;
    levelEl.textContent = level;
    makeBricks();
    running = true;
    ov.classList.add('hide');
    attach();
  }

  function gameOver(win) {
    running = false;
    if (score > best) {
      best = score;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
      bestEl.textContent = best;
    }
    ovTitle.textContent = win ? 'All clear' : 'Out of lives';
    ovScore.textContent = score;
    ov.classList.remove('hide');
  }

  function hitBrick(b) {
    b.hp -= 1;
    score += b.hp > 0 ? 5 : 10;
    scoreEl.textContent = score;
    return b.hp <= 0;
  }

  function moveBall() {
    if (stuck) {
      ball.x = paddle.x;
      ball.y = paddle.y - ball.r - 2;
      return;
    }
    ball.x += ball.vx;
    ball.y += ball.vy;

    if (ball.x - ball.r < 0) { ball.x = ball.r; ball.vx = Math.abs(ball.vx); }
    if (ball.x + ball.r > W) { ball.x = W - ball.r; ball.vx = -Math.abs(ball.vx); }
    if (ball.y - ball.r < 0) { ball.y = ball.r; ball.vy = Math.abs(ball.vy); }

    if (ball.y - ball.r > H) {
      lives -= 1;
      livesEl.textContent = lives;
      if (lives <= 0) return gameOver(false);
      attach();
      return;
    }

    var pl = paddle.x - paddle.w / 2, pr = paddle.x + paddle.w / 2;
    if (ball.vy > 0 && ball.y + ball.r >= paddle.y && ball.y - ball.r < paddle.y + paddle.h &&
        ball.x >= pl - ball.r && ball.x <= pr + ball.r) {
      var rel = (ball.x - paddle.x) / (paddle.w / 2);
      rel = Math.max(-1, Math.min(1, rel));
      var ang = rel * 1.05;
      var sp = Math.sqrt(ball.vx * ball.vx + ball.vy * ball.vy);
      ball.vx = Math.sin(ang) * sp;
      ball.vy = -Math.abs(Math.cos(ang) * sp);
      ball.y = paddle.y - ball.r - 1;
    }

    for (var i = 0; i < bricks.length; i++) {
      var b = bricks[i];
      if (!b) continue;
      if (ball.x + ball.r < b.x || ball.x - ball.r > b.x + b.w) continue;
      if (ball.y + ball.r < b.y || ball.y - ball.r > b.y + b.h) continue;

      var overlapL = ball.x + ball.r - b.x;
      var overlapR = b.x + b.w - (ball.x - ball.r);
      var overlapT = ball.y + ball.r - b.y;
      var overlapB = b.y + b.h - (ball.y - ball.r);
      var min = Math.min(overlapL, overlapR, overlapT, overlapB);
      if (min === overlapL) { ball.vx = -Math.abs(ball.vx); ball.x = b.x - ball.r; }
      else if (min === overlapR) { ball.vx = Math.abs(ball.vx); ball.x = b.x + b.w + ball.r; }
      else if (min === overlapT) { ball.vy = -Math.abs(ball.vy); ball.y = b.y - ball.r; }
      else { ball.vy = Math.abs(ball.vy); ball.y = b.y + b.h + ball.r; }

      if (hitBrick(b)) bricks[i] = null;
      break;
    }

    if (bricks.length && bricks.every(function (b) { return !b; })) {
      level += 1;
      levelEl.textContent = level;
      makeBricks();
      attach();
      score += 25;
      scoreEl.textContent = score;
    }
  }

  function draw() {
    var g = x.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#070912');
    g.addColorStop(1, '#05060c');
    x.fillStyle = g;
    x.fillRect(0, 0, W, H);

    x.strokeStyle = 'rgba(78,213,255,0.05)';
    for (var i = 1; i < 9; i++) {
      x.beginPath(); x.moveTo(i * 80, 0); x.lineTo(i * 80, H); x.stroke();
    }

    for (var j = 0; j < bricks.length; j++) {
      var b = bricks[j];
      if (!b) continue;
      x.fillStyle = b.color;
      x.globalAlpha = b.hp > 1 ? 1 : 0.82;
      x.shadowColor = b.color;
      x.shadowBlur = 14;
      x.beginPath();
      var r = 9;
      x.moveTo(b.x + r, b.y);
      x.arcTo(b.x + b.w, b.y, b.x + b.w, b.y + b.h, r);
      x.arcTo(b.x + b.w, b.y + b.h, b.x, b.y + b.h, r);
      x.arcTo(b.x, b.y + b.h, b.x, b.y, r);
      x.arcTo(b.x, b.y, b.x + b.w, b.y, r);
      x.closePath();
      x.fill();
      x.shadowBlur = 0;
      x.globalAlpha = 1;
      if (b.hp > 1) {
        x.fillStyle = 'rgba(255,255,255,0.45)';
        x.beginPath(); x.arc(b.x + b.w / 2, b.y + b.h / 2, 5, 0, Math.PI * 2); x.fill();
      }
    }

    var pg = x.createLinearGradient(paddle.x - paddle.w / 2, 0, paddle.x + paddle.w / 2, 0);
    pg.addColorStop(0, '#4ed5ff');
    pg.addColorStop(1, '#9e6df7');
    x.fillStyle = pg;
    x.shadowColor = '#7b8cf8';
    x.shadowBlur = 18;
    x.beginPath();
    var rr = paddle.h / 2;
    var px = paddle.x - paddle.w / 2;
    x.moveTo(px + rr, paddle.y);
    x.arcTo(px + paddle.w, paddle.y, px + paddle.w, paddle.y + paddle.h, rr);
    x.arcTo(px + paddle.w, paddle.y + paddle.h, px, paddle.y + paddle.h, rr);
    x.arcTo(px, paddle.y + paddle.h, px, paddle.y, rr);
    x.arcTo(px, paddle.y, px + paddle.w, paddle.y, rr);
    x.closePath();
    x.fill();

    x.fillStyle = '#eef1f9';
    x.shadowColor = '#4ed5ff';
    x.shadowBlur = 22;
    x.beginPath(); x.arc(ball.x, ball.y, ball.r, 0, Math.PI * 2); x.fill();
    x.shadowBlur = 0;

    if (stuck && running) {
      x.fillStyle = 'rgba(238,241,249,0.6)';
      x.font = '600 26px -apple-system, Segoe UI, Roboto, sans-serif';
      x.textAlign = 'center';
      x.fillText('Tap or press Space to launch', W / 2, H - 170);
    }
  }

  function loop() {
    if (running) {
      if (keys.left) paddle.x -= 11;
      if (keys.right) paddle.x += 11;
      paddle.x = Math.max(paddle.w / 2, Math.min(W - paddle.w / 2, paddle.x));
      if (!stuck) moveBall();
      else { ball.x = paddle.x; ball.y = paddle.y - ball.r - 2; }
    }
    draw();
    requestAnimationFrame(loop);
  }

  function point(clientX) {
    var r = cv.getBoundingClientRect();
    var rel = (clientX - r.left) / r.width;
    paddle.x = Math.max(paddle.w / 2, Math.min(W - paddle.w / 2, rel * W));
    if (stuck) { ball.x = paddle.x; ball.y = paddle.y - ball.r - 2; }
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

  reset(true);
  requestAnimationFrame(loop);
})();
