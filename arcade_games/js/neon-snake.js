(function () {
  'use strict';

  var K = window.Kit;
  var cv = document.getElementById('c');
  var x = cv.getContext('2d');
  var N = 18, U = 44, S = N * U;
  cv.width = S; cv.height = S;

  var scoreEl = document.getElementById('score');
  var bestEl = document.getElementById('best');
  var ov = document.getElementById('ov');
  var ovScore = document.getElementById('ovScore');
  var again = document.getElementById('again');
  var KEY = 'mdn:best:neon-snake';
  var CY = '#38e8ff', VI = '#a06bff', PK = '#ff5fd2';

  var best = 0;
  try { best = parseInt(localStorage.getItem(KEY) || '0', 10) || 0; } catch (e) {}
  bestEl.textContent = best;

  var snake, dir, queue, food, score, alive, speed, acc, last, combo, comboT, flash, grow;

  function place() {
    do {
      food = { x: (Math.random() * N) | 0, y: (Math.random() * N) | 0, born: 0 };
    } while (snake.some(function (s) { return s.x === food.x && s.y === food.y; }));
  }

  function reset() {
    snake = [{ x: 8, y: 9 }, { x: 7, y: 9 }, { x: 6, y: 9 }];
    dir = { x: 1, y: 0 };
    queue = [];
    score = 0;
    alive = true;
    speed = 155;
    acc = 0;
    last = 0;
    combo = 0;
    comboT = 0;
    flash = 0;
    grow = 0;
    K.reset();
    scoreEl.textContent = '0';
    ov.classList.add('hide');
    place();
  }

  function over() {
    alive = false;
    K.fx('lose');
    K.shake(20);
    K.haptic(40);
    for (var i = 0; i < snake.length; i += 1) {
      K.burst(snake[i].x * U + U / 2, snake[i].y * U + U / 2, 3, { color: i ? CY : '#e8fbff', speed: 6, life: 0.7 });
    }
    flash = 1;
    if (score > best) {
      best = score;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
      bestEl.textContent = best;
    }
    ovScore.textContent = score;
    ov.classList.remove('hide');
  }

  function step() {
    if (queue.length) dir = queue.shift();
    var head = { x: snake[0].x + dir.x, y: snake[0].y + dir.y };
    if (head.x < 0 || head.y < 0 || head.x >= N || head.y >= N) return over();
    for (var i = 0; i < snake.length - 1; i++) {
      if (snake[i].x === head.x && snake[i].y === head.y) return over();
    }
    snake.unshift(head);
    if (head.x === food.x && head.y === food.y) {
      combo = comboT > 0 ? combo + 1 : 1;
      comboT = 3.4;
      var pts = 10 * Math.min(combo, 5);
      score += pts;
      scoreEl.textContent = score;
      K.fx('eat');
      K.burst(food.x * U + U / 2, food.y * U + U / 2, 16, { color: combo > 1 ? '#ffd166' : PK, speed: 7, life: 0.55, size: 3 });
      K.pop(food.x * U + U / 2, food.y * U + U / 2, '+' + pts + (combo > 1 ? ' ×' + combo : ''), combo > 1 ? '#ffd166' : '#9df6ff');
      K.shake(3);
      K.haptic(8);
      if (speed > 72) speed -= 2.2;
      grow += 1;
      place();
    } else if (grow > 0) {
      grow -= 1;
    } else {
      snake.pop();
    }
  }

  function draw(ts) {
    x.setTransform(1, 0, 0, 1, 0, 0);
    x.clearRect(0, 0, S, S);

    var bg = x.createRadialGradient(S * 0.5, S * 0.42, 40, S * 0.5, S * 0.5, S * 0.78);
    bg.addColorStop(0, '#101a3a');
    bg.addColorStop(1, '#05060f');
    x.fillStyle = bg;
    x.fillRect(0, 0, S, S);

    x.strokeStyle = 'rgba(78,213,255,0.06)';
    x.lineWidth = 1;
    for (var i = 1; i < N; i++) {
      x.beginPath(); x.moveTo(i * U, 0); x.lineTo(i * U, S); x.stroke();
      x.beginPath(); x.moveTo(0, i * U); x.lineTo(S, i * U); x.stroke();
    }

    var t = ts / 1000;
    var p = 0.82 + 0.18 * Math.sin(t * 7);
    var fx = food.x * U + U / 2, fy = food.y * U + U / 2;
    x.save();
    x.globalCompositeOperation = 'lighter';
    for (var r = 3; r >= 1; r--) {
      x.globalAlpha = 0.12 * r;
      x.fillStyle = PK;
      x.beginPath(); x.arc(fx, fy, U * 0.26 * p * r * 0.9, 0, 6.2832); x.fill();
    }
    x.restore();
    x.fillStyle = '#ffe6fa';
    x.shadowColor = PK; x.shadowBlur = 30;
    x.beginPath(); x.arc(fx, fy, U * 0.2 * p, 0, 6.2832); x.fill();
    x.shadowBlur = 0;

    if (snake.length) {
      var pts = snake.map(function (s) { return { x: s.x * U + U / 2, y: s.y * U + U / 2 }; });
      var prog = alive ? Math.min(1, acc / speed) : 1;
      var head = pts[0];
      var hx = head.x + dir.x * U * (prog - 1), hy = head.y + dir.y * U * (prog - 1);
      pts[0] = { x: hx, y: hy };

      var g = x.createLinearGradient(pts[0].x, pts[0].y, pts[pts.length - 1].x, pts[pts.length - 1].y);
      g.addColorStop(0, '#d7fdff');
      g.addColorStop(0.35, CY);
      g.addColorStop(1, VI);

      x.lineJoin = 'round';
      x.lineCap = 'round';
      x.shadowColor = CY;
      x.shadowBlur = 26;
      x.strokeStyle = 'rgba(56,232,255,0.30)';
      x.lineWidth = U * 0.95;
      x.beginPath();
      x.moveTo(pts[0].x, pts[0].y);
      for (var k = 1; k < pts.length; k++) x.lineTo(pts[k].x, pts[k].y);
      x.stroke();

      x.shadowBlur = 0;
      x.strokeStyle = g;
      x.lineWidth = U * 0.72;
      x.beginPath();
      x.moveTo(pts[0].x, pts[0].y);
      for (var k2 = 1; k2 < pts.length; k2++) x.lineTo(pts[k2].x, pts[k2].y);
      x.stroke();

      x.fillStyle = 'rgba(255,255,255,0.92)';
      x.beginPath(); x.arc(hx, hy, U * 0.2, 0, 6.2832); x.fill();
      var ex = hx + dir.x * 7, ey = hy + dir.y * 7;
      x.fillStyle = '#04202b';
      x.beginPath(); x.arc(ex - dir.y * 5, ey - dir.x * 5, 3.2, 0, 6.2832); x.fill();
      x.beginPath(); x.arc(ex + dir.y * 5, ey + dir.x * 5, 3.2, 0, 6.2832); x.fill();
    }

    K.draw(x);
    if (flash > 0) {
      x.fillStyle = 'rgba(255,60,110,' + (flash * 0.35).toFixed(3) + ')';
      x.fillRect(0, 0, S, S);
    }
  }

  function loop(ts) {
    if (!last) last = ts;
    var dt = Math.min(ts - last, 120);
    last = ts;
    if (alive) {
      acc += dt;
      while (acc >= speed) {
        acc -= speed;
        step();
        if (!alive) break;
      }
      if (comboT > 0) {
        comboT -= dt / 1000;
        if (comboT <= 0) combo = 0;
      }
    }
    if (flash > 0) flash = Math.max(0, flash - dt / 400);
    K.update(dt / 1000);
    draw(ts);
    requestAnimationFrame(loop);
  }

  function turn(nx, ny) {
    var cur = queue.length ? queue[queue.length - 1] : dir;
    if (nx === -cur.x && ny === -cur.y) return;
    if (nx === cur.x && ny === cur.y) return;
    if (queue.length > 2) return;
    queue.push({ x: nx, y: ny });
  }

  document.addEventListener('keydown', function (ev) {
    var k = ev.key;
    if (k === 'ArrowLeft' || k === 'a' || k === 'A') turn(-1, 0);
    else if (k === 'ArrowRight' || k === 'd' || k === 'D') turn(1, 0);
    else if (k === 'ArrowUp' || k === 'w' || k === 'W') turn(0, -1);
    else if (k === 'ArrowDown' || k === 's' || k === 'S') turn(0, 1);
    else if (k === 'Enter' && !alive) reset();
    else return;
    ev.preventDefault();
  }, { passive: false });

  var sx = 0, sy = 0;
  cv.addEventListener('pointerdown', function (ev) {
    sx = ev.clientX; sy = ev.clientY;
    try { cv.setPointerCapture(ev.pointerId); } catch (e) {}
  });
  cv.addEventListener('pointerup', function (ev) {
    var dx = ev.clientX - sx, dy = ev.clientY - sy;
    if (Math.abs(dx) < 16 && Math.abs(dy) < 16) return;
    if (Math.abs(dx) > Math.abs(dy)) turn(dx > 0 ? 1 : -1, 0);
    else turn(0, dy > 0 ? 1 : -1);
  });
  cv.addEventListener('touchmove', function (ev) { ev.preventDefault(); }, { passive: false });

  again.addEventListener('click', reset);
  if (window.Kit) Kit.wireSound();
  reset();
  requestAnimationFrame(loop);
})();
