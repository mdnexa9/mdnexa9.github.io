/* Riftjump — one button, one runner, and a horizon that keeps breaking.
 *
 * You run by yourself. Tap or hold to jump: hold longer and you go higher, and
 * one tap in the air buys a second jump. The ground is broken into islands, so
 * the jump is the whole game. Spikes sit at the end of islands, drones drift
 * over the gaps, and the orbs pay a bonus for the line you took. Speed climbs
 * forever.
 *
 * Everything is drawn per frame and every sound is synthesised with WebAudio:
 * no images, no audio files, no third-party code.
 *
 * Computer: Space or click to jump, hold for height, R restarts.
 * Phone: tap anywhere, hold for height.
 */
(function () {
  'use strict';

  var K = window.Kit;
  var cv = document.getElementById('c'), g = cv.getContext('2d');
  var W = 720, H = 1280;
  cv.width = W; cv.height = H;

  var scoreEl = document.getElementById('score'),
      levelEl = document.getElementById('time'),
      bestEl = document.getElementById('best'),
      ov = document.getElementById('ov'),
      ovTitle = document.getElementById('ovTitle'),
      ovScore = document.getElementById('ovScore'),
      ovNote = document.getElementById('ovNote');

  var BEST = 'mdn:best:riftjump';
  var FONT = '"Sora","Segoe UI",system-ui,sans-serif';

  var GROUND = 980, PX = 210, GRAV = 2500, JUMP = -910, JUMP2 = -790;

  var S = null, screen = 'menu', t = 0, best = 0, last = 0, holding = false;
  var buttons = [], flashT = 0;

  try { best = parseInt(localStorage.getItem(BEST) || '0', 10) || 0; } catch (e) {}

  function reset() {
    S = {
      x: 0, speed: 400, y: GROUND, vy: 0, onGround: true, jumps: 0,
      islands: [], obstacles: [], orbs: [], parts: [], nextX: -400,
      score: 0, orbsGot: 0, dist: 0, dead: false, held: 0, coyote: 0,
      near: 0, combo: 0, hue: 0
    };
    /* a long starting island */
    S.islands.push({ x: -600, w: 1500, y: GROUND });
    S.nextX = 900;
    while (S.nextX < 5000) addIsland();
    screen = 'run';
    ov.classList.add('hide');
  }

  function rnd(a, b) { return a + Math.random() * (b - a); }

  function addIsland() {
    var gap = rnd(110, 170 + Math.min(170, S.dist / 260));
    var w = rnd(330, 640);
    var prev = S.islands[S.islands.length - 1];
    var y = Math.max(GROUND - 90, Math.min(GROUND + 70, prev.y + rnd(-70, 70)));
    var isl = { x: S.nextX + gap, w: w, y: y };
    S.islands.push(isl);
    S.nextX = isl.x + w;

    /* spikes at the far end of some islands */
    if (Math.random() < 0.55 && w > 380) {
      var n = 1 + ((Math.random() * 2) | 0);
      for (var i = 0; i < n; i++) {
        S.obstacles.push({ type: 'spike', x: isl.x + w - 70 - i * 34, y: y, w: 30, h: 34, hit: false });
      }
    }
    /* a drone over the gap */
    if (Math.random() < 0.4) {
      S.obstacles.push({ type: 'drone', x: isl.x + w + gap / 2, y: y - rnd(110, 200), r: 20, base: y, bob: Math.random() * 6, hit: false });
    }
    /* orbs in an arc over the gap */
    if (Math.random() < 0.75) {
      var n = 3 + ((Math.random() * 3) | 0);
      for (var i = 0; i < n; i++) {
        var f = i / (n - 1 || 1);
        S.orbs.push({
          x: isl.x - gap * 0.4 + f * (gap + 70),
          y: Math.min(prev.y, y) - 140 - Math.sin(f * Math.PI) * 90,
          got: false, ph: Math.random() * 6
        });
      }
    }
  }

  function jump() {
    if (!S || S.dead || screen !== 'run') return;
    if (S.onGround || S.coyote > 0) {
      S.vy = JUMP; S.onGround = false; S.coyote = 0; S.jumps = 1;
      K.fx('jump'); K.burst(PX, S.y, 8, { color: '#7ef0ff', speed: 3, life: 0.35, gravity: 6 });
    } else if (S.jumps < 2) {
      S.vy = JUMP2; S.jumps = 2;
      K.tone(520, 0.1, { type: 'triangle', to: 900, vol: 0.24 });
      K.burst(PX, S.y, 12, { color: '#b78bff', speed: 5, life: 0.4 });
    }
  }

  function die() {
    if (!S || S.dead) return;
    S.dead = true;
    screen = 'done';
    var score = Math.round(S.score);
    if (score > best) { best = score; try { localStorage.setItem(BEST, String(best)); } catch (e) {} }
    ovTitle.textContent = 'The rift closes';
    ovScore.textContent = String(score);
    ovNote.textContent = Math.round(S.dist / 10) + ' m \u00b7 ' + S.orbsGot + ' orbs';
    ov.classList.remove('hide');
    K.fx('lose'); K.shake(16);
    K.burst(PX, S.y - 20, 40, { color: '#ff5b7f', speed: 10, life: 0.9 });
  }

  /* ------------------------------------------------------------------ world */
  function step(dt) {
    if (!S || S.dead) return;
    S.speed += dt * 7.5;
    S.dist += S.speed * dt;
    S.x += S.speed * dt;
    if (S.dist > 60) S.score += S.speed * dt * 0.09;

    /* physics */
    var grav = GRAV;
    if (holding && S.vy < 0 && S.held < 0.22) { grav *= 0.55; S.held += dt; }
    S.vy += grav * dt;
    S.y += S.vy * dt;
    if (S.y > H + 200) { die(); return; }

    /* find the island under us */
    var feet = S.y, land = null;
    for (var i = 0; i < S.islands.length; i++) {
      var isl = S.islands[i];
      if (S.x > isl.x - 10 && S.x < isl.x + isl.w + 10) {
        if (S.vy >= 0 && feet >= isl.y - 2 && feet <= isl.y + 46) land = isl;
      }
    }
    if (land) {
      if (!S.onGround) {
        K.burst(PX, S.y, 6, { color: '#9ff6d0', speed: 3, life: 0.3, gravity: 8 });
      }
      S.y = land.y; S.vy = 0; S.onGround = true; S.jumps = 0; S.coyote = 0.1;
    } else {
      S.onGround = false;
      if (S.coyote > 0) S.coyote -= dt;
    }

    /* islands ahead */
    while (S.nextX < S.x + 2200) addIsland();
    if (S.islands.length > 40) S.islands.splice(0, S.islands.length - 40);

    /* obstacles */
    for (var i = S.obstacles.length - 1; i >= 0; i--) {
      var o = S.obstacles[i];
      if (o.x < S.x - 400) { S.obstacles.splice(i, 1); continue; }
      if (o.type === 'spike') {
        if (PX + 12 > o.x && PX - 12 < o.x + o.w && S.y > o.y - o.h + 4 && S.y < o.y + 30) { die(); return; }
      } else {
        var oy = o.y + Math.sin(t * 2 + o.bob) * 16;
        if (Math.hypot(PX - o.x, (S.y - 24) - oy) < o.r + 16) { die(); return; }
      }
    }

    /* orbs */
    for (var i = 0; i < S.orbs.length; i++) {
      var orb = S.orbs[i];
      if (orb.got) continue;
      if (Math.hypot(PX - orb.x, (S.y - 30) - orb.y) < 34) {
        orb.got = true; S.orbsGot++;
        S.score += 25;
        K.fx('point');
        K.burst(orb.x, orb.y, 10, { color: '#ffe9a8', speed: 4, life: 0.45 });
      }
    }
    if (S.orbs.length > 80) S.orbs = S.orbs.filter(function (o) { return !o.got && o.x > S.x - 400; });

    S.score += dt * 4;
    if (flashT > 0) flashT -= dt;
  }

  /* --------------------------------------------------------------- drawing */
  function rrect(x, y, w, h, r) {
    g.beginPath();
    g.moveTo(x + r, y);
    g.arcTo(x + w, y, x + w, y + h, r);
    g.arcTo(x + w, y + h, x, y + h, r);
    g.arcTo(x, y + h, x, y, r);
    g.arcTo(x, y, x + w, y, r);
    g.closePath();
  }

  function drawSky() {
    var grd = g.createLinearGradient(0, 0, 0, H);
    grd.addColorStop(0, '#150a2e');
    grd.addColorStop(0.42, '#3a1150');
    grd.addColorStop(0.64, '#a12a4a');
    grd.addColorStop(0.76, '#ff7a3c');
    grd.addColorStop(0.83, '#ffc46a');
    grd.addColorStop(1, '#2a0a26');
    g.fillStyle = grd; g.fillRect(0, 0, W, H);

    /* sun */
    var sunY = 830 - Math.sin(t * 0.05) * 4;
    var sg = g.createRadialGradient(520, sunY, 10, 520, sunY, 190);
    sg.addColorStop(0, 'rgba(255,230,170,.55)');
    sg.addColorStop(1, 'rgba(255,140,70,0)');
    g.fillStyle = sg; g.fillRect(0, 300, W, 700);
    g.fillStyle = 'rgba(255,226,160,.85)';
    g.beginPath(); g.arc(520, sunY, 96, 0, 6.2832); g.fill();

    /* far ridges, two parallax layers */
    var off1 = (S ? S.x * 0.06 : 0) % 400;
    g.fillStyle = 'rgba(30,10,44,.55)';
    g.beginPath(); g.moveTo(0, 900);
    for (var x = -200; x <= W + 200; x += 20) {
      var h1 = 760 + Math.sin((x + off1) * 0.006) * 60 + Math.sin((x + off1) * 0.017) * 26;
      g.lineTo(x, h1);
    }
    g.lineTo(W, 1000); g.lineTo(0, 1000); g.closePath(); g.fill();

    var off2 = (S ? S.x * 0.16 : 0) % 300;
    g.fillStyle = 'rgba(18,6,30,.8)';
    g.beginPath(); g.moveTo(0, 1000);
    for (var x = -200; x <= W + 200; x += 18) {
      var h2 = 860 + Math.sin((x + off2) * 0.011 + 1.4) * 44 + Math.sin((x + off2) * 0.031) * 14;
      g.lineTo(x, h2);
    }
    g.lineTo(W, 1100); g.lineTo(0, 1100); g.closePath(); g.fill();

    /* stars */
    for (var i = 0; i < 40; i++) {
      var sx = (i * 137) % W, sy = (i * 71) % 520;
      g.globalAlpha = 0.15 + 0.4 * Math.abs(Math.sin(t * 0.8 + i));
      g.fillStyle = '#fff';
      g.fillRect(sx, sy, 2, 2);
    }
    g.globalAlpha = 1;
  }

  function drawWorld() {
    var off = S ? S.x - PX : 0;

    /* islands */
    for (var i = 0; i < S.islands.length; i++) {
      var isl = S.islands[i];
      var x = isl.x - off;
      if (x > W + 100 || x + isl.w < -100) continue;
      g.fillStyle = '#120a20';
      g.fillRect(x, isl.y, isl.w, H - isl.y);
      g.fillStyle = '#ffb35e';
      g.fillRect(x, isl.y, isl.w, 5);
      /* rim light */
      g.fillStyle = 'rgba(255,110,140,.5)';
      g.fillRect(x, isl.y + 5, isl.w, 3);
      /* strata */
      g.strokeStyle = 'rgba(255,255,255,.05)'; g.lineWidth = 2;
      for (var k = 0; k < 3; k++) {
        g.beginPath();
        g.moveTo(x + 20, isl.y + 40 + k * 44);
        g.lineTo(x + isl.w - 20, isl.y + 48 + k * 44);
        g.stroke();
      }
    }

    /* spikes */
    for (var i = 0; i < S.obstacles.length; i++) {
      var o = S.obstacles[i];
      var x = o.x - off;
      if (x < -80 || x > W + 80) continue;
      if (o.type === 'spike') {
        g.fillStyle = '#2a0d1e';
        g.beginPath();
        g.moveTo(x, o.y);
        g.lineTo(x + o.w / 2, o.y - o.h);
        g.lineTo(x + o.w, o.y);
        g.closePath(); g.fill();
        g.fillStyle = 'rgba(255,90,120,.75)';
        g.beginPath();
        g.moveTo(x + o.w / 2, o.y - o.h);
        g.lineTo(x + o.w - 8, o.y - 2);
        g.lineTo(x + o.w / 2, o.y - 2);
        g.closePath(); g.fill();
      } else {
        var oy = o.y + Math.sin(t * 2 + o.bob) * 16;
        g.save();
        g.translate(x, oy);
        g.fillStyle = 'rgba(0,0,0,.3)';
        g.beginPath(); g.ellipse(0, 28, 22, 6, 0, 0, 6.2832); g.fill();
        g.fillStyle = '#2a1030';
        g.beginPath(); g.arc(0, 0, o.r, 0, 6.2832); g.fill();
        g.strokeStyle = '#ff5b7f'; g.lineWidth = 2.5;
        g.beginPath(); g.arc(0, 0, o.r, 0, 6.2832); g.stroke();
        g.fillStyle = '#ff5b7f';
        g.beginPath(); g.arc(0, 0, 5, 0, 6.2832); g.fill();
        g.strokeStyle = 'rgba(255,91,127,.5)'; g.lineWidth = 2;
        g.beginPath(); g.moveTo(-o.r, 0); g.lineTo(o.r, 0); g.stroke();
        g.restore();
      }
    }

    /* orbs */
    for (var i = 0; i < S.orbs.length; i++) {
      var orb = S.orbs[i];
      if (orb.got) continue;
      var x = orb.x - off;
      if (x < -40 || x > W + 40) continue;
      var y = orb.y + Math.sin(t * 3 + orb.ph) * 5;
      var glow = g.createRadialGradient(x, y, 2, x, y, 26);
      glow.addColorStop(0, 'rgba(255,233,168,.9)');
      glow.addColorStop(1, 'rgba(255,200,90,0)');
      g.fillStyle = glow;
      g.beginPath(); g.arc(x, y, 26, 0, 6.2832); g.fill();
      g.fillStyle = '#ffe9a8';
      g.beginPath(); g.arc(x, y, 8, 0, 6.2832); g.fill();
    }

    /* the runner */
    var py = S.y;
    g.save();
    g.translate(PX, py);
    /* scarf */
    g.strokeStyle = '#ff5b7f'; g.lineWidth = 7; g.lineCap = 'round';
    g.beginPath();
    g.moveTo(-8, -52);
    g.quadraticCurveTo(-40 - (S.speed / 40), -60 + Math.sin(t * 18) * 6, -64 - (S.speed / 30), -44);
    g.stroke();

    var bob = S.onGround ? Math.sin(t * 16) * 2 : 0;
    /* legs */
    g.strokeStyle = '#f2e6d8'; g.lineWidth = 8;
    if (S.onGround) {
      g.beginPath(); g.moveTo(-2, -22); g.lineTo(12, 0); g.stroke();
      g.beginPath(); g.moveTo(4, -22); g.lineTo(-10, 0); g.stroke();
    } else {
      g.beginPath(); g.moveTo(-2, -22); g.lineTo(-16, -2); g.stroke();
      g.beginPath(); g.moveTo(4, -22); g.lineTo(18, -12); g.stroke();
    }
    /* body */
    g.fillStyle = '#f2e6d8';
    rrect(-12, -58 + bob, 24, 38, 10); g.fill();
    g.fillStyle = '#7ef0ff';
    rrect(-12, -46 + bob, 24, 8, 4); g.fill();
    /* head */
    g.fillStyle = '#ffe0c8';
    g.beginPath(); g.arc(2, -70 + bob, 12, 0, 6.2832); g.fill();
    g.fillStyle = '#2a1030';
    g.beginPath(); g.arc(8, -72 + bob, 5, 0, 6.2832); g.fill();
    /* eye */
    g.fillStyle = '#7ef0ff';
    g.beginPath(); g.arc(9, -72 + bob, 2, 0, 6.2832); g.fill();
    g.restore();

    /* speed lines */
    if (S.speed > 560) {
      g.strokeStyle = 'rgba(255,255,255,.12)'; g.lineWidth = 2;
      for (var i = 0; i < 8; i++) {
        var ly = 500 + ((i * 97 + (S.x * 0.9) % 300) % 700);
        g.beginPath(); g.moveTo(W - ((i * 131 + S.x) % W), ly); g.lineTo(W - ((i * 131 + S.x) % W) + 60, ly); g.stroke();
      }
    }
  }

  function drawHud() {
    g.textAlign = 'center';
    g.fillStyle = 'rgba(255,255,255,.9)';
    g.font = '900 92px ' + FONT;
    g.fillText(String(Math.round(S ? S.score : 0)), W / 2, 160);
    g.fillStyle = 'rgba(255,255,255,.45)';
    g.font = '700 16px ' + FONT;
    g.fillText(Math.round((S ? S.dist : 0) / 10) + ' M   \u00b7   ' + (S ? S.orbsGot : 0) + ' ORBS', W / 2, 196);
    g.fillStyle = 'rgba(255,255,255,.3)';
    g.font = '600 14px ' + FONT;
    g.fillText('BEST ' + best, W / 2, 224);

    /* speed bar */
    g.fillStyle = 'rgba(255,255,255,.12)';
    rrect(W / 2 - 90, 240, 180, 5, 3); g.fill();
    g.fillStyle = '#7ef0ff';
    rrect(W / 2 - 90, 240, Math.min(1, (S ? (S.speed - 400) / 700 : 0)) * 180, 5, 3); g.fill();
    g.textAlign = 'left';
  }

  function drawMenu() {
    buttons = [];
    g.textAlign = 'center';
    g.fillStyle = '#7ef0ff'; g.font = '800 16px ' + FONT;
    g.fillText('MD NEXA ARCADE', W / 2, 132);
    g.fillStyle = '#fff3e0'; g.font = '900 96px ' + FONT;
    g.fillText('RIFTJUMP', W / 2, 250);
    g.fillStyle = '#ffb35e'; g.font = '700 21px ' + FONT;
    g.fillText('ONE BUTTON  \u00b7  ONE ROAD  \u00b7  NO BRAKES', W / 2, 292);

    g.fillStyle = 'rgba(0,0,0,.28)';
    rrect(130, 760, 460, 148, 18); g.fill();
    g.fillStyle = '#ffe9a8'; g.font = '800 22px ' + FONT;
    g.fillText('TAP OR SPACE TO JUMP', W / 2, 806);
    g.fillStyle = '#ffd0a0'; g.font = '600 18px ' + FONT;
    g.fillText('Hold for a higher jump', W / 2, 842);
    g.fillText('Tap once more in the air for a second jump', W / 2, 872);

    g.fillStyle = 'rgba(126,240,255,.18)'; g.strokeStyle = '#7ef0ff'; g.lineWidth = 2;
    rrect(150, 950, 420, 92, 16); g.fill(); g.stroke();
    g.fillStyle = '#c9fff9'; g.font = '800 28px ' + FONT;
    g.fillText('RUN', W / 2, 1006);
    buttons.push({ x: 150, y: 950, w: 420, h: 92, fn: reset });

    g.fillStyle = 'rgba(255,255,255,.35)'; g.font = '600 19px ' + FONT;
    g.fillText('Best: ' + best + ' m', W / 2, 1090);
    g.textAlign = 'left';
  }

  /* ------------------------------------------------------------------ input */
  function pos(ev) {
    var r = cv.getBoundingClientRect();
    return { x: (ev.clientX - r.left) * W / r.width, y: (ev.clientY - r.top) * H / r.height };
  }

  cv.addEventListener('pointerdown', function (ev) {
    ev.preventDefault();
    var p = pos(ev);
    if (screen === 'menu') {
      for (var i = 0; i < buttons.length; i++) {
        var b = buttons[i];
        if (p.x >= b.x && p.x <= b.x + b.w && p.y >= b.y && p.y <= b.y + b.h) { b.fn(); return; }
      }
      return;
    }
    if (screen === 'done') return;
    holding = true; jump();
  }, { passive: false });

  cv.addEventListener('pointerup', function () { holding = false; });
  cv.addEventListener('pointercancel', function () { holding = false; });

  window.addEventListener('keydown', function (ev) {
    if (ev.code === 'Space' || ev.key === 'ArrowUp') {
      ev.preventDefault();
      if (screen === 'menu') { reset(); return; }
      if (!ev.repeat) { holding = true; jump(); }
    }
    if (ev.key.toLowerCase() === 'r') { if (screen !== 'menu') reset(); }
  });
  window.addEventListener('keyup', function (ev) {
    if (ev.code === 'Space' || ev.key === 'ArrowUp') holding = false;
  });

  document.getElementById('again').addEventListener('click', function () { reset(); });

  /* ------------------------------------------------------------------- loop */
  function frame(now) {
    var dt = Math.min(0.04, (now - last) / 1000 || 0.016);
    last = now; t += dt;
    if (screen === 'run') step(dt);

    g.clearRect(0, 0, W, H);
    drawSky();
    if (S && screen !== 'menu') drawWorld();
    if (screen === 'menu') {
      drawMenu();
    } else {
      drawHud();
      if (screen === 'done') {
        g.fillStyle = 'rgba(10,4,18,.45)';
        g.fillRect(0, 0, W, H);
      }
    }

    scoreEl.textContent = S ? String(Math.round(S.score)) : '0';
    levelEl.textContent = S ? Math.round(S.dist / 10) + 'm' : '0m';
    bestEl.textContent = String(best);

    if (K) { K.update(dt); K.draw(g); }
    requestAnimationFrame(frame);
  }

  K.wireSound();
  requestAnimationFrame(frame);

  window.MDN = {
    start: reset,
    jump: jump,
    hold: function (on) { holding = !!on; },
    state: function () {
      return {
        screen: screen, score: S ? Math.round(S.score) : 0, dist: S ? Math.round(S.dist / 10) : 0,
        speed: S ? Math.round(S.speed) : 0, y: S ? Math.round(S.y) : 0,
        onGround: S ? S.onGround : false, jumps: S ? S.jumps : 0,
        orbs: S ? S.orbsGot : 0, dead: S ? S.dead : false
      };
    },
    step: function (n) { for (var i = 0; i < (n || 1); i++) step(1 / 60); }
  };
})();
