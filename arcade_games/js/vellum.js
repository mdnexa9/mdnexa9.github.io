/* Vellum — a card duel roguelike.
 *
 * One run is nine duels against ink. You start with a thin deck of strikes and
 * guards, and every duel you win adds one card of your choice. Energy is three
 * a turn, block is gone by your next turn, and burn keeps ticking, so a fight
 * is always a question of what to spend this turn on.
 *
 * Everything is drawn per frame and every sound is synthesised with WebAudio:
 * no images, no audio files, no third-party code.
 *
 * Computer: 1-9 play a card, Space ends the turn, R restarts.
 * Phone: tap a card to play it, tap End turn.
 */
(function () {
  'use strict';

  var K = window.Kit;
  var cv = document.getElementById('c'), g = cv.getContext('2d');
  var W = 720, H = 1280;
  cv.width = W; cv.height = H;

  var scoreEl = document.getElementById('score'),
      floorEl = document.getElementById('time'),
      bestEl = document.getElementById('best'),
      ov = document.getElementById('ov'),
      ovTitle = document.getElementById('ovTitle'),
      ovScore = document.getElementById('ovScore'),
      ovNote = document.getElementById('ovNote');

  var KEY = 'mdn:best:vellum', best = 0;
  try { best = parseInt(localStorage.getItem(KEY) || '0', 10) || 0; } catch (e) {}
  K.wireSound();

  var FONT = '"Sora","Segoe UI",system-ui,sans-serif';
  var SERIF = 'Georgia,"Iowan Old Style","Times New Roman",serif';
  var INK = '#0e0b18', PAPER = '#efe3c6', GOLD = '#e8c47c',
      BLOOD = '#e2506a', TEAL = '#5fd0c6', MUTED = '#8b84a8';

  /* ------------------------------------------------------------------ cards */
  var CARDS = {
    strike: { n: 'Strike', c: 1, t: 'attack', d: 6, txt: 'Deal 6 damage.', gl: 'sword' },
    guard: { n: 'Guard', c: 1, t: 'skill', b: 5, txt: 'Gain 5 block.', gl: 'shield' },
    feint: { n: 'Feint', c: 1, t: 'attack', d: 3, draw: 1, txt: 'Deal 3 damage. Draw 1.', gl: 'feather' },
    heavy: { n: 'Heavy Blow', c: 2, t: 'attack', d: 11, txt: 'Deal 11 damage.', gl: 'hammer' },
    ward: { n: 'Ward', c: 2, t: 'skill', b: 10, txt: 'Gain 10 block.', gl: 'ward' },
    quill: { n: 'Quill', c: 0, t: 'attack', d: 3, draw: 1, txt: 'Deal 3 damage. Draw 1.', gl: 'feather' },
    brand: { n: 'Brand', c: 1, t: 'skill', burn: 4, txt: 'Apply 4 burn.', gl: 'flame' },
    drain: { n: 'Drain', c: 2, t: 'attack', d: 6, heal: 4, txt: 'Deal 6 damage. Heal 4.', gl: 'drop' },
    surge: { n: 'Surge', c: 0, t: 'skill', energy: 2, exhaust: true, txt: 'Gain 2 energy. Exhaust.', gl: 'bolt' },
    twin: { n: 'Twin Cut', c: 1, t: 'attack', d: 3, hits: 2, txt: 'Deal 3 damage twice.', gl: 'twin' },
    siphon: { n: 'Siphon', c: 1, t: 'skill', heal: 5, txt: 'Heal 5.', gl: 'drop' },
    riposte: { n: 'Riposte', c: 1, t: 'skill', b: 5, d: 4, txt: 'Gain 5 block. Deal 4 damage.', gl: 'shield' },
    ember: { n: 'Ember', c: 1, t: 'attack', d: 5, burn: 2, txt: 'Deal 5 damage. Apply 2 burn.', gl: 'flame' },
    aegis: { n: 'Aegis', c: 2, t: 'skill', b: 15, txt: 'Gain 15 block.', gl: 'ward' },
    cleave: { n: 'Cleave', c: 2, t: 'attack', d: 8, burn: 3, txt: 'Deal 8 damage. Apply 3 burn.', gl: 'flame' }
  };
  var POOL = ['heavy', 'ward', 'quill', 'brand', 'drain', 'surge', 'twin',
              'siphon', 'riposte', 'ember', 'aegis', 'cleave'];

  var START_DECK = ['strike', 'strike', 'strike', 'strike', 'strike',
                    'guard', 'guard', 'guard', 'guard', 'feint'];

  /* ----------------------------------------------------------------- foes */
  var FOES = [
    { id: 'mite', name: 'Ink Mite', hp: 14, seq: [{ a: 5 }, { a: 4 }, { a: 6 }] },
    { id: 'hound', name: 'Blot Hound', hp: 20, seq: [{ a: 6 }, { b: 5 }, { a: 8 }] },
    { id: 'marg', name: 'Marginalia', hp: 24, seq: [{ burn: 3 }, { a: 7 }, { a: 5 }, { b: 4 }] },
    { id: 'redact', name: 'The Redactor', hp: 28, seq: [{ a: 8 }, { b: 6 }, { a: 9 }, { b: 4 }] },
    { id: 'wraith', name: 'Quill Wraith', hp: 34, seq: [{ a: 6 }, { a: 6 }, { burn: 2 }, { b: 8 }] },
    { id: 'censor', name: 'The Censor', hp: 42, seq: [{ b: 8 }, { a: 12 }, { a: 6, burn: 2 }] },
    { id: 'tome', name: 'Foxed Tome', hp: 46, seq: [{ a: 9 }, { b: 10 }, { a: 11 }] },
    { id: 'nightpress', name: 'Nightpress', hp: 50, seq: [{ a: 7 }, { a: 7 }, { b: 6 }, { a: 13 }] },
    { id: 'eraser', name: 'The Eraser', hp: 74, seq: [{ a: 10 }, { b: 8 }, { a: 6, burn: 3 }, { a: 16 }] }
  ];

  /* --------------------------------------------------------------- run state */
  var S = null;
  var screen = 'menu';           // menu | duel | reward | done
  var uid = 1;
  var hover = -1;
  var log = [];
  var floats = [];               // {x,y,text,color,age,life}
  var shakeT = 0;
  var banner = { text: '', age: 0, life: 0, color: GOLD };
  var t = 0;

  function rnd(n) { return Math.floor(Math.random() * n); }
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function card(id) { return CARDS[id]; }

  function mk(id) { return { uid: uid++, id: id }; }

  function newRun() {
    S = {
      stage: 0, hp: 30, maxHp: 30, block: 0, energy: 3,
      deck: START_DECK.map(mk),
      hand: [], draw: [], disc: [], exhaust: [],
      foe: null, turn: 0, phase: 'idle', over: false,
      played: 0, dmgDealt: 0, reward: []
    };
    startFight(0);
  }

  function startFight(i) {
    var f = FOES[i];
    S.foe = { id: f.id, name: f.name, hp: f.hp, maxHp: f.hp, block: 0,
              seq: f.seq, pos: 0, burn: 0, flash: 0, hit: 0 };
    S.stage = i;
    S.block = 0; S.energy = 3; S.turn = 0;
    S.hand = []; S.disc = []; S.exhaust = [];
    S.draw = shuffle(S.deck.slice());
    S.phase = 'player';
    S.over = false;
    screen = 'duel';
    log = [];
    floats = [];
    K.reset();
    beginTurn();
  }

  function shuffle(a) {
    for (var i = a.length - 1; i > 0; i--) {
      var j = rnd(i + 1), x = a[i]; a[i] = a[j]; a[j] = x;
    }
    return a;
  }

  function beginTurn() {
    S.turn++;
    S.block = 0;
    S.energy = 3;
    // player burn ticks first
    if (S.burn) {
      var b = S.burn;
      hurtPlayer(b, 'burn');
      S.burn = Math.max(0, S.burn - 1);
    }
    if (S.hp <= 0) return defeat();
    drawTo(5);
    S.phase = 'player';
    tickHud();
  }

  function drawTo(n) {
    while (S.hand.length < n) {
      if (!S.draw.length) {
        if (!S.disc.length) break;
        S.draw = shuffle(S.disc);
        S.disc = [];
      }
      S.hand.push(S.draw.pop());
    }
  }

  function note(text, color) {
    log.unshift({ t: text, c: color || '#c9c3dd' });
    if (log.length > 3) log.pop();
  }

  function pop(x, y, text, color, size) {
    floats.push({ x: x, y: y, text: text, c: color || '#fff', size: size || 30, age: 0, life: 0.85 });
  }

  function hurtFoe(n, src) {
    var f = S.foe, absorbed = Math.min(f.block, n);
    f.block -= absorbed;
    var real = n - absorbed;
    f.hp -= real;
    S.dmgDealt += real;
    f.flash = 0.28;
    f.hit = 1;
    K.shake(real > 8 ? 8 : 4);
    K.fx('hit');
    pop(360 + (Math.random() - 0.5) * 70, 236, '-' + n, real > 0 ? BLOOD : TEAL, 34);
    if (absorbed > 0 && real === 0) note(f.name + ' blocks it.', TEAL);
    if (f.hp <= 0) winFight();
  }

  function hurtPlayer(n, src) {
    var absorbed = Math.min(S.block, n);
    S.block -= absorbed;
    var real = n - absorbed;
    S.hp -= real;
    K.shake(real > 6 ? 9 : 5);
    if (real > 0) K.fx('hit');
    pop(200, 560, '-' + n, real > 0 ? BLOOD : TEAL, 30);
    if (S.hp <= 0) { S.hp = 0; defeat(); }
  }

  function play(i) {
    if (screen !== 'duel' || S.phase !== 'player' || S.over) return false;
    var h = S.hand[i];
    if (!h) return false;
    var c = card(h.id);
    if (c.c > S.energy) { K.fx('lose'); note('Not enough energy.', BLOOD); return false; }
    S.energy -= c.c;
    S.hand.splice(i, 1);
    S.played++;
    K.fx(c.t === 'attack' ? 'hit' : 'place');
    note(you() + ' plays ' + c.n + '.', c.t === 'attack' ? '#ffb0bd' : '#a9e9e2');

    if (c.b) { S.block += c.b; pop(210, 540, '+' + c.b + ' block', TEAL, 26); K.fx('place'); }
    if (c.energy) { S.energy += c.energy; pop(320, 560, '+' + c.energy + ' energy', GOLD, 26); }
    if (c.heal) { S.hp = Math.min(S.maxHp, S.hp + c.heal); pop(210, 520, '+' + c.heal, '#8be08b', 28); K.tone(520, 0.12, { to: 780, vol: 0.22 }); }
    if (c.burn) {
      S.foe.burn += c.burn;
      pop(360, 300, '+' + c.burn + ' burn', '#ff9a4d', 26);
    }
    if (c.d) {
      var hits = c.hits || 1;
      for (var k = 0; k < hits; k++) if (S.foe && S.foe.hp > 0) hurtFoe(c.d, 'card');
    }
    if (c.draw) drawTo(S.hand.length + c.draw);

    if (c.exhaust) S.exhaust.push(h); else S.disc.push(h);
    tickHud();
    return true;
  }

  function you() { return 'You'; }

  function endTurn() {
    if (screen !== 'duel' || S.phase !== 'player' || S.over) return false;
    S.phase = 'enemy';
    // discard the hand
    for (var i = 0; i < S.hand.length; i++) S.disc.push(S.hand[i]);
    S.hand = [];
    enemyTurn();
    return true;
  }

  function enemyTurn() {
    var f = S.foe;
    if (!f || f.hp <= 0) return;
    // burn damage on the foe at the start of its turn
    if (f.burn > 0) {
      var bd = f.burn;
      f.hp -= bd; f.burn--;
      f.flash = 0.2;
      pop(360, 300, '-' + bd + ' burn', '#ff9a4d', 26);
      K.tone(340, 0.14, { type: 'sawtooth', to: 220, vol: 0.16 });
      if (f.hp <= 0) { winFight(); return; }
    }
    var it = f.seq[f.pos % f.seq.length];
    f.pos++;
    f.block = 0;
    if (it.b) { f.block = it.b; pop(470, 300, '+' + it.b + ' block', TEAL, 24); }
    if (it.a) {
      banner = { text: f.name + ' strikes', age: 0, life: 1.1, color: BLOOD };
      hurtPlayer(it.a, 'foe');
      if (S.hp <= 0) return;
    }
    if (it.burn) {
      S.burn = (S.burn || 0) + it.burn;
      pop(200, 540, '+' + it.burn + ' burn', '#ff9a4d', 24);
      note(f.name + ' sets you alight.', '#ff9a4d');
    }
    f.hit = 0;
    beginTurn();
  }

  function winFight() {
    if (S.over) return;
    S.over = true;
    S.phase = 'over';
    K.fx('point');
    banner = { text: 'Duel won', age: 0, life: 1.4, color: GOLD };
    S.foe.hp = 0;
    var healed = 0;
    if ((S.stage + 1) % 3 === 0) {
      healed = 6;
      S.hp = Math.min(S.maxHp, S.hp + healed);
    }
    if (S.stage + 1 >= FOES.length) {
      screen = 'done';
      finish(true);
      return;
    }
    screen = 'reward';
    S.reward = pickRewards();
    S.healAfter = healed;
    tickHud();
  }

  function pickRewards() {
    var pool = shuffle(POOL.slice()), out = [];
    for (var i = 0; i < 3; i++) out.push(pool[i]);
    return out;
  }

  function takeReward(i) {
    if (screen !== 'reward') return false;
    var id = S.reward[i];
    if (id) S.deck.push(mk(id));
    nextFight();
    return true;
  }

  function skipReward() {
    if (screen !== 'reward') return false;
    nextFight();
    return true;
  }

  function nextFight() {
    startFight(S.stage + 1);
  }

  function defeat() {
    if (S.over) return;
    S.over = true;
    S.phase = 'over';
    K.fx('lose');
    finish(false);
  }

  function scoreOf(won) {
    return Math.max(0, Math.round(S.stage * 140 + S.hp * 12 + (won ? 400 : 0) + S.dmgDealt * 0.6));
  }

  function finish(won) {
    screen = 'done';
    var sc = scoreOf(won);
    S.finalScore = sc;
    if (sc > best) {
      best = sc;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
      try { localStorage.setItem('mdn:best:' + 'vellum' + ':raw', JSON.stringify({ score: sc })); } catch (e) {}
    }
    if (ov) {
      ovTitle.textContent = won ? 'The book closes' : 'Ink takes you';
      ovScore.textContent = String(sc);
      ovNote.textContent = won
        ? 'all nine duels, ' + S.hp + ' hp left'
        : 'duel ' + (S.stage + 1) + ' of 9';
      ov.classList.remove('hide');
    }
    tickHud();
  }

  function tickHud() {
    if (scoreEl) scoreEl.textContent = String(S ? scoreOf(false) : 0);
    if (floorEl) floorEl.textContent = S ? String(Math.min(S.stage + 1, FOES.length)) + '/9' : '1/9';
    if (bestEl) bestEl.textContent = String(best);
  }

  /* ------------------------------------------------------------------ draw */
  function rr(x, y, w, h, r) {
    g.beginPath();
    g.moveTo(x + r, y);
    g.arcTo(x + w, y, x + w, y + h, r);
    g.arcTo(x + w, y + h, x, y + h, r);
    g.arcTo(x, y + h, x, y, r);
    g.arcTo(x, y, x + w, y, r);
    g.closePath();
  }

  function wrap(text, max, size, font) {
    g.font = (font || '') + size + 'px ' + FONT;
    var words = text.split(' '), lines = [], line = '';
    for (var i = 0; i < words.length; i++) {
      var test = line ? line + ' ' + words[i] : words[i];
      if (g.measureText(test).width > max && line) { lines.push(line); line = words[i]; }
      else line = test;
    }
    if (line) lines.push(line);
    return lines;
  }

  function bg() {
    var grd = g.createLinearGradient(0, 0, 0, H);
    grd.addColorStop(0, '#141022');
    grd.addColorStop(0.55, '#0d0a17');
    grd.addColorStop(1, '#0a0812');
    g.fillStyle = grd;
    g.fillRect(0, 0, W, H);
    // faint ruled paper
    g.strokeStyle = 'rgba(232,196,124,0.045)';
    g.lineWidth = 1;
    for (var y = 120; y < H; y += 46) {
      g.beginPath(); g.moveTo(40, y); g.lineTo(W - 40, y); g.stroke();
    }
    // margin rule
    g.strokeStyle = 'rgba(226,80,106,0.10)';
    g.beginPath(); g.moveTo(74, 90); g.lineTo(74, H - 60); g.stroke();
    // vignette
    var v = g.createRadialGradient(360, 620, 220, 360, 620, 740);
    v.addColorStop(0, 'rgba(0,0,0,0)');
    v.addColorStop(1, 'rgba(0,0,0,0.55)');
    g.fillStyle = v;
    g.fillRect(0, 0, W, H);
  }

  function glyph(kind, x, y, s, col) {
    g.save();
    g.translate(x, y);
    g.strokeStyle = col; g.fillStyle = col;
    g.lineWidth = Math.max(1.6, s * 0.075);
    g.lineCap = 'round'; g.lineJoin = 'round';
    var i;
    if (kind === 'sword') {
      g.beginPath(); g.moveTo(-s * 0.42, s * 0.42); g.lineTo(s * 0.36, -s * 0.36); g.stroke();
      g.beginPath(); g.moveTo(-s * 0.5, s * 0.16); g.lineTo(-s * 0.16, s * 0.5); g.stroke();
      g.beginPath(); g.moveTo(s * 0.18, -s * 0.44); g.lineTo(s * 0.44, -s * 0.18); g.stroke();
    } else if (kind === 'shield') {
      g.beginPath();
      g.moveTo(0, -s * 0.5); g.lineTo(s * 0.42, -s * 0.28);
      g.lineTo(s * 0.34, s * 0.2); g.quadraticCurveTo(0, s * 0.55, -s * 0.34, s * 0.2);
      g.lineTo(-s * 0.42, -s * 0.28); g.closePath(); g.stroke();
      g.beginPath(); g.moveTo(0, -s * 0.24); g.lineTo(0, s * 0.26); g.stroke();
    } else if (kind === 'feather') {
      g.beginPath();
      g.moveTo(-s * 0.4, s * 0.42);
      g.quadraticCurveTo(s * 0.1, -s * 0.1, s * 0.16, -s * 0.46);
      g.stroke();
      g.beginPath();
      g.moveTo(-s * 0.4, s * 0.42); g.quadraticCurveTo(-s * 0.3, -s * 0.1, s * 0.16, -s * 0.46);
      for (i = 1; i <= 4; i++) {
        var p = i / 5;
        g.moveTo(-s * 0.4 + (s * 0.56) * p * 0.4 + s * 0.1 * p, s * 0.42 - s * 0.88 * p * 0.55);
        g.lineTo(-s * 0.4 + s * 0.3 * p, s * 0.42 - s * 0.88 * p);
      }
      g.stroke();
    } else if (kind === 'flame') {
      g.beginPath();
      g.moveTo(0, -s * 0.5);
      g.bezierCurveTo(s * 0.34, -s * 0.14, s * 0.3, s * 0.36, 0, s * 0.48);
      g.bezierCurveTo(-s * 0.3, s * 0.36, -s * 0.34, -s * 0.1, 0, -s * 0.5);
      g.stroke();
      g.beginPath(); g.arc(0, s * 0.16, s * 0.12, 0, 6.2832); g.fill();
    } else if (kind === 'drop') {
      g.beginPath();
      g.moveTo(0, -s * 0.48);
      g.bezierCurveTo(s * 0.36, -s * 0.02, s * 0.3, s * 0.44, 0, s * 0.46);
      g.bezierCurveTo(-s * 0.3, s * 0.44, -s * 0.36, -s * 0.02, 0, -s * 0.48);
      g.stroke();
    } else if (kind === 'bolt') {
      g.beginPath();
      g.moveTo(s * 0.08, -s * 0.5); g.lineTo(-s * 0.3, s * 0.06);
      g.lineTo(-s * 0.02, s * 0.06); g.lineTo(-s * 0.1, s * 0.5);
      g.lineTo(s * 0.32, -s * 0.08); g.lineTo(s * 0.02, -s * 0.08);
      g.closePath(); g.stroke();
    } else if (kind === 'twin') {
      g.beginPath(); g.moveTo(-s * 0.36, s * 0.38); g.lineTo(s * 0.1, -s * 0.38); g.stroke();
      g.beginPath(); g.moveTo(-s * 0.1, s * 0.38); g.lineTo(s * 0.36, -s * 0.38); g.stroke();
    } else if (kind === 'hammer') {
      g.beginPath(); g.moveTo(-s * 0.36, s * 0.42); g.lineTo(s * 0.12, -s * 0.1); g.stroke();
      g.beginPath(); g.rect(s * 0.02, -s * 0.46, s * 0.4, s * 0.24); g.fill();
    } else if (kind === 'ward') {
      g.beginPath();
      for (i = 0; i < 6; i++) {
        var a = Math.PI / 6 + i * Math.PI / 3;
        var px = Math.cos(a) * s * 0.44, py = Math.sin(a) * s * 0.44;
        if (i === 0) g.moveTo(px, py); else g.lineTo(px, py);
      }
      g.closePath(); g.stroke();
      g.beginPath(); g.arc(0, 0, s * 0.1, 0, 6.2832); g.fill();
    } else {
      g.beginPath(); g.arc(0, 0, s * 0.4, 0, 6.2832); g.stroke();
    }
    g.restore();
  }

  function drawCardFace(x, y, w, h, c, lift, dim, index) {
    var id = c.id, d = card(id);
    g.save();
    g.translate(x + w / 2, y + lift + h / 2);
    g.rotate(lift ? -0.01 : 0);
    // shadow
    g.shadowColor = 'rgba(0,0,0,0.55)';
    g.shadowBlur = 18;
    g.shadowOffsetY = 8;
    rr(-w / 2, -h / 2, w, h, 14);
    var face = g.createLinearGradient(0, -h / 2, 0, h / 2);
    if (dim) { face.addColorStop(0, '#2b2438'); face.addColorStop(1, '#211b2c'); }
    else { face.addColorStop(0, '#f4e9cd'); face.addColorStop(0.5, '#e9dcbb'); face.addColorStop(1, '#d9c9a4'); }
    g.fillStyle = face;
    g.fill();
    g.shadowColor = 'transparent'; g.shadowBlur = 0; g.shadowOffsetY = 0;

    var kind = d.t === 'attack' ? BLOOD : d.t === 'skill' ? '#2f8f88' : GOLD;
    g.strokeStyle = dim ? '#3b334e' : 'rgba(74,56,32,0.35)';
    g.lineWidth = 2;
    rr(-w / 2, -h / 2, w, h, 14); g.stroke();

    // art plate
    g.save();
    rr(-w / 2 + 9, -h / 2 + 9, w - 18, h * 0.46, 9);
    g.clip();
    var art = g.createLinearGradient(0, -h / 2, 0, -h / 2 + h * 0.46);
    art.addColorStop(0, dim ? '#241f31' : '#f7efd9');
    art.addColorStop(1, dim ? '#1a1626' : '#e3d4b1');
    g.fillStyle = art;
    g.fillRect(-w / 2, -h / 2, w, h * 0.5);
    g.globalAlpha = 0.16;
    g.fillStyle = kind;
    g.beginPath(); g.arc(0, -h / 2 + h * 0.23, w * 0.42, 0, 6.2832); g.fill();
    g.globalAlpha = 1;
    glyph(d.gl, 0, -h / 2 + h * 0.23, h * 0.24, dim ? '#6a6180' : kind);
    g.restore();

    // cost medallion
    g.beginPath(); g.arc(-w / 2 + 20, -h / 2 + 20, 17, 0, 6.2832);
    g.fillStyle = dim ? '#3a3150' : '#241c33'; g.fill();
    g.strokeStyle = dim ? '#4a3f66' : GOLD; g.lineWidth = 2; g.stroke();
    g.fillStyle = dim ? '#8d84a6' : GOLD;
    g.font = '700 19px ' + FONT;
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText(String(d.c), -w / 2 + 20, -h / 2 + 21);

    // name
    var nameSize = d.n.length > 10 ? 12.5 : 14;
    g.fillStyle = dim ? '#9a92b4' : '#2a2140';
    g.font = '700 ' + nameSize + 'px ' + SERIF;
    var nm = wrap(d.n, w - 18, nameSize, '700 ');
    g.fillText(nm[0], 0, -h / 2 + h * 0.52 + 8);

    // text
    g.fillStyle = dim ? '#7e7596' : '#4a3d5c';
    g.font = '400 11.5px ' + FONT;
    var lines = wrap(d.txt, w - 20, 11.5).slice(0, 4);
    for (var i = 0; i < lines.length; i++) {
      g.fillText(lines[i], 0, -h / 2 + h * 0.66 + i * 14);
    }

    // footer strip
    g.fillStyle = dim ? 'rgba(255,255,255,0.04)' : 'rgba(74,56,32,0.07)';
    rr(-w / 2 + 8, h / 2 - 22, w - 16, 14, 6); g.fill();
    g.fillStyle = dim ? '#6a6180' : kind;
    g.font = '700 9px ' + FONT;
    g.fillText(d.t === 'attack' ? 'ATTACK' : d.t === 'skill' ? 'SKILL' : 'POWER', 0, h / 2 - 14);

    g.restore();
  }

  function drawFoe(f) {
    var cx = 360, cy = 252;
    g.save();
    g.translate(cx, cy);
    var sq = 1 + (f ? f.hit * 0.08 : 0);
    g.scale(1 / sq, sq);
    // ink body
    var col = f.flash > 0 ? '#ffd0d8' : '#241a38';
    g.fillStyle = col;
    g.shadowColor = 'rgba(0,0,0,0.6)'; g.shadowBlur = 26;
    g.beginPath();
    for (var i = 0; i <= 40; i++) {
      var a = i / 40 * Math.PI * 2;
      var r = 76 + Math.sin(a * 3 + t * 1.2) * 7 + Math.sin(a * 5 - t * 0.9) * 4;
      var px = Math.cos(a) * r, py = Math.sin(a) * r * 0.92;
      if (i === 0) g.moveTo(px, py); else g.lineTo(px, py);
    }
    g.closePath(); g.fill();
    g.shadowBlur = 0;
    // eyes
    var blink = (Math.sin(t * 1.7) > 0.965) ? 0.15 : 1;
    g.fillStyle = f.flash > 0 ? '#3a1020' : '#ffd9a0';
    g.beginPath(); g.ellipse(-26, -6, 12, 16 * blink, 0, 0, 6.2832); g.fill();
    g.beginPath(); g.ellipse(26, -6, 12, 16 * blink, 0, 0, 6.2832); g.fill();
    g.fillStyle = '#1a0d1c';
    g.beginPath(); g.arc(-24, -4, 5.5, 0, 6.2832); g.fill();
    g.beginPath(); g.arc(28, -4, 5.5, 0, 6.2832); g.fill();
    // mouth: burning if on fire
    g.strokeStyle = f.burn > 0 ? '#ff8a3d' : 'rgba(255,217,160,0.5)';
    g.lineWidth = 3; g.beginPath();
    g.arc(0, 30, 22, 0.22, Math.PI - 0.22); g.stroke();
    if (f.burn > 0) {
      g.fillStyle = 'rgba(255,138,61,0.28)';
      for (var k = 0; k < 5; k++) {
        var kx = -40 + k * 20, ky = -60 - Math.sin(t * 3 + k) * 8;
        g.beginPath(); g.arc(kx, ky, 9 + Math.sin(t * 4 + k) * 3, 0, 6.2832); g.fill();
      }
    }
    g.restore();
  }

  function intentOf(f) {
    var it = f.seq[f.pos % f.seq.length];
    return it;
  }

  function drawIntent(f) {
    var it = intentOf(f);
    var x = 360, y = 372;
    var w = 232, h = 46;
    g.save();
    rr(x - w / 2, y - h / 2, w, h, 23);
    g.fillStyle = 'rgba(20,16,32,0.92)';
    g.fill();
    g.strokeStyle = 'rgba(232,196,124,0.35)'; g.lineWidth = 1.5; g.stroke();
    g.textAlign = 'left'; g.textBaseline = 'middle';
    var ix = x - w / 2 + 26;
    if (it.a) {
      glyph('sword', ix, y, 22, BLOOD);
      g.fillStyle = '#ffd9df'; g.font = '700 19px ' + FONT;
      g.textAlign = 'left';
      g.fillText(String(it.a), ix + 20, y + 1);
    } else if (it.b) {
      glyph('shield', ix, y, 22, TEAL);
      g.fillStyle = '#c6f5f0'; g.font = '700 19px ' + FONT;
      g.fillText(String(it.b), ix + 20, y + 1);
    } else if (it.burn) {
      glyph('flame', ix, y, 22, '#ff9a4d');
      g.fillStyle = '#ffd3b0'; g.font = '700 19px ' + FONT;
      g.fillText(String(it.burn), ix + 20, y + 1);
    }
    if (it.b && it.a === undefined && it.burn === undefined) {
      g.fillStyle = '#9fb9b6'; g.font = '400 13px ' + FONT;
      g.fillText('guarding', ix + 40, y + 1);
    } else if (it.a && it.b) {
      g.fillStyle = '#9fb9b6'; g.font = '400 13px ' + FONT;
      g.fillText('and ' + it.b + ' block', ix + 44, y + 1);
    } else if (it.a && it.burn) {
      g.fillStyle = '#9fb9b6'; g.font = '400 13px ' + FONT;
      g.fillText('+ ' + it.burn + ' burn', ix + 44, y + 1);
    } else if (it.a) {
      g.fillStyle = '#9a93b2'; g.font = '400 13px ' + FONT;
      g.fillText('attack', ix + 40, y + 1);
    }
    g.restore();
  }

  function drawBars() {
    var f = S.foe;
    // foe name
    g.textAlign = 'center'; g.textBaseline = 'alphabetic';
    g.fillStyle = PAPER; g.font = '400 30px ' + SERIF;
    g.fillText(f.name, 360, 132);
    // hp bar
    var bw = 380, bx = 360 - bw / 2, by = 158;
    g.fillStyle = 'rgba(255,255,255,0.08)';
    rr(bx, by, bw, 15, 7.5); g.fill();
    var p = clamp(f.hp / f.maxHp, 0, 1);
    var hp = g.createLinearGradient(bx, 0, bx + bw, 0);
    hp.addColorStop(0, '#8a2544'); hp.addColorStop(1, BLOOD);
    g.fillStyle = hp;
    rr(bx, by, Math.max(0, bw * p), 15, 7.5); g.fill();
    g.save();
    g.fillStyle = 'rgba(255,255,255,0.95)';
    g.shadowColor = 'rgba(60,10,26,0.9)'; g.shadowBlur = 6;
    g.font = '700 11px ' + FONT;
    g.fillText(f.hp + ' / ' + f.maxHp, 360, by + 12);
    g.restore();
    if (f.block > 0) {
      g.fillStyle = 'rgba(95,208,198,0.16)';
      rr(bx + bw + 10, by - 6, 54, 27, 8); g.fill();
      glyph('shield', bx + bw + 26, by + 7, 17, TEAL);
      g.fillStyle = '#bff3ee'; g.font = '700 16px ' + FONT; g.textAlign = 'left';
      g.fillText(String(f.block), bx + bw + 38, by + 13);
      g.textAlign = 'center';
    }
    if (f.burn > 0) {
      glyph('flame', bx - 24, by + 7, 18, '#ff9a4d');
      g.fillStyle = '#ffb877'; g.font = '700 15px ' + FONT;
      g.fillText(String(f.burn), bx - 42, by + 13);
    }
  }

  function drawPlayerPanel() {
    function bar(x, y, w, label, val, max, col) {
      g.textAlign = 'left'; g.textBaseline = 'middle';
      g.fillStyle = MUTED; g.font = '600 11px ' + FONT;
      g.fillText(label, x, y - 12);
      g.fillStyle = 'rgba(255,255,255,0.07)';
      rr(x, y, w, 12, 6); g.fill();
      g.fillStyle = col;
      rr(x, y, Math.max(0, w * clamp(val / max, 0, 1)), 12, 6); g.fill();
      g.fillStyle = '#efe3c6'; g.font = '600 11px ' + FONT;
      g.fillText(val + ' / ' + max, x + w + 10, y + 6);
    }
    bar(64, 508, 250, 'VITALITY', S.hp, S.maxHp, '#69c46f');
    // block badge
    g.strokeStyle = 'rgba(95,208,198,0.5)';
    g.fillStyle = 'rgba(95,208,198,0.10)';
    rr(430, 486, 84, 46, 10); g.fill(); g.stroke();
    glyph('shield', 452, 509, 20, TEAL);
    g.fillStyle = '#c9f6f1'; g.font = '700 20px ' + FONT; g.textAlign = 'left'; g.textBaseline = 'middle';
    g.fillText(String(S.block), 468, 510);
    // energy orbs
    for (var i = 0; i < 3; i++) {
      var cx = 64 + 22 + i * 40;
      g.beginPath(); g.arc(cx, 566, 12, 0, 6.2832);
      if (i < S.energy) {
        g.fillStyle = GOLD; g.fill();
        g.shadowColor = GOLD; g.shadowBlur = 16; g.fill(); g.shadowBlur = 0;
      } else {
        g.strokeStyle = 'rgba(232,196,124,0.28)'; g.lineWidth = 1.6; g.stroke();
      }
    }
    g.fillStyle = MUTED; g.font = '600 11px ' + FONT;
    g.fillText('ENERGY', 60, 590);
    // pile counts
    g.textAlign = 'right';
    g.fillStyle = MUTED; g.font = '600 11px ' + FONT;
    g.fillText('DRAW ' + S.draw.length, 660, 508);
    g.fillText('DISCARD ' + S.disc.length, 660, 530);
    g.fillText('TURN ' + S.turn, 660, 560);
    if (S.burn > 0) {
      glyph('flame', 590, 590, 16, '#ff9a4d');
      g.fillStyle = '#ffb877'; g.font = '700 14px ' + FONT;
      g.fillText(String(S.burn), 622, 594);
    }
    g.textAlign = 'left';
    // log
    g.font = '400 13px ' + FONT;
    for (var k = 0; k < Math.min(2, log.length); k++) {
      g.globalAlpha = k === 0 ? 0.95 : 0.5;
      g.fillStyle = log[k].c;
      g.fillText(log[k].t, 64, 630 + k * 20);
    }
    g.globalAlpha = 1;
  }

  var CARD_W = 126, CARD_H = 190;
  var handBoxes = [], endBox = null, rewardBoxes = [], menuBoxes = [];

  function handLayout() {
    handBoxes = [];
    var n = S.hand.length;
    if (!n) return;
    var gap = 8;
    var total = n * CARD_W + (n - 1) * gap;
    if (total > 660) { gap = Math.max(-18, (660 - n * CARD_W) / (n - 1)); total = n * CARD_W + (n - 1) * gap; }
    var x0 = (W - total) / 2;
    var baseY = 690;
    for (var i = 0; i < n; i++) {
      var lift = 0;
      if (screen === 'duel') {
        var c = card(S.hand[i].id);
        if (c.c > S.energy) lift = 0;
        if (hover === i) lift = 18;
      }
      handBoxes.push({ x: x0 + i * (CARD_W + gap), y: baseY - lift, w: CARD_W, h: CARD_H, lift: 0, i: i });
    }
  }

  function drawHand() {
    if (!S.hand.length) {
      g.textAlign = 'center';
      g.fillStyle = 'rgba(200,190,220,0.35)';
      g.font = '400 15px ' + FONT;
      g.fillText('no cards in hand', 360, 900);
      return;
    }
    for (var i = 0; i < handBoxes.length; i++) {
      var b = handBoxes[i], c = S.hand[i];
      if (!c) continue;
      var d = card(c.id);
      var dim = d.c > S.energy;
      drawCardFace(b.x, b.y, b.w, b.h, c, 0, dim, i);
      if (dim) {
        g.save();
        rr(b.x, b.y, b.w, b.h, 14); g.clip();
        g.fillStyle = 'rgba(10,8,18,0.45)';
        g.fillRect(b.x, b.y, b.w, b.h);
        g.restore();
      }
    }
  }

  function drawEndTurn() {
    var w = 300, h = 58, x = (W - w) / 2, y = 908;
    endBox = { x: x, y: y, w: w, h: h };
    var active = screen === 'duel' && S.phase === 'player' && !S.over;
    g.save();
    rr(x, y, w, h, 14);
    var grd = g.createLinearGradient(x, y, x + w, y + h);
    if (active) { grd.addColorStop(0, '#2a2140'); grd.addColorStop(1, '#3b2d55'); }
    else { grd.addColorStop(0, '#1b1728'); grd.addColorStop(1, '#1b1728'); }
    g.fillStyle = grd; g.fill();
    g.strokeStyle = active ? 'rgba(232,196,124,0.7)' : 'rgba(255,255,255,0.10)';
    g.lineWidth = 1.5; g.stroke();
    g.fillStyle = active ? PAPER : '#5a5273';
    g.font = '700 17px ' + FONT;
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('END TURN', x + w / 2 - 8, y + h / 2 + 1);
    g.strokeStyle = active ? GOLD : '#4a4360';
    g.beginPath(); g.moveTo(x + w - 54, y + h / 2); g.lineTo(x + w - 34, y + h / 2);
    g.moveTo(x + w - 40, y + h / 2 - 6); g.lineTo(x + w - 34, y + h / 2);
    g.lineTo(x + w - 40, y + h / 2 + 6); g.stroke();
    g.restore();
  }

  function drawPiles() {
    function pile(x, y, n, label) {
      for (var i = 2; i >= 0; i--) {
        g.save();
        rr(x - 40 + i * 2, y - 54 + i * 3, 80, 108, 10);
        g.fillStyle = i === 0 ? '#241c33' : '#1c1628';
        g.fill();
        g.strokeStyle = i === 0 ? 'rgba(232,196,124,0.45)' : 'rgba(255,255,255,0.08)';
        g.lineWidth = 1.2; g.stroke();
        g.restore();
      }
      g.textAlign = 'center'; g.textBaseline = 'top';
      g.fillStyle = '#8b84a8'; g.font = '600 10px ' + FONT;
      g.fillText(label, x, y + 60);
      g.fillStyle = PAPER; g.font = '700 16px ' + FONT;
      g.fillText(String(n), x, y + 78);
    }
    pile(112, 1030, S.draw.length, 'DRAW');
    pile(W - 112, 1030, S.disc.length, 'DISCARD');
    if (S.exhaust.length) pile(W / 2, 1030, S.exhaust.length, 'EXHAUSTED');
    g.textAlign = 'center'; g.textBaseline = 'alphabetic';
    g.fillStyle = 'rgba(160,152,190,0.55)';
    g.font = '400 13px ' + FONT;
    g.fillText('three energy a turn · block is spent by your next turn', 360, 1180);
    g.fillText('burn works at the start of the creature\u2019s turn', 360, 1202);
  }

  function drawReward() {
    g.textAlign = 'center'; g.textBaseline = 'alphabetic';
    g.fillStyle = GOLD; g.font = '400 16px ' + FONT;
    g.save();
    g.translate(360, 140); g.letterSpacing = '';
    g.fillText('D U E L   W O N', 0, 0);
    g.restore();
    g.fillStyle = PAPER; g.font = '400 34px ' + SERIF;
    g.fillText('Add one card to your deck', 360, 192);
    if (S.healAfter) {
      g.fillStyle = '#8be08b'; g.font = '400 15px ' + FONT;
      g.fillText('camp: you recover ' + S.healAfter + ' vitality', 360, 222);
    }
    g.fillStyle = MUTED; g.font = '400 14px ' + FONT;
    g.fillText('duel ' + (S.stage + 2) + ' of 9 is waiting', 360, 250);

    rewardBoxes = [];
    var w = 176, h = 260, gap = 26;
    var total = 3 * w + 2 * gap, x0 = (W - total) / 2, y = 330;
    for (var i = 0; i < S.reward.length; i++) {
      var id = S.reward[i];
      rewardBoxes.push({ x: x0 + i * (w + gap), y: y, w: w, h: h, i: i });
      drawCardFace(x0 + i * (w + gap), y, w, h, { id: id }, 0, false, i);
    }
    // skip
    var sw = 220, sx = (W - sw) / 2, sy = y + h + 46;
    endBox = { x: sx, y: sy, w: sw, h: 54, skip: true };
    rr(sx, sy, sw, 54, 12);
    g.fillStyle = 'rgba(255,255,255,0.05)'; g.fill();
    g.strokeStyle = 'rgba(255,255,255,0.14)'; g.stroke();
    g.fillStyle = '#a79fc0'; g.font = '600 15px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('Skip and keep the deck thin', sx + sw / 2, sy + 28);
  }

  function drawMenu() {
    g.textAlign = 'center';
    g.fillStyle = GOLD; g.font = '400 15px ' + FONT;
    g.fillText('A  D E C K B U I L D I N G  D U E L', 360, 300);
    g.fillStyle = PAPER; g.font = '400 92px ' + SERIF;
    g.fillText('Vellum', 360, 400);
    g.strokeStyle = 'rgba(232,196,124,0.4)';
    g.beginPath(); g.moveTo(200, 428); g.lineTo(520, 428); g.stroke();
    g.fillStyle = '#b7afca'; g.font = '400 18px ' + FONT;
    g.fillText('Nine duels against ink.', 360, 470);
    g.fillText('Nine choices that make your deck.', 360, 500);

    var bw = 320, bh = 62, bx = (W - bw) / 2, by = 600;
    menuBoxes = [{ x: bx, y: by, w: bw, h: bh }];
    rr(bx, by, bw, bh, 16);
    var grd = g.createLinearGradient(bx, by, bx + bw, by + bh);
    grd.addColorStop(0, '#e8c47c'); grd.addColorStop(1, '#c99a4f');
    g.fillStyle = grd; g.fill();
    g.fillStyle = '#231a10'; g.font = '700 20px ' + FONT;
    g.textBaseline = 'middle';
    g.fillText('Begin the run', 360, by + 32);

    g.textBaseline = 'alphabetic';
    g.fillStyle = '#8b84a8'; g.font = '400 15px ' + FONT;
    g.fillText('Tap a card to play it · three energy a turn', 360, 720);
    g.fillText('block is spent by your next turn, burn keeps ticking', 360, 748);
    g.fillStyle = '#5f5878'; g.font = '400 13px ' + FONT;
    g.fillText('best run ' + best, 360, 795);

    // decorative cards
    for (var i = 0; i < 3; i++) {
      var ids = ['strike', 'guard', 'brand'];
      var ang = (i - 1) * 0.16;
      g.save();
      g.translate(360 + (i - 1) * 92, 940);
      g.rotate(ang);
      g.globalAlpha = 0.9;
      drawCardFace(-58, -88, 116, 176, { id: ids[i] }, 0, false, i);
      g.restore();
    }
    g.globalAlpha = 1;
  }

  function drawBanner() {
    if (!banner.life) return;
    var a = 1 - banner.age / banner.life;
    if (a <= 0) return;
    g.save();
    g.globalAlpha = Math.min(1, a * 2.4);
    g.fillStyle = banner.color;
    g.font = '400 20px ' + FONT;
    g.textAlign = 'center';
    g.fillText(banner.text, 360, 700);
    g.restore();
  }

  function draw() {
    g.clearRect(0, 0, W, H);
    bg();
    g.save();
    if (shakeT > 0) g.translate((Math.random() - 0.5) * shakeT, (Math.random() - 0.5) * shakeT);

    if (screen === 'menu') {
      drawMenu();
    } else if (screen === 'duel' || screen === 'done') {
      if (S && S.foe) {
        g.textAlign = 'center';
        g.fillStyle = '#6f6790'; g.font = '600 12px ' + FONT;
        g.fillText('D U E L  ' + (S.stage + 1) + '  O F  9', 360, 72);
        drawBars();
        drawFoe(S.foe);
        drawIntent(S.foe);
        drawPlayerPanel();
        handLayout();
        drawHand();
        drawEndTurn();
        drawPiles();
        drawBanner();
      }
    } else if (screen === 'reward') {
      drawReward();
    }

    // floating text
    for (var i = floats.length - 1; i >= 0; i--) {
      var f = floats[i], a = 1 - f.age / f.life;
      g.globalAlpha = a;
      g.fillStyle = f.c;
      g.font = '800 ' + f.size + 'px ' + FONT;
      g.textAlign = 'center';
      g.fillText(f.text, f.x, f.y - (1 - a) * 44);
      g.globalAlpha = 1;
    }
    g.restore();
  }

  /* ------------------------------------------------------------------ input */
  var pointer = { down: false, x: 0, y: 0 };

  function canvasPoint(e) {
    var r = cv.getBoundingClientRect();
    return { x: (e.clientX - r.left) / r.width * W, y: (e.clientY - r.top) / r.height * H };
  }

  function inside(b, p) { return b && p.x >= b.x && p.x <= b.x + b.w && p.y >= b.y && p.y <= b.y + b.h; }

  function hitCard(p) {
    // topmost first
    for (var i = handBoxes.length - 1; i >= 0; i--) {
      if (inside(handBoxes[i], p)) return i;
    }
    return -1;
  }

  cv.addEventListener('pointerdown', function (e) {
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    var p = canvasPoint(e);
    if (screen === 'menu') {
      for (var m = 0; m < menuBoxes.length; m++) {
        if (inside(menuBoxes[m], p)) { newRun(); K.fx('place'); return; }
      }
      newRun();
      return;
    }
    if (screen === 'reward') {
      for (var i = 0; i < rewardBoxes.length; i++) {
        if (inside(rewardBoxes[i], p)) { takeReward(i); return; }
      }
      if (inside(endBox, p)) skipReward();
      return;
    }
    if (screen === 'duel') {
      var ci = hitCard(p);
      if (ci >= 0) { play(ci); return; }
      if (inside(endBox, p)) endTurn();
    }
  }, { passive: true });

  cv.addEventListener('pointermove', function (e) {
    if (screen !== 'duel') return;
    var p = canvasPoint(e);
    hover = hitCard(p);
    cv.style.cursor = hover >= 0 ? 'pointer' : 'default';
  });

  cv.addEventListener('pointerleave', function () { hover = -1; });

  window.addEventListener('keydown', function (e) {
    if (e.code === 'Space' || e.code === 'Enter') {
      e.preventDefault();
      if (screen === 'menu') { newRun(); return; }
      if (screen === 'reward') { skipReward(); return; }
      endTurn();
      return;
    }
    if (e.code === 'KeyR') { newRun(); return; }
    var m = /^Digit([1-9])$/.exec(e.code);
    if (m && screen === 'duel') play(parseInt(m[1], 10) - 1);
  });

  var ag = document.getElementById('again');
  if (ag) ag.addEventListener('click', function (e) { e.preventDefault(); if (ov) ov.classList.add('hide'); newRun(); });

  /* ------------------------------------------------------------------- loop */
  var last = 0;
  function tick(dt) {
    t += dt;
    if (S && S.foe) {
      S.foe.flash = Math.max(0, S.foe.flash - dt);
      S.foe.hit = Math.max(0, S.foe.hit - dt * 5);
    }
    if (shakeT > 0) shakeT = Math.max(0, shakeT - dt * 60);
    banner.age += dt;
    if (banner.age > banner.life) banner.life = 0;
    for (var i = floats.length - 1; i >= 0; i--) {
      floats[i].age += dt;
      if (floats[i].age >= floats[i].life) floats.splice(i, 1);
    }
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
  function handIds() { return S ? S.hand.map(function (c) { return c.id; }) : []; }

  window.MDN = {
    cards: function () { return Object.keys(CARDS); },
    deck: function () { return S ? S.deck.map(function (c) { return c.id; }) : []; },
    hand: function () { return handIds(); },
    handEnergy: function () {
      if (!S) return [];
      return S.hand.map(function (c) { return CARDS[c.id].c; });
    },
    state: function () {
      if (!S) return { screen: screen };
      return {
        screen: screen, stage: S.stage, stageName: S.foe ? S.foe.name : '',
        hp: S.hp, maxHp: S.maxHp, block: S.block, energy: S.energy,
        burn: S.burn || 0, turn: S.turn, phase: S.phase,
        foe: S.foe ? { name: S.foe.name, hp: S.foe.hp, maxHp: S.foe.maxHp,
                       block: S.foe.block, burn: S.foe.burn,
                       intent: intentOf(S.foe) } : null,
        hand: handIds(), draw: S.draw.length, disc: S.disc.length,
        deckSize: S.deck.length, reward: S.reward, played: S.played,
        dmgDealt: Math.round(S.dmgDealt),
        score: scoreOf(false), final: S.finalScore || 0, best: best,
        overlay: ov ? !ov.classList.contains('hide') : false
      };
    },
    start: function () { if (ov) ov.classList.add('hide'); newRun(); return this.state(); },
    play: function (i) { return play(i); },
    endTurn: function () { return endTurn(); },
    setEnergy: function (n) { if (S) S.energy = n; return S ? S.energy : 0; },
    setHp: function (n) { if (S) S.hp = n; tickHud(); return S ? S.hp : 0; },
    give: function (id) { if (S && CARDS[id]) { S.hand.push(mk(id)); return true; } return false; },
    addToDeck: function (id) { if (S && CARDS[id]) { S.deck.push(mk(id)); return S.deck.length; } return 0; },
    killFoe: function () { if (S && S.foe) { S.foe.hp = 0; winFight(); } return this.state(); },
    hurtFoe: function (n) { if (S) hurtFoe(n, 'test'); return this.state(); },
    hurtPlayer: function (n) { if (S) hurtPlayer(n, 'test'); return this.state(); },
    reward: function (i) { return takeReward(i); },
    skipReward: function () { return skipReward(); },
    win: function () {
      if (!S) return;
      S.stage = FOES.length - 1;
      if (S.foe) S.foe.hp = 1;
      S.over = false;
      winFight();
      return this.state();
    },
    lose: function () { if (S) { S.hp = 0; defeat(); } return this.state(); },
    shuffleTest: function () {
      if (!S) return null;
      var before = S.draw.length + S.disc.length;
      S.draw = []; S.disc = shuffle(S.disc);
      drawTo(5);
      return { before: before, hand: handIds(), draw: S.draw.length, disc: S.disc.length };
    }
  };

  tickHud();
  requestAnimationFrame(frame);
})();
