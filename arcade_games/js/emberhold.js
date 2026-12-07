/* Emberhold — the last reactor, four weapons and everything that wants it out.
 *
 * A top-down wave action game drawn on one canvas: no textures, no sprites, no
 * audio files. You hold a ring of floor around the Ember while husks, runners,
 * spitters, brutes and weavers come at it in waves; every fifth wave brings a
 * Harrow that has to be put down before the next one starts. Crates drop new
 * weapons, the dash buys you a way out, and the run ends when either you or the
 * Ember stops burning.
 *
 * Desktop: WASD / arrows to move, mouse to aim, hold the left button to fire,
 * Space to dash. Phone: left thumb stick to move, right thumb stick to aim and
 * fire, the DASH button bottom-right.
 */
(function () {
  'use strict';

  var K = window.Kit;
  var cv = document.getElementById('c'), g = cv.getContext('2d');
  var W = 960, H = 540;
  cv.width = W; cv.height = H;

  var scoreEl = document.getElementById('score');
  var timeEl = document.getElementById('time');
  var bestEl = document.getElementById('best');
  var ov = document.getElementById('ov'), ovScore = document.getElementById('ovScore');
  var ovTitle = document.getElementById('ovTitle'), ovNote = document.getElementById('ovNote');
  var again = document.getElementById('again');
  var hintEl = document.querySelector('.phint');

  var WW = 1440, WH = 900;
  var EMBER = { x: WW / 2, y: WH / 2, r: 36, hp: 100, max: 100, beat: 0, hurt: 0 };

  var WEAPONS = [
    { n: 'PULSE', rate: 0.14, dmg: 13, spd: 880, spread: 0.025, count: 1, col: '#67e8ff' },
    { n: 'SCATTER', rate: 0.46, dmg: 9, spd: 740, spread: 0.19, count: 6, col: '#ffc46b' },
    { n: 'RAIL', rate: 0.78, dmg: 52, spd: 1700, spread: 0, count: 1, col: '#d9e4ff' },
    { n: 'ARC', rate: 0.3, dmg: 13, col: '#c08bff' }
  ];

  var keys = {}, mouse = { x: W / 2, y: H / 2, down: false };
  var touch = {
    move: { id: null, ox: 0, oy: 0, x: 0, y: 0 },
    aim: { id: null, ox: 0, oy: 0, x: 0, y: 0 },
    dash: false
  };
  var touchUsed = false;

  var player, cam, enemies, shots, orbs, beams, drops, phase, score, best, wave;
  var spawnQueue, spawnT, betweenT, elapsed, hurtFlash, banner, bannerT, autoFire;
  var floorCv = null;
  var uiScale = 1;

  best = 0;
  try { best = parseInt(localStorage.getItem('mdn:emberhold:best') || '0', 10) || 0; } catch (e) { best = 0; }

  /* ------------------------------------------------------------- helpers */
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function rnd(a, b) { return a + Math.random() * (b - a); }
  function dist(ax, ay, bx, by) { var dx = ax - bx, dy = ay - by; return Math.sqrt(dx * dx + dy * dy); }
  function angTo(ax, ay, bx, by) { return Math.atan2(by - ay, bx - ax); }

  /* A bullet can move further in one frame than an enemy is wide, so hits are
   * tested against the whole step it took, not just where it stopped. */
  function segClose(x1, y1, x2, y2, cx, cy, r) {
    var dx = x2 - x1, dy = y2 - y1, l2 = dx * dx + dy * dy;
    var t = l2 ? ((cx - x1) * dx + (cy - y1) * dy) / l2 : 0;
    t = clamp(t, 0, 1);
    var px = x1 + dx * t, py = y1 + dy * t;
    return (px - cx) * (px - cx) + (py - cy) * (py - cy) <= r * r;
  }

  /* ------------------------------------------------------------- the floor */
  function buildFloor() {
    floorCv = document.createElement('canvas');
    floorCv.width = WW; floorCv.height = WH;
    var f = floorCv.getContext('2d');
    f.fillStyle = '#060a14';
    f.fillRect(0, 0, WW, WH);

    var glow = f.createRadialGradient(EMBER.x, EMBER.y, 40, EMBER.x, EMBER.y, 760);
    glow.addColorStop(0, 'rgba(255,140,60,0.20)');
    glow.addColorStop(0.45, 'rgba(255,110,60,0.06)');
    glow.addColorStop(1, 'rgba(0,0,0,0)');
    f.fillStyle = glow;
    f.fillRect(0, 0, WW, WH);

    f.strokeStyle = 'rgba(120,175,255,0.055)';
    f.lineWidth = 1;
    for (var x = 0; x <= WW; x += 64) { f.beginPath(); f.moveTo(x + 0.5, 0); f.lineTo(x + 0.5, WH); f.stroke(); }
    for (var y = 0; y <= WH; y += 64) { f.beginPath(); f.moveTo(0, y + 0.5); f.lineTo(WW, y + 0.5); f.stroke(); }

    /* big ring around the ember, and the arena edge */
    f.strokeStyle = 'rgba(255,150,80,0.18)';
    f.lineWidth = 3;
    f.beginPath(); f.arc(EMBER.x, EMBER.y, 150, 0, 6.2832); f.stroke();
    f.strokeStyle = 'rgba(90,140,240,0.22)';
    f.lineWidth = 8;
    f.strokeRect(4, 4, WW - 8, WH - 8);
  }

  /* The canvas is 960 wide but a phone shows it at about 370, so every label
   * is drawn at the size that ends up looking the same on both. */
  function measure() {
    var w = 0;
    try { w = cv.getBoundingClientRect().width || 0; } catch (e) { w = 0; }
    uiScale = w > 40 ? clamp(W / w, 1, 1.9) : 1;
  }
  window.addEventListener('resize', measure);
  window.addEventListener('orientationchange', measure);

  /* ------------------------------------------------------------- reset */
  function reset() {
    player = {
      x: EMBER.x, y: EMBER.y + 170, vx: 0, vy: 0, hp: 100, max: 100, r: 13,
      ang: -Math.PI / 2, dashT: 0, dashCd: 0, inv: 0, weapon: 0, fireT: 0, walk: 0, tilt: 0
    };
    cam = { x: clamp(EMBER.x * 0.58 + player.x * 0.42 - W / 2, 0, WW - W),
            y: clamp(EMBER.y * 0.58 + player.y * 0.42 - H / 2, 0, WH - H) };
    enemies = []; shots = []; orbs = []; beams = []; drops = [];
    phase = 'ready'; score = 0; wave = 0;
    spawnQueue = []; spawnT = 0; betweenT = 0; elapsed = 0;
    hurtFlash = 0; banner = 'HOLD THE LINE'; bannerT = 0;
    EMBER.hp = EMBER.max; EMBER.beat = 0; EMBER.hurt = 0;
    mouse.down = false; keys = {};

    if (scoreEl) scoreEl.textContent = '0';
    if (timeEl) timeEl.textContent = 'W0';
    if (bestEl) bestEl.textContent = String(best);
    if (ov) ov.classList.add('hide');
    if (!floorCv) buildFloor();
    measure();
    K.reset();
  }

  function begin() {
    if (phase !== 'ready') return;
    phase = 'run';
    startWave(1);
    K.tone(120, 0.5, { type: 'sine', to: 220, vol: 0.24 });
    K.tone(440, 0.3, { type: 'triangle', to: 660, vol: 0.14 });
    K.haptic(18);
  }

  /* ------------------------------------------------------------- waves */
  function startWave(n) {
    wave = n;
    spawnQueue = [];
    var t = 0.35;
    var boss = n % 5 === 0;
    var husks = 3 + Math.floor(n * 0.9);
    var runners = n >= 2 ? Math.floor(n * 0.7) : 0;
    var spitters = n >= 3 ? Math.floor(n * 0.45) : 0;
    var brutes = n >= 4 ? Math.floor((n - 1) / 3) : 0;
    var weavers = n >= 6 ? Math.floor((n - 4) / 2) : 0;

    function push(kind, gap) { spawnQueue.push({ t: t, kind: kind }); t += gap; }
    push('husk', 0.55);
    for (var i = 0; i < husks; i++) push('husk', Math.max(0.3, 0.7 - n * 0.02));
    for (var r = 0; r < runners; r++) push('runner', 0.45);
    for (var s = 0; s < spitters; s++) push('spitter', 0.6);
    for (var b = 0; b < brutes; b++) push('brute', 0.85);
    for (var wv = 0; wv < weavers; wv++) push('weaver', 0.5);
    if (boss) push('harrow', 0.9);

    spawnQueue.sort(function (a, b) { return a.t - b.t; });
    spawnT = 0;
    betweenT = 0;
    banner = (boss ? 'WAVE ' + n + ' \u00b7 HARROW' : 'WAVE ' + n);
    bannerT = 2.2;
    if (timeEl) timeEl.textContent = 'W' + n;
    K.tone(boss ? 70 : 200, 0.5, { type: boss ? 'sawtooth' : 'triangle', to: boss ? 45 : 280, vol: 0.2 });
  }

  function waveClear() {
    var bonus = 80 + wave * 25;
    score += bonus;
    EMBER.hp = Math.min(EMBER.max, EMBER.hp + 8);
    banner = 'WAVE ' + wave + ' CLEAR  +' + bonus;
    bannerT = 2.6;
    betweenT = 3.4;
    K.tone(520, 0.22, { type: 'triangle', vol: 0.24 });
    K.tone(780, 0.3, { type: 'triangle', vol: 0.16 });
    K.tone(1040, 0.4, { type: 'sine', vol: 0.12 });
    dropCrate(EMBER.x + rnd(-70, 70), EMBER.y + rnd(-70, 70), true);
    if (scoreEl) scoreEl.textContent = String(score);
  }

  /* ------------------------------------------------------------- enemies */
  function mkEnemy(kind) {
    var n = wave, e, a = rnd(0, 6.2832), d = rnd(600, 760);
    var x = clamp(EMBER.x + Math.cos(a) * d, 40, WW - 40);
    var y = clamp(EMBER.y + Math.sin(a) * d, 40, WH - 40);

    if (kind === 'husk') e = { hp: 22 + n * 3.4, spd: 52 + n * 1.4, r: 13, dmg: 4.2, score: 12, col: '#7ef0b0' };
    else if (kind === 'runner') e = { hp: 13 + n * 2.2, spd: 132 + n * 2.4, r: 11, dmg: 0, score: 14, col: '#ff8b6b', touch: 9 };
    else if (kind === 'spitter') e = { hp: 20 + n * 2.6, spd: 48, r: 14, dmg: 0, score: 18, col: '#c08bff', shoot: rnd(1.2, 2.6) };
    else if (kind === 'brute') e = { hp: 110 + n * 20, spd: 38, r: 24, dmg: 12, score: 40, col: '#ffd166' };
    else if (kind === 'weaver') e = { hp: 16 + n * 2, spd: 108, r: 12, dmg: 0, score: 16, col: '#69d2ff', touch: 7, wob: rnd(0, 6) };
    else e = { hp: 620 + n * 130, spd: 40, r: 40, dmg: 16, score: 400, col: '#ff4d6d', boss: true, burst: 3, touch: 16 };

    e.kind = kind;
    e.x = x; e.y = y;
    e.vx = 0; e.vy = 0;
    e.hitT = 0; e.touchT = 0;
    e.maxHp = e.hp;
    return e;
  }

  function spawnOne(kind) {
    enemies.push(mkEnemy(kind));
    K.haptic(kind === 'harrow' ? 40 : 6);
    if (kind === 'harrow') {
      banner = 'THE HARROW'; bannerT = 2.2;
      K.tone(60, 1.4, { type: 'sawtooth', to: 34, vol: 0.34 });
      K.noise(1.0, { freq: 180, vol: 0.3, q: 0.4 });
      K.shake(14);
    }
  }

  function hurtEnemy(e, dmg, byX, byY) {
    e.hp -= dmg;
    e.hitT = 0.09;
    K.burst(byX == null ? e.x : byX, byY == null ? e.y : byY, e.boss ? 3 : 2,
      { color: e.col, speed: 3.4, life: 0.3, gravity: 2, size: 2 });
    if (e.hp <= 0) killEnemy(e);
    else if (e.boss || e.kind === 'brute') K.noise(0.04, { freq: 2400, vol: 0.1 });
  }

  function killEnemy(e) {
    var i = enemies.indexOf(e);
    if (i >= 0) enemies.splice(i, 1);
    score += e.score;
    if (scoreEl) scoreEl.textContent = String(score);
    K.burst(e.x, e.y, e.boss ? 46 : 14, {
      color: e.col, speed: e.boss ? 8 : 5, life: e.boss ? 1.1 : 0.55, gravity: 1.5, size: e.boss ? 4 : 2.6
    });
    K.shake(e.boss ? 22 : 4);
    K.haptic(e.boss ? 70 : 10);
    if (e.boss) {
      K.tone(160, 0.8, { type: 'sawtooth', to: 40, vol: 0.34 });
      K.noise(0.9, { freq: 300, vol: 0.3 });
      dropCrate(e.x, e.y, true);
      dropCrate(e.x + 30, e.y - 20, true);
    } else if (e.kind === 'brute') {
      K.noise(0.22, { freq: 500, vol: 0.26 });
      if (Math.random() < 0.55) dropCrate(e.x, e.y, false);
    } else {
      K.fx('hit');
    }
  }

  /* ------------------------------------------------------------- weapons */
  function dropCrate(x, y, good) {
    drops.push({ x: x, y: y, t: 0, good: !!good, weapon: (player.weapon + 1 + ((Math.random() * 3) | 0)) % 4 });
  }

  function fire() {
    var wp = WEAPONS[player.weapon];
    player.fireT = wp.rate;
    var x = player.x + Math.cos(player.ang) * 16;
    var y = player.y + Math.sin(player.ang) * 16;

    if (wp.n === 'ARC') {
      var reach = wp.reach || 300, found = [], i, e, d;
      for (i = 0; i < enemies.length; i++) {
        e = enemies[i];
        d = dist(player.x, player.y, e.x, e.y);
        if (d > reach) continue;
        var da = Math.abs(((angTo(player.x, player.y, e.x, e.y) - player.ang + Math.PI * 3) % 6.2832) - Math.PI);
        if (da > 1.1) continue;
        found.push({ e: e, d: d });
      }
      found.sort(function (a, b) { return a.d - b.d; });
      var targets = found.slice(0, 4), prevX = x, prevY = y;
      for (i = 0; i < targets.length; i++) {
        e = targets[i].e;
        beams.push({ x1: prevX, y1: prevY, x2: e.x, y2: e.y, t: 0.12, col: wp.col });
        hurtEnemy(e, wp.dmg, e.x, e.y);
        prevX = e.x; prevY = e.y;
      }
      if (!targets.length) beams.push({ x1: x, y1: y, x2: x + Math.cos(player.ang) * 90, y2: y + Math.sin(player.ang) * 90, t: 0.1, col: wp.col });
      K.tone(1240, 0.07, { type: 'square', to: 620, vol: 0.14 });
      return;
    }

    for (var s = 0; s < wp.count; s++) {
      var a = player.ang + rnd(-wp.spread, wp.spread);
      shots.push({
        x: x, y: y, vx: Math.cos(a) * wp.spd, vy: Math.sin(a) * wp.spd,
        dmg: wp.dmg, col: wp.col, life: 1.4, pierce: wp.n === 'RAIL' ? 3 : 0, r: wp.n === 'RAIL' ? 3.5 : 2.6
      });
    }
    if (wp.n === 'RAIL') {
      K.tone(1800, 0.12, { type: 'sawtooth', to: 380, vol: 0.16 });
      K.shake(3);
    } else if (wp.n === 'SCATTER') {
      K.noise(0.12, { freq: 900, vol: 0.24 });
      K.tone(180, 0.1, { type: 'square', to: 90, vol: 0.14 });
      K.shake(5);
    } else {
      K.tone(760, 0.05, { type: 'square', to: 420, vol: 0.13 });
      K.burst(x, y, 1, { color: wp.col, speed: 1.6, life: 0.2, gravity: 0 });
    }
  }

  /* ------------------------------------------------------------- damage */
  function hurtPlayer(n) {
    if (phase !== 'run' || player.inv > 0) return;
    player.hp -= n;
    hurtFlash = Math.min(1, hurtFlash + 0.5);
    K.shake(7);
    K.haptic(26);
    K.tone(150, 0.16, { type: 'square', to: 70, vol: 0.24 });
    if (player.hp <= 0) { player.hp = 0; endRun('You went down'); }
  }

  function hurtEmber(n) {
    if (phase !== 'run') return;
    EMBER.hp -= n;
    EMBER.hurt = 1;
    K.shake(5);
    if (EMBER.hp <= 0) { EMBER.hp = 0; endRun('The Ember went out'); }
  }

  function endRun(why) {
    if (phase !== 'run') return;
    phase = 'over';
    score += Math.round(EMBER.hp) * 6 + wave * 60;
    if (score > best) {
      best = score;
      try { localStorage.setItem('mdn:emberhold:best', String(best)); } catch (e) {}
    }
    if (scoreEl) scoreEl.textContent = String(score);
    if (bestEl) bestEl.textContent = String(best);
    if (ovScore) ovScore.textContent = String(score);
    if (ovTitle) ovTitle.textContent = why;
    if (ovNote) ovNote.textContent = 'held to wave ' + wave + ' \u00b7 ' + Math.max(0, Math.round(EMBER.hp)) + '% ember left';
    if (ov) ov.classList.remove('hide');
    K.shake(26);
    K.tone(240, 1.0, { type: 'sawtooth', to: 40, vol: 0.36 });
    K.noise(1.2, { freq: 240, vol: 0.4, q: 0.4 });
    K.haptic(80);
  }

  /* ------------------------------------------------------------- input */
  function cpos(e) {
    var r = cv.getBoundingClientRect();
    return { x: (e.clientX - r.left) / r.width * W, y: (e.clientY - r.top) / r.height * H };
  }

  function dash() {
    if (phase !== 'run' || player.dashCd > 0) return;
    var mx = 0, my = 0;
    if (keys.w || keys.arrowup) my -= 1;
    if (keys.s || keys.arrowdown) my += 1;
    if (keys.a || keys.arrowleft) mx -= 1;
    if (keys.d || keys.arrowright) mx += 1;
    if (!mx && !my) { mx = Math.cos(player.ang); my = Math.sin(player.ang); }
    var l = Math.sqrt(mx * mx + my * my) || 1;
    player.vx = mx / l * 780;
    player.vy = my / l * 780;
    player.dashT = 0.16;
    player.dashCd = 1.25;
    player.inv = 0.42;
    K.tone(420, 0.16, { type: 'sine', to: 900, vol: 0.16 });
    K.burst(player.x, player.y, 10, { color: '#8fd4ff', speed: 3, life: 0.4, gravity: 0 });
  }

  cv.addEventListener('pointerdown', function (e) {
    e.preventDefault();
    if (phase === 'ready') { begin(); return; }
    if (phase !== 'run') return;
    var p = cpos(e);
    if (e.pointerType === 'mouse') {
      mouse.down = true;
      mouse.x = p.x; mouse.y = p.y;
      return;
    }
    touchUsed = true;
    if (p.x > W * 0.78 && p.y > H * 0.70) { touch.dash = true; dash(); return; }
    if (p.x < W * 0.48) {
      touch.move.id = e.pointerId; touch.move.ox = p.x; touch.move.oy = p.y;
      touch.move.x = p.x; touch.move.y = p.y;
    } else {
      touch.aim.id = e.pointerId; touch.aim.ox = p.x; touch.aim.oy = p.y;
      touch.aim.x = p.x; touch.aim.y = p.y;
    }
    try { cv.setPointerCapture(e.pointerId); } catch (err) {}
  });

  cv.addEventListener('pointermove', function (e) {
    var p = cpos(e);
    if (e.pointerType === 'mouse') { mouse.x = p.x; mouse.y = p.y; if (e.buttons) mouse.down = true; return; }
    if (e.pointerId === touch.move.id) { touch.move.x = p.x; touch.move.y = p.y; }
    else if (e.pointerId === touch.aim.id) { touch.aim.x = p.x; touch.aim.y = p.y; }
  });

  function release(e) {
    if (e.pointerId === touch.move.id) touch.move.id = null;
    if (e.pointerId === touch.aim.id) touch.aim.id = null;
    touch.dash = false;
  }
  cv.addEventListener('pointerup', function (e) { mouse.down = false; release(e); });
  cv.addEventListener('pointercancel', function (e) { mouse.down = false; release(e); });

  document.addEventListener('keydown', function (e) {
    var k = (e.key || '').toLowerCase();
    keys[k] = true;
    if (k === ' ' || k.startsWith('arrow')) e.preventDefault();
    if (k === ' ' || k === 'shift') dash();
    if (k === 'j' || k === 'f') mouse.down = true;
    if (k === 'enter') {
      if (phase === 'ready') begin();
      else if (phase === 'over') { reset(); begin(); }
    }
  });
  document.addEventListener('keyup', function (e) {
    var k = (e.key || '').toLowerCase();
    keys[k] = false;
    if (k === 'j' || k === 'f') mouse.down = false;
  });

  /* ------------------------------------------------------------- update */
  function step(dt) {
    K.update(dt);
    hurtFlash = Math.max(0, hurtFlash - dt * 1.6);
    EMBER.hurt = Math.max(0, EMBER.hurt - dt * 2);
    EMBER.beat += dt * (1.2 + (1 - EMBER.hp / EMBER.max) * 2.2);
    if (bannerT > 0) bannerT -= dt;

    if (phase === 'ready') { camStep(dt); return; }
    if (phase === 'over') { camStep(dt); return; }

    elapsed += dt;

    /* ---- player movement ---- */
    var mx = 0, my = 0;
    if (keys.w || keys.arrowup) my -= 1;
    if (keys.s || keys.arrowdown) my += 1;
    if (keys.a || keys.arrowleft) mx -= 1;
    if (keys.d || keys.arrowright) mx += 1;
    if (touch.move.id !== null) {
      var jx = clamp(touch.move.x - touch.move.ox, -46, 46);
      var jy = clamp(touch.move.y - touch.move.oy, -46, 46);
      if (jx * jx + jy * jy > 90) { mx = jx / 46; my = jy / 46; }
    }

    player.dashT = Math.max(0, player.dashT - dt);
    player.dashCd = Math.max(0, player.dashCd - dt);
    player.inv = Math.max(0, player.inv - dt);

    if (player.dashT <= 0) {
      var l = Math.sqrt(mx * mx + my * my);
      if (l > 1) { mx /= l; my /= l; }
      var speed = 232;
      player.vx += (mx * speed - player.vx) * Math.min(1, dt * 14);
      player.vy += (my * speed - player.vy) * Math.min(1, dt * 14);
    }
    player.x = clamp(player.x + player.vx * dt, 24, WW - 24);
    player.y = clamp(player.y + player.vy * dt, 24, WH - 24);
    var moving = Math.abs(player.vx) + Math.abs(player.vy) > 30;
    if (moving) {
      player.walk += dt * 9;
      if (Math.random() < dt * 12) {
        K.spawn(player.x - player.vx * 0.02, player.y - player.vy * 0.02, {
          color: '#3c6b9c', speed: 0.8, life: 0.3, gravity: -1, size: 1.8
        });
      }
    }

    /* ---- aim ---- */
    if (touch.aim.id !== null) {
      var ax = touch.aim.x - touch.aim.ox, ay = touch.aim.y - touch.aim.oy;
      if (ax * ax + ay * ay > 120) player.ang = Math.atan2(ay, ax);
      autoFire = true;
    } else if (touchUsed && touch.move.id !== null) {
      /* no aiming thumb: lock on to the nearest thing that is not the Ember */
      var near = null, nd = 1e9;
      for (var q = 0; q < enemies.length; q++) {
        var dd = dist(player.x, player.y, enemies[q].x, enemies[q].y);
        if (dd < nd) { nd = dd; near = enemies[q]; }
      }
      if (near) player.ang = angTo(player.x, player.y, near.x, near.y);
      autoFire = true;
    } else {
      autoFire = false;
      player.ang = Math.atan2(mouse.y + cam.y - player.y, mouse.x + cam.x - player.x);
    }

    /* ---- firing ---- */
    player.fireT = Math.max(0, player.fireT - dt);
    if ((mouse.down || autoFire) && player.fireT <= 0) fire();

    /* ---- camera ---- */
    camStep(dt);

    /* ---- wave pipeline ---- */
    if (betweenT > 0) {
      betweenT -= dt;
      if (betweenT <= 0) startWave(wave + 1);
    } else if (spawnQueue.length) {
      spawnT += dt;
      while (spawnQueue.length && spawnQueue[0].t <= spawnT) {
        spawnOne(spawnQueue.shift().kind);
      }
    } else if (!enemies.length && phase === 'run') {
      waveClear();
    }

    /* ---- enemies ---- */
    var i, e;
    for (i = enemies.length - 1; i >= 0; i--) {
      e = enemies[i];
      e.hitT = Math.max(0, e.hitT - dt);
      e.touchT = Math.max(0, e.touchT - dt);

      var tx = EMBER.x, ty = EMBER.y;
      if (e.kind === 'runner' || e.kind === 'weaver') { tx = player.x; ty = player.y; }
      if (e.kind === 'harrow') { tx = EMBER.x; ty = EMBER.y; }

      var a = angTo(e.x, e.y, tx, ty), d = dist(e.x, e.y, tx, ty);
      var spd = e.spd;

      if (e.kind === 'spitter') {
        if (d > 250) { /* close in */ }
        else spd = 0;
        e.shoot -= dt;
        if (e.shoot <= 0 && d < 420) {
          e.shoot = rnd(1.7, 2.8);
          var oa = angTo(e.x, e.y, EMBER.x, EMBER.y) + rnd(-0.12, 0.12);
          orbs.push({ x: e.x, y: e.y, vx: Math.cos(oa) * 210, vy: Math.sin(oa) * 210, t: 5, col: '#d0a2ff', r: 7 });
          K.tone(520, 0.14, { type: 'sine', to: 300, vol: 0.1 });
        }
      }
      if (e.kind === 'weaver') {
        e.wob += dt * 5;
        a += Math.sin(e.wob) * 0.55;
      }
      if (e.boss) {
        e.burst -= dt;
        if (e.burst <= 0) {
          e.burst = 3.6;
          for (var n = 0; n < 12; n++) {
            var ba = (n / 12) * 6.2832 + rnd(0, 0.2);
            orbs.push({ x: e.x, y: e.y, vx: Math.cos(ba) * 190, vy: Math.sin(ba) * 190, t: 5, col: '#ff6b8a', r: 7 });
          }
          K.tone(180, 0.4, { type: 'sawtooth', to: 90, vol: 0.2 });
          K.shake(8);
        }
      }

      /* separation so they do not stack into one blob */
      var sx = 0, sy = 0;
      for (var j = 0; j < enemies.length; j++) {
        if (j === i) continue;
        var o = enemies[j];
        var ddx = e.x - o.x, ddy = e.y - o.y, d2 = ddx * ddx + ddy * ddy;
        var want = e.r + o.r + 4;
        if (d2 > 0.001 && d2 < want * want) {
          var dl = Math.sqrt(d2);
          sx += ddx / dl * (want - dl) * 3.2;
          sy += ddy / dl * (want - dl) * 3.2;
        }
      }

      e.x = clamp(e.x + (Math.cos(a) * spd + sx) * dt, 18, WW - 18);
      e.y = clamp(e.y + (Math.sin(a) * spd + sy) * dt, 18, WH - 18);

      /* damage the ember */
      if (d < EMBER.r + e.r + 6 && (e.dmg || 0) > 0) {
        hurtEmber(e.dmg * dt * 0.5);
        if (Math.random() < dt * 9) {
          K.burst(e.x, e.y, 2, { color: '#ff9d5c', speed: 2, life: 0.35, gravity: 0 });
        }
      }

      /* hurt the player on contact */
      if (dist(e.x, e.y, player.x, player.y) < e.r + player.r + 3 && e.touchT <= 0) {
        if (e.touch) { hurtPlayer(e.touch); e.touchT = 0.8; }
        else if (e.dmg) { hurtPlayer(e.dmg * 0.35); e.touchT = 0.7; }
      }
    }

    /* ---- player shots ---- */
    for (i = shots.length - 1; i >= 0; i--) {
      var s = shots[i];
      var px = s.x, py = s.y;
      s.x += s.vx * dt; s.y += s.vy * dt; s.life -= dt;
      if (s.life <= 0 || s.x < 0 || s.y < 0 || s.x > WW || s.y > WH) { shots.splice(i, 1); continue; }
      for (j = 0; j < enemies.length; j++) {
        e = enemies[j];
        if (segClose(px, py, s.x, s.y, e.x, e.y, e.r + s.r)) {
          hurtEnemy(e, s.dmg, s.x, s.y);
          if (s.pierce > 0) { s.pierce -= 1; s.x += s.vx * 0.008; s.y += s.vy * 0.008; }
          else { shots.splice(i, 1); }
          break;
        }
      }
    }

    /* ---- enemy orbs ---- */
    for (i = orbs.length - 1; i >= 0; i--) {
      var ob = orbs[i];
      ob.x += ob.vx * dt; ob.y += ob.vy * dt; ob.t -= dt;
      if (ob.t <= 0) { orbs.splice(i, 1); continue; }
      if (dist(ob.x, ob.y, player.x, player.y) < player.r + ob.r) {
        hurtPlayer(8); orbs.splice(i, 1);
        K.burst(ob.x, ob.y, 8, { color: ob.col, speed: 3, life: 0.4, gravity: 0 });
        continue;
      }
      if (dist(ob.x, ob.y, EMBER.x, EMBER.y) < EMBER.r + ob.r) {
        hurtEmber(6); orbs.splice(i, 1);
        K.burst(ob.x, ob.y, 8, { color: '#ff9d5c', speed: 3, life: 0.4, gravity: 0 });
      }
    }

    /* ---- beams & crates ---- */
    for (i = beams.length - 1; i >= 0; i--) {
      beams[i].t -= dt;
      if (beams[i].t <= 0) beams.splice(i, 1);
    }
    for (i = drops.length - 1; i >= 0; i--) {
      var dr = drops[i];
      dr.t += dt;
      if (dist(dr.x, dr.y, player.x, player.y) < player.r + 20) {
        player.weapon = dr.weapon;
        banner = WEAPONS[player.weapon].n + ' ONLINE';
        bannerT = 1.6;
        K.tone(700, 0.1, { type: 'triangle', vol: 0.2 });
        K.tone(1050, 0.14, { type: 'triangle', vol: 0.14 });
        K.burst(dr.x, dr.y, 14, { color: WEAPONS[player.weapon].col, speed: 3, life: 0.5, gravity: 0 });
        drops.splice(i, 1);
      }
    }
  }

  function camStep(dt) {
    /* Frame the space between you and the Ember, and never let the Ember
     * leave the screen: it is the thing being eaten. */
    var fx = player.x * 0.42 + EMBER.x * 0.58 + Math.cos(player.ang) * 40;
    var fy = player.y * 0.42 + EMBER.y * 0.58 + Math.sin(player.ang) * 40;
    var tx = clamp(fx - W / 2, 0, WW - W);
    var ty = clamp(fy - H / 2, 0, WH - H);
    tx = clamp(tx, EMBER.x - W + 140, EMBER.x - 140);
    ty = clamp(ty, EMBER.y - H + 130, EMBER.y - 130);
    tx = clamp(tx, 0, WW - W);
    ty = clamp(ty, 0, WH - H);
    cam.x += (tx - cam.x) * Math.min(1, dt * 5);
    cam.y += (ty - cam.y) * Math.min(1, dt * 5);
  }

  /* ------------------------------------------------------------- drawing */
  function drawEmberGlow() {
    var pulse = 0.85 + Math.sin(EMBER.beat) * 0.12;
    var life = EMBER.hp / EMBER.max;
    var rad = (330 + life * 90) * pulse;
    var gr = g.createRadialGradient(EMBER.x, EMBER.y, 10, EMBER.x, EMBER.y, rad);
    gr.addColorStop(0, 'rgba(255,168,84,' + (0.34 * pulse * (0.55 + life * 0.45)) + ')');
    gr.addColorStop(0.4, 'rgba(255,120,60,0.10)');
    gr.addColorStop(1, 'rgba(255,90,40,0)');
    g.save();
    g.globalCompositeOperation = 'lighter';
    g.fillStyle = gr;
    g.beginPath(); g.arc(EMBER.x, EMBER.y, rad, 0, 6.2832); g.fill();
    g.restore();
  }

  function drawEmber() {
    var life = EMBER.hp / EMBER.max;
    var pulse = 1 + Math.sin(EMBER.beat * 2) * 0.06;

    g.save();
    g.translate(EMBER.x, EMBER.y);
    g.globalCompositeOperation = 'lighter';
    g.fillStyle = 'rgba(255,150,70,0.20)';
    g.beginPath(); g.arc(0, 0, EMBER.r * 2.1 * pulse, 0, 6.2832); g.fill();
    g.restore();

    g.save();
    g.translate(EMBER.x, EMBER.y);
    var core = g.createRadialGradient(0, 0, 4, 0, 0, EMBER.r);
    core.addColorStop(0, '#fff3d0');
    core.addColorStop(0.45, '#ffb347');
    core.addColorStop(1, 'rgba(255,90,40,0.85)');
    g.fillStyle = core;
    g.beginPath(); g.arc(0, 0, EMBER.r * pulse, 0, 6.2832); g.fill();

    /* the ring shows what is left of it */
    g.strokeStyle = 'rgba(255,255,255,0.10)';
    g.lineWidth = 5;
    g.beginPath(); g.arc(0, 0, EMBER.r + 13, 0, 6.2832); g.stroke();
    g.strokeStyle = life > 0.35 ? '#ffc46b' : '#ff5a5a';
    g.lineWidth = 5;
    g.beginPath(); g.arc(0, 0, EMBER.r + 13, -Math.PI / 2, -Math.PI / 2 + 6.2832 * Math.max(0, life)); g.stroke();

    g.restore();
  }

  function drawEnemies() {
    for (var i = 0; i < enemies.length; i++) {
      var e = enemies[i];
      g.save();
      g.translate(e.x, e.y);

      g.globalCompositeOperation = 'lighter';
      g.fillStyle = 'rgba(120,160,220,0.10)';
      g.beginPath(); g.arc(0, 0, e.r * 2.2, 0, 6.2832); g.fill();
      g.globalCompositeOperation = 'source-over';

      g.fillStyle = e.hitT > 0 ? '#ffffff' : e.col;
      g.strokeStyle = 'rgba(4,8,16,0.75)';
      g.lineWidth = 2;

      var a = angTo(e.x, e.y, e.kind === 'runner' || e.kind === 'weaver' ? player.x : EMBER.x,
        e.kind === 'runner' || e.kind === 'weaver' ? player.y : EMBER.y);
      g.rotate(a);

      if (e.kind === 'brute' || e.boss) {
        g.beginPath(); g.arc(0, 0, e.r, 0, 6.2832); g.fill(); g.stroke();
        g.fillStyle = 'rgba(6,10,18,0.55)';
        g.beginPath(); g.arc(e.r * 0.2, 0, e.r * 0.42, 0, 6.2832); g.fill();
      } else if (e.kind === 'spitter') {
        g.beginPath(); g.moveTo(e.r, 0); g.lineTo(-e.r * 0.7, -e.r); g.lineTo(-e.r * 0.35, 0);
        g.lineTo(-e.r * 0.7, e.r); g.closePath(); g.fill(); g.stroke();
      } else {
        g.beginPath(); g.moveTo(e.r * 1.25, 0); g.lineTo(-e.r, -e.r * 0.9); g.lineTo(-e.r * 0.5, 0);
        g.lineTo(-e.r, e.r * 0.9); g.closePath(); g.fill(); g.stroke();
      }
      g.restore();

      if (e.boss || e.kind === 'brute') {
        var w = e.r * 2.4, hp = clamp(e.hp / e.maxHp, 0, 1);
        g.fillStyle = 'rgba(0,0,0,0.5)';
        g.fillRect(e.x - w / 2, e.y - e.r - 16, w, 5);
        g.fillStyle = e.boss ? '#ff4d6d' : '#ffd166';
        g.fillRect(e.x - w / 2, e.y - e.r - 16, w * hp, 5);
      }
    }
  }

  function drawTerrain() {
    for (var i = 0; i < drops.length; i++) {
      var d = drops[i];
      var col = WEAPONS[d.weapon].col;
      g.save();
      g.translate(d.x, d.y);
      g.rotate(d.t * 0.9);
      g.globalCompositeOperation = 'lighter';
      g.fillStyle = col;
      g.globalAlpha = 0.22;
      g.fillRect(-15, -15, 30, 30);
      g.globalAlpha = 1;
      g.globalCompositeOperation = 'source-over';
      g.strokeStyle = col;
      g.lineWidth = 2;
      g.strokeRect(-11, -11, 22, 22);
      g.restore();
      g.fillStyle = col;
      g.font = '700 10px -apple-system, system-ui, sans-serif';
      g.textAlign = 'center';
      g.fillText('CRATE', d.x, d.y + 28);
    }
    g.textAlign = 'left';
  }

  function drawPlayer() {
    var blink = player.inv > 0 && Math.floor(player.inv * 30) % 2 === 0;
    g.save();
    g.translate(player.x, player.y);

    if (player.dashT > 0) {
      g.globalCompositeOperation = 'lighter';
      g.fillStyle = 'rgba(110,200,255,0.28)';
      g.beginPath(); g.arc(0, 0, player.r * 2.6, 0, 6.2832); g.fill();
      g.globalCompositeOperation = 'source-over';
    }

    g.rotate(player.ang);
    g.globalAlpha = blink ? 0.45 : 1;
    g.fillStyle = '#e8f6ff';
    g.strokeStyle = 'rgba(6,12,24,0.8)';
    g.lineWidth = 2;
    g.beginPath();
    g.moveTo(player.r * 1.45, 0);
    g.lineTo(-player.r * 0.95, -player.r);
    g.lineTo(-player.r * 0.4, 0);
    g.lineTo(-player.r * 0.95, player.r);
    g.closePath();
    g.fill(); g.stroke();

    /* the weapon sits in the barrel */
    g.fillStyle = WEAPONS[player.weapon].col;
    g.fillRect(player.r * 0.2, -2.4, player.r * 1.05, 4.8);
    g.restore();
    g.globalAlpha = 1;
  }

  function drawShots() {
    for (var i = 0; i < shots.length; i++) {
      var s = shots[i];
      var l = Math.sqrt(s.vx * s.vx + s.vy * s.vy) || 1;
      g.save();
      g.globalCompositeOperation = 'lighter';
      g.strokeStyle = s.col;
      g.lineWidth = s.r * 1.4;
      g.lineCap = 'round';
      g.beginPath();
      g.moveTo(s.x, s.y);
      g.lineTo(s.x - s.vx / l * (s.pierce ? 46 : 24), s.y - s.vy / l * (s.pierce ? 46 : 24));
      g.stroke();
      g.restore();
    }
  }

  function drawOrbs() {
    for (var i = 0; i < orbs.length; i++) {
      var o = orbs[i];
      g.save();
      g.globalCompositeOperation = 'lighter';
      g.fillStyle = o.col;
      g.globalAlpha = 0.25;
      g.beginPath(); g.arc(o.x, o.y, o.r * 2.4, 0, 6.2832); g.fill();
      g.globalAlpha = 1;
      g.beginPath(); g.arc(o.x, o.y, o.r, 0, 6.2832); g.fill();
      g.restore();
    }
  }

  function drawBeams() {
    for (var i = 0; i < beams.length; i++) {
      var b = beams[i];
      g.save();
      g.globalCompositeOperation = 'lighter';
      g.strokeStyle = b.col;
      g.lineWidth = 3;
      g.globalAlpha = clamp(b.t / 0.12, 0, 1);
      g.beginPath();
      g.moveTo(b.x1, b.y1);
      var segs = 5;
      for (var s = 1; s <= segs; s++) {
        var t = s / segs;
        g.lineTo(b.x1 + (b.x2 - b.x1) * t + rnd(-9, 9), b.y1 + (b.y2 - b.y1) * t + rnd(-9, 9));
      }
      g.stroke();
      g.restore();
    }
  }

  function drawUi() {
    /* player health, bottom left */
    var pad = 18, bw = 210, bh = 12;
    g.fillStyle = 'rgba(4,8,16,0.55)';
    g.fillRect(pad - 6, H - 62, bw + 12, 40);
    g.fillStyle = 'rgba(255,255,255,0.13)';
    g.fillRect(pad, H - 50, bw, bh);
    var hpf = clamp(player.hp / player.max, 0, 1);
    g.fillStyle = hpf > 0.5 ? '#6ef0b8' : hpf > 0.25 ? '#ffd166' : '#ff5a5a';
    g.fillRect(pad, H - 50, bw * hpf, bh);
    g.fillStyle = 'rgba(220,235,255,0.72)';
    g.font = '700 ' + Math.round(11 * uiScale) + 'px -apple-system, system-ui, sans-serif';
    g.textAlign = 'left';
    g.fillText('YOU', pad, H - 56);
    g.fillText(Math.round(player.hp) + '%', pad + bw - 30, H - 56);

    /* dash meter */
    var dReady = player.dashCd <= 0;
    g.fillStyle = 'rgba(255,255,255,0.12)';
    g.fillRect(pad, H - 32, bw, 5);
    g.fillStyle = dReady ? '#67e8ff' : 'rgba(103,232,255,0.35)';
    g.fillRect(pad, H - 32, bw * (1 - clamp(player.dashCd / 1.25, 0, 1)), 5);
    g.fillStyle = dReady ? 'rgba(150,225,255,0.9)' : 'rgba(150,180,210,0.5)';
    g.font = '700 ' + Math.round(10 * uiScale) + 'px -apple-system, system-ui, sans-serif';
    g.fillText(dReady ? 'DASH READY' : 'DASH', pad, H - 38);

    /* weapon, top right so the dash corner stays clear */
    g.textAlign = 'right';
    g.fillStyle = WEAPONS[player.weapon].col;
    g.font = '800 ' + Math.round(15 * uiScale) + 'px -apple-system, system-ui, sans-serif';
    g.fillText(WEAPONS[player.weapon].n, W - pad, 44);
    g.fillStyle = 'rgba(190,205,230,0.55)';
    g.font = '700 ' + Math.round(10 * uiScale) + 'px -apple-system, system-ui, sans-serif';
    g.fillText('WEAPON', W - pad, 28);
    g.textAlign = 'left';

    /* ember health, top centre */
    var ew = 280;
    g.fillStyle = 'rgba(4,8,16,0.55)';
    g.fillRect(W / 2 - ew / 2 - 8, 12, ew + 16, 34);
    g.fillStyle = 'rgba(255,255,255,0.13)';
    g.fillRect(W / 2 - ew / 2, 26, ew, 8);
    var ef = clamp(EMBER.hp / EMBER.max, 0, 1);
    g.fillStyle = ef > 0.4 ? '#ffb347' : '#ff5a5a';
    g.fillRect(W / 2 - ew / 2, 26, ew * ef, 8);
    g.fillStyle = 'rgba(255,220,190,0.8)';
    g.font = '700 ' + Math.round(10 * uiScale) + 'px -apple-system, system-ui, sans-serif';
    g.textAlign = 'center';
    g.fillText('EMBER', W / 2, 21);
    g.textAlign = 'left';

    /* banners */
    if (bannerT > 0) {
      var a2 = clamp(bannerT > 1.4 ? (2.2 - bannerT) / 0.8 : bannerT / 1.4, 0, 1);
      g.save();
      g.globalAlpha = a2;
      g.textAlign = 'center';
      g.fillStyle = '#ffe9c9';
      g.font = '850 ' + Math.round(30 * uiScale) + 'px -apple-system, system-ui, sans-serif';
      g.fillText(banner, W / 2, H * 0.30);
      g.restore();
      g.textAlign = 'left';
    }

    /* ready prompt */
    if (phase === 'ready') {
      g.save();
      g.textAlign = 'center';
      g.fillStyle = 'rgba(255,240,220,0.94)';
      g.font = '850 ' + Math.round(34 * uiScale) + 'px -apple-system, system-ui, sans-serif';
      g.fillText('THE EMBER IS BURNING', W / 2, H * 0.42);
      g.fillStyle = 'rgba(200,220,255,0.8)';
      g.font = '600 ' + Math.round(15 * uiScale) + 'px -apple-system, system-ui, sans-serif';
      g.fillText('WASD to move · mouse to aim · hold to fire · Space to dash', W / 2, H * 0.42 + 32);
      g.fillStyle = 'rgba(255,196,107,0.9)';
      g.font = '800 ' + Math.round(15 * uiScale) + 'px -apple-system, system-ui, sans-serif';
      g.fillText('Click, tap or press Enter to start', W / 2, H * 0.42 + 62);
      g.restore();
      g.textAlign = 'left';
    }

    /* touch sticks */
    if (phase === 'run' && touchUsed) {
      drawStick(touch.move, 'MOVE', W * 0.18, H * 0.74);
      drawStick(touch.aim, 'AIM', W * 0.60, H * 0.74);
      var dbx = W * 0.89, dby = H * 0.82, dr = 36;
      g.fillStyle = player.dashCd <= 0 ? 'rgba(103,232,255,0.22)' : 'rgba(255,255,255,0.07)';
      g.beginPath(); g.arc(dbx, dby, dr, 0, 6.2832); g.fill();
      g.strokeStyle = player.dashCd <= 0 ? 'rgba(103,232,255,0.85)' : 'rgba(255,255,255,0.18)';
      g.lineWidth = 2;
      g.beginPath(); g.arc(dbx, dby, dr, 0, 6.2832); g.stroke();
      g.fillStyle = 'rgba(230,245,255,0.85)';
      g.font = '800 ' + Math.round(12 * uiScale) + 'px -apple-system, system-ui, sans-serif';
      g.textAlign = 'center';
      g.fillText('DASH', dbx, dby + 4);
      g.textAlign = 'left';
    }

    /* crosshair */
    if (!touchUsed && phase === 'run') {
      g.strokeStyle = 'rgba(255,255,255,0.55)';
      g.lineWidth = 1.5;
      g.beginPath(); g.arc(mouse.x, mouse.y, 9, 0, 6.2832); g.stroke();
      g.beginPath();
      g.moveTo(mouse.x - 14, mouse.y); g.lineTo(mouse.x - 5, mouse.y);
      g.moveTo(mouse.x + 5, mouse.y); g.lineTo(mouse.x + 14, mouse.y);
      g.stroke();
    }

    /* hurt vignette */
    if (hurtFlash > 0.01) {
      g.save();
      var vg = g.createRadialGradient(W / 2, H / 2, H * 0.25, W / 2, H / 2, H * 0.8);
      vg.addColorStop(0, 'rgba(255,40,60,0)');
      vg.addColorStop(1, 'rgba(255,30,50,' + (0.55 * hurtFlash) + ')');
      g.fillStyle = vg;
      g.fillRect(0, 0, W, H);
      g.restore();
    }
  }

  function drawStick(st, label, dx, dy) {
    var cx = st.id !== null ? st.ox : dx, cy = st.id !== null ? st.oy : dy;
    g.strokeStyle = 'rgba(255,255,255,0.13)';
    g.lineWidth = 2;
    g.beginPath(); g.arc(cx, cy, 44, 0, 6.2832); g.stroke();
    if (st.id !== null) {
      var jx = clamp(st.x - st.ox, -44, 44), jy = clamp(st.y - st.oy, -44, 44);
      g.fillStyle = 'rgba(160,215,255,0.30)';
      g.beginPath(); g.arc(st.ox + jx, st.oy + jy, 19, 0, 6.2832); g.fill();
    }
    g.fillStyle = 'rgba(255,255,255,0.28)';
    g.font = '700 ' + Math.round(9 * uiScale) + 'px -apple-system, system-ui, sans-serif';
    g.textAlign = 'center';
    g.fillText(label, cx, cy + 60);
    g.textAlign = 'left';
  }

  function draw() {
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.fillStyle = '#04070f';
    g.fillRect(0, 0, W, H);

    g.save();
    g.translate(-cam.x + K.shakeX, -cam.y + K.shakeY);
    if (floorCv) g.drawImage(floorCv, 0, 0);
    drawEmberGlow();
    drawTerrain();
    drawEmber();
    drawEnemies();
    drawShots();
    drawOrbs();
    drawBeams();
    drawPlayer();
    K.draw(g);
    g.restore();

    drawUi();
  }

  function loop(ts) {
    if (!loop.last) loop.last = ts;
    var dt = Math.min(ts - loop.last, 50) / 1000;
    loop.last = ts;
    step(dt);
    draw();
    requestAnimationFrame(loop);
  }

  again.addEventListener('click', function () { reset(); begin(); });
  window.MDN = Object.assign(window.MDN || {}, {
    restart: function () { reset(); begin(); },
    state: function () {
      return {
        score: score, wave: wave, hp: Math.round(player.hp),
        ember: Math.round(EMBER.hp), alive: phase === 'run',
        enemies: enemies.length, weapon: WEAPONS[player.weapon].n, dashCd: Math.round(player.dashCd * 100) / 100
      };
    }
  });
  K.wireSound();
  if (hintEl) {
    hintEl.textContent = 'WASD to move · mouse to aim · hold to fire · Space to dash · ' +
      'on a phone: left thumb moves, right thumb aims and fires, DASH bottom-right';
  }

  reset();
  requestAnimationFrame(loop);
})();
