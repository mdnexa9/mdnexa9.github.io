/* Pipeworks 3D — a hexagonal pipe-network puzzle on a tilted 3D board.
 *
 * Every level lays a fresh network on a hex grid: one power core, a set of
 * outlets, and a pipe on every tile. The network is always solvable, because
 * each level starts as a spanning tree and the tiles are then spun into random
 * rotations. Turn the tiles until every outlet is fed from the core.
 *
 * Turn a tile clockwise with a tap, click or Enter; anticlockwise with a
 * right-click or Shift-tap. The clock only stops when the grid is drained.
 */
(function () {
  'use strict';

  var DIRS = [[1, 0], [0, 1], [-1, 1], [-1, 0], [0, -1], [1, -1]];
  var SQ3 = Math.sqrt(3);
  var doc = document;
  var Kit = window.Kit || null;

  var gridEl = doc.getElementById('grid');
  var flashEl = doc.getElementById('flash');
  var ov = doc.getElementById('ov');
  var ovScore = doc.getElementById('ovScore');
  var ovTitle = doc.getElementById('ovTitle');
  var ovNote = doc.getElementById('ovNote');
  var elLevel = doc.getElementById('lvl');
  var elScore = doc.getElementById('score');
  var elTime = doc.getElementById('time');
  if (!gridEl) return;

  var BEST_KEY = 'mdn:best:hexapipes';

  var S = {
    level: 1, score: 0, best: 0, radius: 2,
    tiles: [], nb: [], sockets: [], comp: [],
    left: 0, budget: 0, running: false, over: false, busy: false, raf: 0
  };

  try { S.best = parseInt(window.localStorage.getItem(BEST_KEY), 10) || 0; } catch (e) { S.best = 0; }

  /* ---------- hex maths ---------- */

  function cellsForRadius(R) {
    var out = [[0, 0]];
    for (var q = -R; q <= R; q++) {
      for (var r = -R; r <= R; r++) {
        if (q === 0 && r === 0) continue;
        if (Math.abs(q) + Math.abs(r) + Math.abs(q + r) <= 2 * R) out.push([q, r]);
      }
    }
    return out;
  }

  function bitCount(m) {
    var n = 0;
    for (var i = 0; i < 6; i++) if (m >> i & 1) n++;
    return n;
  }

  function rotateMask(m, n) {
    n = ((n % 6) + 6) % 6;
    var out = 0;
    for (var i = 0; i < 6; i++) if (m >> i & 1) out |= 1 << ((i + n) % 6);
    return out;
  }

  /* A spanning tree over the whole grid, then a random spin per tile. The tree
     is the solution; spinning the tiles never destroys it. */
  function makeLevel(R) {
    var cells = cellsForRadius(R);
    var n = cells.length;
    var idx = {};
    cells.forEach(function (c, i) { idx[c[0] + ',' + c[1]] = i; });

    var open = [], seen = [], nb = [];
    for (var i = 0; i < n; i++) { open.push(0); seen.push(false); }

    for (i = 0; i < n; i++) {
      var row = [];
      for (var d = 0; d < 6; d++) {
        var j = idx[(cells[i][0] + DIRS[d][0]) + ',' + (cells[i][1] + DIRS[d][1])];
        row.push(j == null ? -1 : j);
      }
      nb.push(row);
    }

    var stack = [0];
    seen[0] = true;
    while (stack.length) {
      var at = stack.pop();
      var opts = [];
      for (d = 0; d < 6; d++) {
        var to = nb[at][d];
        if (to >= 0 && !seen[to]) opts.push([d, to]);
      }
      if (!opts.length) continue;
      var pick = opts[(Math.random() * opts.length) | 0];
      seen[pick[1]] = true;
      open[at] |= 1 << pick[0];
      open[pick[1]] |= 1 << ((pick[0] + 3) % 6);
      stack.push(at);
      stack.push(pick[1]);
    }

    var tiles = [], sockets = [];
    for (i = 0; i < n; i++) {
      var rot = (Math.random() * 6) | 0;
      if (i === 0) rot = (Math.random() * 6) | 0;
      tiles.push({ q: cells[i][0], r: cells[i][1], base: open[i], rot: rot, deg: bitCount(open[i]) });
      if (i > 0 && bitCount(open[i]) === 1) sockets.push(i);
    }
    var allZero = tiles.every(function (t) { return t.rot === 0; });
    if (allZero) tiles[1].rot = 1 + ((Math.random() * 5) | 0);

    return { tiles: tiles, nb: nb, sockets: sockets, cells: cells };
  }

  function eff(t) { return rotateMask(t.base, t.rot); }

  /* Everything reachable from the power core through matching pipe ends. */
  function connectivity() {
    var n = S.tiles.length;
    var comp = new Array(n);
    for (var i = 0; i < n; i++) comp[i] = false;
    comp[0] = true;
    var q = [0];
    while (q.length) {
      var at = q.pop();
      var m = eff(S.tiles[at]);
      for (var d = 0; d < 6; d++) {
        if (!(m >> d & 1)) continue;
        var to = S.nb[at][d];
        if (to < 0 || comp[to]) continue;
        if (eff(S.tiles[to]) >> ((d + 3) % 6) & 1) { comp[to] = true; q.push(to); }
      }
    }
    S.comp = comp;
    return comp;
  }

  /* ---------- drawing ---------- */

  var PIPE_END = [
    [96, 50], [73, 89.8], [27, 89.8], [4, 50], [27, 10.2], [73, 10.2]
  ];
  var HEX_POINTS = '50,0 93.3,25 93.3,75 50,100 6.7,75 6.7,25';

  function tileSVG(t, isSocket) {
    var m = t.base, out = [], d;
    for (d = 0; d < 6; d++) {
      if (m >> d & 1) {
        out.push('<line class="p" x1="50" y1="50" x2="' + PIPE_END[d][0] + '" y2="' + PIPE_END[d][1] + '"/>');
      }
    }
    var mark = '';
    if (isSocket) {
      for (d = 0; d < 6; d++) {
        if (m >> d & 1) {
          var x = 50 + (PIPE_END[d][0] - 50) * 0.74;
          var y = 50 + (PIPE_END[d][1] - 50) * 0.74;
          mark = '<circle class="ring" cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="9"/>';
          break;
        }
      }
    }
    var core = t === S.tiles[0]
      ? '<circle class="core" cx="50" cy="50" r="15"/><circle class="coreln" cx="50" cy="50" r="21"/>'
      : '';
    return '<svg viewBox="0 0 100 100" aria-hidden="true" focusable="false">'
      + '<polygon class="hx" points="' + HEX_POINTS + '"/>'
      + out.join('') + '<circle class="hub" cx="50" cy="50" r="8"/>' + core + mark + '</svg>';
  }

  function buildBoard() {
    var R = S.radius;
    S.cells = cellsForRadius(R);
    var w = [], h = [], minX = 1e9, maxX = -1e9, minY = 1e9, maxY = -1e9;
    S.cells.forEach(function (c) {
      var px = SQ3 * (c[0] + c[1] / 2), py = 1.5 * c[1];
      w.push(px); h.push(py);
      minX = Math.min(minX, px - SQ3 / 2); maxX = Math.max(maxX, px + SQ3 / 2);
      minY = Math.min(minY, py - 1); maxY = Math.max(maxY, py + 1);
    });
    var span = Math.max(maxX - minX, maxY - minY);
    var s = 0.94 / span;
    var cx = (minX + maxX) / 2, cy = (minY + maxY) / 2;
    var tw = SQ3 * s * 100, th = 2 * s * 100;

    gridEl.innerHTML = '';
    S.tiles.forEach(function (t, i) {
      var el = doc.createElement('button');
      el.type = 'button';
      el.className = 'htile';
      el.setAttribute('data-i', i);
      el.setAttribute('data-rot', t.rot);
      el.setAttribute('aria-label', (i === 0 ? 'Power core tile' : 'Pipe tile') + ' ' + (i + 1) + ', turn to connect');
      el.style.left = (((w[i] - cx) * s + 0.5) * 100 - tw / 2) + '%';
      el.style.top = (((h[i] - cy) * s + 0.5) * 100 - th / 2) + '%';
      el.style.width = tw + '%';
      el.style.height = th + '%';
      el.innerHTML = '<span class="spin" style="transform:rotate(' + (t.rot * 60) + 'deg)">'
        + tileSVG(t, S.sockets.indexOf(i) > -1) + '</span>';
      if (i === 0) el.classList.add('core');
      if (S.sockets.indexOf(i) > -1) el.classList.add('sock');
      gridEl.appendChild(el);
    });
    paint();
  }

  function paint() {
    var comp = connectivity();
    var el = gridEl.children;
    for (var i = 0; i < el.length; i++) {
      if (comp[i]) el[i].classList.add('on');
      else el[i].classList.remove('on');
    }
    elTime.textContent = Math.ceil(Math.max(0, S.left));
    elLevel.textContent = S.level;
    elScore.textContent = S.score;
    if (S.sockets.every(function (i) { return comp[i]; })) found();
  }

  function flash(text, cls) {
    flashEl.textContent = text;
    flashEl.className = 'on ' + (cls || '');
    void flashEl.offsetWidth;
    flashEl.className = 'on show ' + (cls || '');
    setTimeout(function () { flashEl.className = ''; }, 900);
  }

  /* ---------- rounds ---------- */

  function levelBudget(level) {
    return Math.max(40, 82 - (level - 1) * 6);
  }

  function startLevel() {
    S.radius = S.level < 3 ? 2 : 3;
    var made = makeLevel(S.radius);
    S.tiles = made.tiles;
    S.nb = made.nb;
    S.sockets = made.sockets;
    S.budget = levelBudget(S.level);
    S.left = S.budget;
    S.running = true;
    S.busy = false;
    gridEl.classList.remove('done');
    buildBoard();
    last = 0;
    if (!S.raf) S.raf = window.requestAnimationFrame(tick);
  }

  function found() {
    if (S.busy || S.over) return;
    S.busy = true;
    S.running = false;
    var bonus = 120 + S.level * 25 + Math.round(S.left * 3);
    S.score += bonus;
    elScore.textContent = S.score;
    gridEl.classList.add('done');
    flash('+' + bonus, 'good');
    if (Kit) { Kit.tone(520, 0.1, { type: 'triangle', to: 880, vol: 0.3 }); }
    setTimeout(function () {
      S.level++;
      startLevel();
      ready();
    }, 700);
  }

  function gameOver() {
    S.running = false;
    S.over = true;
    if (S.score > S.best) {
      S.best = S.score;
      try { window.localStorage.setItem(BEST_KEY, String(S.best)); } catch (e) {}
    }
    if (ov) {
      ov.classList.remove('hide');
      if (ovTitle) ovTitle.textContent = 'Grid drained';
      if (ovScore) ovScore.textContent = S.score;
      if (ovNote) ovNote.textContent = 'points · level ' + S.level;
    }
    if (Kit) { Kit.tone(220, 0.5, { type: 'sawtooth', to: 90, vol: 0.28 }); }
  }

  function restart() {
    S.level = 1;
    S.score = 0;
    S.over = false;
    S.busy = false;
    if (ov) ov.classList.add('hide');
    startLevel();
  }

  function ready() {
    if (!S.running && !S.over) {
      flash('Level ' + S.level, 'go');
      S.running = true;
    }
  }

  /* ---------- clock ---------- */

  var last = 0;
  function tick(now) {
    S.raf = window.requestAnimationFrame(tick);
    if (!last) { last = now; return; }
    var dt = Math.min(0.25, (now - last) / 1000);
    last = now;
    if (S.running && !S.over && !S.busy) {
      S.left -= dt;
      if (S.left <= 0) {
        S.left = 0;
        elTime.textContent = '0';
        gameOver();
      } else {
        elTime.textContent = Math.ceil(S.left);
      }
    }
  }

  /* ---------- input ---------- */

  function turn(i, dir) {
    if (S.over || S.busy) return;
    var t = S.tiles[i];
    if (!t) return;
    t.rot = (t.rot + dir + 6) % 6;
    var el = gridEl.children[i];
    if (el) {
      el.setAttribute('data-rot', t.rot);
      var spin = el.querySelector('.spin');
      if (spin) spin.style.transform = 'rotate(' + (t.rot * 60) + 'deg)';
    }
    if (Kit) Kit.tone(dir > 0 ? 380 : 340, 0.06, { type: 'square', vol: 0.12 });
    paint();
  }

  gridEl.addEventListener('click', function (e) {
    var el = e.target.closest ? e.target.closest('.htile') : null;
    if (!el) return;
    e.preventDefault();
    turn(+el.getAttribute('data-i'), e.shiftKey ? -1 : 1);
  });

  gridEl.addEventListener('contextmenu', function (e) {
    var el = e.target.closest ? e.target.closest('.htile') : null;
    if (!el) return;
    e.preventDefault();
    turn(+el.getAttribute('data-i'), -1);
  });

  var pressTimer = 0, pressed = -1;
  gridEl.addEventListener('pointerdown', function (e) {
    var el = e.target.closest ? e.target.closest('.htile') : null;
    if (!el) return;
    pressed = +el.getAttribute('data-i');
    clearTimeout(pressTimer);
    pressTimer = setTimeout(function () {
      if (pressed >= 0) { turn(pressed, -1); pressed = -2; }
    }, 480);
  });
  ['pointerup', 'pointerleave', 'pointercancel'].forEach(function (ev) {
    gridEl.addEventListener(ev, function () {
      clearTimeout(pressTimer);
      if (pressed !== -2) pressed = -1;
    });
  });

  doc.addEventListener('keydown', function (e) {
    if (e.key === 'r' || e.key === 'R') { restart(); return; }
    if (e.key === 'Enter' || e.key === ' ') {
      var focus = doc.activeElement;
      if (focus && focus.classList && focus.classList.contains('htile')) {
        e.preventDefault();
        turn(+focus.getAttribute('data-i'), e.shiftKey ? -1 : 1);
      }
    }
  });

  var again = doc.getElementById('again');
  if (again) again.addEventListener('click', function (e) { e.preventDefault(); restart(); });

  window.MDN = {
    restart: restart,
    state: function () {
      return {
        level: S.level, score: S.score, left: S.left, over: S.over,
        radius: S.radius, sockets: S.sockets.slice(),
        tiles: S.tiles.map(function (t, i) {
          return { q: t.q, r: t.r, rot: t.rot, mask: eff(t), on: !!S.comp[i] };
        })
      };
    }
  };

  startLevel();
})();
