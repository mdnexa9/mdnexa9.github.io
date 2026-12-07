/* Foundry — an idle game about turning ore into bigger numbers.
 *
 * Tap the anvil to smelt ore by hand. Spend it on machines that smelt while you
 * do something else: a drill, a hopper, a conveyor, a bloomery, a steam hammer,
 * a Bessemer converter, an arc furnace and finally an ore rig. Each one costs
 * 15% more than the last, so the game is a long argument about what to buy
 * next. Ore that piles up while the page is closed is paid at half rate for up
 * to three hours.
 *
 * Everything is drawn per frame and every sound is synthesised with WebAudio:
 * no images, no audio files, no third-party code.
 *
 * Computer: Space smelts, 1-8 buys a machine, C cashes out.
 * Phone: tap the anvil to smelt, tap a row to buy.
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

  var SAVE = 'mdn:foundry:save', BEST = 'mdn:best:foundry';
  var FONT = '"Sora","Segoe UI",system-ui,sans-serif';
  var HOT = '#ffa04a', HOT2 = '#ff5f3a', STEEL = '#8fa3bf', PAPER = '#f2ece1';

  var BUILD = [
    { name: 'Hand drill', rate: 0.2, base: 15, tint: '#8fa3bf', note: 'a pick and a bad temper' },
    { name: 'Coal hopper', rate: 1.1, base: 100, tint: '#c08b52', note: 'feeds the fire' },
    { name: 'Conveyor', rate: 6, base: 700, tint: '#7f93ad', note: 'ore that moves itself' },
    { name: 'Bloomery', rate: 34, base: 4500, tint: '#e07a3a', note: 'the first real furnace' },
    { name: 'Steam hammer', rate: 190, base: 26000, tint: '#9fb2c9', note: 'four tonnes of iron' },
    { name: 'Bessemer', rate: 1100, base: 150000, tint: '#ff8a4c', note: 'steel in minutes' },
    { name: 'Arc furnace', rate: 6500, base: 900000, tint: '#6fd8ff', note: 'lightning in a pot' },
    { name: 'Ore rig', rate: 38000, base: 5500000, tint: '#b9f36a', note: 'the whole hill, eaten' }
  ];

  var st = {
    ore: 0, lifetime: 0, taps: 0, tapPower: 1, gloves: 0,
    counts: BUILD.map(function () { return 0; }),
    at: Date.now(), startedAt: Date.now(), runs: 0
  };
  var best = 0;
  try { var raw = localStorage.getItem(SAVE); if (raw) { var s = JSON.parse(raw); if (s && s.counts) st = Object.assign(st, s); } } catch (e) {}
  try { best = parseInt(localStorage.getItem(BEST) || '0', 10) || 0; } catch (e) {}
  if (!st.counts || st.counts.length !== BUILD.length) st.counts = BUILD.map(function () { return 0; });

  function persist() {
    st.at = Date.now();
    try { localStorage.setItem(SAVE, JSON.stringify(st)); } catch (e) {}
    try { localStorage.setItem(BEST, String(best)); } catch (e) {}
  }

  function cost(i, n) {
    var c = BUILD[i].base, owned = st.counts[i], sum = 0;
    for (var k = 0; k < n; k++) { sum += Math.ceil(c * Math.pow(1.15, owned + k)); }
    return sum;
  }
  function rateOf(i) { return BUILD[i].rate * st.counts[i]; }
  function perSec() {
    var sum = 0;
    for (var i = 0; i < BUILD.length; i++) sum += rateOf(i);
    return sum;
  }

  var buyMode = 1;
  function affordable(i) { return st.ore >= cost(i, buyMode); }
  function buy(i, many) {
    many = many || buyMode;
    var c = cost(i, many);
    if (st.ore < c) { K.tone(160, 0.1, { type: 'square', vol: 0.2 }); flashRow(i, 0.3); return false; }
    st.ore -= c;
    st.counts[i] += many;
    K.fx('place');
    K.pop(560, 780 + i * 58, BUILD[i].name + ' \u00d7' + many, BUILD[i].tint, 24);
    K.burst(560, 760 + i * 58, 14, { color: BUILD[i].tint, speed: 5, life: 0.5 });
    dirty = true;
    return true;
  }

  function smelt() {
    var got = st.tapPower;
    st.ore += got; st.lifetime += got; st.taps++;
    tapPop = 1;
    K.tone(300 + Math.random() * 40, 0.06, { type: 'triangle', to: 520, vol: 0.22 });
    K.spawn(W / 2 + (Math.random() - 0.5) * 160, 470, { color: HOT, speed: 4, life: 0.5, size: 3 });
    K.pop(W / 2 + (Math.random() - 0.5) * 120, 500, '+' + fmt(got), '#ffd9a8', 28);
    dirty = true;
  }

  function gloveCost() { return Math.ceil(50 * Math.pow(2.1, st.gloves)); }
  function buyGloves() {
    var c = gloveCost();
    if (st.ore < c) { K.tone(160, 0.1, { type: 'square', vol: 0.2 }); return; }
    st.ore -= c; st.gloves++; st.tapPower++;
    K.fx('perfect');
    K.pop(W / 2, 620, 'tap \u00d7' + st.tapPower, HOT, 26);
    dirty = true;
  }

  /* offline pay: half rate, at most three hours, and only when it is worth it */
  var offline = 0;
  (function () {
    var away = Math.max(0, (Date.now() - (st.at || Date.now())) / 1000);
    if (away > 20 && perSec() > 0) {
      offline = Math.floor(Math.min(away, 3 * 3600) * perSec() * 0.5);
      if (offline > 0) { st.ore += offline; st.lifetime += offline; }
    }
  })();

  function fmt(n) {
    n = Math.floor(n);
    if (n < 1000) return String(n);
    var units = ['K', 'M', 'B', 'T', 'Qa', 'Qi', 'Sx', 'Sp', 'Oc', 'No'];
    var u = -1, v = n;
    while (v >= 1000 && u < units.length - 1) { v /= 1000; u++; }
    return (v >= 100 ? Math.round(v) : v.toFixed(v >= 10 ? 1 : 2)) + units[u];
  }

  /* ---------------------------------------------------------------- drawing */
  var dirty = true, t = 0, tapPop = 0, flash = {}, toast = null, sparks = [];
  var screen = 'run';

  function rrect(x, y, w, h, r) {
    g.beginPath();
    g.moveTo(x + r, y);
    g.arcTo(x + w, y, x + w, y + h, r);
    g.arcTo(x + w, y + h, x, y + h, r);
    g.arcTo(x, y + h, x, y, r);
    g.arcTo(x, y, x + w, y, r);
    g.closePath();
  }

  function flashRow(i, sec) { flash[i] = sec; }

  function drawScene() {
    /* back wall */
    var grd = g.createLinearGradient(0, 0, 0, 640);
    grd.addColorStop(0, '#12100f');
    grd.addColorStop(1, '#251a12');
    g.fillStyle = grd; g.fillRect(0, 0, W, 640);

    /* brickwork */
    g.strokeStyle = 'rgba(255,255,255,.035)'; g.lineWidth = 2;
    for (var y = 90; y < 640; y += 46) {
      g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke();
      var off = (Math.floor(y / 46) % 2) * 60;
      for (var x = off; x < W; x += 120) {
        g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 46); g.stroke();
      }
    }

    /* furnace */
    var fx = W / 2, fy = 470;
    var glow = 0.55 + Math.sin(t * 3.1) * 0.06 + tapPop * 0.35;
    var rg = g.createRadialGradient(fx, fy + 40, 10, fx, fy + 40, 300);
    rg.addColorStop(0, 'rgba(255,150,60,' + (0.55 * glow) + ')');
    rg.addColorStop(0.45, 'rgba(255,90,40,' + (0.16 * glow) + ')');
    rg.addColorStop(1, 'rgba(255,70,30,0)');
    g.fillStyle = rg; g.fillRect(0, 140, W, 500);

    /* chimney */
    g.fillStyle = '#2b2320';
    rrect(fx - 46, 120, 92, 190, 8); g.fill();
    g.fillStyle = '#3a2f2a';
    rrect(fx - 58, 112, 116, 22, 6); g.fill();

    /* dome */
    g.fillStyle = '#332621';
    g.beginPath(); g.arc(fx, fy - 34, 176, Math.PI, 0); g.fill();
    g.fillStyle = '#3d2d26';
    g.beginPath(); g.arc(fx, fy - 34, 150, Math.PI, 0); g.fill();
    g.strokeStyle = 'rgba(255,170,90,.18)'; g.lineWidth = 6;
    g.beginPath(); g.arc(fx, fy - 34, 130, Math.PI * 1.08, Math.PI * 1.92); g.stroke();

    /* mouth */
    g.fillStyle = '#1a1310';
    rrect(fx - 104, fy - 10, 208, 178, 18); g.fill();
    var fire = g.createLinearGradient(fx, fy + 150, fx, fy - 10);
    fire.addColorStop(0, '#ffe9a8');
    fire.addColorStop(0.35, '#ffb04a');
    fire.addColorStop(0.75, '#ff5f2a');
    fire.addColorStop(1, '#7a1d0c');
    g.save();
    rrect(fx - 92, fy + 2, 184, 152, 14); g.clip();
    g.fillStyle = fire; g.fillRect(fx - 92, fy - 10, 184, 170);
    /* flame tongues */
    for (var f = 0; f < 7; f++) {
      var px = fx - 76 + f * 25;
      var hh = 34 + Math.sin(t * (4 + f * 0.4) + f) * 18 + tapPop * 26;
      g.globalAlpha = 0.5;
      g.fillStyle = '#ffd27a';
      g.beginPath();
      g.moveTo(px - 9, fy + 150);
      g.quadraticCurveTo(px, fy + 150 - hh, px + 9, fy + 150);
      g.fill();
    }
    g.globalAlpha = 1;
    g.restore();

    /* anvil in front */
    var ax = fx, ay = fy + 186;
    g.fillStyle = '#181312';
    g.beginPath(); g.ellipse(ax, ay + 46, 118, 18, 0, 0, 6.2832); g.fill();
    g.fillStyle = '#4b515c';
    g.beginPath();
    g.moveTo(ax - 96, ay);
    g.lineTo(ax + 96, ay);
    g.lineTo(ax + 66, ay + 22);
    g.lineTo(ax - 66, ay + 22);
    g.closePath(); g.fill();
    g.fillStyle = '#3b414b';
    rrect(ax - 40, ay + 22, 80, 34, 6); g.fill();
    g.fillStyle = '#2c313a';
    rrect(ax - 72, ay + 56, 144, 20, 8); g.fill();
    g.fillStyle = 'rgba(255,160,74,' + (0.25 + tapPop * 0.4) + ')';
    rrect(ax - 96, ay, 192, 6, 3); g.fill();

    /* tap hint ring */
    g.strokeStyle = 'rgba(255,190,110,' + (0.18 + Math.sin(t * 2) * 0.06) + ')';
    g.lineWidth = 2;
    g.beginPath(); g.arc(ax, ay - 10, 150 + Math.sin(t * 2) * 6, 0, 6.2832); g.stroke();
    g.fillStyle = 'rgba(255,215,170,.55)';
    g.font = '700 17px ' + FONT; g.textAlign = 'center';
    g.fillText('TAP THE ANVIL', ax, ay + 112);
    g.textAlign = 'left';

    /* sparks */
    for (var s = sparks.length - 1; s >= 0; s--) {
      var p = sparks[s];
      p.life -= 0.016; p.x += p.vx; p.y += p.vy; p.vy += 0.12;
      if (p.life <= 0) { sparks.splice(s, 1); continue; }
      g.globalAlpha = Math.max(0, p.life);
      g.fillStyle = p.c;
      g.fillRect(p.x, p.y, 2.4, 2.4);
    }
    g.globalAlpha = 1;
  }

  function drawHud() {
    g.textAlign = 'left';
    g.fillStyle = 'rgba(255,255,255,.045)';
    rrect(28, 24, W - 56, 118, 18); g.fill();
    g.strokeStyle = 'rgba(255,160,74,.20)'; g.lineWidth = 2;
    rrect(28, 24, W - 56, 118, 18); g.stroke();

    g.fillStyle = '#a69a8c'; g.font = '700 16px ' + FONT;
    g.fillText('ORE', 52, 58);
    g.fillStyle = HOT; g.font = '900 46px ' + FONT;
    g.fillText(fmt(st.ore), 50, 108);

    g.textAlign = 'right';
    g.fillStyle = '#c9bfae'; g.font = '700 22px ' + FONT;
    g.fillText(fmt(perSec()) + ' / sec', W - 52, 80);
    g.fillStyle = '#8b7f70'; g.font = '600 16px ' + FONT;
    g.fillText('tap +' + fmt(st.tapPower), W - 52, 110);
    g.textAlign = 'left';

    if (tapPop > 0) {
      g.globalAlpha = tapPop * 0.5;
      g.strokeStyle = HOT; g.lineWidth = 3;
      rrect(28, 24, W - 56, 118, 18); g.stroke();
      g.globalAlpha = 1;
    }
  }

  function sceneButton(x, y, w, h, label, sub, fn, tint) {
    var hover = false;
    g.fillStyle = 'rgba(255,255,255,.05)';
    g.strokeStyle = tint + '66'; g.lineWidth = 2;
    rrect(x, y, w, h, 14); g.fill(); g.stroke();
    g.textAlign = 'center';
    g.fillStyle = tint; g.font = '800 20px ' + FONT;
    g.fillText(label, x + w / 2, y + h / 2 + (sub ? -2 : 6));
    if (sub) { g.fillStyle = '#9c9184'; g.font = '600 14px ' + FONT; g.fillText(sub, x + w / 2, y + h / 2 + 20); }
    g.textAlign = 'left';
    return { x: x, y: y, w: w, h: h, fn: fn };
  }

  var buttons = [];

  function drawPanel() {
    /* control strip */
    buttons = [];
    g.fillStyle = '#0c0a09'; g.fillRect(0, 640, W, H - 640);

    var b1 = sceneButton(28, 656, 150, 58, 'BUY \u00d7' + buyMode, buyMode === 1 ? 'tap to change' : '', function () {
      buyMode = buyMode === 1 ? 10 : buyMode === 10 ? 25 : 1;
      K.tone(520, 0.06, { vol: 0.2 });
    }, STEEL);
    buttons.push(b1);

    var gc = gloveCost();
    var b2 = sceneButton(190, 656, 150, 58, 'GLOVES', fmt(gc) + ' ore', buyGloves, '#ffcf8a');
    buttons.push(b2);

    var b3 = sceneButton(352, 656, 150, 58, 'CASH OUT', 'bank the run', cashOut, '#8ef0c0');
    buttons.push(b3);

    var b4 = sceneButton(514, 656, 178, 58, 'RESET', 'start over', function () { confirmReset = true; }, '#e2506a');
    buttons.push(b4);

    /* machine rows */
    for (var i = 0; i < BUILD.length; i++) {
      var y = 726 + i * 64, h = 56;
      var owned = st.counts[i], c = cost(i, buyMode), can = st.ore >= c;
      g.save();
      g.fillStyle = flash[i] > 0 ? 'rgba(226,80,106,.18)' : can ? 'rgba(255,255,255,.055)' : 'rgba(255,255,255,.025)';
      g.strokeStyle = can ? 'rgba(255,160,74,.35)' : 'rgba(255,255,255,.06)';
      g.lineWidth = 1.6;
      rrect(28, y, W - 56, h, 12); g.fill(); g.stroke();

      /* icon block */
      g.fillStyle = BUILD[i].tint + '22';
      rrect(40, y + 9, 38, 38, 9); g.fill();
      g.fillStyle = BUILD[i].tint;
      g.font = '900 22px ' + FONT; g.textAlign = 'center';
      g.fillText(String(i + 1), 59, y + 36);

      g.textAlign = 'left';
      g.fillStyle = can ? PAPER : 'rgba(242,236,225,.5)';
      g.font = '700 20px ' + FONT;
      g.fillText(BUILD[i].name, 92, y + 26);
      g.fillStyle = '#8b7f70'; g.font = '600 14px ' + FONT;
      g.fillText(owned + ' owned \u00b7 ' + fmt(rateOf(i)) + '/s', 92, y + 46);

      g.textAlign = 'right';
      g.fillStyle = can ? HOT : 'rgba(255,160,74,.4)';
      g.font = '800 19px ' + FONT;
      g.fillText(fmt(c), W - 44, y + 26);
      g.fillStyle = '#8b7f70'; g.font = '600 13px ' + FONT;
      g.fillText('\u00d7' + buyMode, W - 44, y + 46);
      g.restore();

      if (flash[i] > 0) flash[i] -= 0.016;
    }

    g.textAlign = 'center';
    g.fillStyle = '#5d554b'; g.font = '600 14px ' + FONT;
    g.fillText('Machines keep smelting while this page is open. Half rate while it is closed, up to three hours.', W / 2, 1254);
    g.textAlign = 'left';
  }

  var confirmReset = false;

  function drawConfirm() {
    g.fillStyle = 'rgba(6,5,4,.88)'; g.fillRect(0, 0, W, H);
    g.textAlign = 'center';
    g.fillStyle = PAPER; g.font = '800 34px ' + FONT;
    g.fillText('Start the run over?', W / 2, 520);
    g.fillStyle = '#9c9184'; g.font = '600 20px ' + FONT;
    g.fillText('The machines, the ore and the gloves go back to zero.', W / 2, 560);
    buttons = [
      { x: 96, y: 600, w: 250, h: 74, fn: function () { hardReset(); } },
      { x: 374, y: 600, w: 250, h: 74, fn: function () { confirmReset = false; } }
    ];
    g.fillStyle = 'rgba(226,80,106,.18)'; g.strokeStyle = '#e2506a'; g.lineWidth = 2;
    rrect(96, 600, 250, 74, 14); g.fill(); g.stroke();
    g.fillStyle = '#ff9aac'; g.font = '800 22px ' + FONT;
    g.fillText('Yes, reset', 221, 646);
    g.fillStyle = 'rgba(255,255,255,.06)'; g.strokeStyle = 'rgba(255,255,255,.2)';
    rrect(374, 600, 250, 74, 14); g.fill(); g.stroke();
    g.fillStyle = PAPER; g.font = '800 22px ' + FONT;
    g.fillText('Keep playing', 499, 646);
    g.textAlign = 'left';
  }

  function hardReset() {
    confirmReset = false;
    st.ore = 0; st.lifetime = 0; st.taps = 0; st.tapPower = 1; st.gloves = 0;
    st.counts = BUILD.map(function () { return 0; });
    st.startedAt = Date.now();
    persist();
    K.fx('lose');
  }

  function cashOut() {
    screen = 'done';
    if (st.lifetime > best) best = st.lifetime;
    persist();
    ovTitle.textContent = 'The furnace cools';
    ovScore.textContent = fmt(st.lifetime);
    ovNote.textContent = 'ore smelted \u00b7 ' + fmt(perSec()) + ' per second at the end';
    ov.classList.remove('hide');
    K.tone(660, 0.18, { type: 'triangle', vol: 0.3 });
    K.tone(990, 0.26, { type: 'triangle', vol: 0.2 });
  }

  /* ------------------------------------------------------------------ input */
  function pos(ev) {
    var r = cv.getBoundingClientRect();
    return { x: (ev.clientX - r.left) * W / r.width, y: (ev.clientY - r.top) * H / r.height };
  }
  function inRect(p, b) { return p.x >= b.x && p.x <= b.x + b.w && p.y >= b.y && p.y <= b.y + b.h; }

  cv.addEventListener('pointerdown', function (ev) {
    ev.preventDefault();
    if (confirmReset) {
      var p0 = pos(ev);
      for (var q = 0; q < buttons.length; q++) if (inRect(p0, buttons[q])) { buttons[q].fn(); return; }
      confirmReset = false; return;
    }
    if (screen === 'done') return;
    var p = pos(ev);
    for (var i = 0; i < buttons.length; i++) if (inRect(p, buttons[i])) { buttons[i].fn(); return; }
    if (p.y < 640) {
      smelt();
      for (var s = 0; s < 6; s++) sparks.push({ x: W / 2 + (Math.random() - 0.5) * 120, y: 480, vx: (Math.random() - 0.5) * 5, vy: -3 - Math.random() * 5, life: 1, c: Math.random() < 0.5 ? '#ffd27a' : '#ff8a4c' });
      tapPop = 1;
      return;
    }
    /* tapping a row buys it */
    var row = Math.floor((p.y - 726) / 64);
    if (row >= 0 && row < BUILD.length && p.y > 726 && p.y < 726 + BUILD.length * 64) buy(row);
  }, { passive: false });

  window.addEventListener('keydown', function (ev) {
    if (ev.code === 'Space') { ev.preventDefault(); smelt(); }
    var n = parseInt(ev.key, 10);
    if (n >= 1 && n <= 8) buy(n - 1);
    if (ev.key.toLowerCase() === 'c') cashOut();
    if (ev.key.toLowerCase() === 'g') buyGloves();
    if (ev.key.toLowerCase() === 'b') buyMode = buyMode === 1 ? 10 : buyMode === 10 ? 25 : 1;
  });

  document.getElementById('again').addEventListener('click', function () {
    st.ore = 0; st.lifetime = 0; st.taps = 0; st.tapPower = 1; st.gloves = 0;
    st.counts = BUILD.map(function () { return 0; });
    st.startedAt = Date.now();
    screen = 'run'; ov.classList.add('hide'); persist();
  });

  /* ------------------------------------------------------------------- loop */
  var last = 0, saveAt = 0;

  function frame(now) {
    var dt = Math.min(0.1, (now - last) / 1000 || 0.016);
    last = now;
    t += dt;
    if (tapPop > 0) tapPop = Math.max(0, tapPop - dt * 3);
    if (screen === 'run') {
      var gain = perSec() * dt;
      st.ore += gain; st.lifetime += gain;
    }
    saveAt += dt;
    if (saveAt > 4) { saveAt = 0; persist(); }

    g.clearRect(0, 0, W, H);
    drawScene();
    drawHud();
    drawPanel();
    if (confirmReset) drawConfirm();

    scoreEl.textContent = fmt(st.ore);
    levelEl.textContent = fmt(st.lifetime);
    bestEl.textContent = fmt(best);

    if (K) { K.update(dt); K.draw(g); }
    if (offline && !offlineShown) {
      offlineShown = true;
      K.pop(W / 2, 640, 'while away +' + fmt(offline), '#8ef0c0', 26);
    }
    requestAnimationFrame(frame);
  }

  var offlineShown = false;

  K.wireSound();
  persist();
  requestAnimationFrame(frame);

  window.MDN = {
    state: function () {
      return {
        ore: st.ore, lifetime: st.lifetime, tapPower: st.tapPower,
        counts: st.counts.slice(), perSec: perSec(), buyMode: buyMode,
        cost: BUILD.map(function (_, i) { return cost(i, 1); })
      };
    },
    smelt: smelt, buy: buy, gloves: buyGloves, cashOut: cashOut,
    give: function (n) { st.ore += n; st.lifetime += n; },
    setCount: function (i, n) { st.counts[i] = n; }
  };
})();
