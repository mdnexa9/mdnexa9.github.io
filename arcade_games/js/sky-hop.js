(function () {
  'use strict';

  var cv = document.getElementById('c');
  var x = cv.getContext('2d');
  var W = 720, H = 1040;
  cv.width = W; cv.height = H;

  var scoreEl = document.getElementById('score');
  var bestEl = document.getElementById('best');
  var ov = document.getElementById('ov');
  var ovScore = document.getElementById('ovScore');
  var again = document.getElementById('again');
  var KEY = 'mdn:best:sky-hop';

  var best = 0;
  try { best = parseInt(localStorage.getItem(KEY) || '0', 10) || 0; } catch (e) {}
  bestEl.textContent = best;

  var GRAV = 0.62, FLAP = -9.2;
  var bird = { x: 210, y: H / 2, r: 22, vy: 0, rot: 0 };
  var pipes = [];
  var score = 0, alive = true, started = false, t = 0;
  var speed = 4.6, gap = 300, spacing = 430;
  var trail = [];

  function reset() {
    bird.y = H / 2; bird.vy = 0; bird.rot = 0;
    pipes = [];
    score = 0; alive = true; started = false; t = 0;
    speed = 4.6; gap = 300;
    trail = [];
    scoreEl.textContent = '0';
    ov.classList.add('hide');
    spawn(H + 260);
    spawn(H + 260 + spacing);
    spawn(H + 260 + spacing * 2);
  }

  function spawn(atX) {
    var margin = 150;
    var top = margin + Math.random() * (H - gap - margin * 2);
    pipes.push({ x: atX, top: top, gap: gap, passed: false });
  }

  function flap() {
    if (!alive) { reset(); return; }
    started = true;
    bird.vy = FLAP;
  }

  function over() {
    alive = false;
    if (score > best) {
      best = score;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
      bestEl.textContent = best;
    }
    ovScore.textContent = score;
    ov.classList.remove('hide');
  }

  function update(dt) {
    if (!started) {
      bird.y = H / 2 + Math.sin(t / 380) * 12;
      t += dt;
      return;
    }
    t += dt;
    bird.vy += GRAV;
    bird.y += bird.vy;
    bird.rot = Math.max(-0.45, Math.min(0.9, bird.vy / 14));

    if (bird.y - bird.r < 0) { bird.y = bird.r; bird.vy = 0; }
    if (bird.y + bird.r > H) { bird.y = H - bird.r; return over(); }

    for (var i = 0; i < pipes.length; i++) {
      var p = pipes[i];
      p.x -= speed;

      if (!p.passed && p.x + 110 < bird.x - bird.r) {
        p.passed = true;
        score += 1;
        scoreEl.textContent = score;
        if (score % 5 === 0 && gap > 210) gap = Math.max(210, gap - 10);
        if (speed < 7.4) speed += 0.12;
      }

      if (bird.x + bird.r > p.x && bird.x - bird.r < p.x + 110) {
        if (bird.y - bird.r < p.top || bird.y + bird.r > p.top + p.gap) return over();
      }
    }

    if (pipes.length && pipes[0].x < -160) pipes.shift();
    var last = pipes[pipes.length - 1];
    if (!last || last.x < W - spacing) spawn(W + 40);

    trail.unshift({ x: bird.x, y: bird.y });
    if (trail.length > 12) trail.pop();
  }

  function draw() {
    var g = x.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#0a1030');
    g.addColorStop(0.55, '#0a0b18');
    g.addColorStop(1, '#05060c');
    x.fillStyle = g;
    x.fillRect(0, 0, W, H);

    x.fillStyle = 'rgba(255,255,255,0.5)';
    for (var s = 0; s < 38; s++) {
      var sx = (s * 137) % W;
      var sy = (s * 311 + t * 0.02) % H;
      x.globalAlpha = 0.15 + 0.25 * ((s % 5) / 5);
      x.fillRect(sx, sy, 3, 3);
    }
    x.globalAlpha = 1;

    for (var i = 0; i < pipes.length; i++) {
      var p = pipes[i];
      var pg = x.createLinearGradient(p.x, 0, p.x + 110, 0);
      pg.addColorStop(0, '#4ed5ff');
      pg.addColorStop(1, '#7b8cf8');
      x.fillStyle = pg;
      x.shadowColor = '#4ed5ff';
      x.shadowBlur = 20;
      x.fillRect(p.x, 0, 110, p.top);
      x.fillRect(p.x, p.top + p.gap, 110, H - p.top - p.gap);
      x.shadowBlur = 0;
      x.fillStyle = 'rgba(5,6,12,0.55)';
      x.fillRect(p.x + 14, p.top - 26, 82, 26);
      x.fillRect(p.x + 14, p.top + p.gap, 82, 26);
    }

    for (var k = trail.length - 1; k >= 0; k--) {
      var pt = trail[k];
      x.fillStyle = 'rgba(158,109,247,' + (0.16 * (1 - k / trail.length)).toFixed(3) + ')';
      x.beginPath();
      x.arc(pt.x, pt.y, bird.r * (0.9 - k * 0.05), 0, Math.PI * 2);
      x.fill();
    }

    x.save();
    x.translate(bird.x, bird.y);
    x.rotate(bird.rot);
    x.shadowColor = '#9e6df7';
    x.shadowBlur = 28;
    var bg = x.createRadialGradient(-6, -6, 4, 0, 0, bird.r);
    bg.addColorStop(0, '#ffffff');
    bg.addColorStop(0.5, '#9e6df7');
    bg.addColorStop(1, '#4ed5ff');
    x.fillStyle = bg;
    x.beginPath();
    x.arc(0, 0, bird.r, 0, Math.PI * 2);
    x.fill();
    x.shadowBlur = 0;
    x.fillStyle = '#05060c';
    x.beginPath(); x.arc(8, -6, 4.4, 0, Math.PI * 2); x.fill();
    x.fillRect(10, 4, 20, 7);
    x.restore();

    if (!started && alive) {
      x.fillStyle = 'rgba(238,241,249,0.85)';
      x.font = '600 30px -apple-system, Segoe UI, Roboto, sans-serif';
      x.textAlign = 'center';
      x.fillText('Tap, click or press Space', W / 2, H - 230);
    }
  }

  var last = 0;
  function loop(ts) {
    if (!last) last = ts;
    var dt = Math.min(ts - last, 60);
    last = ts;
    if (alive) update(dt);
    draw();
    requestAnimationFrame(loop);
  }

  cv.addEventListener('pointerdown', function (ev) { ev.preventDefault(); flap(); });
  document.addEventListener('keydown', function (ev) {
    if (ev.key === ' ' || ev.key === 'ArrowUp' || ev.key === 'Enter') {
      ev.preventDefault();
      if (!alive && ev.key !== 'Enter') return;
      flap();
    }
  });
  again.addEventListener('click', function (ev) { ev.stopPropagation(); reset(); });

  reset();
  requestAnimationFrame(loop);
})();
