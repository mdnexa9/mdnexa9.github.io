(function () {
  'use strict';

  var K = window.Kit;
  var cv = document.getElementById('c');
  var x = cv.getContext('2d');
  var W = 720, H = 1180;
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

  var orb, towers, score, alive, gapH, speed, stars, flash, tilt;
  var G = 1750, LIFT = -560, MAXV = 780;

  function makeStars() {
    stars = [];
    for (var i = 0; i < 70; i++) {
      stars.push({ x: Math.random() * W, y: Math.random() * H, r: Math.random() * 2.2 + 0.6, d: 0.2 + Math.random() * 0.8 });
    }
  }

  function reset() {
    orb = { x: W * 0.32, y: H * 0.4, vy: 0, r: 23, rot: 0 };
    towers = [];
    score = 0;
    alive = true;
    gapH = 300;
    speed = 240;
    flash = 0;
    tilt = 0;
    K.reset();
    scoreEl.textContent = '0';
    ov.classList.add('hide');
    makeStars();
    for (var i = 0; i < 3; i++) addTower(W * 0.9 + i * 430);
  }

  function addTower(px) {
    var margin = 110;
    var center = margin + gapH / 2 + Math.random() * (H - gapH - margin * 2);
    towers.push({ x: px, w: 132, gapY: center - gapH / 2, gapH: gapH, passed: false, hue: (towers.length * 37) % 360 });
  }

  function over() {
    alive = false;
    K.fx('lose');
    K.shake(18);
    K.haptic(35);
    K.burst(orb.x, orb.y, 26, { color: '#ff5fd2', speed: 9, life: 0.8 });
    flash = 1;
    if (score > best) {
      best = score;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
      bestEl.textContent = best;
    }
    ovScore.textContent = score;
    ov.classList.remove('hide');
  }

  function flap() {
    if (!alive) return;
    orb.vy = LIFT;
    K.fx('jump');
    K.burst(orb.x, orb.y + orb.r * 0.6, 6, { color: '#8f7bff', speed: 3, life: 0.35, size: 2.4, up: -1 });
    tilt = -0.5;
    K.haptic(6);
  }

  var last = 0;
  function loop(ts) {
    if (!last) last = ts;
    var dt = Math.min(ts - last, 48) / 1000;
    last = ts;

    if (alive) {
      orb.vy = Math.min(MAXV, orb.vy + G * dt);
      orb.y += orb.vy * dt;
      orb.rot += dt * 1.6;
      tilt += (Math.max(-0.7, Math.min(0.7, orb.vy / 900)) - tilt) * 0.12;

      for (var i = towers.length - 1; i >= 0; i--) {
        var t = towers[i];
        t.x -= speed * dt;
        if (!t.passed && t.x + t.w < orb.x) {
          t.passed = true;
          score += 1;
          scoreEl.textContent = score;
          K.fx('point');
          K.pop(orb.x + 40, orb.y - 30, '+1', '#8ef0c0', 24);
          if (score % 5 === 0) {
            gapH = Math.max(210, gapH - 10);
            speed = Math.min(430, speed + 12);
          }
        }
        if (t.x + t.w < -40) towers.splice(i, 1);
      }
      if (!towers.length || towers[towers.length - 1].x < W + 140) addTower(towers.length ? towers[towers.length - 1].x + 400 : W + 200);

      if (orb.y + orb.r > H - 8) { orb.y = H - 8 - orb.r; over(); }
      if (orb.y - orb.r < -60) { orb.y = -60 + orb.r; orb.vy = 0; }

      for (var j = 0; j < towers.length; j++) {
        var tw = towers[j];
        if (orb.x + orb.r * 0.8 > tw.x && orb.x - orb.r * 0.8 < tw.x + tw.w) {
          if (orb.y - orb.r < tw.gapY || orb.y + orb.r > tw.gapY + tw.gapH) {
            return over();
          }
        }
      }

      if (Math.random() < 0.5) {
        K.spawn(orb.x, orb.y, { vx: (Math.random() - 0.5) * 1.2, vy: 0.6, life: 0.4, size: 2, color: '#38e8ff', gravity: 0 });
      }
    }

    draw(ts);
    K.update(dt);
    if (flash > 0) flash = Math.max(0, flash - dt * 2.6);
    requestAnimationFrame(loop);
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
    var t = ts / 1000;
    var bg = x.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#0a0b2a');
    bg.addColorStop(0.5, '#0b1236');
    bg.addColorStop(1, '#05060f');
    x.fillStyle = bg;
    x.fillRect(0, 0, W, H);

    for (var s = 0; s < stars.length; s++) {
      var st = stars[s];
      var sx = st.x - (t * 18 * st.d) % W;
      if (sx < 0) sx += W;
      x.globalAlpha = 0.25 + st.d * 0.55;
      x.fillStyle = st.d > 0.6 ? '#9fe8ff' : '#c9d4ff';
      x.beginPath(); x.arc(sx, st.y, st.r, 0, 6.2832); x.fill();
    }
    x.globalAlpha = 1;

    var hg = x.createRadialGradient(W * 0.2, H, 60, W * 0.2, H, 620);
    hg.addColorStop(0, 'rgba(80,60,220,0.28)');
    hg.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = hg;
    x.fillRect(0, 0, W, H);

    for (var i = 0; i < towers.length; i++) {
      var tw = towers[i];
      var c1 = 'hsl(' + tw.hue + ',88%,62%)';
      var c2 = 'hsl(' + ((tw.hue + 44) % 360) + ',88%,52%)';
      var g = x.createLinearGradient(tw.x, 0, tw.x + tw.w, 0);
      g.addColorStop(0, c1);
      g.addColorStop(1, c2);
      x.fillStyle = g;
      x.shadowColor = c1;
      x.shadowBlur = 22;
      roundRect(x, tw.x, 0, tw.w, tw.gapY, 0);
      x.fill();
      roundRect(x, tw.x, tw.gapY + tw.gapH, tw.w, H - tw.gapY - tw.gapH, 0);
      x.fill();
      x.shadowBlur = 0;
      x.fillStyle = 'rgba(255,255,255,0.18)';
      x.fillRect(tw.x + 10, 0, 6, tw.gapY - 10);
      x.fillRect(tw.x + 10, tw.gapY + tw.gapH + 10, 6, H);
      x.strokeStyle = 'rgba(255,255,255,0.35)';
      x.lineWidth = 3;
      x.beginPath(); x.moveTo(tw.x + 8, tw.gapY); x.lineTo(tw.x + tw.w - 8, tw.gapY); x.stroke();
      x.beginPath(); x.moveTo(tw.x + 8, tw.gapY + tw.gapH); x.lineTo(tw.x + tw.w - 8, tw.gapY + tw.gapH); x.stroke();
    }

    x.save();
    x.translate(orb.x, orb.y);
    x.rotate(tilt);
    x.shadowColor = '#38e8ff';
    x.shadowBlur = 34;
    var og = x.createRadialGradient(-8, -8, 4, 0, 0, orb.r);
    og.addColorStop(0, '#ffffff');
    og.addColorStop(0.5, '#7ef0ff');
    og.addColorStop(1, '#4e7bff');
    x.fillStyle = og;
    x.beginPath(); x.arc(0, 0, orb.r, 0, 6.2832); x.fill();
    x.shadowBlur = 0;
    x.fillStyle = 'rgba(4,20,40,0.85)';
    x.beginPath(); x.arc(8, -4, 4.2, 0, 6.2832); x.fill();
    x.beginPath(); x.arc(8, 8, 4.2, 0, 6.2832); x.fill();
    x.restore();

    K.draw(x);
    if (flash > 0) { x.fillStyle = 'rgba(255,70,140,' + (flash * 0.4).toFixed(3) + ')'; x.fillRect(0, 0, W, H); }
  }

  function press(ev) { if (ev && ev.preventDefault) ev.preventDefault(); flap(); }
  ['pointerdown', 'touchstart'].forEach(function (ev) {
    document.addEventListener(ev, function (e) {
      var t = e.target;
      if (t && t.closest && t.closest('a,button')) return;
      press(e);
    }, { passive: false });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === ' ' || e.key === 'ArrowUp' || e.key === 'w' || e.key === 'W') { e.preventDefault(); flap(); }
    else if (e.key === 'Enter' && !alive) reset();
  });

  again.addEventListener('click', reset);
  if (window.Kit) Kit.wireSound();
  reset();
  requestAnimationFrame(loop);
})();
