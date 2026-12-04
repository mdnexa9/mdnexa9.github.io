(function () {
  'use strict';

  var cv = document.getElementById('c');
  var x = cv.getContext('2d');
  var N = 18, U = 40, S = N * U;
  cv.width = S; cv.height = S;

  var scoreEl = document.getElementById('score');
  var bestEl = document.getElementById('best');
  var ov = document.getElementById('ov');
  var ovScore = document.getElementById('ovScore');
  var again = document.getElementById('again');
  var KEY = 'mdn:best:neon-snake';

  var best = 0;
  try { best = parseInt(localStorage.getItem(KEY) || '0', 10) || 0; } catch (e) {}
  bestEl.textContent = best;

  var snake, dir, queue, food, score, alive, speed, acc, last;

  function place() {
    do {
      food = { x: (Math.random() * N) | 0, y: (Math.random() * N) | 0 };
    } while (snake.some(function (s) { return s.x === food.x && s.y === food.y; }));
  }

  function reset() {
    snake = [{ x: 8, y: 9 }, { x: 7, y: 9 }, { x: 6, y: 9 }];
    dir = { x: 1, y: 0 };
    queue = [];
    score = 0;
    alive = true;
    speed = 150;
    acc = 0;
    last = 0;
    scoreEl.textContent = '0';
    ov.classList.add('hide');
    place();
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

  function step() {
    if (queue.length) dir = queue.shift();
    var head = { x: snake[0].x + dir.x, y: snake[0].y + dir.y };
    if (head.x < 0 || head.y < 0 || head.x >= N || head.y >= N) return over();
    for (var i = 0; i < snake.length - 1; i++) {
      if (snake[i].x === head.x && snake[i].y === head.y) return over();
    }
    snake.unshift(head);
    if (head.x === food.x && head.y === food.y) {
      score += 10;
      scoreEl.textContent = score;
      if (speed > 70) speed -= 2.5;
      place();
    } else {
      snake.pop();
    }
  }

  function roundRect(px, py, w, h, r) {
    x.beginPath();
    x.moveTo(px + r, py);
    x.arcTo(px + w, py, px + w, py + h, r);
    x.arcTo(px + w, py + h, px, py + h, r);
    x.arcTo(px, py + h, px, py, r);
    x.arcTo(px, py, px + w, py, r);
    x.closePath();
  }

  function draw() {
    x.fillStyle = '#080a14';
    x.fillRect(0, 0, S, S);

    x.strokeStyle = 'rgba(78,213,255,0.055)';
    x.lineWidth = 1;
    for (var i = 1; i < N; i++) {
      x.beginPath();
      x.moveTo(i * U, 0); x.lineTo(i * U, S);
      x.moveTo(0, i * U); x.lineTo(S, i * U);
      x.stroke();
    }

    var p = 0.8 + 0.2 * Math.sin(Date.now() / 280);
    x.fillStyle = '#ff5fd2';
    x.shadowColor = '#ff5fd2';
    x.shadowBlur = 26 * p;
    x.beginPath();
    x.arc(food.x * U + U / 2, food.y * U + U / 2, U * 0.3 * p, 0, Math.PI * 2);
    x.fill();
    x.shadowBlur = 0;

    for (var j = snake.length - 1; j >= 0; j--) {
      var s = snake[j];
      var f = snake.length > 1 ? j / (snake.length - 1) : 0;
      x.fillStyle = j === 0 ? '#c9fbff' : 'rgba(78,213,255,' + (0.92 - 0.6 * f).toFixed(2) + ')';
      x.shadowColor = '#4ed5ff';
      x.shadowBlur = j === 0 ? 24 : 0;
      roundRect(s.x * U + 2, s.y * U + 2, U - 4, U - 4, 9);
      x.fill();
    }
    x.shadowBlur = 0;

    var h = snake[0];
    x.fillStyle = '#06121d';
    var ex = h.x * U + U / 2 + dir.x * 5;
    var ey = h.y * U + U / 2 + dir.y * 5;
    x.beginPath(); x.arc(ex - 4, ey - 3, 2.6, 0, Math.PI * 2); x.fill();
    x.beginPath(); x.arc(ex + 4, ey + 3, 2.6, 0, Math.PI * 2); x.fill();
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
    }
    draw();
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
    cv.setPointerCapture(ev.pointerId);
  });
  cv.addEventListener('pointerup', function (ev) {
    var dx = ev.clientX - sx, dy = ev.clientY - sy;
    if (Math.abs(dx) < 18 && Math.abs(dy) < 18) return;
    if (Math.abs(dx) > Math.abs(dy)) turn(dx > 0 ? 1 : -1, 0);
    else turn(0, dy > 0 ? 1 : -1);
  });
  cv.addEventListener('touchmove', function (ev) { ev.preventDefault(); }, { passive: false });

  again.addEventListener('click', reset);
  reset();
  requestAnimationFrame(loop);
})();
