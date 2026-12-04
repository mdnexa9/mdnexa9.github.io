/* Pulse Fighter — a one-on-one neon duel. Punch with the right side of the
 * screen, block with the left, swipe up to kick. A block timed at the last
 * moment is a perfect block: no damage and the rival is left wide open. */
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
  var P, F, score, best, round, wins, losses, phase, blockT, combo, comboT, msg, msgT;
  var pauseT, endKind, downPt;

  best = 0;
  try { best = parseInt(localStorage.getItem('mdn:fighter:best') || '0', 10) || 0; } catch (e) { best = 0; }

  function hud() {
    scoreEl.textContent = String(score);
    hpEl.textContent = String(Math.max(0, Math.round(P.hp)));
    bestEl.textContent = String(best);
  }

  function resetRound() {
    P = { x: 214, y: GROUND, hp: 100, state: 'idle', t: 0, hurt: 0, hitDone: false, face: 1 };
    F = { x: 506, y: GROUND, hp: 100, state: 'idle', t: 1.1, hurt: 0, hitDone: false, face: -1, mode: 'punch', stagger: 0 };
    blockT = 0; combo = 0; comboT = 0;
    hud();
  }

  function reset() {
    score = 0; round = 1; wins = 0; losses = 0;
    phase = 'fight'; pauseT = 0; endKind = '';
    msg = ''; msgT = 0;
    resetRound();
    ov.classList.add('hide');
    K.reset();
  }

  function showMsg(text) { msg = text; msgT = 1.2; }

  function playerAttack(kind) {
    if (phase !== 'fight' || P.state !== 'idle' || P.hp <= 0) return;
    P.state = kind === 'kick' ? 'kick' : 'punch';
    P.t = 0; P.hitDone = false;
    if (kind === 'kick') K.tone(170, 0.14, { type: 'sawtooth', to: 340, vol: 0.22 });
    else K.tone(540, 0.06, { type: 'square', to: 780, vol: 0.16 });
  }

  function playerStrike() {
    var dur = P.state === 'punch' ? 0.28 : 0.5;
    var hitAt = P.state === 'punch' ? 0.1 : 0.24;
    var reach = P.state === 'punch' ? 178 : 216;
    var dmg = P.state === 'punch' ? 8 : 16;

    P.t += 1 / 60;
    if (!P.hitDone && P.t >= hitAt) {
      P.hitDone = true;
      if (Math.abs(F.x - P.x) < reach && F.state !== 'stagger') {
        F.hp -= dmg; F.hurt = 0.22;
        score += 10;
        combo += 1; comboT = 1.4;
        K.fx('hit'); K.shake(dmg === 16 ? 9 : 5); K.haptic(14);
        K.burst(F.x - 24, P.y - 140, 10, { color: '#ff4d6d', speed: 6, life: 0.4 });
        K.pop(F.x, F.y - 250, dmg === 16 ? 'KICK' : 'HIT', '#ffffff', 26);
        if (combo >= 3) {
          score += combo * 2;
          K.pop(P.x, P.y - 300, 'x' + combo, '#ffd166', 30);
          K.fx('point');
        }
      }
    }
    if (P.t >= dur) P.state = 'idle';
  }

  function foeAI(dt) {
    if (F.state === 'stagger') {
      F.t += dt;
      if (F.t > F.stagger) { F.state = 'idle'; F.t = 1.1; }
      return;
    }
    if (F.state === 'idle') {
      var want = P.x + 152;
      F.x += Math.max(-110 * dt, Math.min(110 * dt, want - F.x));
      F.t -= dt;
      if (F.t <= 0) {
        F.state = 'windup'; F.t = 0; F.hitDone = false;
        F.mode = Math.random() < 0.32 ? 'kick' : 'punch';
      }
    } else if (F.state === 'windup') {
      F.t += dt;
      var wind = F.mode === 'kick' ? 0.62 : 0.5;
      if (F.t >= wind) { F.state = 'strike'; F.t = 0; F.hitDone = false; }
    } else if (F.state === 'strike') {
      F.t += dt;
      if (!F.hitDone && F.t >= 0.06) {
        F.hitDone = true;
        var reach = F.mode === 'kick' ? 218 : 178;
        if (Math.abs(F.x - P.x) < reach) {
          if (blockT > 0) {
            if (blockT > 0.32) {
              F.state = 'stagger'; F.t = 0; F.stagger = 1.15;
              blockT = 0;
              score += 15;
              K.fx('perfect'); K.pop(P.x, P.y - 270, 'PERFECT', '#8ef0c0', 30);
              K.burst(P.x + 30, P.y - 160, 16, { color: '#8ef0c0', speed: 7, life: 0.5 });
            } else {
              P.hp -= 3; blockT = 0;
              K.fx('place'); K.shake(3);
              K.pop(P.x, P.y - 240, 'BLOCK', '#38e8ff', 24);
            }
          } else {
            P.hp -= F.mode === 'kick' ? 15 : 9;
            P.hurt = 0.3; combo = 0;
            K.fx('hit'); K.shake(F.mode === 'kick' ? 14 : 8); K.haptic(30);
            K.burst(P.x + 20, P.y - 150, 12, { color: '#ff4d6d', speed: 6, life: 0.5 });
          }
        }
      }
      if (F.t > 0.18) { F.state = 'recover'; F.t = 0; }
    } else if (F.state === 'recover') {
      F.t += dt;
      if (F.t > 0.42) { F.state = 'idle'; F.t = 0.85 + Math.random() * 1.1; }
    }
  }

  function endRound(win) {
    phase = 'pause'; pauseT = 1.35; endKind = win ? 'win' : 'lose';
    showMsg(win ? 'ROUND WON' : 'ROUND LOST');
    if (win) { score += 50; K.fx('perfect'); K.shake(14); }
    else { K.fx('lose'); K.shake(18); }
    hud();
  }

  function finishMatch(win) {
    phase = 'over';
    if (win) { score += 100; K.fx('perfect'); }
    if (score > best) {
      best = score;
      try { localStorage.setItem('mdn:fighter:best', String(best)); } catch (e) {}
    }
    hud();
    ovTitle.textContent = win ? 'Victory' : 'Knocked out';
    ovScore.textContent = String(score);
    ov.classList.remove('hide');
  }

  function step(dt) {
    if (phase === 'fight') {
      blockT = Math.max(0, blockT - dt);
      if (comboT > 0) { comboT -= dt; if (comboT <= 0) combo = 0; }
      if (P.hurt > 0) P.hurt = Math.max(0, P.hurt - dt);
      if (F.hurt > 0) F.hurt = Math.max(0, F.hurt - dt);

      if (P.state !== 'idle') playerStrike();
      foeAI(dt);

      if (F.hp <= 0 && phase === 'fight') { wins += 1; endRound(true); }
      else if (P.hp <= 0 && phase === 'fight') { losses += 1; endRound(false); }
    } else if (phase === 'pause') {
      pauseT -= dt;
      if (pauseT <= 0) {
        if (endKind === 'win') {
          if (wins >= 2) finishMatch(true);
          else { round += 1; phase = 'fight'; resetRound(); }
        } else {
          if (losses >= 2) finishMatch(false);
          else { round += 1; phase = 'fight'; resetRound(); }
        }
      }
    }
    if (msgT > 0) msgT -= dt;
  }

  /* ---------- drawing ---------- */
  function drawFighter(f, main, ghost) {
    var face = f.x < 360 ? 1 : -1;
    var glow = ghost ? '#7b4dff' : main;
    var lift = f.state === 'strike' || f.state === 'windup' ? 4 : 0;
    var hurt = (f.state === 'stagger') || f.hurt > 0;

    x.save();
    x.translate(f.x, f.y);

    // shadow
    x.fillStyle = 'rgba(0,0,0,.45)';
    x.beginPath(); x.ellipse(0, 4, 56, 14, 0, 0, 6.2832); x.fill();

    x.translate(0, -lift);
    x.scale(face, 1);

    x.shadowColor = glow; x.shadowBlur = 26;
    x.fillStyle = hurt ? '#ffffff' : glow;

    // legs
    x.lineWidth = 17;
    x.lineCap = 'round';
    x.strokeStyle = hurt ? '#ffffff' : glow;
    x.beginPath(); x.moveTo(-16, 0); x.lineTo(-34, -108); x.stroke();
    x.beginPath(); x.moveTo(16, 0); x.lineTo(44, -105); x.stroke();

    // torso
    x.fillStyle = '#0b0a1c';
    x.strokeStyle = hurt ? '#ffffff' : glow;
    x.lineWidth = 5;
    x.beginPath();
    x.roundRect ? x.roundRect(-34, -232, 68, 128, 22) : x.rect(-34, -232, 68, 128);
    x.fill(); x.stroke();

    // head
    x.beginPath(); x.arc(0, -262, 30, 0, 6.2832); x.fill();
    x.fillStyle = '#0b0a1c';
    x.beginPath(); x.arc(10, -266, 9, 0, 6.2832); x.fill();

    // arms
    x.strokeStyle = hurt ? '#ffffff' : glow;
    x.lineWidth = 15;
    var punching = f.state === 'strike' || f.state === 'punch';
    var reaching = f.state === 'windup' || f.state === 'kick';
    if (punching) {
      x.beginPath(); x.moveTo(20, -206); x.lineTo(106, -196); x.stroke();
      x.beginPath(); x.moveTo(-20, -206); x.lineTo(-42, -150); x.stroke();
    } else if (reaching) {
      x.beginPath(); x.moveTo(20, -206); x.lineTo(58, -246); x.stroke();
      x.beginPath(); x.moveTo(-20, -206); x.lineTo(-46, -166); x.stroke();
    } else if (blockT > 0 && !ghost) {
      x.beginPath(); x.moveTo(18, -206); x.lineTo(48, -250); x.stroke();
      x.beginPath(); x.moveTo(-18, -206); x.lineTo(-4, -256); x.stroke();
    } else {
      x.beginPath(); x.moveTo(20, -206); x.lineTo(58, -164); x.stroke();
      x.beginPath(); x.moveTo(-20, -206); x.lineTo(-52, -160); x.stroke();
    }
    x.restore();

    // guard sparkle
    if (blockT > 0 && !ghost) {
      x.strokeStyle = 'rgba(56,232,255,.75)';
      x.lineWidth = 3;
      x.shadowColor = '#38e8ff'; x.shadowBlur = 20;
      x.beginPath(); x.arc(f.x + face * 30, f.y - 230, 54, -1.2, 1.2); x.stroke();
      x.shadowBlur = 0;
    }
  }

  function drawBars() {
    var top = 46;
    var bw = 250, bh = 16;
    x.save();
    x.fillStyle = 'rgba(10,9,26,.8)';
    x.strokeStyle = 'rgba(36,31,69,.9)';
    x.lineWidth = 2;
    x.beginPath();
    x.roundRect ? x.roundRect(44, top, bw, bh, 8) : x.rect(44, top, bw, bh);
    x.fill(); x.stroke();
    x.beginPath();
    x.roundRect ? x.roundRect(W - 44 - bw, top, bw, bh, 8) : x.rect(W - 44 - bw, top, bw, bh);
    x.fill(); x.stroke();

    var pg = x.createLinearGradient(44, 0, 44 + bw, 0);
    pg.addColorStop(0, '#38e8ff'); pg.addColorStop(1, '#8ef0c0');
    x.fillStyle = pg;
    x.fillRect(46, top + 2, Math.max(0, (bw - 4) * P.hp / 100), bh - 4);

    var fg = x.createLinearGradient(W - 44, 0, W - 44 - bw, 0);
    fg.addColorStop(0, '#ff4d6d'); fg.addColorStop(1, '#ff9d3d');
    x.fillStyle = fg;
    x.fillRect(W - 46 - (bw - 4) * F.hp / 100, top + 2, Math.max(0, (bw - 4) * F.hp / 100), bh - 4);

    x.fillStyle = '#cfcbe8';
    x.font = '700 14px -apple-system,Segoe UI,Roboto,sans-serif';
    x.fillText('YOU', 44, top - 12);
    x.textAlign = 'right';
    x.fillText('RIVAL', W - 44, top - 12);
    x.textAlign = 'left';

    x.fillStyle = '#8a86ae';
    x.font = '600 13px -apple-system,Segoe UI,Roboto,sans-serif';
    x.fillText('ROUND ' + Math.min(round, 3) + ' · ' + wins + '–' + losses, 44, top + 44);
    x.restore();
  }

  function drawArena() {
    var bg = x.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#0a0620');
    bg.addColorStop(0.55, '#100a2e');
    bg.addColorStop(1, '#05040e');
    x.fillStyle = bg; x.fillRect(0, 0, W, H);

    // distant towers
    for (var i = 0; i < 11; i++) {
      var tw = 60 + (i % 3) * 26;
      var th = 160 + ((i * 97) % 330);
      var tx = 10 + i * 66;
      x.fillStyle = 'rgba(28,22,64,.75)';
      x.fillRect(tx, GROUND - 120 - th, tw, th);
      x.fillStyle = 'rgba(56,232,255,.14)';
      for (var w = 0; w < 4; w++) {
        x.fillRect(tx + 10, GROUND - 120 - th + 18 + w * 34, tw - 22, 6);
      }
    }

    // ring glow
    var ring = x.createRadialGradient(360, GROUND - 60, 40, 360, GROUND - 60, 520);
    ring.addColorStop(0, 'rgba(160,107,255,.25)');
    ring.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = ring; x.fillRect(0, 300, W, 760);

    // floor
    var fl = x.createLinearGradient(0, GROUND - 20, 0, H);
    fl.addColorStop(0, '#1a1240');
    fl.addColorStop(1, '#07050f');
    x.fillStyle = fl; x.fillRect(0, GROUND - 20, W, H);

    x.strokeStyle = 'rgba(56,232,255,.55)';
    x.lineWidth = 3;
    x.shadowColor = '#38e8ff'; x.shadowBlur = 18;
    x.beginPath(); x.moveTo(0, GROUND - 18); x.lineTo(W, GROUND - 18); x.stroke();
    x.shadowBlur = 0;
  }

  function draw() {
    drawArena();
    drawFighter(F, '#ff4d6d', false);
    drawFighter(P, '#38e8ff', false);
    drawBars();

    if (blockT > 0) {
      x.fillStyle = 'rgba(56,232,255,.07)';
      x.fillRect(0, 0, W, H);
    }
    if (msgT > 0) {
      x.save();
      x.globalAlpha = Math.min(1, msgT * 1.6);
      x.fillStyle = '#ffffff';
      x.font = '900 44px -apple-system,Segoe UI,Roboto,sans-serif';
      x.textAlign = 'center';
      x.shadowColor = '#a06bff'; x.shadowBlur = 26;
      x.fillText(msg, W / 2, 300);
      x.restore();
    }

    var vig = x.createRadialGradient(W / 2, H / 2, H * 0.36, W / 2, H / 2, H * 0.8);
    vig.addColorStop(0, 'rgba(0,0,0,0)');
    vig.addColorStop(1, 'rgba(0,0,0,.62)');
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

  /* ---------- input ---------- */
  function pos(e) {
    var r = cv.getBoundingClientRect();
    return {
      x: (e.clientX - r.left) / r.width * W,
      y: (e.clientY - r.top) / r.height * H
    };
  }

  cv.addEventListener('pointerdown', function (e) {
    if (phase !== 'fight') return;
    downPt = pos(e);
    try { cv.setPointerCapture(e.pointerId); } catch (err) {}
  });
  cv.addEventListener('pointerup', function (e) {
    if (phase !== 'fight' || !downPt) { downPt = null; return; }
    var p = pos(e);
    if (p.y - downPt.y < -80) playerAttack('kick');
    else if (downPt.x > W * 0.55) playerAttack('punch');
    else blockT = 0.5;
    downPt = null;
  });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'j' || e.key === 'J' || e.key === ' ') {
      e.preventDefault();
      if (phase === 'over') reset(); else playerAttack('punch');
    }
    if (e.key === 'l' || e.key === 'L') playerAttack('kick');
    if (e.key === 'k' || e.key === 'K') blockT = 0.5;
    if (e.key === 'Enter' && phase === 'over') reset();
  });

  again.addEventListener('click', reset);
  if (K) K.wireSound();
  reset();
  requestAnimationFrame(loop);
})();
