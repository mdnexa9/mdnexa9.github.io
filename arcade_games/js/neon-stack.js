(function () {
  'use strict';

  var K = window.Kit;
  var cv = document.getElementById('c');
  var x = cv.getContext('2d');
  var W = 720, H = 1180;
  cv.width = W; cv.height = H;

  var scoreEl = document.getElementById('score');
  var bestEl = document.getElementById('best');
  var comboEl = document.getElementById('combo');
  var ov = document.getElementById('ov');
  var ovScore = document.getElementById('ovScore');
  var again = document.getElementById('again');
  var KEY = 'mdn:best:neon-stack';

  var best = 0;
  try { best = parseInt(localStorage.getItem(KEY) || '0', 10) || 0; } catch (e) {}
  bestEl.textContent = best;

  var BH = 84, BASE = 300;
  var blocks, cur, cam, phase, dropT, score, alive, speed, flash, combo;
  var groundY = H - 190;

  function reset() {
    blocks = [{ x: W / 2 - BASE / 2, w: BASE, y: 0, hit: 0 }];
    cam = 0;
    score = 0;
    alive = true;
    speed = 260;
    flash = 0;
    combo = 0;
    scoreEl.textContent = '0';
    comboEl.textContent = '0';
    ov.classList.add('hide');
    K.reset();
    next();
  }

  function next() {
    var top = blocks[blocks.length - 1];
    var w = top.w;
    var fromLeft = blocks.length % 2 === 0;
    cur = {
      w: w, x: fromLeft ? -w * 0.45 : W - w * 0.55, dir: fromLeft ? 1 : -1,
      y: top.y - BH, speed: speed, placed: false
    };
    phase = 'move';
    dropT = 0;
  }

  function over() {
    alive = false;
    K.fx('lose');
    K.shake(18);
    K.haptic(40);
    flash = 1;
    if (score > best) {
      best = score;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
      bestEl.textContent = best;
    }
    ovScore.textContent = score;
    ov.classList.remove('hide');
  }

  function place() {
    if (phase !== 'move' || !alive) return;
    var top = blocks[blocks.length - 1];
    var left = Math.max(cur.x, top.x);
    var right = Math.min(cur.x + cur.w, top.x + top.w);
    var overlap = right - left;

    cur.targetY = top.y - BH;
    if (overlap <= 6) {
      phase = 'miss';
      dropT = 0;
      K.fx('lose');
      K.burst(cur.x + cur.w / 2, cur.targetY, 14, { color: '#ff5fd2', speed: 7, life: 0.6, square: true });
      setTimeout(function () { if (alive) over(); }, 320);
      return;
    }

    var perfect = Math.abs(left - cur.x) < 7;
    cur.x = left;
    cur.w = overlap;
    cur.placed = true;
    phase = 'drop';
    dropT = 0;

    score += 1;
    scoreEl.textContent = score;

    if (perfect) {
      combo += 1;
      K.fx('perfect');
      K.pop(cur.x + cur.w / 2, cur.targetY, 'PERFECT', '#8ef0c0', 30);
      K.burst(cur.x + cur.w / 2, cur.targetY, 20, { color: '#8ef0c0', speed: 8, life: 0.6, size: 3, square: true });
      K.shake(4);
    } else {
      combo = 0;
      K.fx('place');
      K.burst(left, cur.targetY, 8, { color: '#c46bff', speed: 5, life: 0.4, size: 2.5, square: true });
      K.shake(2);
    }
    comboEl.textContent = String(combo);
    K.haptic(perfect ? 14 : 6);
  }

  function hueFor(i) { return (200 + i * 17) % 360; }

  var last = 0;
  function loop(ts) {
    if (!last) last = ts;
    var dt = Math.min(ts - last, 48) / 1000;
    last = ts;

    if (alive) {
      if (phase === 'move') {
        cur.x += cur.speed * cur.dir * dt;
        if (cur.dir > 0 && cur.x > W - cur.w + 40) { cur.x = W - cur.w + 40; cur.dir = -1; }
        if (cur.dir < 0 && cur.x < -40) { cur.x = -40; cur.dir = 1; }
      } else if (phase === 'drop' || phase === 'miss') {
        dropT += dt;
        var p = Math.min(1, dropT / 0.14);
        cur.y = cur.y + (cur.targetY - cur.y) * Math.min(1, p * 1.6);
        if (p >= 1) {
          if (phase === 'miss') {
            blocks.push({ x: cur.x, w: cur.w, y: cur.targetY, hit: 0, dead: true });
            return;
          }
          blocks.push({ x: cur.x, w: cur.w, y: cur.targetY, hit: 0.35 });
          speed = Math.min(560, speed + 9);
          next();
        }
      }
    }

    for (var i = 0; i < blocks.length; i++) {
      if (blocks[i].hit > 0) blocks[i].hit = Math.max(0, blocks[i].hit - dt * 2);
    }
    cam += (Math.max(0, -(blocks[blocks.length - 1].y) - (H * 0.55)) - cam) * 0.14;
    if (flash > 0) flash = Math.max(0, flash - dt * 2.4);

    draw(ts);
    K.update(dt);
    requestAnimationFrame(loop);
  }

  function block(g, b, i, isCur) {
    var hue = hueFor(i);
    var c1 = 'hsl(' + hue + ',92%,64%)';
    var c2 = 'hsl(' + ((hue + 40) % 360) + ',92%,48%)';
    var y = b.y + cam + groundY;
    var grad = g.createLinearGradient(b.x, y, b.x + b.w, y + BH);
    grad.addColorStop(0, c1);
    grad.addColorStop(1, c2);
    g.fillStyle = grad;
    g.shadowColor = c1;
    g.shadowBlur = isCur ? 26 : 12;
    var r = 12;
    g.beginPath();
    g.moveTo(b.x + r, y);
    g.arcTo(b.x + b.w, y, b.x + b.w, y + BH, r);
    g.arcTo(b.x + b.w, y + BH, b.x, y + BH, r);
    g.arcTo(b.x, y + BH, b.x, y, r);
    g.arcTo(b.x, y, b.x + b.w, y, r);
    g.closePath();
    g.fill();
    g.shadowBlur = 0;
    g.fillStyle = 'rgba(255,255,255,0.2)';
    g.fillRect(b.x + 6, y + 6, Math.max(0, b.w - 12), 7);
    if (b.hit > 0) {
      g.globalAlpha = b.hit;
      g.fillStyle = '#ffffff';
      g.fillRect(b.x, y, b.w, BH);
      g.globalAlpha = 1;
    }
  }

  function draw(ts) {
    var bg = x.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#080623');
    bg.addColorStop(0.6, '#0a0a24');
    bg.addColorStop(1, '#04040c');
    x.fillStyle = bg;
    x.fillRect(0, 0, W, H);

    var glow = x.createRadialGradient(W / 2, H * 0.75, 40, W / 2, H * 0.75, 660);
    glow.addColorStop(0, 'rgba(90,70,240,0.30)');
    glow.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = glow;
    x.fillRect(0, 0, W, H);

    var top = blocks[blocks.length - 1];
    var ty = top.y + cam + groundY;
    x.strokeStyle = 'rgba(126,240,255,0.18)';
    x.setLineDash([10, 10]);
    x.beginPath(); x.moveTo(0, ty); x.lineTo(W, ty); x.stroke();
    x.setLineDash([]);

    for (var i = 0; i < blocks.length; i++) {
      block(x, blocks[i], i, false);
    }
    if (cur && phase !== 'placed') {
      block(x, { x: cur.x, w: cur.w, y: cur.y, hit: 0 }, blocks.length, true);
      if (phase === 'move') {
        x.strokeStyle = 'rgba(255,255,255,0.28)';
        x.lineWidth = 2;
        x.setLineDash([6, 8]);
        x.strokeRect(cur.x, top.y + cam + groundY - BH, cur.w, BH);
        x.setLineDash([]);
      }
    }

    K.draw(x);
    if (flash > 0) { x.fillStyle = 'rgba(255,60,120,' + (flash * 0.32).toFixed(3) + ')'; x.fillRect(0, 0, W, H); }
  }

  function tap(ev) {
    if (ev && ev.preventDefault) ev.preventDefault();
    if (!alive) return;
    place();
  }
  cv.addEventListener('pointerdown', tap);
  cv.addEventListener('touchstart', function (e) { e.preventDefault(); }, { passive: false });
  document.addEventListener('keydown', function (e) {
    if (e.key === ' ' || e.key === 'ArrowDown') { e.preventDefault(); if (alive) place(); }
    else if (e.key === 'Enter' && !alive) reset();
  });

  again.addEventListener('click', reset);
  if (window.Kit) Kit.wireSound();
  reset();
  requestAnimationFrame(loop);
})();
