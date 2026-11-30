/* Neon Dodge — MD Nexa Game Kit
 * Drag (or arrow keys) to dodge what falls. The fall speed ramps up on its own.
 */
(function () {
  'use strict';

  var c = document.getElementById('c');
  var ctx = c.getContext('2d');
  var scoreEl = document.getElementById('score');
  var bestEl = document.getElementById('best');
  var ov = document.getElementById('ov');
  var ovScore = document.getElementById('ovScore');
  var intro = document.getElementById('intro');

  var W = 360, H = 640;
  var BLOCK_COLORS = ['#4ed5ff', '#7b8cf8', '#9e6df7', '#f7a26d', '#5ce0b0', '#ff7ba8'];

  var player = { x: W / 2, y: H - 62, w: 30, h: 30, target: W / 2 };
  var blocks = [];
  var spawnIn = 0;
  var elapsed = 0;
  var score = 0;
  var best = 0;
  var state = 'ready';
  var last = 0;
  var keys = { left: false, right: false };

  function resize() {
    var r = c.getBoundingClientRect();
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    c.width = Math.max(1, Math.round(r.width * dpr));
    c.height = Math.max(1, Math.round(r.height * dpr));
    ctx.setTransform(c.width / W, 0, 0, c.height / H, 0, 0);
  }

  function loadBest() {
    try { return parseInt(localStorage.getItem('mdk_dodge_best') || '0', 10) || 0; } catch (e) { return 0; }
  }
  function saveBest(v) {
    try { localStorage.setItem('mdk_dodge_best', String(v)); } catch (e) {}
  }

  function reset() {
    blocks = [];
    spawnIn = 0;
    elapsed = 0;
    score = 0;
    state = 'play';
    player.x = W / 2;
    player.target = W / 2;
    best = loadBest();
    scoreEl.textContent = '0';
    bestEl.textContent = String(best);
    ov.classList.add('hide');
    last = 0;
  }

  function begin() {
    if (intro) intro.classList.add('hide');
    reset();
  }

  function spawn() {
    var w = 24 + Math.random() * 26;
    blocks.push({
      x: Math.random() * (W - w),
      y: -60,
      w: w,
      h: 14 + Math.random() * 22,
      vy: 150 + Math.random() * 110 + Math.min(elapsed * 8, 220),
      color: BLOCK_COLORS[Math.floor(Math.random() * BLOCK_COLORS.length)]
    });
  }

  function roundRect(x, y, w, h, r) {
    var rr = Math.min(r, w / 2, h / 2);
    ctx.beginPath();
    ctx.moveTo(x + rr, y);
    ctx.arcTo(x + w, y, x + w, y + h, rr);
    ctx.arcTo(x + w, y + h, x, y + h, rr);
    ctx.arcTo(x, y + h, x, y, rr);
    ctx.arcTo(x, y, x + w, y, rr);
    ctx.closePath();
  }

  function draw() {
    ctx.clearRect(0, 0, W, H);

    var g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#0b0f22');
    g.addColorStop(1, '#05060c');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, W, H);

    ctx.strokeStyle = 'rgba(78,213,255,.07)';
    ctx.lineWidth = 1;
    for (var gy = (elapsed * 60) % 48; gy < H; gy += 48) {
      ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(W, gy); ctx.stroke();
    }

    for (var i = 0; i < blocks.length; i++) {
      var b = blocks[i];
      ctx.save();
      ctx.shadowColor = b.color;
      ctx.shadowBlur = 16;
      ctx.fillStyle = b.color;
      roundRect(b.x, b.y, b.w, b.h, 6);
      ctx.fill();
      ctx.restore();
    }

    // player: a glowing chevron
    ctx.save();
    ctx.translate(player.x, player.y);
    ctx.shadowColor = '#4ed5ff';
    ctx.shadowBlur = 22;
    ctx.fillStyle = '#eafcff';
    ctx.beginPath();
    ctx.moveTo(0, -16);
    ctx.lineTo(17, 15);
    ctx.lineTo(0, 8);
    ctx.lineTo(-17, 15);
    ctx.closePath();
    ctx.fill();
    ctx.restore();

    ctx.fillStyle = 'rgba(78,213,255,.18)';
    ctx.fillRect(0, H - 18, W, 18);
  }

  function hits(b) {
    return b.x < player.x + player.w / 2 &&
           b.x + b.w > player.x - player.w / 2 &&
           b.y < player.y + player.h / 2 &&
           b.y + b.h > player.y - player.h / 2;
  }

  function gameOver() {
    state = 'over';
    if (score > best) { best = score; saveBest(best); }
    bestEl.textContent = String(best);
    ovScore.textContent = String(score);
    ov.classList.remove('hide');
    if (navigator.vibrate) navigator.vibrate(40);
  }

  function frame(now) {
    if (!last) last = now;
    var dt = Math.min(now - last, 60) / 1000;
    last = now;

    if (state === 'play') {
      elapsed += dt;
      score = Math.max(score, Math.floor(elapsed * 10));

      spawnIn -= dt;
      if (spawnIn <= 0) {
        spawn();
        spawnIn = Math.max(0.26, 0.82 - elapsed * 0.011);
      }

      if (keys.left) player.target -= 420 * dt;
      if (keys.right) player.target += 420 * dt;
      player.target = Math.max(18, Math.min(W - 18, player.target));
      player.x += (player.target - player.x) * Math.min(1, 16 * dt);

      for (var i = blocks.length - 1; i >= 0; i--) {
        var b = blocks[i];
        b.y += b.vy * dt;
        if (b.y > H + 60) { blocks.splice(i, 1); continue; }
        if (hits(b)) { gameOver(); break; }
      }

      scoreEl.textContent = String(score);
    }

    draw();
    requestAnimationFrame(frame);
  }

  /* -------- input -------- */
  function pointerToCanvas(clientX) {
    var r = c.getBoundingClientRect();
    return (clientX - r.left) / r.width * W;
  }

  c.addEventListener('pointerdown', function (e) {
    player.target = pointerToCanvas(e.clientX);
    c.setPointerCapture && c.setPointerCapture(e.pointerId);
  });
  c.addEventListener('pointermove', function (e) {
    // steer with a dragging finger, a held button, or a plain mouse move over the board
    player.target = pointerToCanvas(e.clientX);
  });
  c.addEventListener('touchmove', function (e) {
    if (e.touches[0]) player.target = pointerToCanvas(e.touches[0].clientX);
    e.preventDefault();
  }, { passive: false });

  window.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowLeft' || e.key === 'a') keys.left = true;
    if (e.key === 'ArrowRight' || e.key === 'd') keys.right = true;
    if (e.key === 'Enter' && (state === 'over' || state === 'ready')) begin();
    if (e.key === ' ') e.preventDefault();
  });
  window.addEventListener('keyup', function (e) {
    if (e.key === 'ArrowLeft' || e.key === 'a') keys.left = false;
    if (e.key === 'ArrowRight' || e.key === 'd') keys.right = false;
  });

  document.getElementById('again').addEventListener('click', reset);
  var startBtn = document.getElementById('startDemo');
  if (startBtn) startBtn.addEventListener('click', begin);
  window.addEventListener('resize', function () { resize(); draw(); });

  resize();
  reset();
  state = 'ready';
  last = 0;
  requestAnimationFrame(frame);
})();
