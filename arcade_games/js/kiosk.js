/* Kiosk — a small shop, a long day, and one till that keeps ringing.
 *
 * Customers arrive on their own. Each one wants something: a coffee, a
 * sandwich, a slice of cake. You serve by tapping the thing they ask for, and
 * serving fast pays more and keeps the queue moving. Tips buy upgrades — a
 * second till, a bigger menu, a barista who serves while you do not — and the
 * day ends when the clock reaches six.
 *
 * Everything is drawn per frame and every sound is synthesised with WebAudio:
 * no images, no audio files, no third-party code.
 *
 * Computer: 1-4 serve that item, Space serves the front customer, U upgrades.
 * Phone: tap the item the front customer wants.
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

  var BEST = 'mdn:best:kiosk';
  var FONT = '"Sora","Segoe UI",system-ui,sans-serif';

  var DAY = 180;               /* three minutes is a working day */
  var ITEMS = [
    { key: 'coffee', name: 'Coffee', price: 4, time: 2.4, color: '#c98a52', cup: '#7a4a2a', icon: 'cup' },
    { key: 'sandwich', name: 'Sandwich', price: 7, time: 3.0, color: '#e8c46a', cup: '#b98a35', icon: 'sand' },
    { key: 'cake', name: 'Cake', price: 6, time: 2.8, color: '#ff9ab8', cup: '#c2537a', icon: 'cake' },
    { key: 'juice', name: 'Juice', price: 5, time: 2.2, color: '#ffb347', cup: '#d47a18', icon: 'juice' }
  ];

  var UPGRADES = [
    { key: 'till', name: 'Second till', base: 40, note: 'serves two at once', max: 3 },
    { key: 'menu', name: 'Bigger menu', base: 55, note: 'unlocks juice, then cake faster', max: 2 },
    { key: 'barista', name: 'Barista', base: 90, note: 'serves on their own', max: 2 },
    { key: 'sign', name: 'Neon sign', base: 70, note: 'more customers, more patience', max: 3 }
  ];

  var S = null, screen = 'menu', t = 0, best = 0, last = 0;
  var buttons = [], flashT = 0, floaters = [];

  try { best = parseInt(localStorage.getItem(BEST) || '0', 10) || 0; } catch (e) {}

  function reset() {
    S = {
      clock: 0, money: 0, served: 0, lost: 0, streak: 0, bestStreak: 0,
      queue: [], spawn: 1.2, spawnGap: 3.1,
      ups: { till: 0, menu: 0, barista: 0, sign: 0 },
      baristaTimer: 0, tillTimers: [0, 0, 0], hearts: 5, combo: 0,
      day: 1, noise: 0
    };
    screen = 'run';
    ov.classList.add('hide');
    floaters = [];
  }

  function menuCount() { return 2 + S.ups.menu; }
  function tillCount() { return 1 + S.ups.till; }
  function patience() { return 13 + S.ups.sign * 2; }

  function upCost(u) {
    var owned = S.ups[u.key];
    return Math.round(u.base * Math.pow(1.9, owned));
  }
  function buyUp(i) {
    var u = UPGRADES[i];
    if (S.ups[u.key] >= u.max) { K.tone(180, 0.08, { type: 'square', vol: 0.2 }); return false; }
    var c = upCost(u);
    if (S.money < c) { K.tone(160, 0.1, { type: 'square', vol: 0.2 }); flashT = 0.25; return false; }
    S.money -= c;
    S.ups[u.key]++;
    K.fx('perfect');
    K.pop(W / 2, 400, u.name, '#8ef0c0', 26);
    return true;
  }

  function spawnCustomer() {
    var n = menuCount();
    var item = (Math.random() * n) | 0;
    S.queue.push({
      item: item, born: S.clock, wait: patience(), state: 'wait',
      till: -1, served: 0, face: (Math.random() * 4) | 0, bob: Math.random() * 6
    });
    if (S.queue.length > 9) {
      /* the queue is full: the newest one walks away */
      S.queue.pop();
      S.lost++;
    }
  }

  function serve(i) {
    if (!S || screen !== 'run') return false;
    var c = S.queue[0];
    if (!c) return false;
    if (c.item !== i) {
      S.streak = 0; S.combo = 0;
      K.tone(150, 0.09, { type: 'square', vol: 0.2 });
      flashT = 0.2;
      return false;
    }
    var item = ITEMS[i];
    var speed = 1 - Math.min(0.55, (S.clock - c.born) / c.wait);
    var tip = Math.round(item.price * (0.6 + speed * 1.4) + S.streak * 0.6);
    S.money += tip;
    S.served++;
    S.streak++;
    if (S.streak > S.bestStreak) S.bestStreak = S.streak;
    S.combo = Math.min(8, S.combo + 1);
    S.queue.shift();
    floaters.push({ x: 360, y: 700, text: '+$' + tip, life: 1, age: 0, color: '#8ef0c0' });
    K.fx('point');
    K.tone(600 + S.combo * 40, 0.08, { type: 'triangle', vol: 0.26 });
    K.burst(360, 760, 10, { color: item.color, speed: 5, life: 0.5 });
    if (S.streak > 0 && S.streak % 5 === 0) {
      floaters.push({ x: 360, y: 620, text: S.streak + ' in a row', life: 1.4, age: 0, color: '#ffd166' });
      K.fx('perfect');
    }
    return true;
  }

  /* the barista serves the front customer automatically, a little slower */
  function autoServe() {
    if (!S.ups.barista || !S.queue.length) return;
    var c = S.queue[0];
    S.baristaTimer -= 1 / 60;
    if (S.baristaTimer > 0) return;
    S.baristaTimer = 1.9 / S.ups.barista;
    var item = ITEMS[c.item];
    var tip = Math.round(item.price * 1.1);
    S.money += tip;
    S.served++;
    S.queue.shift();
    floaters.push({ x: 360, y: 760, text: 'barista +$' + tip, life: 0.9, age: 0, color: '#6fd8ff' });
    K.tone(520, 0.06, { type: 'triangle', vol: 0.14 });
  }

  function step(dt) {
    if (!S || screen !== 'run') return;
    S.clock += dt;
    if (S.noise > 0) S.noise -= dt;

    /* arrivals: faster with a sign, faster later in the day */
    S.spawn -= dt;
    if (S.spawn <= 0) {
      spawnCustomer();
      var base = Math.max(1.25, S.spawnGap - S.ups.sign * 0.32 - S.clock * 0.004);
      S.spawn = base * (0.75 + Math.random() * 0.6);
    }

    /* patience */
    for (var i = S.queue.length - 1; i >= 0; i--) {
      var c = S.queue[i];
      if (c.state === 'wait') {
        c.wait -= dt;
        if (c.wait <= 0) {
          S.queue.splice(i, 1);
          S.lost++;
          S.streak = 0;
          S.combo = 0;
          S.hearts--;
          S.noise = 0.4;
          K.fx('hit');
          K.pop(360, 800, 'walked out', '#ff5b7f', 22);
          if (S.hearts <= 0) { finish(false); return; }
        }
      }
    }
    autoServe();
    if (S.clock >= DAY) finish(true);
  }

  function finish(survived) {
    if (screen !== 'run') return;
    screen = 'done';
    var score = Math.round(S.money);
    if (score > best) { best = score; try { localStorage.setItem(BEST, String(best)); } catch (e) {} }
    ovTitle.textContent = survived ? 'Six o\u2019clock' : 'The shutters come down';
    ovScore.textContent = String(score);
    ovNote.textContent = S.served + ' served \u00b7 ' + S.lost + ' lost \u00b7 streak ' + S.bestStreak;
    ov.classList.remove('hide');
    K.tone(survived ? 780 : 260, 0.28, { type: 'triangle', vol: 0.3 });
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

  function drawShop() {
    /* wall */
    var grd = g.createLinearGradient(0, 0, 0, 760);
    grd.addColorStop(0, '#1a1420');
    grd.addColorStop(1, '#241a1e');
    g.fillStyle = grd; g.fillRect(0, 0, W, 760);

    /* tiles */
    g.strokeStyle = 'rgba(255,255,255,.03)'; g.lineWidth = 2;
    for (var x = 0; x < W; x += 72) { g.beginPath(); g.moveTo(x, 300); g.lineTo(x, 760); g.stroke(); }
    for (var y = 300; y < 760; y += 72) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }

    /* counter */
    g.fillStyle = '#3a2620';
    g.fillRect(0, 640, W, 130);
    g.fillStyle = '#8a5a3a';
    g.fillRect(0, 640, W, 16);
    g.fillStyle = 'rgba(255,220,170,.06)';
    g.fillRect(0, 656, W, 6);

    /* back shelf */
    g.fillStyle = 'rgba(255,255,255,.04)';
    rrect(60, 240, W - 120, 130, 12); g.fill();
    for (var i = 0; i < 8; i++) {
      g.fillStyle = ['#c98a52', '#e8c46a', '#ff9ab8', '#ffb347'][i % 4] + '55';
      rrect(90 + i * 68, 300 - (i % 3) * 12, 40, 54 + (i % 3) * 12, 6); g.fill();
    }
    /* neon sign */
    var on = S && S.ups.sign ? 1 : 0.25;
    g.save();
    g.globalAlpha = 0.55 + 0.45 * Math.abs(Math.sin(t * 1.6)) * on;
    g.shadowColor = '#ff6fae'; g.shadowBlur = 26;
    g.strokeStyle = '#ff9ad0'; g.lineWidth = 3;
    g.font = '900 34px ' + FONT; g.textAlign = 'center';
    g.fillStyle = '#ffc6e4';
    g.fillText('KIOSK', W / 2, 190);
    g.restore();
    g.textAlign = 'left';

    /* the till / staff side */
    for (var i = 0; i < tillCount(); i++) {
      var tx = 150 + i * 150;
      g.fillStyle = '#4a3328';
      rrect(tx - 54, 600, 108, 46, 8); g.fill();
      g.fillStyle = '#6fd8ff';
      rrect(tx - 30, 578, 60, 26, 4); g.fill();
      g.fillStyle = '#122a33';
      g.font = '700 12px ' + FONT; g.textAlign = 'center';
      g.fillText('$' + (S ? S.money : 0), tx, 596);
      g.textAlign = 'left';
    }

    /* queue: the front customer stands nearest the counter */
    var q = S ? S.queue : [];
    var shown = Math.min(q.length, 6);
    for (var i = shown - 1; i >= 0; i--) {
      var c = q[i];
      var px = 292 + i * 56, py = 636;
      var f = Math.max(0, c.wait / patience());

      /* body */
      g.fillStyle = ['#4a6fa8', '#a84a6f', '#4aa87a', '#a87a4a'][c.face];
      rrect(px - 18, py - 60, 36, 52, 10); g.fill();
      /* head */
      g.fillStyle = '#ffe0c8';
      g.beginPath(); g.arc(px, py - 76, 14, 0, 6.2832); g.fill();
      g.fillStyle = '#2a1a14';
      g.beginPath(); g.arc(px, py - 80, 14, Math.PI, 0); g.fill();
      /* eyes */
      g.fillStyle = '#2a1a14';
      g.beginPath(); g.arc(px - 5, py - 74, 1.8, 0, 6.2832); g.fill();
      g.beginPath(); g.arc(px + 5, py - 74, 1.8, 0, 6.2832); g.fill();

      /* patience ring, outside the head so it reads at a glance */
      g.strokeStyle = 'rgba(255,255,255,.14)';
      g.lineWidth = 4;
      g.beginPath(); g.arc(px, py - 76, 21, 0, 6.2832); g.stroke();
      g.strokeStyle = f > 0.5 ? '#8ef0c0' : f > 0.25 ? '#ffd166' : '#ff5b7f';
      g.lineWidth = 4;
      g.beginPath(); g.arc(px, py - 76, 21, -Math.PI / 2, -Math.PI / 2 + 6.2832 * f); g.stroke();

      /* what they want */
      var it = ITEMS[c.item];
      g.fillStyle = 'rgba(255,255,255,.94)';
      rrect(px - 26, py - 132, 52, 34, 10); g.fill();
      g.fillStyle = 'rgba(255,255,255,.94)';
      g.beginPath(); g.moveTo(px - 6, py - 99); g.lineTo(px + 6, py - 99); g.lineTo(px, py - 92); g.fill();
      g.fillStyle = it.cup;
      g.font = '800 17px ' + FONT; g.textAlign = 'center';
      g.fillText(it.name[0], px, py - 108);
      g.textAlign = 'left';
    }
    if (q.length > shown) {
      g.fillStyle = 'rgba(255,255,255,.10)';
      rrect(292 + shown * 56 - 18, 606, 52, 34, 12); g.fill();
      g.fillStyle = '#c9b6c4'; g.font = '800 17px ' + FONT; g.textAlign = 'center';
      g.fillText('+' + (q.length - shown), 292 + shown * 56 + 8, 629);
      g.textAlign = 'left';
    }

    if (S && S.noise > 0) {
      g.fillStyle = 'rgba(255,91,127,' + (S.noise * 0.3) + ')';
      g.fillRect(0, 0, W, H);
    }
  }

  function drawHud() {
    g.fillStyle = '#0d0a10'; g.fillRect(0, 0, W, 132);
    g.textAlign = 'left';
    g.fillStyle = '#ff9ad0'; g.font = '800 14px ' + FONT;
    g.fillText('MD NEXA ARCADE', 40, 40);
    g.fillStyle = '#f6f0e2'; g.font = '900 44px ' + FONT;
    g.fillText('KIOSK', 36, 92);

    g.textAlign = 'right';
    g.fillStyle = '#8ef0c0'; g.font = '900 44px ' + FONT;
    g.fillText('$' + (S ? S.money : 0), W - 40, 84);
    g.fillStyle = '#7d6b7a'; g.font = '600 13px ' + FONT;
    g.fillText('TILL', W - 40, 106);

    /* clock */
    var left = S ? Math.max(0, DAY - S.clock) : DAY;
    g.textAlign = 'center';
    g.fillStyle = 'rgba(255,255,255,.06)';
    rrect(W / 2 - 96, 104, 192, 10, 5); g.fill();
    g.fillStyle = left < 30 ? '#ff5b7f' : '#ffd166';
    rrect(W / 2 - 96, 104, 192 * (left / DAY), 10, 5); g.fill();
    g.fillStyle = '#8b7a86'; g.font = '600 13px ' + FONT;
    g.fillText(Math.ceil(left) + 's left', W / 2, 130);
    g.textAlign = 'left';

    /* hearts and streak */
    for (var i = 0; i < 5; i++) {
      g.fillStyle = S && i < S.hearts ? '#ff5b7f' : 'rgba(255,255,255,.12)';
      g.beginPath(); g.arc(40 + i * 22, 124, 6, 0, 6.2832); g.fill();
    }
    if (S && S.streak > 1) {
      g.textAlign = 'right';
      g.fillStyle = '#ffd166'; g.font = '800 16px ' + FONT;
      g.fillText('streak ' + S.streak, W - 40, 124);
      g.textAlign = 'left';
    }
  }

  function itemButton(i, x, y, w, h) {
    var it = ITEMS[i];
    var unlocked = i < menuCount();
    g.fillStyle = unlocked ? 'rgba(255,255,255,.05)' : 'rgba(255,255,255,.02)';
    g.strokeStyle = unlocked ? it.color + '88' : 'rgba(255,255,255,.08)';
    g.lineWidth = 2;
    rrect(x, y, w, h, 14); g.fill(); g.stroke();

    /* cup glyph */
    g.save();
    g.translate(x + 34, y + h / 2);
    g.fillStyle = unlocked ? it.cup : '#4a4048';
    if (it.icon === 'cup') {
      rrect(-14, -14, 28, 24, 5); g.fill();
      g.strokeStyle = g.fillStyle; g.lineWidth = 4;
      g.beginPath(); g.arc(18, -2, 8, -1.2, 1.2); g.stroke();
    } else if (it.icon === 'sand') {
      g.beginPath(); g.moveTo(-18, 8); g.lineTo(18, 8); g.lineTo(0, -16); g.closePath(); g.fill();
    } else if (it.icon === 'cake') {
      g.fillRect(-16, -2, 32, 16);
      g.beginPath(); g.arc(0, -2, 16, Math.PI, 0); g.fill();
    } else {
      rrect(-12, -18, 24, 34, 5); g.fill();
      g.fillStyle = 'rgba(255,255,255,.5)';
      rrect(-8, -14, 6, 10, 2); g.fill();
    }
    g.restore();

    g.fillStyle = unlocked ? '#f6f0e2' : '#4f4550';
    g.font = '800 20px ' + FONT;
    g.fillText(it.name, x + 62, y + 32);
    g.fillStyle = unlocked ? '#8b7a86' : '#3f3640';
    g.font = '600 14px ' + FONT;
    g.fillText(unlocked ? '$' + it.price : 'locked', x + 62, y + 54);
    g.textAlign = 'right';
    g.fillStyle = unlocked ? it.color : '#3f3640';
    g.font = '800 15px ' + FONT;
    g.fillText(String(i + 1), x + w - 16, y + h / 2 + 5);
    g.textAlign = 'left';
  }

  function drawPanel() {
    g.fillStyle = '#0d0a10';
    g.fillRect(0, 770, W, H - 770);
    buttons = [];

    /* item buttons */
    for (var i = 0; i < 4; i++) {
      var x = 28 + (i % 2) * 340, y = 788 + Math.floor(i / 2) * 82;
      itemButton(i, x, y, 324, 72);
      (function (k) {
        buttons.push({ x: x, y: y, w: 324, h: 72, fn: function () { serve(k); } });
      })(i);
    }

    /* upgrades */
    g.fillStyle = '#8b7a86'; g.font = '700 13px ' + FONT;
    g.fillText('UPGRADES', 30, 970);
    for (var i = 0; i < UPGRADES.length; i++) {
      var u = UPGRADES[i];
      var y = 986 + i * 62;
      var owned = S ? S.ups[u.key] : 0;
      var maxed = owned >= u.max;
      var c = maxed ? 0 : upCost(u);
      var can = S && !maxed && S.money >= c;
      g.fillStyle = can ? 'rgba(255,255,255,.06)' : 'rgba(255,255,255,.025)';
      g.strokeStyle = can ? 'rgba(142,240,192,.4)' : 'rgba(255,255,255,.07)';
      g.lineWidth = 1.6;
      rrect(28, y, W - 56, 54, 12); g.fill(); g.stroke();

      g.fillStyle = maxed ? '#5f5568' : can ? '#f6f0e2' : '#6b6070';
      g.font = '700 19px ' + FONT;
      g.fillText(u.name, 46, y + 24);
      g.fillStyle = '#5f5568'; g.font = '600 13px ' + FONT;
      g.fillText(u.note, 46, y + 44);

      g.textAlign = 'right';
      g.fillStyle = maxed ? '#5f5568' : can ? '#8ef0c0' : '#4f4550';
      g.font = '800 18px ' + FONT;
      g.fillText(maxed ? 'MAX' : '$' + c, W - 46, y + 28);
      g.fillStyle = '#5f5568'; g.font = '600 12px ' + FONT;
      g.fillText(owned + '/' + u.max, W - 46, y + 46);
      g.textAlign = 'left';
      (function (k) {
        buttons.push({ x: 28, y: y, w: W - 56, h: 54, fn: function () { buyUp(k); } });
      })(i);
    }

    /* floaters */
    for (var i = floaters.length - 1; i >= 0; i--) {
      var f = floaters[i];
      f.age += 1 / 60;
      if (f.age > f.life) { floaters.splice(i, 1); continue; }
      g.globalAlpha = 1 - f.age / f.life;
      g.fillStyle = f.color;
      g.font = '900 26px ' + FONT;
      g.textAlign = 'center';
      g.fillText(f.text, f.x, f.y - f.age * 50);
      g.globalAlpha = 1;
      g.textAlign = 'left';
    }
  }

  function drawMenu() {
    buttons = [];
    g.textAlign = 'center';
    g.fillStyle = '#ff9ad0'; g.font = '800 16px ' + FONT;
    g.fillText('MD NEXA ARCADE', W / 2, 130);
    g.fillStyle = '#f6f0e2'; g.font = '900 104px ' + FONT;
    g.fillText('KIOSK', W / 2, 250);
    g.fillStyle = '#8ef0c0'; g.font = '700 20px ' + FONT;
    g.fillText('OPEN THE SHUTTERS \u00b7 SERVE THE QUEUE', W / 2, 292);

    /* a row of customers wanting things */
    for (var i = 0; i < 4; i++) {
      var px = 150 + i * 140, py = 520 + (i % 2) * 10;
      g.fillStyle = ['#4a6fa8', '#a84a6f', '#4aa87a', '#a87a4a'][i];
      rrect(px - 22, py - 60, 44, 62, 12); g.fill();
      g.fillStyle = '#ffe0c8';
      g.beginPath(); g.arc(px, py - 76, 17, 0, 6.2832); g.fill();
      g.fillStyle = '#2a1a14';
      g.beginPath(); g.arc(px, py - 80, 17, Math.PI, 0); g.fill();
      g.fillStyle = 'rgba(255,255,255,.92)';
      rrect(px - 30, py - 128, 60, 40, 10); g.fill();
      g.fillStyle = ITEMS[i].cup;
      g.font = '800 20px ' + FONT;
      g.fillText(ITEMS[i].name[0], px, py - 101);
    }

    g.fillStyle = '#a996a2'; g.font = '600 22px ' + FONT;
    g.fillText('Customers arrive on their own. Tap what they want', W / 2, 700);
    g.fillText('before they lose patience and walk out.', W / 2, 736);
    g.fillText('Serve fast for a bigger tip. Tips buy upgrades.', W / 2, 772);

    g.fillStyle = 'rgba(255,154,208,.15)'; g.strokeStyle = '#ff9ad0'; g.lineWidth = 2;
    rrect(150, 860, 420, 92, 16); g.fill(); g.stroke();
    g.fillStyle = '#ffd6ec'; g.font = '800 28px ' + FONT;
    g.fillText('START THE DAY', W / 2, 916);
    buttons.push({ x: 150, y: 860, w: 420, h: 92, fn: reset });

    g.fillStyle = '#6b5a66'; g.font = '600 19px ' + FONT;
    g.fillText('Best day: $' + best, W / 2, 1000);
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
    for (var i = 0; i < buttons.length; i++) {
      var b = buttons[i];
      if (p.x >= b.x && p.x <= b.x + b.w && p.y >= b.y && p.y <= b.y + b.h) { b.fn(); return; }
    }
  }, { passive: false });

  window.addEventListener('keydown', function (ev) {
    if (screen === 'menu') { if (ev.key === 'Enter' || ev.key === ' ') reset(); return; }
    if (screen !== 'run') return;
    var n = parseInt(ev.key, 10);
    if (n >= 1 && n <= 4) serve(n - 1);
    if (ev.code === 'Space') { ev.preventDefault(); if (S && S.queue.length) serve(S.queue[0].item); }
    if (ev.key.toLowerCase() === 'u') buyUp(0);
  });

  document.getElementById('again').addEventListener('click', function () { reset(); });

  /* ------------------------------------------------------------------- loop */
  function frame(now) {
    var dt = Math.min(0.05, (now - last) / 1000 || 0.016);
    last = now; t += dt;
    if (screen === 'run') step(dt);
    if (flashT > 0) flashT -= dt;

    g.clearRect(0, 0, W, H);
    g.fillStyle = '#0d0a10'; g.fillRect(0, 0, W, H);
    if (screen === 'menu') drawMenu();
    else {
      drawShop();
      drawHud();
      drawPanel();
      if (flashT > 0) {
        g.fillStyle = 'rgba(255,60,90,' + (flashT * 0.4) + ')';
        g.fillRect(0, 0, W, H);
      }
    }

    scoreEl.textContent = S ? '$' + S.money : '$0';
    levelEl.textContent = S ? S.served + ' served' : '0';
    bestEl.textContent = '$' + best;

    if (K) { K.update(dt); K.draw(g); }
    requestAnimationFrame(frame);
  }

  K.wireSound();
  requestAnimationFrame(frame);

  window.MDN = {
    start: reset,
    serve: serve,
    buy: buyUp,
    state: function () {
      return {
        screen: screen, money: S ? S.money : 0, served: S ? S.served : 0,
        lost: S ? S.lost : 0, hearts: S ? S.hearts : 0, streak: S ? S.streak : 0,
        clock: S ? Math.round(S.clock) : 0, queue: S ? S.queue.map(function (c) { return c.item; }) : [],
        ups: S ? Object.assign({}, S.ups) : {}, menu: menuCount()
      };
    },
    spawn: function () { if (S) spawnCustomer(); },
    step: function (n) { for (var i = 0; i < (n || 1); i++) step(1 / 60); }
  };
})();
