/* Orbit Hook — a 2026 one-tap space swing game from MD Nexa.
 *
 * Hold to hook the nearest planet and swing around it; let go to fly off in a
 * straight line. Catch the gold rings that hang between the planets and stay
 * clear of the rock belt. One finger, one rule: hold, swing, release.
 */
(function () {
  'use strict';

  var K = window.Kit || { reset: function () {}, update: function () {}, draw: function () {},
    burst: function () {}, spawn: function () {}, pop: function () {}, fx: function () {},
    shake: function () {}, haptic: function () {}, tone: function () {} };

  var cv = document.getElementById('c');
  var x = cv.getContext('2d');
  var W = 1600, H = 900;
  cv.width = W; cv.height = H;

  /* Keep the 16:9 world and letterbox it inside the stage, so the arc is not
     squashed on a tall phone. */
  var view = { s: 1, ox: 0, oy: 0 };
  function resize() {
    var rect = cv.getBoundingClientRect();
    var dpr = Math.min(2, window.devicePixelRatio || 1);
    var w = Math.max(1, Math.round(rect.width * dpr));
    var h = Math.max(1, Math.round(rect.height * dpr));
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
    view.s = Math.min(w / W, h / H);
    view.ox = (w - W * view.s) / 2;
    view.oy = (h - H * view.s) / 2;
  }
  window.addEventListener('resize', resize);
  window.addEventListener('orientationchange', resize);

  var scoreEl = document.getElementById('score');
  var ringsEl = document.getElementById('rings');
  var bestEl = document.getElementById('best');
  var ov = document.getElementById('ov');
  var ovScore = document.getElementById('ovScore');
  var ovTitle = document.getElementById('ovTitle');
  var ovNote = document.getElementById('ovNote');
  var again = document.getElementById('again');
  var KEY = 'mdn:best:orbit-hook';

  var best = 0;
  try { best = parseInt(localStorage.getItem(KEY) || '0', 10) || 0; } catch (e) {}
  if (bestEl) bestEl.textContent = best;

  var planets, rocks, rings, trail, ship, score, got, alive, held, anchor, orbitDir,
      orbitSpeed, time, spawnT, hintT, last, nextPlanetAt, bestChase, grace;

  function reset() {
    planets = []; rocks = []; rings = []; trail = [];
    ship = { x: W * 0.30 + 150, y: H * 0.45 - 60, vx: 180, vy: -220, r: 13 };
    score = 0; got = 0; alive = true; held = false; anchor = null;
    orbitDir = 1; orbitSpeed = 3.1; time = 0; spawnT = 0.5; hintT = 5; nextPlanetAt = 0; bestChase = 0; grace = 0;
    K.reset();
    planets.push(makePlanet(W * 0.30, H * 0.45, 74));
    /* The run opens already swinging on the first planet: nothing moves until the
       player lets go, so the first tap always does what it says it does. */
    var first = planets[0];
    ship.x = first.x + Math.cos(-0.55) * (first.r + 110);
    ship.y = first.y + Math.sin(-0.55) * (first.r + 110);
    anchor = first; held = true; orbitDir = 1; orbitSpeed = 2.5;
    addPlanet(W * 0.62, H * 0.30);
    addPlanet(W * 0.62, H * 0.72);
    syncHud();
    if (ov) ov.classList.add('hide');
  }

  function makePlanet(px, py, r) {
    return {
      x: px, y: py, r: r, h: 120 + Math.random() * 60,
      spin: Math.random() * 6.28,
      rock: Math.random() < 0.32 ? { a: Math.random() * 6.28, s: 1.1 + Math.random() * 0.8, len: 0.7 } : null
    };
  }

  function addPlanet(px, py) {
    var r = 58 + Math.random() * 34;
    planets.push(makePlanet(px, py, r));
    var n = 2 + Math.floor(Math.random() * 2);
    for (var i = 0; i < n; i++) {
      var a = Math.random() * 6.28;
      var d = r + 90 + Math.random() * 160;
      rings.push({ x: px + Math.cos(a) * d, y: py + Math.sin(a) * d, r: 16, got: false, spin: Math.random() * 6.28 });
    }
    if (time > 6 && rocks.length < 2 && Math.random() < 0.4) {
      /* rocks sit outside the swing radius, so a spawn can never kill a run */
      var ra = Math.random() * 6.28, rd = 320 + Math.random() * 220;
      rocks.push({
        x: px + Math.cos(ra) * rd, y: py + Math.sin(ra) * rd,
        vx: (Math.random() - 0.5) * 90, vy: (Math.random() - 0.5) * 90,
        r: 14 + Math.random() * 16, spin: Math.random() * 6.28
      });
    }
  }

  function syncHud() {
    if (scoreEl) scoreEl.textContent = String(score);
    if (ringsEl) ringsEl.textContent = String(got);
    if (bestEl) bestEl.textContent = String(best);
  }

  function nearest() {
    var p = null, bd = 1e9;
    for (var i = 0; i < planets.length; i++) {
      var d = Math.hypot(planets[i].x - ship.x, planets[i].y - ship.y);
      if (d < bd) { bd = d; p = planets[i]; }
    }
    return { planet: p, dist: bd };
  }

  function grab() {
    if (!alive) return;
    var n = nearest();
    /* the hook reaches any planet on the board: a bad release costs you time and
       position, never the run, so the player always has a way back. */
    if (!n.planet) return;
    anchor = n.planet;
    orbitDir = Math.random() < 0.5 ? -1 : 1;
    var ang = Math.atan2(ship.y - anchor.y, ship.x - anchor.x);
    var tang = ship.vx * -Math.sin(ang) + ship.vy * Math.cos(ang);
    orbitDir = tang >= 0 ? 1 : -1;
    orbitSpeed = Math.max(3.0, Math.min(5.6, Math.hypot(ship.vx, ship.vy) / Math.max(1, n.dist) * 1.35));
    held = true;
    K.fx('jump');
    K.haptic(10);
  }

  function release() {
    if (!held || !anchor) { held = false; return; }
    var ang = Math.atan2(ship.y - anchor.y, ship.x - anchor.x);
    var d = Math.hypot(ship.x - anchor.x, ship.y - anchor.y);
    var sp = orbitSpeed * d * 1.06;
    ship.vx = -Math.sin(ang) * sp * orbitDir;
    ship.vy = Math.cos(ang) * sp * orbitDir;
    anchor = null;
    held = false;
    grace = 0.45;
    K.fx('slice');
    K.haptic(8);
  }

  function over() {
    alive = false;
    held = false;
    anchor = null;
    K.fx('lose');
    K.shake(20);
    K.burst(ship.x, ship.y, 36, { color: '#ffb066', speed: 540, life: 0.9, gravity: 5 });
    if (score > best) {
      best = score;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
    }
    if (ovTitle) ovTitle.textContent = 'Adrift';
    if (ovScore) ovScore.textContent = String(score);
    if (ovNote) ovNote.textContent = got === 1 ? 'ring caught' : 'rings caught';
    if (ov) ov.classList.remove('hide');
    syncHud();
  }

  /* input: hold anywhere to hook, release to fly */
  ['pointerdown'].forEach(function (ev) {
    document.addEventListener(ev, function (e) {
      if (e.target.closest && e.target.closest('a,button')) return;
      grab();
    }, { passive: true });
  });
  ['pointerup', 'pointercancel', 'pointerleave'].forEach(function (ev) {
    document.addEventListener(ev, function () { release(); }, { passive: true });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === ' ' || e.key === 'ArrowDown') { e.preventDefault(); grab(); }
    else if ((e.key === 'Enter' || e.key === 'r' || e.key === 'R') && !alive) reset();
  });
  document.addEventListener('keyup', function (e) {
    if (e.key === ' ' || e.key === 'ArrowDown') release();
  });

  function loop(ts) {
    if (!last) last = ts;
    var dt = Math.min(ts - last, 46) / 1000;
    last = ts;
    step(dt);
    draw();
    K.update(dt);
    requestAnimationFrame(loop);
  }

  function step(dt) {
    if (hintT > 0) hintT -= dt;
    if (grace > 0) grace = Math.max(0, grace - dt);
    time += dt;

    if (alive) {
      if (held && anchor) {
        var ang = Math.atan2(ship.y - anchor.y, ship.x - anchor.x);
        var d = Math.hypot(ship.x - anchor.x, ship.y - anchor.y);
        orbitSpeed = Math.min(6.2, orbitSpeed + dt * 0.55);
        ang += orbitDir * orbitSpeed * dt;
        d -= dt * 14;
        d = Math.max(anchor.r + 62, d);
        ship.x = anchor.x + Math.cos(ang) * d;
        ship.y = anchor.y + Math.sin(ang) * d;
        ship.vx = -Math.sin(ang) * orbitSpeed * d * orbitDir;
        ship.vy = Math.cos(ang) * orbitSpeed * d * orbitDir;
      } else {
        var n = nearest();
        if (n.planet) {
          var gx = n.planet.x - ship.x, gy = n.planet.y - ship.y;
          var gm = Math.hypot(gx, gy) || 1;
          var pull = 110000 / (gm * gm);
          ship.vx += gx / gm * pull * dt * 60;
          ship.vy += gy / gm * pull * dt * 60;
        }
        ship.x += ship.vx * dt;
        ship.y += ship.vy * dt;
        var sp = Math.hypot(ship.vx, ship.vy);
        if (sp > 980) { ship.vx = ship.vx / sp * 980; ship.vy = ship.vy / sp * 980; }

        /* the sky has a soft wall: you bounce back instead of losing the run to
           an empty corner, so only a crash can end it. */
        var edge = 46;
        if (ship.x < edge) { ship.x = edge; ship.vx = Math.abs(ship.vx) * 0.72; K.haptic(6); }
        if (ship.x > W - edge) { ship.x = W - edge; ship.vx = -Math.abs(ship.vx) * 0.72; K.haptic(6); }
        if (ship.y < edge) { ship.y = edge; ship.vy = Math.abs(ship.vy) * 0.72; K.haptic(6); }
        if (ship.y > H - edge) { ship.y = H - edge; ship.vy = -Math.abs(ship.vy) * 0.72; K.haptic(6); }

        /* a planet is a wall, not a mine: bounce off it and keep the run */
        for (var i = 0; i < planets.length; i++) {
          var p = planets[i];
          var pdx = ship.x - p.x, pdy = ship.y - p.y;
          var pd = Math.hypot(pdx, pdy) || 1;
          if (pd < p.r + ship.r) {
            var nx = pdx / pd, ny = pdy / pd;
            ship.x = p.x + nx * (p.r + ship.r);
            ship.y = p.y + ny * (p.r + ship.r);
            var dot = ship.vx * nx + ship.vy * ny;
            ship.vx = (ship.vx - 2 * dot * nx) * 0.62;
            ship.vy = (ship.vy - 2 * dot * ny) * 0.62;
            /* never come to rest on a surface: slide along it instead */
            if (Math.hypot(ship.vx, ship.vy) < 220) {
              var tx = -ny, ty = nx;
              var sgn = (ship.vx * tx + ship.vy * ty) >= 0 ? 1 : -1;
              ship.vx = tx * 270 * sgn;
              ship.vy = ty * 270 * sgn;
            }
            K.fx('hit');
            K.haptic(10);
            K.burst(ship.x, ship.y, 8, { color: '#9fd8ff', speed: 220, life: 0.35 });
          }
        }
      }

      /* rocks */
      for (var j = rocks.length - 1; j >= 0; j--) {
        var rk = rocks[j];
        rk.x += rk.vx * dt; rk.y += rk.vy * dt; rk.spin += dt;
        if (rk.x < -80 || rk.x > W + 80 || rk.y < -80 || rk.y > H + 80) { rocks.splice(j, 1); continue; }
        if (time > 2 && grace <= 0 && Math.hypot(rk.x - ship.x, rk.y - ship.y) < rk.r + ship.r) { over(); }
      }

      /* rings */
      for (var k = rings.length - 1; k >= 0; k--) {
        var rg = rings[k];
        rg.spin += dt * 2;
        if (Math.hypot(rg.x - ship.x, rg.y - ship.y) < rg.r + ship.r + 12) {
          rings.splice(k, 1);
          got += 1;
          score += 25 + Math.round(Math.hypot(ship.vx, ship.vy) / 40);
          K.fx('eat');
          K.haptic(10);
          K.pop(rg.x, rg.y - 10, '+' + (25 + Math.round(Math.hypot(ship.vx, ship.vy) / 40)), '#ffd166', 26);
          K.burst(rg.x, rg.y, 12, { color: '#ffd166', speed: 300, life: 0.5 });
          syncHud();
        }
      }

      /* keep the sky populated */
      spawnT -= dt;
      if (spawnT <= 0) {
        spawnT = 1.6;
        var wantRocks = Math.min(9, 2 + Math.floor(time / 14));
        if (rocks.length < wantRocks) {
          var side = Math.floor(Math.random() * 4);
          rocks.push({
            x: side === 0 ? 60 : side === 1 ? W - 60 : 120 + Math.random() * (W - 240),
            y: side === 2 ? 60 : side === 3 ? H - 60 : 120 + Math.random() * (H - 240),
            vx: (Math.random() - 0.5) * 110, vy: (Math.random() - 0.5) * 110,
            r: 14 + Math.random() * 16, spin: Math.random() * 6.28
          });
        }
        var want = 4;
        while (planets.length < want) {
          var tries = 0, px, py;
          do {
            px = 180 + Math.random() * (W - 360);
            py = 140 + Math.random() * (H - 280);
            tries++;
          } while (tries < 40 && planets.some(function (p) { return Math.hypot(p.x - px, p.y - py) < 300; }));
          addPlanet(px, py);
        }
      }
    }

    trail.push({ x: ship.x, y: ship.y, a: 1 });
    if (trail.length > 40) trail.shift();
    for (var t = 0; t < trail.length; t++) trail[t].a -= dt * 1.6;
  }

  function draw() {
    x.save();
    resize();
    x.setTransform(1, 0, 0, 1, 0, 0);
    x.clearRect(0, 0, cv.width, cv.height);
    x.fillStyle = '#04040f';
    x.fillRect(0, 0, cv.width, cv.height);
    x.setTransform(view.s, 0, 0, view.s, view.ox, view.oy);
    var g = x.createRadialGradient(W * 0.4, H * 0.4, 60, W * 0.5, H * 0.5, W * 0.8);
    g.addColorStop(0, '#0b1030');
    g.addColorStop(0.55, '#070a1c');
    g.addColorStop(1, '#04040f');
    x.fillStyle = g;
    x.fillRect(0, 0, W, H);

    for (var i = 0; i < 110; i++) {
      var sx = (i * 137.5) % W, sy = (i * 71.3) % H;
      var tw = 0.2 + 0.6 * Math.abs(Math.sin(i + time * 0.8));
      x.fillStyle = 'rgba(200,220,255,' + tw.toFixed(2) + ')';
      x.fillRect(sx, sy, 2, 2);
    }

    /* trail */
    for (i = 0; i < trail.length; i++) {
      var p = trail[i];
      if (p.a <= 0) continue;
      x.globalAlpha = Math.max(0, p.a) * 0.5;
      x.fillStyle = held ? '#ffd166' : '#38e8ff';
      x.beginPath(); x.arc(p.x, p.y, 3.4 + p.a * 3, 0, 6.2832); x.fill();
    }
    x.globalAlpha = 1;

    /* planets */
    for (i = 0; i < planets.length; i++) {
      var pl = planets[i];
      var pg = x.createRadialGradient(pl.x - pl.r * 0.35, pl.y - pl.r * 0.4, pl.r * 0.15, pl.x, pl.y, pl.r);
      pg.addColorStop(0, 'hsl(' + pl.h + ',72%,62%)');
      pg.addColorStop(1, 'hsl(' + pl.h + ',70%,26%)');
      x.fillStyle = pg;
      x.shadowColor = 'hsl(' + pl.h + ',80%,55%)';
      x.shadowBlur = 34;
      x.beginPath(); x.arc(pl.x, pl.y, pl.r, 0, 6.2832); x.fill();
      x.shadowBlur = 0;
      x.strokeStyle = 'rgba(255,255,255,.18)';
      x.lineWidth = 3;
      x.beginPath(); x.arc(pl.x, pl.y, pl.r + 12, 0, 6.2832); x.stroke();

      if (pl.rock) {
        var a = pl.rock.a + time * pl.rock.s;
        x.strokeStyle = 'rgba(255,255,255,.25)';
        x.lineWidth = 2;
        x.beginPath();
        x.moveTo(pl.x + Math.cos(a) * pl.r, pl.y + Math.sin(a) * pl.r);
        x.lineTo(pl.x + Math.cos(a) * (pl.r + pl.rock.len * 40), pl.y + Math.sin(a) * (pl.r + pl.rock.len * 40));
        x.stroke();
      }
    }

    /* rocks */
    for (i = 0; i < rocks.length; i++) {
      var rk = rocks[i];
      x.save();
      x.translate(rk.x, rk.y);
      x.rotate(rk.spin);
      x.fillStyle = '#5b5270';
      x.strokeStyle = '#8b7fa8';
      x.lineWidth = 2;
      x.beginPath();
      for (var h = 0; h < 7; h++) {
        var an = h / 7 * 6.2832;
        var rr = rk.r * (0.72 + ((h * 37) % 10) / 28);
        x[h ? 'lineTo' : 'moveTo'](Math.cos(an) * rr, Math.sin(an) * rr);
      }
      x.closePath(); x.fill(); x.stroke();
      x.restore();
    }

    /* rings */
    for (i = 0; i < rings.length; i++) {
      var rg = rings[i];
      var pulse = 1 + Math.sin(time * 4 + rg.spin) * 0.08;
      x.save();
      x.translate(rg.x, rg.y);
      x.rotate(rg.spin * 0.4);
      x.scale(pulse, pulse);
      x.strokeStyle = '#ffd166';
      x.lineWidth = 5;
      x.shadowColor = '#ffb703';
      x.shadowBlur = 20;
      x.beginPath(); x.arc(0, 0, rg.r, 0, 6.2832); x.stroke();
      x.restore();
    }

    /* ship */
    if (alive) {
      x.save();
      x.translate(ship.x, ship.y);
      x.rotate(Math.atan2(ship.vy, ship.vx));
      x.shadowColor = held ? '#ffd166' : '#7ff3ff';
      x.shadowBlur = 26;
      x.fillStyle = '#ffffff';
      x.beginPath();
      x.moveTo(16, 0); x.lineTo(-10, 10); x.lineTo(-4, 0); x.lineTo(-10, -10);
      x.closePath(); x.fill();
      x.restore();
    }

    K.draw(x);

    /* soft wall */
    x.strokeStyle = 'rgba(120,150,255,.18)';
    x.lineWidth = 6;
    x.strokeRect(3, 3, W - 6, H - 6);

    /* hook line */
    if (held && anchor) {
      x.strokeStyle = 'rgba(255,209,102,.7)';
      x.lineWidth = 2.5;
      x.setLineDash([10, 12]);
      x.beginPath();
      x.moveTo(anchor.x, anchor.y);
      x.lineTo(ship.x, ship.y);
      x.stroke();
      x.setLineDash([]);
    }

    x.fillStyle = 'rgba(255,255,255,.55)';
    x.font = '600 16px -apple-system,Segoe UI,Roboto,sans-serif';
    x.textAlign = 'center';
    x.fillText(held ? 'Swinging — release to fly' : 'Hold to hook the nearest planet', W / 2, H - 30);

    if (hintT > 0) {
      x.save();
      x.globalAlpha = Math.min(1, hintT);
      x.fillStyle = 'rgba(8,8,24,.72)';
      x.beginPath();
      if (x.roundRect) x.roundRect(W / 2 - 330, H * 0.14, 660, 92, 46); else x.rect(W / 2 - 330, H * 0.14, 660, 92);
      x.fill();
      x.fillStyle = '#eaf6ff';
      x.textAlign = 'center';
      x.font = '700 26px -apple-system,Segoe UI,Roboto,sans-serif';
      x.fillText('Let go to fly, then hold again to hook.', W / 2, H * 0.14 + 40);
      x.font = '500 20px -apple-system,Segoe UI,Roboto,sans-serif';
      x.fillStyle = '#9fd8ff';
      x.fillText('Catch the gold rings. Only a crash ends the run.', W / 2, H * 0.14 + 72);
      x.restore();
    }
    x.restore();
  }

  if (again) again.addEventListener('click', reset);
  window.MDN = {
    restart: reset,
    state: function () {
      return {
        score: score, rings: got, alive: alive, held: held,
        x: Math.round(ship.x), y: Math.round(ship.y),
        planets: planets.length, rocks: rocks.length,
        nearest: (function () { var n = nearest(); return n.planet ? { x: Math.round(n.planet.x), y: Math.round(n.planet.y), r: Math.round(n.planet.r), d: Math.round(n.dist) } : null; })()
      };
    }
  };
  reset();
  requestAnimationFrame(loop);
})();
