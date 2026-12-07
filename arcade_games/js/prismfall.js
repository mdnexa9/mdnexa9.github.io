/* Prismfall — a match-3 game about cutting light.
 *
 * Swap two neighbouring gems, line up three or more of a colour and they
 * shatter, the board falls, and the whole thing can chain. Four in a line
 * leaves a burst gem that clears a ring; five leaves a prism that takes every
 * gem of one colour. Six levels, a move limit and a target score on each.
 *
 * Everything is drawn per frame and every sound is synthesised with WebAudio:
 * no images, no audio files, no third-party code.
 *
 * Computer: click two neighbouring gems, or arrow keys and Space.
 * Phone: tap a gem, then tap the one next to it, or drag it.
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

  var KEY = 'mdn:best:prismfall', best = 0;
  try { best = parseInt(localStorage.getItem(KEY) || '0', 10) || 0; } catch (e) {}
  K.wireSound();

  var FONT = '"Sora","Segoe UI",system-ui,sans-serif';
  var SERIF = 'Georgia,"Iowan Old Style","Times New Roman",serif';

  var N = 8, X0 = 40, Y0 = 230, C = 80, R = 30;

  var GEMS = [
    { c: '#ff5b7f', c2: '#b81f4a', sh: 'circle' },
    { c: '#ffb347', c2: '#c27518', sh: 'diamond' },
    { c: '#b6f24a', c2: '#6f9b18', sh: 'hex' },
    { c: '#45e0e8', c2: '#16808f', sh: 'drop' },
    { c: '#a98bff', c2: '#5b3fbf', sh: 'star' },
    { c: '#6f8cff', c2: '#2c46b8', sh: 'square' }
  ];

  var LEVELS = [
    { name: 'Glass Garden', target: 2800, moves: 20, colors: 5 },
    { name: 'Amber Hall', target: 3600, moves: 21, colors: 5 },
    { name: 'Cold Prism', target: 4400, moves: 22, colors: 6 },
    { name: 'The Deep Cut', target: 5200, moves: 23, colors: 6 },
    { name: 'Shatterpoint', target: 6200, moves: 24, colors: 6 },
    { name: 'The Last Facet', target: 7400, moves: 26, colors: 6 }
  ];

  var grid = [], idc = 1, level = 0, movesLeft = 0, levelScore = 0, total = 0, runId = 0;
  var screen = 'menu';        // menu | play | done
  var busy = false, won = false;
  var sel = null, cursor = { x: 3, y: 3 };
  var hintTimer = 0, hint = null;
  var resetTimer = 0;
  var fx = [];                 // visual clears {x,y,c,sp,age,life}
  var falls = [];              // {x,y,dy,age,life,c,sp}
  var pops = [];               // floaters
  var banner = { text: '', age: 0, life: 0, color: '#fff' };
  var shakeT = 0, t = 0;

  function rnd(n) { return Math.floor(Math.random() * n); }
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function px(x) { return X0 + x * C; }
  function py(y) { return Y0 + y * C; }
  function inside(x, y) { return x >= 0 && y >= 0 && x < N && y < N; }
  function cell(x, y) { return inside(x, y) ? grid[y][x] : null; }
  function colors() { return LEVELS[level].colors; }

  function mk(c, sp) { return { c: c == null ? rnd(colors()) : c, sp: sp || 0, id: idc++ }; }

  /* ------------------------------------------------------------------ board */
  function fill() {
    grid = [];
    for (var y = 0; y < N; y++) {
      grid.push([]);
      for (var x = 0; x < N; x++) grid[y].push(mk());
    }
    // remove any starting matches by re-rolling
    var guard = 0;
    while (findRuns().length && guard++ < 200) {
      var runs = findRuns();
      for (var i = 0; i < runs.length; i++) {
        var r = runs[i];
        for (var k = 0; k < r.n; k++) {
          var cx = r.dir === 'h' ? r.x + k : r.x;
          var cy = r.dir === 'h' ? r.y : r.y + k;
          grid[cy][cx] = mk();
        }
      }
    }
    if (!hasMove()) shuffleBoard(true);
  }

  function findRuns() {
    var runs = [], x, y, c, e;
    for (y = 0; y < N; y++) {
      x = 0;
      while (x < N) {
        c = grid[y][x] ? grid[y][x].c : null;
        if (c == null) { x++; continue; }
        e = x + 1;
        while (e < N && grid[y][e] && grid[y][e].c === c) e++;
        if (e - x >= 3) runs.push({ dir: 'h', x: x, y: y, n: e - x, c: c });
        x = e;
      }
    }
    for (x = 0; x < N; x++) {
      y = 0;
      while (y < N) {
        c = grid[y][x] ? grid[y][x].c : null;
        if (c == null) { y++; continue; }
        e = y + 1;
        while (e < N && grid[e][x] && grid[e][x].c === c) e++;
        if (e - y >= 3) runs.push({ dir: 'v', x: x, y: y, n: e - y, c: c });
        y = e;
      }
    }
    return runs;
  }

  function runCells(r) {
    var out = [];
    for (var k = 0; k < r.n; k++) {
      out.push({ x: r.dir === 'h' ? r.x + k : r.x, y: r.dir === 'h' ? r.y : r.y + k });
    }
    return out;
  }

  function swapCells(a, b) {
    var tmp = grid[a.y][a.x];
    grid[a.y][a.x] = grid[b.y][b.x];
    grid[b.y][b.x] = tmp;
  }

  function adjacent(a, b) {
    return Math.abs(a.x - b.x) + Math.abs(a.y - b.y) === 1;
  }

  function hasMove() {
    if (!grid.length) return null;
    for (var y = 0; y < N; y++) {
      for (var x = 0; x < N; x++) {
        var two = [{ x: x + 1, y: y }, { x: x, y: y + 1 }];
        for (var k = 0; k < 2; k++) {
          var b = two[k];
          if (!inside(b.x, b.y)) continue;
          swapCells({ x: x, y: y }, b);
          var ok = findRuns().length > 0;
          swapCells({ x: x, y: y }, b);
          if (ok) return { a: { x: x, y: y }, b: b };
        }
      }
    }
    return null;
  }

  function shuffleBoard(silent) {
    var guard = 0;
    do {
      var all = [];
      for (var y = 0; y < N; y++) for (var x = 0; x < N; x++) all.push(grid[y][x]);
      for (var i = all.length - 1; i > 0; i--) {
        var j = rnd(i + 1), tmp = all[i]; all[i] = all[j]; all[j] = tmp;
      }
      var n = 0;
      for (y = 0; y < N; y++) for (x = 0; x < N; x++) grid[y][x] = all[n++];
      guard++;
    } while ((findRuns().length || !hasMove()) && guard < 60);
    if (!silent) {
      banner = { text: 'no moves — the board reshuffles', age: 0, life: 1.6, color: '#a9c7ff' };
      K.tone(300, 0.2, { type: 'triangle', to: 620, vol: 0.2 });
    }
  }

  /* --------------------------------------------------------------- resolving */
  function specialCells(x, y, sp, guard) {
    var out = [];
    if (sp === 'burst') {
      for (var dy = -1; dy <= 1; dy++) {
        for (var dx = -1; dx <= 1; dx++) {
          if (inside(x + dx, y + dy)) out.push({ x: x + dx, y: y + dy });
        }
      }
    } else if (sp === 'prism') {
      var col = grid[y][x] ? grid[y][x].c : -1;
      for (var yy = 0; yy < N; yy++) {
        for (var xx = 0; xx < N; xx++) {
          if (grid[yy][xx] && grid[yy][xx].c === col) out.push({ x: xx, y: yy });
        }
      }
    }
    return out;
  }

  function clearCells(anchors) {
    // anchors: map "x,y" -> gem that is being created (kept on the board)
    var dead = {}, queue = [], steps = { cells: [], made: [] }, chains = 0;

    function mark(x, y) {
      var key = x + ',' + y;
      if (dead[key] || anchors[key]) return;
      var gem = grid[y][x];
      if (!gem) return;
      dead[key] = true;
      queue.push({ x: x, y: y, gem: gem, sp: gem.sp });
    }

    var runs = findRuns();
    for (var i = 0; i < runs.length; i++) {
      var cells = runCells(runs[i]);
      for (var k = 0; k < cells.length; k++) mark(cells[k].x, cells[k].y);
    }
    // activate any specials caught in the blast
    while (queue.length) {
      var q = queue.shift();
      steps.cells.push(q);
      if (q.sp) {
        var extra = specialCells(q.x, q.y, q.sp);
        for (var e = 0; e < extra.length; e++) mark(extra[e].x, extra[e].y);
        if (q.sp === 'prism') steps.prism = true;
      }
    }
    return steps;
  }

  function anchorsFor(runs, swapPt) {
    var anchors = {}, made = [];
    for (var i = 0; i < runs.length; i++) {
      var r = runs[i], n = r.n;
      if (n < 4) continue;
      var cells = runCells(r), pick = cells[Math.floor(cells.length / 2)];
      if (swapPt) {
        for (var k = 0; k < cells.length; k++) {
          if (cells[k].x === swapPt.x && cells[k].y === swapPt.y) pick = cells[k];
        }
      }
      anchors[pick.x + ',' + pick.y] = 1;
      made.push({ x: pick.x, y: pick.y, sp: n >= 5 ? 'prism' : 'burst' });
      break; // one special per resolve step keeps the board readable
    }
    return { anchors: anchors, made: made };
  }

  function gravity() {
    var moved = [];
    for (var x = 0; x < N; x++) {
      var write = N - 1;
      for (var y = N - 1; y >= 0; y--) {
        if (grid[y][x]) {
          if (write !== y) {
            grid[write][x] = grid[y][x];
            grid[y][x] = null;
            moved.push({ x: x, y: write, dy: write - y });
          }
          write--;
        }
      }
      var above = 0;
      for (var yy = write; yy >= 0; yy--) {
        var gem = mk();
        grid[yy][x] = gem;
        above++;
        moved.push({ x: x, y: yy, dy: -(yy + 1) - above * 0.15 });
      }
    }
    return moved;
  }

  function resolve(swapPt) {
    // Pure logic: clear, gravity and refill until the board is quiet.
    var chain = 0, gained = 0, events = [];
    var runs = findRuns();
    while (runs.length && chain < 12) {
      chain++;
      var anc = anchorsFor(runs, chain === 1 ? swapPt : null);
      var step = clearCells(anc.anchors);
      for (var c = 0; c < step.cells.length; c++) {
        var q = step.cells[c];
        if (grid[q.y][q.x] === q.gem) grid[q.y][q.x] = null;
      }
      var mult = 1 + (chain - 1) * 0.4;
      var gain = Math.round(step.cells.length * 30 * mult);
      gained += gain;
      // upgrade the anchors into specials
      for (var m = 0; m < anc.made.length; m++) {
        var a = anc.made[m];
        if (grid[a.y] && grid[a.y][a.x]) grid[a.y][a.x].sp = a.sp;
      }
      var mv = gravity();
      events.push({ cells: step.cells, made: anc.made, falls: mv, gain: gain, chain: chain });
      runs = findRuns();
    }
    return { chain: chain, gained: gained, events: events };
  }

  function levelTarget() { return LEVELS[level].target; }

  function trySwap(a, b) {
    if (screen !== 'play' || busy || !adjacent(a, b)) return { ok: false, reason: 'nope' };
    var ga = grid[a.y][a.x], gb = grid[b.y][b.x];
    if (!ga || !gb) return { ok: false };
    swapCells(a, b);
    var runs = findRuns();
    if (!runs.length) {
      swapCells(a, b);
      K.fx('lose');
      shakeT = 4;
      return { ok: false, reason: 'no match' };
    }
    busy = true;
    movesLeft--;
    K.fx('place');
    var res = resolve(b);
    levelScore += res.gained;
    total += res.gained;
    animateEvents(res.events);
    if (res.chain > 1) {
      banner = { text: 'cascade x' + res.chain + '  +' + res.gained, age: 0, life: 1.2, color: '#c9f6ff' };
    }
    hint = null; hintTimer = 0;
    sel = null;
    checkLevel();
    tickHud();
    return { ok: true, chain: res.chain, gained: res.gained, events: res.events.length };
  }

  function animateEvents(events) {
    var delay = 0, myRun = runId;
    for (var i = 0; i < events.length; i++) {
      (function (ev, d) {
        setTimeout(function () {
          if (myRun !== runId) return;
          for (var k = 0; k < ev.cells.length; k++) {
            var q = ev.cells[k];
            fx.push({ x: q.x, y: q.y, c: q.gem.c, sp: q.sp, age: 0, life: 0.5 });
            K.burst(px(q.x) + C / 2, py(q.y) + C / 2, 3, { color: GEMS[q.gem.c].c, speed: 4, life: 0.5, gravity: 8, size: 2.6 });
          }
          for (var m = 0; m < ev.falls.length; m++) {
            var f = ev.falls[m];
            var gem = grid[f.y] && grid[f.y][f.x];
            falls.push({ x: f.x, y: f.y, dy: f.dy, age: 0, life: 0.26, c: gem ? gem.c : 0, sp: gem ? gem.sp : 0 });
          }
          if (ev.gain) {
            var mid = ev.cells[Math.floor(ev.cells.length / 2)] || { x: 3, y: 3 };
            pops.push({ x: px(mid.x) + C / 2, y: py(mid.y) + C / 2, text: '+' + ev.gain,
                        color: ev.chain > 1 ? '#ffe08a' : '#dff6ff', age: 0, life: 0.9, size: 26 + Math.min(16, ev.chain * 3) });
          }
          K.tone(420 + Math.min(6, ev.chain) * 90, 0.12, { type: 'triangle', vol: 0.22 });
          if (ev.made.length) K.fx('perfect');
          if (d > 700) shakeT = 3;
        }, d);
      })(events[i], delay);
      delay += 190;
    }
    setTimeout(function () {
      if (myRun !== runId) return;
      busy = false;
      if (!hasMove()) {
        shuffleBoard(false);
        banner = { text: 'no moves — the board reshuffles', age: 0, life: 1.6, color: '#a9c7ff' };
      }
      checkLevel();
    }, delay + 120);
  }

  function checkLevel() {
    if (screen !== 'play') return;
    if (levelScore >= levelTarget()) {
      if (level >= LEVELS.length - 1) { finish(true); return; }
      K.fx('point');
      banner = { text: 'facet cut — next level', age: 0, life: 1.8, color: '#ffe08a' };
      level++;
      levelScore = 0;
      total += 150;
      movesLeft = LEVELS[level].moves;
      runId++;
      fx = []; falls = [];
      fill();
      busy = false;
      tickHud();
      return;
    }
    if (movesLeft <= 0) finish(false);
  }

  function finish(wonRun) {
    screen = 'done';
    won = wonRun;
    total = Math.round(total + (wonRun ? 400 : 0));
    if (total > best) {
      best = total;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
    }
    if (ov) {
      ovTitle.textContent = wonRun ? 'Every facet cut' : 'The prism cracks';
      ovScore.textContent = String(total);
      ovNote.textContent = wonRun ? 'all six levels' : 'level ' + (level + 1) + ' of 6';
      ov.classList.remove('hide');
    }
    tickHud();
  }

  function tickHud() {
    if (scoreEl) scoreEl.textContent = String(total);
    if (levelEl) levelEl.textContent = (level + 1) + '/6';
    if (bestEl) bestEl.textContent = String(best);
  }

  function startRun() {
    if (ov) ov.classList.add('hide');
    level = 0; total = 0; levelScore = 0;
    movesLeft = LEVELS[0].moves;
    runId++;
    screen = 'play'; busy = false; sel = null; hint = null; hintTimer = 0;
    fx = []; falls = []; pops = [];
    fill();
    K.reset();
    tickHud();
  }

  /* ------------------------------------------------------------------- draw */
  function rr(x, y, w, h, r) {
    g.beginPath();
    g.moveTo(x + r, y);
    g.arcTo(x + w, y, x + w, y + h, r);
    g.arcTo(x + w, y + h, x, y + h, r);
    g.arcTo(x, y + h, x, y, r);
    g.arcTo(x, y, x + w, y, r);
    g.closePath();
  }

  function bg() {
    var grd = g.createLinearGradient(0, 0, 0, H);
    grd.addColorStop(0, '#0a0a1e');
    grd.addColorStop(0.5, '#100c28');
    grd.addColorStop(1, '#080612');
    g.fillStyle = grd;
    g.fillRect(0, 0, W, H);

    // soft prism beams from the top
    var beams = [[120, '#ff5b7f'], [300, '#45e0e8'], [480, '#a98bff'], [620, '#b6f24a']];
    for (var i = 0; i < beams.length; i++) {
      var b = beams[i];
      g.save();
      g.globalCompositeOperation = 'lighter';
      var lg = g.createLinearGradient(b[0], 0, b[0] + (i - 1.5) * 60, H);
      lg.addColorStop(0, b[1] + '33');
      lg.addColorStop(0.55, b[1] + '08');
      lg.addColorStop(1, b[1] + '00');
      g.fillStyle = lg;
      g.beginPath();
      g.moveTo(b[0] - 34, 0);
      g.lineTo(b[0] + 34, 0);
      g.lineTo(b[0] + 150 + (i - 1.5) * 40, H);
      g.lineTo(b[0] - 90 + (i - 1.5) * 40, H);
      g.closePath();
      g.fill();
      g.restore();
    }
    // specks
    for (var s = 0; s < 34; s++) {
      var sx = (s * 137.7) % W, sy = (s * 313.3) % H;
      var tw = 0.35 + 0.35 * Math.sin(t * 1.3 + s);
      g.globalAlpha = 0.5 * tw;
      g.fillStyle = '#dfe6ff';
      g.fillRect(sx, sy, 2, 2);
    }
    g.globalAlpha = 1;
  }

  var SHAPES = {
    circle: function (x, y, r) { g.arc(0, 0, r, 0, 6.2832); },
    diamond: function (x, y, r) {
      g.moveTo(0, -r); g.lineTo(r * 0.86, 0); g.lineTo(0, r); g.lineTo(-r * 0.86, 0); g.closePath();
    },
    hex: function (x, y, r) {
      for (var i = 0; i < 6; i++) {
        var a = Math.PI / 6 + i * Math.PI / 3;
        var px2 = Math.cos(a) * r, py2 = Math.sin(a) * r;
        if (i === 0) g.moveTo(px2, py2); else g.lineTo(px2, py2);
      }
      g.closePath();
    },
    drop: function (x, y, r) {
      g.moveTo(0, -r);
      g.bezierCurveTo(r, -r * 0.1, r * 0.8, r * 0.95, 0, r);
      g.bezierCurveTo(-r * 0.8, r * 0.95, -r, -r * 0.1, 0, -r);
      g.closePath();
    },
    star: function (x, y, r) {
      for (var i = 0; i < 10; i++) {
        var rr2 = i % 2 ? r * 0.46 : r;
        var a = -Math.PI / 2 + i * Math.PI / 5;
        var ax = Math.cos(a) * rr2, ay = Math.sin(a) * rr2;
        if (i === 0) g.moveTo(ax, ay); else g.lineTo(ax, ay);
      }
      g.closePath();
    },
    square: function (x, y, r) {
      var s = r * 0.82;
      g.moveTo(-s, -s); g.lineTo(s, -s); g.lineTo(s, s); g.lineTo(-s, s); g.closePath();
    }
  };

  function drawGem(cx, cy, ci, sp, scale, alpha, glow) {
    var gm = GEMS[ci] || GEMS[0];
    g.save();
    g.globalAlpha = alpha == null ? 1 : alpha;
    g.translate(cx, cy);
    g.scale(scale == null ? 1 : scale, scale);
    if (glow) { g.shadowColor = gm.c; g.shadowBlur = glow; }

    // body
    g.beginPath();
    SHAPES[gm.sh](0, 0, R);
    var grd = g.createRadialGradient(-R * 0.3, -R * 0.35, R * 0.12, 0, 0, R * 1.25);
    grd.addColorStop(0, '#ffffff');
    grd.addColorStop(0.28, gm.c);
    grd.addColorStop(1, gm.c2);
    g.fillStyle = grd;
    g.fill();
    g.shadowBlur = 0;

    // facet lines
    g.strokeStyle = 'rgba(255,255,255,0.30)';
    g.lineWidth = 1.3;
    g.beginPath();
    g.moveTo(-R * 0.55, -R * 0.1); g.lineTo(R * 0.1, R * 0.05); g.lineTo(R * 0.4, -R * 0.5);
    g.stroke();
    // inner rim
    g.strokeStyle = 'rgba(255,255,255,0.22)';
    g.lineWidth = 1.2;
    g.beginPath();
    SHAPES[gm.sh](0, 0, R * 0.72);
    g.stroke();

    if (sp === 'burst') {
      g.strokeStyle = '#fff6d8'; g.lineWidth = 2.4;
      g.beginPath(); g.arc(0, 0, R * 0.5, 0, 6.2832); g.stroke();
      for (var i = 0; i < 4; i++) {
        var a = i * Math.PI / 2 + t * 0.6;
        g.beginPath();
        g.moveTo(Math.cos(a) * R * 0.16, Math.sin(a) * R * 0.16);
        g.lineTo(Math.cos(a) * R * 0.52, Math.sin(a) * R * 0.52);
        g.stroke();
      }
    } else if (sp === 'prism') {
      g.strokeStyle = '#ffffff'; g.lineWidth = 2.2;
      g.beginPath();
      for (var k = 0; k < 3; k++) {
        var ang = t * 1.4 + k * 2.09;
        g.moveTo(0, 0);
        g.lineTo(Math.cos(ang) * R * 0.62, Math.sin(ang) * R * 0.62);
      }
      g.stroke();
      g.fillStyle = 'rgba(255,255,255,0.9)';
      g.beginPath(); g.arc(0, 0, R * 0.14, 0, 6.2832); g.fill();
    }
    g.restore();
  }

  function drawBoard() {
    // frame
    g.save();
    rr(X0 - 12, Y0 - 12, C * N + 24, C * N + 24, 22);
    var fr = g.createLinearGradient(X0, Y0, X0 + C * N, Y0 + C * N);
    fr.addColorStop(0, 'rgba(40,34,80,0.55)');
    fr.addColorStop(1, 'rgba(14,11,34,0.75)');
    g.fillStyle = fr; g.fill();
    g.strokeStyle = 'rgba(150,160,255,0.22)'; g.lineWidth = 1.6; g.stroke();

    // cells
    for (var y = 0; y < N; y++) {
      for (var x = 0; x < N; x++) {
        g.fillStyle = (x + y) % 2 ? 'rgba(255,255,255,0.022)' : 'rgba(255,255,255,0.045)';
        rr(X0 + x * C + 3, Y0 + y * C + 3, C - 6, C - 6, 10);
        g.fill();
      }
    }
    g.restore();

    // gems
    for (var yy = 0; yy < N; yy++) {
      for (var xx = 0; xx < N; xx++) {
        var gem = grid[yy] && grid[yy][xx];
        if (!gem) continue;
        var off = 0;
        for (var f = 0; f < falls.length; f++) {
          var fo = falls[f];
          if (fo.x === xx && fo.y === yy) {
            var pr = clamp(fo.age / fo.life, 0, 1);
            off = -fo.dy * C * (1 - pr) * (1 - pr);
          }
        }
        var isSel = sel && sel.x === xx && sel.y === yy;
        var isHint = hint && ((hint.a.x === xx && hint.a.y === yy) || (hint.b.x === xx && hint.b.y === yy));
        var pulse = isSel ? 1 + Math.sin(t * 8) * 0.06 : 1;
        if (isHint) pulse = 1 + Math.sin(t * 5) * 0.05;
        drawGem(px(xx) + C / 2, py(yy) + C / 2 + off, gem.c, gem.sp, pulse, 1,
                isSel ? 26 : isHint ? 16 : (gem.sp ? 12 : 0));
        if (isSel) {
          g.save();
          g.strokeStyle = 'rgba(255,255,255,0.85)';
          g.lineWidth = 2.4;
          rr(px(xx) + 4, py(yy) + 4 + off, C - 8, C - 8, 12);
          g.stroke();
          g.restore();
        }
      }
    }

    // clearing sparks
    for (var i = 0; i < fx.length; i++) {
      var e = fx[i], a = 1 - e.age / e.life;
      if (a <= 0) continue;
      drawGem(px(e.x) + C / 2, py(e.y) + C / 2, e.c, 0, 0.4 + a * 0.75, a * 0.9, 22);
    }
  }

  function drawHeader() {
    g.textAlign = 'center'; g.textBaseline = 'alphabetic';
    g.fillStyle = '#c8c4e8'; g.font = '400 24px ' + SERIF;
    g.fillText(LEVELS[level].name, 360, 74);
    g.fillStyle = '#6e6a96'; g.font = '600 11px ' + FONT;
    g.fillText('L E V E L   ' + (level + 1) + '   O F   6', 360, 100);

    // target bar
    var bw = 520, bx = 100, by = 122, p = clamp(levelScore / levelTarget(), 0, 1);
    g.fillStyle = 'rgba(255,255,255,0.08)';
    rr(bx, by, bw, 12, 6); g.fill();
    var grd = g.createLinearGradient(bx, 0, bx + bw, 0);
    grd.addColorStop(0, '#45e0e8'); grd.addColorStop(0.5, '#a98bff'); grd.addColorStop(1, '#ff5b7f');
    g.fillStyle = grd;
    rr(bx, by, Math.max(2, bw * p), 12, 6); g.fill();
    if (p > 0.02) {
      g.fillStyle = 'rgba(255,255,255,0.55)';
      g.beginPath(); g.arc(bx + bw * p, by + 6, 7, 0, 6.2832); g.fill();
    }
    g.fillStyle = '#9d99c4'; g.font = '600 12px ' + FONT;
    g.textAlign = 'left';
    g.fillText(Math.min(levelScore, levelTarget()).toLocaleString() + ' / ' + levelTarget().toLocaleString(), bx, by - 8);
    g.textAlign = 'right';
    g.fillText('TARGET', bx + bw, by - 8);

    // moves capsule
    var cw = 240, ch = 48, cx2 = (W - cw) / 2, cy2 = 158;
    rr(cx2, cy2, cw, ch, 24);
    g.fillStyle = movesLeft <= 4 ? 'rgba(255,91,127,0.16)' : 'rgba(255,255,255,0.06)';
    g.fill();
    g.strokeStyle = movesLeft <= 4 ? 'rgba(255,91,127,0.55)' : 'rgba(255,255,255,0.13)';
    g.lineWidth = 1.4; g.stroke();
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = movesLeft <= 4 ? '#ffb0c0' : '#dfe6ff';
    g.font = '700 22px ' + FONT;
    g.fillText(movesLeft + '', 360 - 26, cy2 + ch / 2 + 1);
    g.fillStyle = '#8b87b4'; g.font = '400 14px ' + FONT;
    g.textAlign = 'left';
    g.fillText(movesLeft === 1 ? 'move left' : 'moves left', 360 - 4, cy2 + ch / 2 + 1);
    g.textAlign = 'center';
  }

  function drawPips() {
    var n = LEVELS.length, gap = 58, w = gap * (n - 1);
    var x0 = (W - w) / 2, y = 1080;
    for (var i = 0; i < n; i++) {
      var cx = x0 + i * gap, done = i < level, cur = i === level;
      g.save();
      g.translate(cx, y);
      g.beginPath();
      g.moveTo(0, -13); g.lineTo(13, 0); g.lineTo(0, 13); g.lineTo(-13, 0); g.closePath();
      if (cur) {
        g.fillStyle = '#a98bff';
        g.shadowColor = '#a98bff'; g.shadowBlur = 16;
      } else if (done) {
        g.fillStyle = 'rgba(69,224,232,0.75)';
      } else {
        g.fillStyle = 'rgba(255,255,255,0.06)';
      }
      g.fill();
      g.shadowBlur = 0;
      g.strokeStyle = cur ? 'rgba(255,255,255,0.85)' : 'rgba(255,255,255,0.14)';
      g.lineWidth = 1.2; g.stroke();
      if (i < n - 1) {
        g.beginPath();
        g.moveTo(17, 0); g.lineTo(gap - 17, 0);
        g.strokeStyle = 'rgba(255,255,255,0.10)'; g.lineWidth = 1;
        g.stroke();
      }
      g.restore();
    }
    g.textAlign = 'center'; g.textBaseline = 'alphabetic';
    g.fillStyle = 'rgba(160,160,205,0.7)';
    g.font = '400 13px ' + FONT;
    g.fillText('six facets to cut \u00b7 no timer, no lives, just moves', 360, 1126);
    g.fillStyle = 'rgba(140,138,180,0.45)';
    g.fillText('level ' + (level + 1) + ' of ' + LEVELS.length + ' \u00b7 ' + levelTarget().toLocaleString() + ' points in ' + LEVELS[level].moves + ' moves', 360, 1148);
  }

  function drawFooter() {
    g.textAlign = 'center';
    g.fillStyle = '#6f6a96'; g.font = '400 14px ' + FONT;
    g.textBaseline = 'alphabetic';
    g.fillText('swap two neighbouring gems · four in a line leaves a burst', 360, 930);
    g.fillText('five leaves a prism that takes a whole colour', 360, 956);
    if (banner.life > 0) {
      var a = 1 - banner.age / banner.life;
      g.globalAlpha = clamp(a * 2.2, 0, 1);
      g.fillStyle = banner.color;
      g.font = '400 20px ' + FONT;
      g.fillText(banner.text, 360, 890);
      g.globalAlpha = 1;
    }
  }

  function drawMenu() {
    g.textAlign = 'center';
    g.fillStyle = '#8b87b4'; g.font = '600 12px ' + FONT;
    g.fillText('A  M A T C H - 3  O F  L I G H T', 360, 380);
    g.fillStyle = '#eef0ff'; g.font = '400 84px ' + SERIF;
    g.fillText('Prismfall', 360, 470);
    g.strokeStyle = 'rgba(169,139,255,0.5)';
    g.beginPath(); g.moveTo(210, 496); g.lineTo(510, 496); g.stroke();
    g.fillStyle = '#a9a4cc'; g.font = '400 17px ' + FONT;
    g.fillText('Six levels. Thirty gems to a cut.', 360, 534);
    g.fillText('Chains multiply, prisms empty the board.', 360, 562);

    // sample gems
    for (var i = 0; i < 6; i++) {
      var a = -Math.PI / 2 + i * Math.PI / 3;
      drawGem(360 + Math.cos(a) * 150, 700 + Math.sin(a) * 150, i, 0, 1, 1, 18);
    }

    var bw = 320, bh = 62, bx = (W - bw) / 2, by = 900;
    g.save();
    rr(bx, by, bw, bh, 16);
    var grd = g.createLinearGradient(bx, by, bx + bw, by + bh);
    grd.addColorStop(0, '#45e0e8'); grd.addColorStop(0.5, '#a98bff'); grd.addColorStop(1, '#ff5b7f');
    g.fillStyle = grd; g.fill();
    g.fillStyle = '#0a0a1e'; g.font = '700 20px ' + FONT;
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('Start at the first facet', 360, by + 32);
    g.restore();

    g.textBaseline = 'alphabetic';
    g.fillStyle = '#6f6a96'; g.font = '400 14px ' + FONT;
    g.fillText('tap two neighbouring gems · or drag one across', 360, 1000);
    g.fillStyle = '#4f4b72'; g.font = '400 13px ' + FONT;
    g.fillText('best ' + best, 360, 1040);
  }

  function draw() {
    g.clearRect(0, 0, W, H);
    bg();
    g.save();
    if (shakeT > 0) g.translate((Math.random() - 0.5) * shakeT, (Math.random() - 0.5) * shakeT);
    if (screen === 'menu') {
      drawMenu();
    } else {
      drawHeader();
      drawBoard();
      drawFooter();
      drawPips();
    }
    // pops
    for (var i = 0; i < pops.length; i++) {
      var p = pops[i], a = 1 - p.age / p.life;
      g.globalAlpha = clamp(a, 0, 1);
      g.fillStyle = p.color;
      g.font = '800 ' + p.size + 'px ' + FONT;
      g.textAlign = 'center';
      g.fillText(p.text, p.x, p.y - (1 - a) * 50);
      g.globalAlpha = 1;
    }
    K.draw(g);
    g.restore();
  }

  /* ------------------------------------------------------------------ input */
  var drag = null;

  function canvasPoint(e) {
    var r = cv.getBoundingClientRect();
    return { x: (e.clientX - r.left) / r.width * W, y: (e.clientY - r.top) / r.height * H };
  }

  function gemAt(p) {
    var x = Math.floor((p.x - X0) / C), y = Math.floor((p.y - Y0) / C);
    if (!inside(x, y)) return null;
    return { x: x, y: y };
  }

  cv.addEventListener('pointerdown', function (e) {
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    var p = canvasPoint(e);
    if (screen === 'menu') { startRun(); return; }
    if (screen !== 'play' || busy) return;
    var c = gemAt(p);
    if (!c) return;
    drag = { from: c, x: p.x, y: p.y };
    if (sel && adjacent(sel, c)) { trySwap(sel, c); drag = null; return; }
    sel = c;
    hint = null;
    K.tone(520, 0.05, { vol: 0.12 });
  }, { passive: true });

  cv.addEventListener('pointermove', function (e) {
    if (!drag || screen !== 'play' || busy) return;
    var p = canvasPoint(e);
    var dx = p.x - drag.x, dy = p.y - drag.y;
    if (Math.abs(dx) < C * 0.5 && Math.abs(dy) < C * 0.5) return;
    var to = Math.abs(dx) > Math.abs(dy)
      ? { x: drag.from.x + (dx > 0 ? 1 : -1), y: drag.from.y }
      : { x: drag.from.x, y: drag.from.y + (dy > 0 ? 1 : -1) };
    if (inside(to.x, to.y)) { trySwap(drag.from, to); drag = null; }
  });

  cv.addEventListener('pointerup', function () { drag = null; });
  cv.addEventListener('pointercancel', function () { drag = null; });

  window.addEventListener('keydown', function (e) {
    if (e.code === 'Space' || e.code === 'Enter') {
      e.preventDefault();
      if (screen === 'menu' || screen === 'done') { startRun(); return; }
      if (screen === 'play' && !busy) {
        if (!sel) sel = { x: cursor.x, y: cursor.y };
        else {
          var c = { x: cursor.x, y: cursor.y };
          if (adjacent(sel, c)) trySwap(sel, c); else sel = c;
        }
      }
      return;
    }
    if (e.code === 'KeyR') { startRun(); return; }
    if (screen !== 'play') return;
    var dx = 0, dy = 0;
    if (e.code === 'ArrowLeft') dx = -1;
    if (e.code === 'ArrowRight') dx = 1;
    if (e.code === 'ArrowUp') dy = -1;
    if (e.code === 'ArrowDown') dy = 1;
    if (!dx && !dy) return;
    e.preventDefault();
    cursor.x = clamp(cursor.x + dx, 0, N - 1);
    cursor.y = clamp(cursor.y + dy, 0, N - 1);
    if (sel) sel = { x: cursor.x, y: cursor.y };
  });

  var ag = document.getElementById('again');
  if (ag) ag.addEventListener('click', function (e) { e.preventDefault(); startRun(); });

  /* ------------------------------------------------------------------- loop */
  var last = 0;
  function tick(dt) {
    t += dt;
    if (shakeT > 0) shakeT = Math.max(0, shakeT - dt * 40);
    banner.age += dt;
    if (banner.age > banner.life) banner.life = 0;
    for (var i = fx.length - 1; i >= 0; i--) {
      fx[i].age += dt;
      if (fx[i].age >= fx[i].life) fx.splice(i, 1);
    }
    for (i = falls.length - 1; i >= 0; i--) {
      falls[i].age += dt;
      if (falls[i].age >= falls[i].life) falls.splice(i, 1);
    }
    for (i = pops.length - 1; i >= 0; i--) {
      pops[i].age += dt;
      if (pops[i].age >= pops[i].life) pops.splice(i, 1);
    }
    K.update(dt);
    if (screen === 'play' && !busy && movesLeft > 0) {
      hintTimer += dt;
      if (hintTimer > 6 && !hint) hint = hasMove();
    } else if (hintTimer) hintTimer = 0;
  }

  function frame(ts) {
    if (!last) last = ts;
    var dt = Math.min(0.05, (ts - last) / 1000);
    last = ts;
    tick(dt);
    draw();
    requestAnimationFrame(frame);
  }

  /* --------------------------------------------------------------- test API */
  function rowsOut() {
    return grid.map(function (row) {
      return row.map(function (gem) { return gem ? gem.c : -1; });
    });
  }

  window.MDN = {
    state: function () {
      return {
        screen: screen, level: level, levelName: LEVELS[level].name,
        moves: movesLeft, levelScore: levelScore, target: levelTarget(),
        total: total, chainReady: !busy, best: best,
        overlay: ov ? !ov.classList.contains('hide') : false,
        moves_available: grid.length ? !!hasMove() : false
      };
    },
    board: rowsOut,
    gems: function () {
      return grid.map(function (row) {
        return row.map(function (gem) { return gem ? { c: gem.c, sp: gem.sp } : null; });
      });
    },
    setBoard: function (rows) {
      grid = rows.map(function (row) {
        return row.map(function (v) {
          if (v == null || v < 0) return null;
          if (typeof v === 'object') return mk(v.c, v.sp || 0);
          return mk(v);
        });
      });
      return rowsOut();
    },
    runs: function () { return findRuns(); },
    swap: function (x1, y1, x2, y2) {
      return trySwap({ x: x1, y: y1 }, { x: x2, y: y2 });
    },
    swapSync: function (x1, y1, x2, y2) {
      // Logic-only swap for tests: same rules, no animation timers.
      var a = { x: x1, y: y1 }, b = { x: x2, y: y2 };
      if (!adjacent(a, b)) return { ok: false };
      swapCells(a, b);
      if (!findRuns().length) { swapCells(a, b); return { ok: false }; }
      movesLeft--;
      var res = resolve(b);
      levelScore += res.gained;
      total += res.gained;
      checkLevel();
      tickHud();
      return { ok: true, chain: res.chain, gained: res.gained,
               detail: res.events.map(function (e) {
                 return { cells: e.cells.length, made: e.made, gain: e.gain };
               }) };
    },
    cloneBoard: function () {
      return grid.map(function (row) {
        return row.map(function (gem) { return gem ? { c: gem.c, sp: gem.sp } : null; });
      });
    },
    restore: function (rows) { grid = rows; },
    hasMove: hasMove,
    shuffle: function () { shuffleBoard(true); return rowsOut(); },
    start: function () { startRun(); return this.state(); },
    setLevel: function (i) { level = clamp(i, 0, LEVELS.length - 1); levelScore = 0; movesLeft = LEVELS[level].moves; fill(); tickHud(); return this.state(); },
    addScore: function (n) { levelScore += n; total += n; checkLevel(); tickHud(); return this.state(); },
    setMoves: function (n) { movesLeft = n; return movesLeft; },
    finish: function (w) { finish(w !== false); return this.state(); },
    bust: function () { busy = false; return this.state(); },
    resolveNow: function () {
      var res = resolve(null);
      levelScore += res.gained; total += res.gained;
      checkLevel(); tickHud();
      return { chain: res.chain, gained: res.gained, events: res.events.length };
    },
    sim: function (sec) {
      var steps = Math.max(1, Math.round(sec * 60));
      for (var i = 0; i < steps; i++) tick(1 / 60);
      draw();
      return this.state();
    }
  };

  tickHud();
  requestAnimationFrame(frame);
})();
