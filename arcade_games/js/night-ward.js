/* Night Ward — 3 AM in an abandoned hospital, four fuses, and something in the dark.
 *
 * A raycast first-person corridor game drawn on one canvas: no textures, no
 * models, no audio files. The ward is generated fresh each run (a maze of
 * corridors and rooms), four fuses are hidden in it, and the lift back up needs
 * all four. The Matron patrols the same grid: she hears you sprint, she sees you
 * in the light, and once she is hunting she does not stop for long. Break her
 * line of sight, keep your nerve, and get back to the lift.
 *
 * Desktop: WASD / arrows to move, mouse (click to lock) or drag to look,
 * Shift to run, E or Space to pick up. Phone: left thumb stick to move, drag
 * the right side to look, RUN to sprint, USE to pick up.
 */
(function () {
  'use strict';

  var K = window.Kit;
  var cv = document.getElementById('c'), g = cv.getContext('2d');
  var W = 800, H = 450;
  cv.width = W; cv.height = H;

  var scoreEl = document.getElementById('score');
  var timeEl = document.getElementById('time');
  var bestEl = document.getElementById('best');
  var ov = document.getElementById('ov'), ovScore = document.getElementById('ovScore');
  var ovTitle = document.getElementById('ovTitle'), ovNote = document.getElementById('ovNote');
  var again = document.getElementById('again');
  var hintEl = document.querySelector('.phint');

  var MW = 25, MH = 25, grid = null;
  var NEED = 4;
  var RAYS = 400, COL = W / RAYS;

  var P, ang, keys = {}, touch, fuses, exitX, exitY, matron, phase, score, best;
  touch = { move: { id: null, ox: 0, oy: 0, x: 0, y: 0 }, look: { id: null, x: 0 }, run: false, use: false };
  var elapsed, stamina, bob, stepAcc, flash, huntGlow, shake, noiseT, heartT;
  var hint = '', hasAll = false, found = 0, deadT = 0;

  best = 0;
  try { best = parseInt(localStorage.getItem('mdn:nightward:best') || '0', 10) || 0; } catch (e) { best = 0; }

  /* ------------------------------------------------------------------ map */
  function idx(mx, my) { return my * MW + mx; }

  function genMap() {
    grid = new Uint8Array(MW * MH);
    for (var i = 0; i < grid.length; i++) grid[i] = 1;
    grid[idx(1, 1)] = 0;
    var stack = [[1, 1]];
    var dirs = [[2, 0], [-2, 0], [0, 2], [0, -2]];
    while (stack.length) {
      var c = stack[stack.length - 1], cx = c[0], cy = c[1], opts = [];
      for (var d = 0; d < 4; d++) {
        var nx = cx + dirs[d][0], ny = cy + dirs[d][1];
        if (nx > 0 && ny > 0 && nx < MW - 1 && ny < MH - 1 && grid[idx(nx, ny)] === 1) {
          opts.push(dirs[d]);
        }
      }
      if (!opts.length) { stack.pop(); continue; }
      var pick = opts[(Math.random() * opts.length) | 0];
      grid[idx(cx + pick[0] / 2, cy + pick[1] / 2)] = 0;
      grid[idx(cx + pick[0], cy + pick[1])] = 0;
      stack.push([cx + pick[0], cy + pick[1]]);
    }
    /* A few loops: a pure maze is a trap, and a hospital has cross corridors. */
    for (var k = 0; k < 30; k++) {
      var gx = 1 + 2 * ((Math.random() * 11) | 0), gy = 1 + 2 * ((Math.random() * 11) | 0);
      if (gx >= MW - 2 || gy >= MH - 2) continue;
      if (Math.random() < 0.5) grid[idx(gx + 1, gy)] = 0;
      else grid[idx(gx, gy + 1)] = 0;
    }
  }

  function openCells() {
    var out = [];
    for (var y = 1; y < MH - 1; y++) for (var x = 1; x < MW - 1; x++) {
      if (!grid[idx(x, y)]) out.push({ x: x, y: y });
    }
    return out;
  }

  function dist(ax, ay, bx, by) { var dx = ax - bx, dy = ay - by; return Math.sqrt(dx * dx + dy * dy); }

  function lineOfSight(ax, ay, bx, by) {
    var dx = bx - ax, dy = by - ay, n = Math.ceil(dist(ax, ay, bx, by) * 8);
    for (var i = 1; i < n; i++) {
      var t = i / n;
      var mx = (ax + dx * t) | 0, my = (ay + dy * t) | 0;
      if (mx < 0 || my < 0 || mx >= MW || my >= MH || grid[idx(mx, my)]) return false;
    }
    return true;
  }

  function bfsNext(sx, sy, tx, ty) {
    sx |= 0; sy |= 0; tx |= 0; ty |= 0;
    if (sx === tx && sy === ty) return null;
    var prev = new Int16Array(MW * MH).fill(-1);
    var seen = new Uint8Array(MW * MH);
    var q = [idx(sx, sy)], head = 0;
    seen[q[0]] = 1;
    var goal = idx(tx, ty);
    while (head < q.length) {
      var cur = q[head++];
      if (cur === goal) break;
      var cx = cur % MW, cy = (cur / MW) | 0;
      var nb = [[cx + 1, cy], [cx - 1, cy], [cx, cy + 1], [cx, cy - 1]];
      for (var i = 0; i < 4; i++) {
        var nx = nb[i][0], ny = nb[i][1];
        if (nx < 0 || ny < 0 || nx >= MW || ny >= MH) continue;
        var ni = idx(nx, ny);
        if (seen[ni] || grid[ni]) continue;
        seen[ni] = 1; prev[ni] = cur; q.push(ni);
      }
    }
    if (!seen[goal]) return null;
    var step = goal;
    while (prev[step] !== idx(sx, sy) && prev[step] !== -1) step = prev[step];
    return { x: (step % MW) + 0.5, y: ((step / MW) | 0) + 0.5 };
  }

  /* -------------------------------------------------------------- the run */
  function reset() {
    genMap();
    var cells = openCells();
    var start = null;
    for (var i = 0; i < 40; i++) {
      var c = cells[(Math.random() * cells.length) | 0];
      if (dist(c.x, c.y, 1, 1) > 6) { start = c; break; }
    }
    start = start || cells[(Math.random() * cells.length) | 0];

    P = { x: start.x + 0.5, y: start.y + 0.5 };
    var openDirs = [[1, 0], [-1, 0], [0, 1], [0, -1]].filter(function (d) {
      var ox = start.x + d[0], oy = start.y + d[1];
      return ox > 0 && oy > 0 && ox < MW - 1 && oy < MH - 1 && !grid[idx(ox, oy)];
    });
    var face = openDirs.length ? openDirs[(Math.random() * openDirs.length) | 0] : [1, 0];
    ang = Math.atan2(face[1], face[0]);

    /* Four fuses, spread out: pick the farthest of a random handful each time. */
    fuses = [];
    var far = cells.filter(function (c) { return dist(c.x, c.y, P.x, P.y) > 4; });
    for (var f = 0; f < NEED; f++) {
      var bestCell = null, bestD = -1;
      for (var t = 0; t < 60; t++) {
        var cc = far[(Math.random() * far.length) | 0];
        var dmin = 99;
        for (var u = 0; u < fuses.length; u++) {
          dmin = Math.min(dmin, dist(cc.x, cc.y, fuses[u].x, fuses[u].y));
        }
        var dp = dist(cc.x, cc.y, P.x, P.y);
        if (dmin > bestD && dp > 6) { bestD = dmin; bestCell = cc; }
      }
      bestCell = bestCell || far[(Math.random() * far.length) | 0];
      fuses.push({ x: bestCell.x + 0.5, y: bestCell.y + 0.5, taken: false, t: Math.random() * 6 });
    }

    /* The lift: far from the start. */
    var lift = far[(Math.random() * far.length) | 0], liftD = -1;
    for (var l = 0; l < 80; l++) {
      var lc = far[(Math.random() * far.length) | 0];
      var dd = dist(lc.x, lc.y, P.x, P.y);
      if (dd > liftD) { liftD = dd; lift = lc; }
    }
    exitX = lift.x + 0.5; exitY = lift.y + 0.5;

    /* The Matron starts as far from the player as the ward allows. */
    var mc = far[(Math.random() * far.length) | 0], md = -1;
    for (var m = 0; m < 80; m++) {
      var mcell = far[(Math.random() * far.length) | 0];
      var md2 = dist(mcell.x, mcell.y, P.x, P.y);
      if (md2 > md) { md = md2; mc = mcell; }
    }
    matron = {
      x: mc.x + 0.5, y: mc.y + 0.5, ang: 0, hunt: 0, path: null, think: 0,
      speed: 0.95, target: { x: mc.x, y: mc.y }, whisper: 0
    };

    score = 0; elapsed = 0; stamina = 4; bob = 0; stepAcc = 0; flash = 1;
    huntGlow = 0; shake = 0; noiseT = 1.2; heartT = 0;
    hint = ''; hasAll = false; found = 0; deadT = 0;
    phase = 'ready';
    if (scoreEl) scoreEl.textContent = '0';
    if (timeEl) timeEl.textContent = '0';
    if (bestEl) bestEl.textContent = String(best);
    if (ov) ov.classList.add('hide');
  }

  function begin() {
    if (phase !== 'ready') return;
    phase = 'run';
    K.tone(70, 1.8, { type: 'sine', to: 40, vol: 0.22 });
    K.noise(0.5, { freq: 300, vol: 0.14 });
  }

  function endRun(escaped) {
    if (phase !== 'run') return;
    phase = 'over';
    var t = Math.floor(elapsed);
    if (escaped) {
      score = found * 500 + 2000 + Math.max(0, 900 - t * 5);
    } else {
      score = found * 500 + Math.max(0, 400 - t * 4);
    }
    if (score > best) {
      best = score;
      try { localStorage.setItem('mdn:nightward:best', String(best)); } catch (e) {}
    }
    if (scoreEl) scoreEl.textContent = String(score);
    if (bestEl) bestEl.textContent = String(best);
    if (ovScore) ovScore.textContent = String(score);
    if (ovTitle) ovTitle.textContent = escaped ? 'The lift doors close' : 'She found you';
    if (ovNote) {
      ovNote.textContent = (escaped ? 'escaped' : 'fuses found') +
        ' · ' + found + '/' + NEED + ' fuses · ' + t + 's';
    }
    if (ov) ov.classList.remove('hide');
    if (escaped) {
      K.tone(420, 0.5, { type: 'triangle', to: 660, vol: 0.25 });
      K.tone(660, 0.9, { type: 'sine', to: 990, vol: 0.16 });
    } else {
      K.tone(220, 0.9, { type: 'sawtooth', to: 40, vol: 0.4 });
      K.noise(1.1, { freq: 260, vol: 0.5, q: 0.4 });
      deadT = 1;
    }
    K.shake(20);
    K.haptic(60);
  }

  /* --------------------------------------------------------------- action */
  function interact() {
    if (phase === 'ready') { begin(); return; }
    if (phase !== 'run') return;
    for (var i = 0; i < fuses.length; i++) {
      var f = fuses[i];
      if (!f.taken && dist(P.x, P.y, f.x, f.y) < 1.05) {
        f.taken = true; found++;
        score = found * 500;
        flash = 1.6;
        K.tone(880, 0.18, { type: 'triangle', vol: 0.3 });
        K.tone(1320, 0.24, { type: 'triangle', vol: 0.16 });
        K.burst(W / 2, H / 2, 16, { color: '#ffd166', speed: 3, life: 0.5, gravity: -2 });
        if (found === NEED) {
          hasAll = true;
          K.tone(520, 0.5, { type: 'sawtooth', to: 780, vol: 0.18 });
        }
        break;
      }
    }
    if (hasAll && dist(P.x, P.y, exitX, exitY) < 1.25) endRun(true);
  }

  /* ----------------------------------------------------------------- input */
  function keyName(e) { return (e.key || '').toLowerCase(); }

  document.addEventListener('keydown', function (e) {
    var k = keyName(e);
    keys[k] = true;
    if (k === ' ' || k === 'arrowup' || k === 'arrowdown' || k === 'arrowleft' || k === 'arrowright') e.preventDefault();
    if (k === 'e' || k === ' ' || k === 'f') interact();
    if (k === 'enter' && phase === 'ready') begin();
    if (k === 'enter' && phase === 'over') { reset(); begin(); }
  });
  document.addEventListener('keyup', function (e) { keys[keyName(e)] = false; });

  function cpos(e) {
    var r = cv.getBoundingClientRect();
    return { x: (e.clientX - r.left) / r.width * W, y: (e.clientY - r.top) / r.height * H };
  }

  function runHeld(p) { return p.x > W * 0.60 && p.x < W * 0.99 && p.y > H * 0.68 && p.y < H * 0.94; }
  function useHeld(p) { return p.x > W * 0.74 && p.x < W * 0.99 && p.y > H * 0.46 && p.y < H * 0.68; }

  cv.addEventListener('pointerdown', function (e) {
    e.preventDefault();
    if (phase === 'ready') { begin(); return; }
    if (phase !== 'run') return;
    var p = cpos(e);
    if (e.pointerType === 'mouse') {
      try { if (cv.requestPointerLock) cv.requestPointerLock(); } catch (err) {}
      return;
    }
    if (useHeld(p)) { touch.use = true; return; }
    if (runHeld(p)) { touch.run = true; return; }
    if (p.x < W * 0.42) {
      touch.move.id = e.pointerId; touch.move.ox = p.x; touch.move.oy = p.y;
      touch.move.x = p.x; touch.move.y = p.y;
    } else {
      touch.look.id = e.pointerId; touch.look.x = p.x;
    }
    try { cv.setPointerCapture(e.pointerId); } catch (err) {}
  });

  cv.addEventListener('pointermove', function (e) {
    if (e.pointerId === touch.move.id) {
      var p = cpos(e); touch.move.x = p.x; touch.move.y = p.y;
    } else if (e.pointerId === touch.look.id) {
      var q = cpos(e);
      ang += (q.x - touch.look.x) * 0.006;
      touch.look.x = q.x;
    }
  });

  function release(e) {
    if (e.pointerId === touch.move.id) touch.move.id = null;
    if (e.pointerId === touch.look.id) touch.look.id = null;
  }
  cv.addEventListener('pointerup', function (e) {
    touch.use = false; touch.run = false; release(e);
  });
  cv.addEventListener('pointercancel', release);

  document.addEventListener('mousemove', function (e) {
    if (document.pointerLockElement === cv) ang += (e.movementX || 0) * 0.0022;
  });

  /* --------------------------------------------------------------- update */
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }

  function canWalk(nx, ny) {
    var r = 0.26;
    if (nx - r < 0 || ny - r < 0 || nx + r >= MW || ny + r >= MH) return false;
    if (grid[idx((nx - r) | 0, (ny - r) | 0)]) return false;
    if (grid[idx((nx + r) | 0, (ny - r) | 0)]) return false;
    if (grid[idx((nx - r) | 0, (ny + r) | 0)]) return false;
    if (grid[idx((nx + r) | 0, (ny + r) | 0)]) return false;
    return true;
  }

  function step(dt) {
    K.update(dt);
    shake = Math.max(0, shake - dt * 22);
    flash = Math.max(1, flash - dt * 0.9);
    if (phase === 'ready') return;
    if (phase === 'over') { deadT = Math.max(0, deadT - dt * 0.2); return; }

    elapsed += dt;
    if (timeEl) timeEl.textContent = String(Math.floor(elapsed));

    /* ---- movement ---- */
    var fwd = 0, side = 0;
    if (keys.w || keys.arrowup) fwd += 1;
    if (keys.s || keys.arrowdown) fwd -= 1;
    if (keys.a || keys.arrowleft) side -= 1;
    if (keys.d || keys.arrowright) side += 1;
    if (touch.move.id !== null) {
      var dx = touch.move.x - touch.move.ox, dy = touch.move.y - touch.move.oy;
      var m = Math.sqrt(dx * dx + dy * dy);
      if (m > 6) {
        fwd += clamp(-dy / 46, -1, 1);
        side += clamp(dx / 46, -1, 1);
      }
    }
    var running = !!(keys.shift || touch.run) && stamina > 0.1 && (fwd !== 0 || side !== 0);
    if (keys.control || keys.alt) running = false;
    var speed = running ? 3.5 : 2.05;
    if (running) stamina = Math.max(0, stamina - dt); else stamina = Math.min(4, stamina + dt * 0.7);

    var len = Math.hypot(fwd, side);
    if (len > 1) { fwd /= len; side /= len; }
    var dirX = Math.cos(ang), dirY = Math.sin(ang);
    var mx = (dirX * fwd - dirY * side) * speed * dt;
    var my = (dirY * fwd + dirX * side) * speed * dt;
    if (mx && canWalk(P.x + mx, P.y)) P.x += mx;
    if (my && canWalk(P.x, P.y + my)) P.y += my;

    var moving = Math.abs(mx) + Math.abs(my);
    if (moving > 0.0004) {
      bob += moving * 3.4;
      stepAcc += moving;
      var stride = running ? 0.62 : 0.95;
      if (stepAcc > stride) {
        stepAcc = 0;
        K.noise(0.09, { freq: running ? 520 : 360, vol: running ? 0.13 : 0.06, q: 0.7 });
        if (running) K.tone(74, 0.1, { type: 'sine', vol: 0.06 });
      }
    }

    /* ---- the Matron ---- */
    var d = dist(P.x, P.y, matron.x, matron.y);
    var sees = d < 8 && lineOfSight(P.x, P.y, matron.x, matron.y);
    var hears = (running && d < 10) || (moving > 0 && d < 4.2) || d < 1.9;
    if (sees || hears) matron.hunt = Math.max(matron.hunt, sees ? 3.2 : 2.4);
    else matron.hunt = Math.max(0, matron.hunt - dt);
    huntGlow += ((matron.hunt > 0 ? 1 : 0) - huntGlow) * Math.min(1, dt * 3);

    matron.think -= dt;
    matron.speed = matron.hunt > 0 ? 1.78 : 0.92;
    if (matron.think <= 0) {
      matron.think = matron.hunt > 0 ? 0.35 : 1.4;
      if (matron.hunt > 0) matron.target = { x: P.x, y: P.y };
      else if (!matron.path || dist(matron.x, matron.y, matron.target.x + 0.5, matron.target.y + 0.5) < 0.6) {
        var cells = openCells();
        var rc = cells[(Math.random() * cells.length) | 0];
        matron.target = { x: rc.x, y: rc.y };
      }
      matron.path = bfsNext(matron.x, matron.y, matron.target.x, matron.target.y);
    }
    if (matron.path) {
      var pdx = matron.path.x - matron.x, pdy = matron.path.y - matron.y;
      var pd = Math.hypot(pdx, pdy);
      if (pd < 0.12) matron.path = null;
      else {
        matron.x += pdx / pd * matron.speed * dt;
        matron.y += pdy / pd * matron.speed * dt;
        matron.ang = Math.atan2(pdy, pdx);
      }
    }
    if (matron.hunt > 0 && matron.whisper <= 0) {
      matron.whisper = 2.6 + Math.random() * 2.4;
      K.noise(0.5, { freq: 900, vol: 0.05 + 0.09 * Math.max(0, 1 - d / 12), q: 1.6 });
    }
    matron.whisper -= dt;

    /* heartbeat: faster the closer she is */
    heartT -= dt;
    if (d < 8 && heartT <= 0) {
      heartT = clamp(d / 8, 0.24, 0.9);
      K.tone(48, 0.14, { type: 'sine', vol: 0.24 * (1 - d / 9) });
      K.tone(40, 0.18, { type: 'sine', vol: 0.16 * (1 - d / 9) });
    }

    /* the ward itself: a low drone now and then */
    noiseT -= dt;
    if (noiseT <= 0) {
      noiseT = 2.2 + Math.random() * 3.4;
      K.tone(46 + Math.random() * 8, 2.6, { type: 'sine', vol: 0.05 });
      if (Math.random() < 0.4) K.noise(0.7, { freq: 220, vol: 0.03, q: 0.6 });
    }

    if (d < 0.62) endRun(false);

    /* interaction hint */
    hint = '';
    for (var i = 0; i < fuses.length; i++) {
      if (!fuses[i].taken && dist(P.x, P.y, fuses[i].x, fuses[i].y) < 1.05) hint = 'E — take the fuse';
    }
    if (hasAll && dist(P.x, P.y, exitX, exitY) < 1.25) hint = 'E — call the lift';
    else if (hasAll) hint = 'All four fuses. Find the lift.';
  }

  /* ---------------------------------------------------------------- render */
  var zBuf = new Float32Array(RAYS);

  function shade(hex, k) {
    var r = Math.min(255, (k * ((hex >> 16) & 255)) | 0);
    var gg = Math.min(255, (k * ((hex >> 8) & 255)) | 0);
    var b = Math.min(255, (k * (hex & 255)) | 0);
    return 'rgb(' + r + ',' + gg + ',' + b + ')';
  }

  function drawScene() {
    var dirX = Math.cos(ang), dirY = Math.sin(ang);
    var planeX = -dirY * 0.74, planeY = dirX * 0.74;
    var flick = 0.82 + Math.sin(performance.now() / 90) * 0.05 + Math.random() * 0.06;
    if (matron.hunt > 0) flick *= 0.86 + Math.random() * 0.2;

    g.fillStyle = '#05060a';
    g.fillRect(0, 0, W, H);

    var cg = g.createLinearGradient(0, 0, 0, H / 2);
    cg.addColorStop(0, '#05060b'); cg.addColorStop(1, '#0b1018');
    g.fillStyle = cg; g.fillRect(0, 0, W, H / 2);
    var fg = g.createLinearGradient(0, H / 2, 0, H);
    fg.addColorStop(0, '#0a0d13'); fg.addColorStop(1, '#040509');
    g.fillStyle = fg; g.fillRect(0, H / 2, W, H / 2);

    var wob = Math.sin(bob) * 3;

    for (var i = 0; i < RAYS; i++) {
      var camX = 2 * (i + 0.5) / RAYS - 1;
      var rdx = dirX + planeX * camX, rdy = dirY + planeY * camX;
      var mapX = P.x | 0, mapY = P.y | 0;
      var ddx = Math.abs(1 / (rdx || 1e-6)), ddy = Math.abs(1 / (rdy || 1e-6));
      var stepX, stepY, sdx, sdy;
      if (rdx < 0) { stepX = -1; sdx = (P.x - mapX) * ddx; } else { stepX = 1; sdx = (mapX + 1 - P.x) * ddx; }
      if (rdy < 0) { stepY = -1; sdy = (P.y - mapY) * ddy; } else { stepY = 1; sdy = (mapY + 1 - P.y) * ddy; }
      var side = 0, hit = 0, guard = 0;
      while (!hit && guard++ < 70) {
        if (sdx < sdy) { sdx += ddx; mapX += stepX; side = 0; }
        else { sdy += ddy; mapY += stepY; side = 1; }
        if (mapX < 0 || mapY < 0 || mapX >= MW || mapY >= MH) { hit = 2; break; }
        if (grid[mapY * MW + mapX]) hit = 1;
      }
      var perp = side === 0 ? sdx - ddx : sdy - ddy;
      if (perp < 0.05) perp = 0.05;
      zBuf[i] = perp;

      var cone = Math.pow(Math.max(0, 1 - Math.abs(camX) * 1.10), 1.7) * 1.05;
      var fog = Math.max(0.10, 1 - perp / 18);
      var lum = Math.min(1, (0.11 + cone * 1.02 * flick) * fog * (side ? 0.74 : 1));
      var cellx = mapX - stepX, celly = mapY - stepY;

      var wallX = side === 0 ? P.y + perp * rdy : P.x + perp * rdx;
      wallX -= Math.floor(wallX);
      if (wallX < 0.035 || wallX > 0.965) lum *= 0.62;

      var base = ((cellx * 7 + celly * 13) % 5);
      var wallCol = [0x7d8b95, 0x76848d, 0x84929b, 0x6d7a83, 0x8a97a0][base];
      var h = H / perp, top = (H - h) / 2 + wob;
      var px = i * COL;
      g.fillStyle = shade(wallCol, lum);
      g.fillRect(px, top, COL + 0.6, h);
      g.fillStyle = shade(0x2b3a35, lum * 0.95);
      g.fillRect(px, top + h * 0.72, COL + 0.6, h * 0.28);
      g.fillStyle = shade(0x141a20, lum);
      g.fillRect(px, top + h * 0.985, COL + 0.6, h * 0.06);
      g.fillStyle = shade(0x2a343a, lum * 1.05);
      g.fillRect(px, top + h * 0.44, COL + 0.6, Math.max(1, h * 0.012));

      if (((cellx * 31 + celly * 17) % 11) === 0 && h > 30) {
        g.fillStyle = shade(0x3a2c22, lum * 0.9);
        g.fillRect(px, top + h * 0.12, COL + 0.6, h * 0.76);
      }
    }

    /* ---- sprites (far first) ---- */
    var sprites = [];
    for (var f = 0; f < fuses.length; f++) if (!fuses[f].taken) sprites.push({ k: 'fuse', o: fuses[f], d: dist(P.x, P.y, fuses[f].x, fuses[f].y) });
    sprites.push({ k: 'lift', o: { x: exitX, y: exitY }, d: dist(P.x, P.y, exitX, exitY) });
    sprites.push({ k: 'matron', o: matron, d: dist(P.x, P.y, matron.x, matron.y) });
    sprites.sort(function (a, b) { return b.d - a.d; });

    var invDet = 1 / (planeX * dirY - dirX * planeY);
    for (var s = 0; s < sprites.length; s++) {
      var sp = sprites[s].o;
      var sx = sp.x - P.x, sy = sp.y - P.y;
      var tx = invDet * (dirY * sx - dirX * sy);
      var ty = invDet * (-planeY * sx + planeX * sy);
      if (ty < 0.18) continue;
      var scr = (W / 2) * (1 + tx / ty);
      var size = H / ty;
      var light = Math.min(1, 2.4 / Math.max(ty, 0.4));
      if (sprites[s].k === 'fuse') drawFuse(scr, size, ty, light, sprites[s].o);
      else if (sprites[s].k === 'lift') drawLift(scr, size, ty, light);
      else drawMatron(scr, size, ty, light);
    }

    var lg = g.createRadialGradient(W / 2, H / 2, H * 0.10, W / 2, H / 2, H * 0.98);
    lg.addColorStop(0, 'rgba(255,244,214,' + (0.05 * flash) + ')');
    lg.addColorStop(0.38, 'rgba(255,240,200,0.02)');
    lg.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = lg; g.fillRect(0, 0, W, H);

    var vg = g.createRadialGradient(W / 2, H / 2, H * 0.26, W / 2, H / 2, H * 0.95);
    vg.addColorStop(0, 'rgba(0,0,0,0)');
    vg.addColorStop(1, 'rgba(0,0,0,' + (0.72 + huntGlow * 0.12) + ')');
    g.fillStyle = vg; g.fillRect(0, 0, W, H);

    if (huntGlow > 0.05) {
      g.fillStyle = 'rgba(120,10,20,' + (0.06 * huntGlow * (0.6 + 0.4 * Math.sin(performance.now() / 260))) + ')';
      g.fillRect(0, 0, W, H);
    }

    g.fillStyle = 'rgba(0,0,0,0.16)';
    for (var q = 0; q < H; q += 3) g.fillRect(0, q, W, 1);
    g.fillStyle = 'rgba(255,255,255,0.06)';
    for (var n = 0; n < 40; n++) g.fillRect(Math.random() * W, Math.random() * H, 1.4, 1.4);
  }

  function drawFuse(scr, size, ty, light, f) {
    var hgt = size * 0.30, wdt = size * 0.16;
    var bottom = H / 2 + size * 0.5;
    var cy = bottom - size * 0.34;
    var bobY = Math.sin(performance.now() / 500 + f.t) * size * 0.02;
    var a = Math.min(1, light * 1.4) * 0.9;
    g.save();
    var lg = g.createRadialGradient(scr, cy + bobY, 0, scr, cy + bobY, size * 0.42);
    lg.addColorStop(0, 'rgba(255,214,120,' + (0.65 * a) + ')');
    lg.addColorStop(1, 'rgba(255,180,60,0)');
    g.fillStyle = lg;
    g.beginPath(); g.arc(scr, cy + bobY, size * 0.42, 0, 6.2832); g.fill();
    g.fillStyle = 'rgba(255,236,180,' + a + ')';
    g.fillRect(scr - wdt / 2, cy - hgt / 2 + bobY, wdt, hgt);
    g.fillStyle = 'rgba(255,190,90,' + a + ')';
    g.fillRect(scr - wdt * 0.8, cy - hgt * 0.62 + bobY, wdt * 1.6, hgt * 0.16);
    g.restore();
  }

  function drawLift(scr, size, ty, light) {
    var wdt = size * 0.52, hgt = size * 0.92;
    var bottom = H / 2 + size * 0.5;
    var a = Math.min(1, light * 1.3);
    g.fillStyle = 'rgba(70,84,92,' + (0.42 * a) + ')';
    g.fillRect(scr - wdt / 2, bottom - hgt, wdt, hgt);
    g.fillStyle = 'rgba(8,11,14,' + (0.9 * a) + ')';
    g.fillRect(scr - wdt * 0.34, bottom - hgt * 0.86, wdt * 0.68, hgt * 0.74);
    g.fillStyle = 'rgba(90,110,120,' + (0.20 * a) + ')';
    g.fillRect(scr - wdt * 0.03, bottom - hgt * 0.74, wdt * 0.06, hgt * 0.6);
    g.fillStyle = 'rgba(255,70,80,' + ((0.35 + 0.45 * Math.sin(performance.now() / 400)) * a) + ')';
    g.beginPath(); g.arc(scr, bottom - hgt * 0.94, Math.max(2, wdt * 0.08), 0, 6.2832); g.fill();
  }

  function drawMatron(scr, size, ty, light) {
    var bodyW = size * 0.30, bodyH = size * 0.96;
    var bottom = H / 2 + size * 0.5;
    var top = bottom - bodyH;
    var a = Math.min(1, light * (matron.hunt > 0 ? 1.6 : 1.15));
    if (a < 0.04) return;
    var blocked = true;
    for (var c = 0; c < RAYS; c++) {
      var px = c * COL + COL / 2;
      if (Math.abs(px - scr) > bodyW * 0.55) continue;
      if (zBuf[c] >= ty) { blocked = false; break; }
    }
    if (blocked) return;
    g.fillStyle = 'rgba(228,226,232,' + (0.88 * a) + ')';
    g.fillRect(scr - bodyW / 2, top, bodyW, bodyH);
    g.beginPath(); g.ellipse(scr, top - size * 0.06, bodyW * 0.42, size * 0.10, 0, 0, 6.2832); g.fill();
    g.fillStyle = 'rgba(16,10,14,' + (0.9 * a) + ')';
    g.beginPath(); g.ellipse(scr, top - size * 0.05, bodyW * 0.22, size * 0.075, 0, 0, 6.2832); g.fill();
    g.fillStyle = matron.hunt > 0 ? 'rgba(255,60,70,' + a + ')' : 'rgba(160,30,40,' + (0.5 * a) + ')';
    g.fillRect(scr - bodyW * 0.26, top - size * 0.075, bodyW * 0.12, bodyW * 0.05);
    g.fillRect(scr + bodyW * 0.14, top - size * 0.075, bodyW * 0.12, bodyW * 0.05);
  }

  var hasTouch = (window.matchMedia && window.matchMedia('(pointer: coarse)').matches) || 'ontouchstart' in window;

  function drawUi() {
    g.save();
    g.font = '26px ui-monospace, SFMono-Regular, Menlo, monospace';
    g.fillStyle = 'rgba(206,214,226,0.72)';
    g.fillText('FUSES ' + found + '/' + NEED, 16, 26);
    if (hasAll) {
      g.fillStyle = 'rgba(255,214,120,0.9)';
      g.fillText('LIFT', 16, 44);
    }
    g.fillStyle = 'rgba(255,255,255,0.10)';
    g.fillRect(16, H - 26, 118, 5);
    g.fillStyle = stamina > 0.5 ? 'rgba(120,220,190,0.85)' : 'rgba(255,120,120,0.9)';
    g.fillRect(16, H - 26, 118 * (stamina / 4), 5);

    if (!hasAll) {
      var near = null, nd = 99;
      for (var i = 0; i < fuses.length; i++) {
        if (fuses[i].taken) continue;
        var d = dist(P.x, P.y, fuses[i].x, fuses[i].y);
        if (d < nd) { nd = d; near = fuses[i]; }
      }
      if (near && nd < 10) {
        var a2 = Math.atan2(near.y - P.y, near.x - P.x) - ang;
        var alpha = 0.12 + 0.20 * (1 - nd / 10);
        g.save();
        g.translate(W / 2, H - 34);
        g.rotate(a2 + Math.PI / 2);
        g.fillStyle = 'rgba(255,200,110,' + alpha + ')';
        g.beginPath(); g.moveTo(0, -12); g.lineTo(9, 6); g.lineTo(-9, 6); g.closePath(); g.fill();
        g.restore();
      }
    }

    if (hint) {
      g.font = '24px -apple-system, system-ui, sans-serif';
      g.textAlign = 'center';
      g.fillStyle = 'rgba(255,240,210,0.92)';
      g.fillText(hint, W / 2, H - 46);
      g.textAlign = 'left';
    }

    if (phase === 'ready') {
      g.fillStyle = 'rgba(3,4,8,0.78)';
      g.fillRect(0, 0, W, H);
      g.textAlign = 'center';
      g.font = '700 44px -apple-system, system-ui, sans-serif';
      g.fillStyle = '#f1eee8';
      g.fillText('NIGHT WARD', W / 2, H / 2 - 40);
      g.font = '15px -apple-system, system-ui, sans-serif';
      g.fillStyle = 'rgba(220,215,206,0.72)';
      g.fillText('3:04 AM. The lift is dead and the fuses are somewhere in the dark.', W / 2, H / 2 - 6);
      g.fillText('Find four. Do not let the Matron hear you run.', W / 2, H / 2 + 20);
      g.font = '600 14px -apple-system, system-ui, sans-serif';
      g.fillStyle = 'rgba(255,214,120,' + (0.6 + 0.4 * Math.sin(performance.now() / 380)) + ')';
      g.fillText('TAP OR PRESS ANY KEY TO ENTER', W / 2, H / 2 + 78);
      g.textAlign = 'left';
    }

    if (phase === 'over' && !deadT) {
      g.fillStyle = 'rgba(20,2,6,0.28)';
      g.fillRect(0, 0, W, H);
    }

    if (phase === 'run' && hasTouch) {
      if (touch.move.id !== null) {
        g.strokeStyle = 'rgba(255,255,255,0.14)';
        g.lineWidth = 2;
        g.beginPath(); g.arc(touch.move.ox, touch.move.oy, 38, 0, 6.2832); g.stroke();
        var jx = clamp(touch.move.x - touch.move.ox, -38, 38);
        var jy = clamp(touch.move.y - touch.move.oy, -38, 38);
        g.fillStyle = 'rgba(255,255,255,0.18)';
        g.beginPath(); g.arc(touch.move.ox + jx, touch.move.oy + jy, 16, 0, 6.2832); g.fill();
      } else {
        g.strokeStyle = 'rgba(255,255,255,0.07)';
        g.beginPath(); g.arc(92, H - 74, 34, 0, 6.2832); g.stroke();
      }
      g.fillStyle = touch.run ? 'rgba(255,214,120,0.24)' : 'rgba(255,255,255,0.07)';
      roundRect(W * 0.74, H * 0.70, W * 0.22, H * 0.20, 14); g.fill();
      g.fillStyle = 'rgba(255,255,255,0.55)';
      g.font = '600 20px -apple-system, system-ui, sans-serif';
      g.textAlign = 'center';
      g.fillText('RUN', W * 0.85, H * 0.815);
      g.fillStyle = touch.use ? 'rgba(255,214,120,0.28)' : 'rgba(255,255,255,0.07)';
      roundRect(W * 0.78, H * 0.50, W * 0.18, H * 0.16, 14); g.fill();
      g.fillStyle = 'rgba(255,255,255,0.55)';
      g.fillText('USE', W * 0.87, H * 0.585);
      g.textAlign = 'left';
    }
    g.restore();
  }

  function roundRect(x0, y0, w, h, r) {
    g.beginPath();
    g.moveTo(x0 + r, y0);
    g.arcTo(x0 + w, y0, x0 + w, y0 + h, r);
    g.arcTo(x0 + w, y0 + h, x0, y0 + h, r);
    g.arcTo(x0, y0 + h, x0, y0, r);
    g.arcTo(x0, y0, x0 + w, y0, r);
    g.closePath();
  }

  function loop(ts) {
    if (!loop.last) loop.last = ts;
    var dt = Math.min(ts - loop.last, 50) / 1000;
    loop.last = ts;
    step(dt);
    drawScene();
    drawUi();
    K.draw(g);
    requestAnimationFrame(loop);
  }

  again.addEventListener('click', function () { reset(); });
  window.MDN = {
    restart: function () { reset(); begin(); },
    state: function () {
      return { score: score, fuses: found, alive: phase !== 'over', time: Math.floor(elapsed) };
    }
  };
  K.wireSound();
  if (hintEl) hintEl.textContent = 'WASD to move · mouse or drag to look · Shift to run · E to pick up · on a phone: left stick, drag the right side, RUN and USE';

  reset();
  requestAnimationFrame(loop);
})();
