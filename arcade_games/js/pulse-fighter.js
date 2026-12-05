/* Pulse Fighter — a real one-on-one duel.
 *   Move: A/D or ←/→ (or hold the left/right of the arena)
 *   Punch: J (or the PUNCH pad)   Kick: K (or the KICK pad)
 *   Block: L held (or the BLOCK pad)   Pulse: O when the meter is full
 * A perfect block (raised in the last moment) staggers the rival.
 * Best of three rounds, 60 seconds each. */
(function () {
  'use strict';

  var K = window.Kit;
  var cv = document.getElementById('c'), x = cv.getContext('2d');
  var W = 720, H = 1180;
  cv.width = W; cv.height = H;

  var scoreEl = document.getElementById('score');
  var hpEl = document.getElementById('lives');
  var bestEl = document.getElementById('best');
  var ov = document.getElementById('ov'), ovScore = document.getElementById('ovScore');
  var ovTitle = document.getElementById('ovTitle');
  var again = document.getElementById('again');

  var GROUND = 900;
  var LEFT = 96, RIGHT = W - 96;

  var P, F, score, best, round, wins, losses, phase, pauseT, endKind;
  var msg, msgT, clock, timeLeft, combo, comboT, meter, overlayT;
  var keys = {}, pads = { left: false, right: false, block: false };

  best = 0;
  try { best = parseInt(localStorage.getItem('mdn:fighter:best') || '0', 10) || 0; } catch (e) { best = 0; }

  function newFighter(x0, face, hp) {
    return {
      x: x0, y: GROUND, hp: hp, maxhp: hp, face: face,
      vx: 0, state: 'idle', t: 0, hitDone: false, hurt: 0,
      block: 0, blockT: 0, stagger: 0, walk: 0, down: 0,
      mode: 'punch', think: 0.8, push: 0
    };
  }

  function hud() {
    scoreEl.textContent = String(score);
    hpEl.textContent = String(Math.max(0, Math.round(P ? P.hp : 0)));
    bestEl.textContent = String(best);
  }

  function resetRound() {
    P = newFighter(250, 1, 100);
    F = newFighter(500, -1, 100);
    clock = 60; timeLeft = 0; combo = 0; comboT = 0;
    if (meter == null) meter = 0;
    P.state = F.state = 'idle';
    hud();
  }

  function reset() {
    score = 0; round = 1; wins = 0; losses = 0; meter = 0;
    phase = 'intro'; overlayT = 0; pauseT = 0.9; endKind = '';
    msg = 'ROUND 1'; msgT = 0.9;
    resetRound();
    ov.classList.add('hide');
    K.reset();
  }

  function showMsg(text, t) { msg = text; msgT = t || 1.1; }

  /* ---------------- player actions ---------------- */
  function canAct(f) {
    return phase === 'fight' && f.hp > 0 && (f.state === 'idle' || f.state === 'walk');
  }

  function attack(f, kind) {
    if (!canAct(f)) return;
    f.state = kind === 'kick' ? 'kick' : kind === 'special' ? 'special' : 'punch';
    f.t = 0; f.hitDone = false; f.hits = 0; f.vx = 0;
    if (kind === 'kick') K.tone(150, 0.16, { type: 'sawtooth', to: 320, vol: 0.2 });
    else if (kind === 'special') { K.tone(300, 0.3, { type: 'square', to: 900, vol: 0.22 }); K.shake(6); }
    else K.tone(520, 0.05, { type: 'square', to: 760, vol: 0.14 });
  }

  function specialReady() { return meter >= 100; }
  function doSpecial() {
    if (!specialReady() || !canAct(P)) return;
    meter = 0; hud();
    attack(P, 'special');
    showMsg('PULSE', 0.7);
    K.fx('perfect');
  }

  /* attack timings: startup, active, total, reach, damage */
  var ATK = {
    punch: { hit: 0.09, dur: 0.30, reach: 168, dmg: 7, push: 16 },
    kick: { hit: 0.19, dur: 0.48, reach: 214, dmg: 14, push: 30 },
    special: { hit: 0.14, dur: 0.78, reach: 196, dmg: 8, push: 20 }
  };

  function landHit(att, def, kind) {
    var a = ATK[kind];
    var gap = Math.abs(def.x - att.x);
    if (gap > a.reach || def.hp <= 0) return false;
    if (def.state === 'ko') return false;

    var dmg = a.dmg;
    var blocked = def.block > 0 && facing(def, att);
    if (blocked) {
      if (def.blockT > 0.30) {
        // perfect: guard breaks
        deff_stagger(def, att);
        dmg = 0;
        def.hp -= 1;
        if (att === P) { score += 25; meter = Math.min(100, meter + 22); }
        K.fx('perfect'); K.shake(6);
        K.pop(def.x, def.y - 300, 'PERFECT', '#8ef0c0', 30);
        K.burst(def.x + def.face * 20, def.y - 210, 16, { color: '#8ef0c0', speed: 7, life: 0.5 });
      } else {
        dmg = Math.max(1, Math.round(a.dmg * 0.25));
        def.hp -= dmg;
        K.fx('place'); K.shake(3);
        K.pop(def.x, def.y - 280, 'BLOCK', '#38e8ff', 22);
        K.burst(def.x + def.face * 24, def.y - 220, 6, { color: '#38e8ff', speed: 4, life: 0.3 });
      }
    } else {
      var vuln = def.state === 'stagger' || def.state === 'hurt' ? 1.4 : 1;
      dmg = Math.round(dmg * vuln);
      def.hp -= dmg;
      def.hurt = 0.28;
      def.state = 'hurt'; def.t = 0;
      def.vx = att.face * a.push * 5;
      if (att === P) {
        score += dmg * 2;
        combo += 1; comboT = 1.6;
        meter = Math.min(100, meter + 8);
        if (combo >= 3) {
          score += combo * 2;
          K.pop(P.x, P.y - 340, 'x' + combo, '#ffd166', 28);
          K.fx('point');
        }
        K.pop(def.x, def.y - 260, '-' + dmg, '#ffffff', 24);
      }
      K.fx('hit');
      K.shake(dmg > 10 ? 12 : 6);
      K.haptic(dmg > 10 ? 24 : 10);
      K.burst(def.x + att.face * 30, def.y - 220, 12, { color: '#ff4d6d', speed: 6, life: 0.45 });
    }
    hud();
    return true;
  }

  function deff_stagger(def, att) {
    def.state = 'stagger'; def.t = 0; def.stagger = 1.15;
    def.block = 0; def.blockT = 0;
    def.vx = att.face * 60;
  }

  function facing(a, b) { return (b.x - a.x) * a.face > 0; }

  var SPECIAL_AT = [0.14, 0.32, 0.50];

  function updateAttack(f, foe, dt) {
    var kind = f.state;
    if (kind === 'special') {
      f.t += dt;
      if (f.hits == null) f.hits = 0;
      while (f.hits < 3 && f.t >= SPECIAL_AT[f.hits]) {
        f.hits += 1;
        if (foe.hp > 0) landHit(f, foe, 'special');
      }
      if (f.t >= 0.78) { f.state = 'idle'; f.t = 0; }
      return;
    }
    var a = ATK[kind];
    f.t += dt;
    if (f.hitDone) {
      /* nothing to do until the animation ends */
    } else if (f.t >= a.hit) {
      f.hitDone = true;
      if (Math.abs(foe.x - f.x) < a.reach && foe.hp > 0) landHit(f, foe, kind);
    }
    if (f.t >= a.dur) { f.state = 'idle'; f.t = 0; }
  }

  /* ---------------- rival AI ---------------- */
  function aiStep(dt) {
    if (F.state === 'ko' || F.hp <= 0) return;
    if (F.state === 'hurt') { F.t += dt; if (F.t > 0.29) { F.state = 'idle'; F.t = 0; F.think = 0.18; } return; }
    if (F.state === 'stagger') { F.t += dt; if (F.t > F.stagger) { F.state = 'idle'; F.t = 0; F.think = 0.1; } return; }
    if (F.state === 'punch' || F.state === 'kick') { updateAttack(F, P, dt); return; }

    var gap = P.x - F.x;
    var dist = Math.abs(gap);
    F.face = gap >= 0 ? 1 : -1;

    var want = 150 + (round - 1) * 6;
    if (dist > want + 40) F.x += Math.sign(gap) * 190 * dt;
    else if (dist < want - 60) F.x -= Math.sign(gap) * 130 * dt;

    F.think -= dt;
    if (F.think <= 0) {
      var r = Math.random();
      if (dist < 235 && r < 0.62) { F.mode = r < 0.34 ? 'kick' : 'punch'; attack(F, F.mode); F.think = 0.7; }
      else if (dist < 260 && P.state !== 'idle' && P.state !== 'walk' && r < 0.86) { F.block = 0.45; F.blockT = 0.45; F.think = 0.5; }
      else F.think = 0.22 + Math.random() * 0.4;
    }
    F.x = Math.max(LEFT, Math.min(RIGHT, F.x));
  }

  /* ---------------- round flow ---------------- */
  function endRound(win) {
    phase = 'ko'; pauseT = 1.7; endKind = win ? 'win' : 'lose';
    showMsg(win ? 'K.O.' : 'YOU ARE DOWN', 1.6);
    var loser = win ? F : P;
    loser.state = 'ko'; loser.t = 0;
    if (win) { score += 120; K.fx('perfect'); K.shake(18); }
    else { K.fx('lose'); K.shake(20); }
    if (win) wins += 1; else losses += 1;
    hud();
  }

  function finishMatch(win) {
    phase = 'over';
    timerRunning = false;
    if (win) { score += 200; K.fx('perfect'); }
    if (score > best) {
      best = score;
      try { localStorage.setItem('mdn:fighter:best', String(best)); } catch (e) {}
    }
    hud();
    ovTitle.textContent = win ? 'Match won' : 'Knocked out';
    ovScore.textContent = String(score);
    ov.classList.remove('hide');
  }

  var timerRunning = false;

  function step(dt) {
    if (msgT > 0) msgT -= dt;
    if (phase === 'intro') {
      pauseT -= dt;
      P.block = 0; F.block = 0;
      if (pauseT <= 0) { phase = 'fight'; showMsg('FIGHT', 0.7); timerRunning = true; }
      return;
    }
    if (phase === 'ko') {
      pauseT -= dt;
      if (endKind === 'win') F.t += dt; else P.t += dt;
      if (pauseT <= 0) {
        if (wins >= 2) finishMatch(true);
        else if (losses >= 2) finishMatch(false);
        else {
          round += 1; phase = 'intro'; pauseT = 0.9;
          resetRound(); showMsg('ROUND ' + round, 0.9);
        }
      }
      return;
    }
    if (phase !== 'fight') return;

    if (timerRunning) {
      clock -= dt;
      if (clock <= 0) { clock = 0; endRound(P.hp >= F.hp); return; }
    }
    if (comboT > 0) { comboT -= dt; if (comboT <= 0) combo = 0; }
    if (P.hurt > 0) P.hurt = Math.max(0, P.hurt - dt);
    if (F.hurt > 0) F.hurt = Math.max(0, F.hurt - dt);
    if (P.block > 0) P.block = Math.max(0, P.block - dt);
    if (F.block > 0) F.block = Math.max(0, F.block - dt);

    var gap = F.x - P.x;
    P.face = gap >= 0 ? 1 : -1;

    /* block (hold): the first instant of the guard is the perfect window */
    if (P.blockT > 0) P.blockT = Math.max(0, P.blockT - dt);
    if (canAct(P)) {
      var wantBlock = !!(pads.block || keys.block);
      if (wantBlock) {
        if (P.blockT <= 0 && P.block <= 0) P.blockT = 0.42;
        P.block = 0.1;
      } else { P.block = 0; P.blockT = 0; }
      var mv = wantBlock ? 0 : (keys.left || pads.left ? -1 : 0) + (keys.right || pads.right ? 1 : 0);
      if (P.state === 'idle' && mv) P.state = 'walk';
      if (P.state === 'walk' && !mv) P.state = 'idle';
      P.vx = mv * 250;
    }
    P.x += P.vx * dt;
    if (Math.abs(P.vx) > 10) P.walk += dt * 11 * Math.sign(P.vx * P.face || 1);

    /* knockback / friction */
    if (P.state === 'hurt' || P.state === 'stagger') { P.x += P.vx * dt; P.vx *= 0.86; }
    if (F.state === 'hurt' || F.state === 'stagger') { F.x += F.vx * dt; F.vx *= 0.86; }

    P.x = Math.max(LEFT, Math.min(RIGHT, P.x));
    F.x = Math.max(LEFT, Math.min(RIGHT, F.x));

    if (P.state === 'punch' || P.state === 'kick' || P.state === 'special') updateAttack(P, F, dt);
    if (P.state === 'hurt') { P.t += dt; if (P.t > 0.29) { P.state = 'idle'; P.t = 0; } }
    if (P.state === 'stagger') { P.t += dt; if (P.t > P.stagger) { P.state = 'idle'; P.t = 0; } }

    aiStep(dt);

    if (F.hp <= 0 && phase === 'fight') endRound(true);
    else if (P.hp <= 0 && phase === 'fight') endRound(false);
  }

  /* ---------------- drawing ---------------- */
  function limb(x1, y1, x2, y2, w, col) {
    x.strokeStyle = col; x.lineWidth = w;
    x.beginPath(); x.moveTo(x1, y1); x.lineTo(x2, y2); x.stroke();
  }

  function poseOf(f) {
    var t = f.state === 'idle' ? performance.now() / 1000 : f.t;
    var bob = f.state === 'idle' ? Math.sin(t * 2.6) * 3 : 0;
    var p = {
      lean: 0, hipY: -128 + bob, chestY: -244 + bob, headY: -286 + bob,
      fa: [56, -214], fe: [34, -190], ba: [26, -206], be: [6, -188],
      fl: [38, 0], fk: [30, -64], bl: [-36, 0], bk: [-26, -66],
      fist: 10, foot: 12
    };
    if (f.state === 'walk') {
      var s = Math.sin(f.walk), c = Math.cos(f.walk);
      p.fl = [38 + c * 30, 0]; p.fk = [28 + c * 22, -62];
      p.bl = [-36 - c * 30, 0]; p.bk = [-26 - c * 22, -64];
      p.hipY += Math.abs(s) * -3; p.chestY += Math.abs(s) * -3; p.headY += Math.abs(s) * -3;
      p.fa = [50 + s * 8, -212]; p.ba = [22 - s * 8, -204];
    } else if (f.state === 'punch') {
      var k = Math.min(1, f.t / 0.13);
      var back = Math.min(1, Math.max(0, (f.t - 0.2) / 0.1));
      var ext = k * (1 - back);
      p.fa = [56 + ext * 96, -216 - ext * 6]; p.fe = [34 + ext * 56, -198];
      p.ba = [26 - ext * 26, -206]; p.be = [6 - ext * 12, -192];
      p.lean = ext * 0.12;
      p.fist = 11;
    } else if (f.state === 'kick') {
      var kk = Math.min(1, f.t / 0.2);
      var rb = Math.min(1, Math.max(0, (f.t - 0.32) / 0.16));
      var e = kk * (1 - rb);
      p.fk = [30 + e * 96, -64 - e * 66]; p.fl = [38 + e * 168, -e * 66];
      p.bk = [-30 - e * 10, -66];
      p.fa = [48 - e * 10, -208]; p.fe = [30, -186];
      p.lean = -0.16 * e;
      p.foot = 14;
    } else if (f.state === 'block') {
      p.fa = [40, -268]; p.fe = [26, -222];
      p.ba = [16, -262]; p.be = [8, -226];
      p.lean = -0.05;
    } else if (f.state === 'hurt') {
      p.lean = -0.3; p.headY = -272; p.chestY = -236;
      p.fa = [30, -190]; p.ba = [-16, -186];
      p.fist = 11;
    } else if (f.state === 'stagger') {
      var wob = Math.sin(f.t * 22) * 0.09;
      p.lean = -0.26 + wob; p.headY = -268;
      p.fa = [40, -180]; p.ba = [-20, -176];
      p.fl = [48, 0]; p.bl = [-48, 0];
    } else if (f.state === 'ko') {
      var fall = Math.min(1, f.t / 0.7);
      p.lean = -1.35 * fall; p.hipY = -60 * (1 - fall) - 8;
      p.headY = p.chestY; p.fa = [30, -180]; p.ba = [-10, -176];
      p.fl = [60, 0]; p.bl = [-40, 0];
    }
    if (f.block > 0 && (f.state === 'idle' || f.state === 'walk')) {
      p.fa = [40, -268]; p.fe = [26, -222];
      p.ba = [16, -262]; p.be = [8, -226];
      p.fl = [30, 0]; p.bl = [-30, 0];
    }
    return p;
  }

  function drawFighter(f, col, col2) {
    var p = poseOf(f);
    var flash = f.hurt > 0 && Math.floor(f.hurt * 30) % 2 === 0;
    var main = flash ? '#ffffff' : col;

    x.save();
    x.translate(f.x, f.y + (f.state === 'ko' ? 0 : 0));

    /* shadow */
    x.fillStyle = 'rgba(0,0,0,.5)';
    x.beginPath(); x.ellipse(0, 4, 62, 15, 0, 0, 6.2832); x.fill();

    x.scale(f.face, 1);
    x.rotate(p.lean * 0.55);

    /* back limbs first */
    x.lineCap = 'round'; x.lineJoin = 'round';
    x.shadowColor = col; x.shadowBlur = 18;
    limb(0, -128, p.bk[0], p.bk[1], 19, '#0b0a1c');
    limb(p.bk[0], p.bk[1], p.bl[0], p.bl[1], 17, col2);
    limb(0, -238, p.be[0], p.be[1], 16, '#0b0a1c');
    limb(p.be[0], p.be[1], p.ba[0], p.ba[1], 14, col2);
    x.beginPath(); x.fillStyle = col2; x.arc(p.ba[0], p.ba[1], 9, 0, 6.2832); x.fill();

    /* torso */
    x.shadowBlur = 26;
    x.fillStyle = flash ? '#ffffff' : '#0d0b24';
    x.strokeStyle = main; x.lineWidth = 5;
    x.beginPath();
    var top = p.chestY, bot = p.hipY;
    if (x.roundRect) x.roundRect(-36, top, 72, bot - top + 10, 20); else x.rect(-36, top, 72, bot - top + 10);
    x.fill(); x.stroke();

    /* chest core */
    x.fillStyle = main; x.globalAlpha = 0.85;
    x.beginPath(); x.arc(4, top + 44, 8, 0, 6.2832); x.fill();
    x.globalAlpha = 1;

    /* head */
    x.fillStyle = '#0d0b24'; x.strokeStyle = main; x.lineWidth = 5;
    x.beginPath(); x.arc(0, p.headY, 31, 0, 6.2832); x.fill(); x.stroke();
    /* visor */
    x.fillStyle = main; x.globalAlpha = 0.95;
    x.beginPath(); x.ellipse(8, p.headY - 3, 15, 7, 0, 0, 6.2832); x.fill();
    x.globalAlpha = 1;

    /* front limbs */
    limb(0, -128, p.fk[0], p.fk[1], 20, '#0b0a1c');
    limb(p.fk[0], p.fk[1], p.fl[0], p.fl[1], 18, col2);
    limb(0, -238, p.fe[0], p.fe[1], 17, '#0b0a1c');
    limb(p.fe[0], p.fe[1], p.fa[0], p.fa[1], 15, main);
    x.shadowBlur = 0;
    x.beginPath(); x.fillStyle = main; x.arc(p.fa[0], p.fa[1], p.fist, 0, 6.2832); x.fill();
    /* glove highlight */
    x.beginPath(); x.fillStyle = 'rgba(255,255,255,.5)'; x.arc(p.fa[0] - 2, p.fa[1] - 3, p.fist * 0.4, 0, 6.2832); x.fill();

    x.restore();

    /* block shield */
    if (f.block > 0 && (f.state === 'idle' || f.state === 'walk') && f.hp > 0) {
      x.save();
      x.strokeStyle = 'rgba(56,232,255,' + (0.35 + 0.4 * Math.min(1, f.blockT * 3)) + ')';
      x.lineWidth = 3;
      x.shadowColor = '#38e8ff'; x.shadowBlur = 22;
      x.beginPath(); x.arc(f.x + f.face * 26, f.y - 212, 66, f.face > 0 ? -1.35 : Math.PI - 1.35, f.face > 0 ? 1.35 : Math.PI + 1.35); x.stroke();
      x.restore();
    }

    /* wind-up telegraph */
    var wind = (f.state === 'punch' || f.state === 'kick') && f.t < (f.state === 'kick' ? 0.19 : 0.09);
    if (wind) {
      x.save();
      var a = 0.5 + 0.5 * Math.sin(performance.now() / 60);
      x.strokeStyle = f === F ? 'rgba(255,77,109,' + a + ')' : 'rgba(255,209,102,' + a + ')';
      x.lineWidth = 4; x.lineCap = 'round';
      x.beginPath(); x.arc(f.x + f.face * 30, f.y - 300, 22, 0, 6.2832); x.stroke();
      x.restore();
    }
  }

  function drawBars() {
    var top = 40, bw = 250, bh = 18;
    x.save();
    /* meter under the player bar */
    var mx = 44, my = top + 26, mw = bw;
    x.fillStyle = 'rgba(10,9,26,.85)';
    x.beginPath(); x.roundRect ? x.roundRect(mx, my, mw, 7, 4) : x.rect(mx, my, mw, 7); x.fill();
    var mg = x.createLinearGradient(mx, 0, mx + mw, 0);
    mg.addColorStop(0, '#7b4dff'); mg.addColorStop(1, '#ffd166');
    x.fillStyle = mg;
    x.fillRect(mx, my, mw * Math.min(1, meter / 100), 7);

    function bar(bx, right, hp) {
      x.fillStyle = 'rgba(10,9,26,.85)';
      x.strokeStyle = 'rgba(36,31,69,.9)'; x.lineWidth = 2;
      x.beginPath(); x.roundRect ? x.roundRect(bx, top, bw, bh, 9) : x.rect(bx, top, bw, bh); x.fill(); x.stroke();
      var g = right
        ? (function () { var q = x.createLinearGradient(bx + bw, 0, bx, 0); q.addColorStop(0, '#ff4d6d'); q.addColorStop(1, '#ff9d3d'); return q; })()
        : (function () { var q = x.createLinearGradient(bx, 0, bx + bw, 0); q.addColorStop(0, '#38e8ff'); q.addColorStop(1, '#8ef0c0'); return q; })();
      x.fillStyle = g;
      var w = Math.max(0, (bw - 4) * hp / 100);
      x.fillRect(right ? bx + bw - 2 - w : bx + 2, top + 2, w, bh - 4);
    }
    bar(44, false, P.hp);
    bar(W - 44 - bw, true, F.hp);

    x.fillStyle = '#cfcbe8';
    x.font = '800 15px -apple-system,Segoe UI,Roboto,sans-serif';
    x.fillText('YOU', 44, top - 10);
    x.textAlign = 'right'; x.fillText('RIVAL', W - 44, top - 10); x.textAlign = 'left';

    x.fillStyle = '#9a95bd';
    x.font = '600 13px -apple-system,Segoe UI,Roboto,sans-serif';
    x.fillText('ROUND ' + Math.min(round, 3) + ' · ' + wins + '–' + losses, 44, top + 56);

    /* clock */
    x.textAlign = 'center';
    x.fillStyle = clock <= 10 ? '#ff6b81' : '#f4f2ff';
    x.font = '900 34px -apple-system,Segoe UI,Roboto,sans-serif';
    x.fillText(String(Math.ceil(clock)).padStart(2, '0'), W / 2, top + 34);
    x.textAlign = 'left';

    /* pulse meter label */
    x.fillStyle = specialReady() ? '#ffd166' : '#5f5a85';
    x.font = '700 10px -apple-system,Segoe UI,Roboto,sans-serif';
    x.fillText(specialReady() ? 'PULSE READY — O' : 'PULSE ' + Math.round(meter) + '%', 44, top + 74);
    x.restore();
  }

  function drawArena() {
    var bg = x.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#0a0620');
    bg.addColorStop(0.5, '#140b34');
    bg.addColorStop(1, '#05040e');
    x.fillStyle = bg; x.fillRect(0, 0, W, H);

    /* moon glow */
    var moon = x.createRadialGradient(W / 2, 250, 20, W / 2, 250, 330);
    moon.addColorStop(0, 'rgba(123,77,255,.35)');
    moon.addColorStop(1, 'rgba(123,77,255,0)');
    x.fillStyle = moon; x.fillRect(0, 0, W, 700);

    /* skyline */
    for (var i = 0; i < 12; i++) {
      var tw = 58 + (i % 3) * 24;
      var th = 150 + ((i * 97) % 340);
      var tx = -10 + i * 62;
      x.fillStyle = 'rgba(30,23,70,.8)';
      x.fillRect(tx, GROUND - 118 - th, tw, th);
      x.fillStyle = 'rgba(87,200,255,.12)';
      for (var w = 0; w < 4; w++) x.fillRect(tx + 9, GROUND - 118 - th + 16 + w * 32, tw - 20, 5);
      if (i % 4 === 0) { x.fillStyle = 'rgba(255,77,109,.3)'; x.fillRect(tx + tw / 2, GROUND - 118 - th - 22, 3, 22); }
    }

    /* ring light */
    var ring = x.createRadialGradient(W / 2, GROUND - 40, 30, W / 2, GROUND - 40, 560);
    ring.addColorStop(0, 'rgba(160,107,255,.22)');
    ring.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = ring; x.fillRect(0, 300, W, 800);

    /* floor */
    var fl = x.createLinearGradient(0, GROUND - 24, 0, H);
    fl.addColorStop(0, '#1d1448');
    fl.addColorStop(1, '#06040f');
    x.fillStyle = fl; x.fillRect(0, GROUND - 24, W, H);

    x.strokeStyle = 'rgba(56,232,255,.6)'; x.lineWidth = 3;
    x.shadowColor = '#38e8ff'; x.shadowBlur = 22;
    x.beginPath(); x.moveTo(0, GROUND - 20); x.lineTo(W, GROUND - 20); x.stroke();
    x.shadowBlur = 0;

    /* floor grid */
    x.strokeStyle = 'rgba(120,90,255,.16)'; x.lineWidth = 1;
    for (var g = 1; g < 9; g++) {
      var yy = GROUND - 20 + g * g * 12;
      if (yy > H) break;
      x.beginPath(); x.moveTo(0, yy); x.lineTo(W, yy); x.stroke();
    }
  }

  /* on-screen pads */
  var PADS = [
    { id: 'left', label: '◀', x: 84, y: 1050, r: 54 },
    { id: 'right', label: '▶', x: 208, y: 1050, r: 54 },
    { id: 'block', label: 'BLOCK', x: 366, y: 1062, r: 50 },
    { id: 'kick', label: 'KICK', x: 512, y: 1080, r: 58 },
    { id: 'punch', label: 'PUNCH', x: 646, y: 1040, r: 68 }
  ];

  function drawPads() {
    if (phase === 'over') return;
    x.save();
    for (var i = 0; i < PADS.length; i++) {
      var p = PADS[i];
      var on = pads[p.id] || (p.id === 'block' && P.block > 0);
      x.globalAlpha = on ? 0.95 : 0.55;
      x.fillStyle = on ? 'rgba(123,77,255,.5)' : 'rgba(14,12,34,.7)';
      x.strokeStyle = p.id === 'punch' ? '#ff4d6d' : p.id === 'kick' ? '#ff9d3d' : '#4a4478';
      x.lineWidth = 2.5;
      x.beginPath(); x.arc(p.x, p.y, p.r, 0, 6.2832); x.fill(); x.stroke();
      x.fillStyle = '#f4f2ff';
      x.font = '800 ' + (p.label.length > 2 ? 13 : 20) + 'px -apple-system,Segoe UI,Roboto,sans-serif';
      x.textAlign = 'center'; x.textBaseline = 'middle';
      x.fillText(p.label, p.x, p.y);
    }
    x.restore();
    x.textBaseline = 'alphabetic'; x.textAlign = 'left'; x.globalAlpha = 1;
  }

  function draw() {
    drawArena();
    drawFighter(F, '#ff4d6d', '#8a1f45');
    drawFighter(P, '#38e8ff', '#1f6f8a');
    drawBars();
    drawPads();

    if (P.block > 0) { x.fillStyle = 'rgba(56,232,255,.05)'; x.fillRect(0, 0, W, H); }

    if (msgT > 0) {
      x.save();
      var a = Math.min(1, msgT * 2);
      x.globalAlpha = a;
      x.fillStyle = '#ffffff';
      x.font = '900 62px -apple-system,Segoe UI,Roboto,sans-serif';
      x.textAlign = 'center';
      x.shadowColor = '#a06bff'; x.shadowBlur = 34;
      x.fillText(msg, W / 2, 470);
      x.restore();
      x.textAlign = 'left';
    }

    var vig = x.createRadialGradient(W / 2, H / 2, H * 0.34, W / 2, H / 2, H * 0.82);
    vig.addColorStop(0, 'rgba(0,0,0,0)');
    vig.addColorStop(1, 'rgba(0,0,0,.66)');
    x.fillStyle = vig; x.fillRect(0, 0, W, H);

    K.draw(x);
  }

  function loop(ts) {
    if (!loop.last) loop.last = ts;
    var dt = Math.min(ts - loop.last, 46) / 1000;
    loop.last = ts;
    step(dt);
    draw();
    K.update(dt);
    requestAnimationFrame(loop);
  }

  /* ---------------- input ---------------- */
  function pos(e) {
    var r = cv.getBoundingClientRect();
    return {
      x: (e.clientX - r.left) / r.width * W,
      y: (e.clientY - r.top) / r.height * H
    };
  }

  function padAt(p) {
    for (var i = 0; i < PADS.length; i++) {
      var d = Math.hypot(p.x - PADS[i].x, p.y - PADS[i].y);
      if (d < PADS[i].r + 14) return PADS[i].id;
    }
    return null;
  }

  var held = { id: null, pad: null };

  cv.addEventListener('pointerdown', function (e) {
    if (phase === 'over') return;
    var p = pos(e);
    held.id = e.pointerId; held.pad = padAt(p);
    try { cv.setPointerCapture(e.pointerId); } catch (err) {}
    var pad = held.pad;
    if (pad === 'punch') attack(P, 'punch');
    else if (pad === 'kick') attack(P, 'kick');
    else if (pad === 'block') { pads.block = true; }
    else if (pad === 'left') pads.left = true;
    else if (pad === 'right') pads.right = true;
    else if (p.x < W * 0.4) pads.left = true;
    else if (p.x > W * 0.6) pads.right = true;
  });

  function release(e) {
    if (held.id !== null && e && e.pointerId !== held.id) return;
    held.id = null; held.pad = null;
    pads.left = pads.right = pads.block = false;
  }
  cv.addEventListener('pointerup', release);
  cv.addEventListener('pointercancel', release);
  cv.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse' && e.buttons === 0) release(e); });

  document.addEventListener('keydown', function (e) {
    var k = e.key.toLowerCase();
    if (k === 'arrowleft' || k === 'a') { keys.left = true; e.preventDefault(); }
    if (k === 'arrowright' || k === 'd') { keys.right = true; e.preventDefault(); }
    if (k === 'l') keys.block = true;
    if (k === 'j' || k === ' ') { e.preventDefault(); attack(P, 'punch'); }
    if (k === 'k') attack(P, 'kick');
    if (k === 'o') doSpecial();
    if (k === 'enter' && phase === 'over') reset();
  });
  document.addEventListener('keyup', function (e) {
    var k = e.key.toLowerCase();
    if (k === 'arrowleft' || k === 'a') keys.left = false;
    if (k === 'arrowright' || k === 'd') keys.right = false;
    if (k === 'l') keys.block = false;
  });

  again.addEventListener('click', reset);
  K.wireSound();

  var hintEl = document.querySelector('.phint');
  if (hintEl) hintEl.textContent = 'Move: A / D or the arrows · Punch: J · Kick: K · Block: L (hold) · Pulse: O — or use the pads';

  reset();
  requestAnimationFrame(loop);
})();
