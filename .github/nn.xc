tw.ang = Math.atan2(tp.y - tw.y, tp.x - tw.x);
    }
    if (target && tw.cd <= 0) {
      tw.cd = 1 / st.rate;
      tw.shots++;
      var p = posAt(target.d);
      if (b.kind === 'bolt') {
        bolts.push({ x: tw.x, y: tw.y, tx: p.x, ty: p.y, e: target, sp: 780, col: b.col, dmg: st.dmg });
        if (tw.shots % 3 === 0) K.tone(680, 0.05, { type: 'square', vol: 0.12, to: 900 });
      } else if (b.kind === 'chain') {
        var hitList = [], from = { x: tw.x, y: tw.y }, cur = target, mul = 1;
        for (var i = 0; i < b.chain; i++) {
          if (!cur) break;
          var q = posAt(cur.d);
          beams.push({ x1: from.x, y1: from.y, x2: q.x, y2: q.y, life: 0.16, max: 0.16, col: b.col, w: 3 });
          hurt(cur, st.dmg * mul);
          hitList.push(cur);
          from = q; mul *= 0.6;
          cur = nearest(from, hitList, 1.7 * CELL, st.range + 60);
        }
        K.tone(880, 0.07, { type: 'sawtooth', vol: 0.1, to: 520 });
      } else if (b.kind === 'ring') {
        rings.push({ x: tw.x, y: tw.y, r: 10, max: st.range, life: 0.45, col: b.col, dmg: st.dmg, done: false });
        K.tone(420, 0.16, { type: 'sine', vol: 0.16, to: 260 });
      } else if (b.kind === 'beam') {
        var ang = Math.atan2(p.y - tw.y, p.x - tw.x);
        var ex = tw.x + Math.cos(ang) * st.range, ey = tw.y + Math.sin(ang) * st.range;
        beams.push({ x1: tw.x, y1: tw.y, x2: ex, y2: ey, life: 0.22, max: 0.22, col: b.col, w: 5 });
        var done = 0;
        for (var j = 0; j < enemies.length && done < b.pierce; j++) {
          var en = enemies[j];
          if (en.dead) continue;
          if (segClose(tw.x, tw.y, ex, ey, posAt(en.d), 20)) { hurt(en, st.dmg); done++; }
        }
        K.tone(240, 0.14, { type: 'sawtooth', vol: 0.18, to: 120 });
        K.shake(2);
      }
    }
  }

  function segClose(x1, y1, x2, y2, p, lim) {
    var vx = x2 - x1, vy = y2 - y1, t = ((p.x - x1) * vx + (p.y - y1) * vy) / (vx * vx + vy * vy || 1);
    t = Math.max(0, Math.min(1, t));
    return Math.hypot(p.x - (x1 + vx * t), p.y - (y1 + vy * t)) <= lim;
  }

  function nearest(from, skip, radius, limit) {
    var bst = null, bd = radius;
    for (var i = 0; i < enemies.length; i++) {
      var e = enemies[i];
      if (e.dead || skip.indexOf(e) >= 0) continue;
      var p = posAt(e.d);
      var d = Math.hypot(p.x - from.x, p.y - from.y);
      if (d < bd && Math.hypot(p.x - from.x, p.y - from.y) <= limit) { bd = d; bst = e; }
    }
    return bst;
  }

  /* ------------------------------------------------------------ update */
  function update(dt) {
    t += dt;
    K.update(dt);
    var i, j, r;

    for (i = 0; i < beams.length; i++) beams[i].life -= dt;
    for (i = 0; i < rings.length; i++) {
      var rg = rings[i];
      rg.life -= dt;
      rg.r += (rg.max - rg.r) * Math.min(1, dt * 9) + 80 * dt;
      if (!rg.done && rg.r >= rg.max * 0.35) {
        rg.done = true;
        for (j = 0; j < enemies.length; j++) {
          var en = enemies[j];
          if (en.dead) continue;
          if (Math.hypot(posAt(en.d).x - rg.x, posAt(en.d).y - rg.y) <= rg.max) {
            hurt(en, rg.dmg);
            en.slowT = 1.35;
          }
        }
      }
    }
    beams = beams.filter(function (b) { return b.life > 0; });
    rings = rings.filter(function (r) { return r.life > 0; });

    for (i = 0; i < ghosts.length; i++) ghosts[i].life -= dt;
    ghosts = ghosts.filter(function (g) { return g.life > 0; });

    for (i = 0; i < enemies.length; i++) {
      var e = enemies[i];
      if (e.dead) continue;
      if (e.hitT > 0) e.hitT -= dt;
      if (e.slowT > 0) e.slowT -= dt;
      var mul = e.slowT > 0 ? 0.48 : 1;
      e.d += e.mode.sp * mul * dt;
      if (e.d >= LEN) leak(e);
    }

    for (r = 0; r < ROWS; r++) {
      for (var c = 0; c < COLS; c++) {
        var tw = gridTowers[r][c];
        if (tw) towerTick(tw, dt);
      }
    }

    for (i = 0; i < bolts.length; i++) {
      var bo = bolts[i];
      var tx = bo.tx, ty = bo.ty;
      if (bo.e && !bo.e.dead) { var pp = posAt(bo.e.d); tx = pp.x; ty = pp.y; bo.tx = tx; bo.ty = ty; }
      var dx = tx - bo.x, dy = ty - bo.y, dl = Math.hypot(dx, dy);
      if (dl < 12) {
        if (bo.e && !bo.e.dead) hurt(bo.e, bo.dmg);
        bo.done = true;
      } else {
        bo.x += dx / dl * bo.sp * dt;
        bo.y += dy / dl * bo.sp * dt;
      }
    }
    bolts = bolts.filter(function (b) { return !b.done; });

    enemies = enemies.filter(function (e) { return !e.dead; });

    if (phase === 'wave') {
      if (spawnList.length) {
        spawnT -= dt;
        while (spawnT <= 0 && spawnList.length) {
          var s = spawnList.shift();
          spawn(s.type);
          spawnT += s.gap;
        }
      } else if (!enemies.length) {
        credits += 18 + 4 * wave;
        score += 60 * wave;
        K.fx('point');
        K.pop(CORE.x, CORE.y - 46, 'WAVE CLEAR', 