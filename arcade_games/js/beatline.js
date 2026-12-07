/* Beatline — a four-lane rhythm game.
 *
 * The notes you catch are the melody: every lane is a step of the scale, so
 * hitting the chart on time plays the lead line, and the drums and bass are
 * scheduled from the same clock underneath it. Nothing is loaded: the music is
 * synthesised with WebAudio and the whole board is drawn per frame.
 *
 * Computer: D F J K (or the arrow keys), Space to start, P to pause.
 * Phone: tap the lane you want to hit, anywhere down the lane.
 */
(function () {
  'use strict';

  var K = window.Kit;
  var cv = document.getElementById('c'), x = cv.getContext('2d');
  var W = 720, H = 1280;
  cv.width = W; cv.height = H;

  var scoreEl = document.getElementById('score'),
      comboEl = document.getElementById('time'),
      accEl = document.getElementById('best'),
      ov = document.getElementById('ov'),
      ovTitle = document.getElementById('ovTitle'),
      ovScore = document.getElementById('ovScore'),
      ovNote = document.getElementById('ovNote');

  var KEY = 'mdn:best:beatline', best = 0;
  try { best = parseInt(localStorage.getItem(KEY) || '0', 10) || 0; } catch (e) {}
  K.wireSound();

  /* --------------------------------------------------------------- layout */
  var LW = 150, LANES = 4, X0 = 60;                 // 60 .. 660
  var TOP = 168, HIT = 976, TRAVEL = 1.75;          // seconds to fall
  var LANE_COL = ['#38e8ff', '#7ef0c0', '#ffb347', '#ff5fd2'];
  var LANE_KEY = ['D', 'F', 'J', 'K'];
  var FONT = '"Sora","Segoe UI",system-ui,sans-serif';

  function laneX(i) { return X0 + i * LW + LW / 2; }

  /* ---------------------------------------------------------------- audio */
  var AC = window.AudioContext || window.webkitAudioContext;
  var ac = null, master = null;

  function muted() {
    try { return localStorage.getItem('mdn:mute') === '1'; } catch (e) { return false; }
  }

  function initAudio() {
    if (ac || !AC) return;
    try {
      ac = new AC();
      master = ac.createGain();
      master.gain.value = 0.34;
      master.connect(ac.destination);
    } catch (e) { ac = null; }
  }

  function voice(freq, dur, opt) {
    if (!ac || muted()) return;
    opt = opt || {};
    var t0 = opt.at == null ? ac.currentTime : opt.at;
    var o = ac.createOscillator(), g = ac.createGain();
    o.type = opt.type || 'triangle';
    o.frequency.setValueAtTime(Math.max(20, freq), t0);
    if (opt.to) o.frequency.exponentialRampToValueAtTime(Math.max(20, opt.to), t0 + dur);
    var v = opt.vol == null ? 0.3 : opt.vol;
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.exponentialRampToValueAtTime(v, t0 + 0.008);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    o.connect(g); g.connect(master);
    o.start(t0); o.stop(t0 + dur + 0.02);
  }

  var noiseBuf = null;
  function noiseBufMake() {
    if (!ac || noiseBuf) return noiseBuf;
    var n = Math.floor(ac.sampleRate * 0.35);
    noiseBuf = ac.createBuffer(1, n, ac.sampleRate);
    var d = noiseBuf.getChannelData(0);
    for (var i = 0; i < n; i++) d[i] = Math.random() * 2 - 1;
    return noiseBuf;
  }

  function hit(opt) {
    if (!ac || muted()) return;
    var t0 = opt.at == null ? ac.currentTime : opt.at;
    var buf = noiseBufMake(); if (!buf) return;
    var s = ac.createBufferSource(); s.buffer = buf;
    var f = ac.createBiquadFilter(); f.type = 'bandpass';
    f.frequency.value = opt.freq || 2400; f.Q.value = opt.q == null ? 0.9 : opt.q;
    var g = ac.createGain();
    var v = opt.vol == null ? 0.2 : opt.vol, dur = opt.dur || 0.05;
    g.gain.setValueAtTime(v, t0);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    s.connect(f); f.connect(g); g.connect(master);
    s.start(t0); s.stop(t0 + dur + 0.02);
  }

  /* --------------------------------------------------------------- tracks */
  var SCALE = [0, 2, 3, 5, 7, 8, 10];               // natural minor
  function degFreq(root, deg) {
    var o = Math.floor(deg / 7), i = ((deg % 7) + 7) % 7;
    return root * Math.pow(2, (SCALE[i] + 12 * o) / 12);
  }

  var TRACKS = [
    { id: 'cold-start', name: 'Cold Start', bpm: 96, bars: 32, root: 220, seed: 9137,
      note: 'The machine waking up. Slow, wide, forgiving.', cover: '#38e8ff',
      pool: { normal: [0, 1, 2, 3], hard: [0, 1, 2, 3, 4, 5] } },
    { id: 'neon-corridor', name: 'Neon Corridor', bpm: 126, bars: 36, root: 196, seed: 4471,
      note: 'A straight run of lights. Syncopated, still readable.', cover: '#7ef0c0',
      pool: { normal: [1, 2, 3, 4], hard: [2, 3, 4, 5, 6] } },
    { id: 'overdrive', name: 'Overdrive', bpm: 148, bars: 40, root: 233, seed: 7703,
      note: 'Everything at once. Sixteenth runs and chords.', cover: '#ff5fd2',
      pool: { normal: [2, 3, 4, 5], hard: [4, 5, 6, 7] } },
  ];

  var FIG = [
    [0, 4, 8, 12],
    [0, 2, 8, 10],
    [0, 6, 8, 14],
    [0, 4, 6, 12],
    [0, 2, 4, 8, 10, 12],
    [0, 2, 4, 6, 8, 10, 12, 14],
    [0, 3, 6, 8, 11, 14],
    [0, 2, 6, 8, 10, 14],
    [0, 1, 4, 6, 8, 9, 12, 14],
    [0, 2, 3, 6, 8, 10, 11, 14],
    [0, 2, 4, 7, 8, 10, 12, 15],
    [0, 1, 3, 4, 6, 8, 9, 11, 12, 14],
  ];

  function mulberry32(a) {
    return function () {
      a |= 0; a = a + 0x6D2B79F5 | 0;
      var t = Math.imul(a ^ a >>> 15, 1 | a);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }

  /* A chart is generated once per track and difficulty, from a fixed seed, so
   * the same run is the same chart every time. */
  function makeChart(tr, diff) {
    var rnd = mulberry32(tr.seed + (diff === 'hard' ? 17 : 0));
    var pool = tr.pool[diff], bars = tr.bars, notes = [];
    var chordP = diff === 'hard' ? 0.16 : 0.06;
    var deg = 5, lastLaneT = [-9, -9, -9, -9];
    for (var b = 0; b < bars; b++) {
      var fig = FIG[pool[Math.floor(rnd() * pool.length)]].slice();
      if (b % 8 === 7) fig.push(15);                       // a fill every eighth bar
      if (b < 2) fig = fig.slice(0, Math.max(2, Math.ceil(fig.length / 2)));
      for (var k = 0; k < fig.length; k++) {
        var step = fig[k];
        var beatT = b * 4 + step / 4;                      // in beats
        deg += [-3, -2, -1, 1, 2, 3, 2, -2][Math.floor(rnd() * 8)];
        if (deg < 0) deg = 1; if (deg > 12) deg = 11;
        var lane = Math.max(0, Math.min(3, Math.round(deg / 12 * 3.2)));
        if (beatT - lastLaneT[lane] < 0.30) lane = (lane + 1) % 4;
        if (beatT - lastLaneT[lane] < 0.30) continue;
        lastLaneT[lane] = beatT;
        notes.push({ beat: beatT, lane: lane, deg: deg });
        if (rnd() < chordP) {
          var l2 = (lane + (rnd() < 0.5 ? 1 : 3)) % 4;
          if (beatT - lastLaneT[l2] >= 0.30) {
            lastLaneT[l2] = beatT;
            notes.push({ beat: beatT, lane: l2, deg: Math.min(13, deg + 2) });
          }
        }
      }
    }
    notes.sort(function (a, b) { return a.beat - b.beat || a.lane - b.lane; });
    return notes;
  }

  /* ---------------------------------------------------------------- state */
  var screen = 'menu';            // menu | count | play | pause | over
  var sel = 0, diff = 'normal';
  var T = null, chart = [], spb = 0.6, countIn = 0, total = 0;
  var songT = 0, p0 = 0, pOff = 0, pausedAt = 0;
  var score = 0, combo = 0, maxCombo = 0, judged = 0, accSum = 0, misses = 0;
  var signal = 100, failed = false;
  var press = [0, 0, 0, 0], flash = [0, 0, 0, 0];
  var judgeText = '', judgeCol = '#fff', judgeAge = 9;
  var stepIdx = 0, finishedAt = 0, lanesDirty = true;

  /* The board runs on the page clock, not the audio clock: a phone can refuse
   * to start the audio context until it feels a real tap, and the game still
   * has to move. Audio is scheduled relative to the clock on every step, so
   * the drums stay on the chart even when the sound starts late. */
  function clockNow() {
    return (performance.now() - p0) / 1000 - pOff;
  }

  function reset() {
    screen = 'menu';
    sel = 0; chart = []; judgeText = ''; judgeAge = 9;
    score = 0; combo = 0; maxCombo = 0; judged = 0; accSum = 0; misses = 0;
    signal = 100; failed = false; songT = 0; stepIdx = 0; finishedAt = 0;
    for (var i = 0; i < 4; i++) { press[i] = 0; flash[i] = 0; }
    if (ov) ov.classList.add('hide');
    if (ovTitle) ovTitle.textContent = 'Track cleared';
    if (ovScore) ovScore.textContent = '0';
    if (ovNote) ovNote.textContent = '';
    syncHud();
  }

  function syncHud() {
    if (scoreEl) scoreEl.textContent = Math.round(score).toLocaleString('en-US');
    if (comboEl) comboEl.textContent = combo;
    if (accEl) accEl.textContent = judged ? (Math.round(accSum / judged * 1000) / 10) + '%' : '100%';
  }

  function startTrack(i) {
    initAudio();
    if (ac && ac.state === 'suspended') { try { ac.resume(); } catch (e) {} }
    T = TRACKS[i];
    spb = 60 / T.bpm;
    chart = makeChart(T, diff);
    countIn = 4 * spb;
    for (var ci = 0; ci < chart.length; ci++) {
      chart[ci].t = countIn + chart[ci].beat * spb;
      chart[ci].judged = false;
      chart[ci].hit = false;
    }
    total = countIn + T.bars * 4 * spb + 1.2;
    p0 = performance.now(); pOff = 0; pausedAt = 0;
    songT = 0;
    score = 0; combo = 0; maxCombo = 0; judged = 0; accSum = 0; misses = 0;
    signal = 100; failed = false; stepIdx = 0; finishedAt = 0; judgeAge = 9;
    screen = 'play';
    if (ov) ov.classList.add('hide');
    syncHud();
  }

  function pauseToggle() {
    if (screen === 'play') {
      screen = 'pause';
      pausedAt = performance.now();
      if (ac) { try { ac.suspend(); } catch (e) {} }
    } else if (screen === 'pause') {
      screen = 'play';
      if (pausedAt) { pOff += (performance.now() - pausedAt) / 1000; pausedAt = 0; }
      if (ac) { try { ac.resume(); } catch (e) {} }
    }
  }

  /* ----------------------------------------------------------- judgement */
  var WIN = { perfect: 0.055, great: 0.100, ok: 0.165 };
  var PTS = { perfect: 320, great: 200, ok: 90 };
  var WGT = { perfect: 1, great: 0.7, ok: 0.4 };

  function judgeName(d) {
    var a = Math.abs(d);
    if (a <= WIN.perfect) return 'perfect';
    if (a <= WIN.great) return 'great';
    if (a <= WIN.ok) return 'ok';
    return null;
  }

  function tap(lane) {
    if (screen !== 'play') return null;
    if (lane < 0 || lane > 3) return null;
    press[lane] = 1; flash[lane] = 1;
    var now = songT, bestNote = null, bestD = 9;
    for (var i = 0; i < chart.length; i++) {
      var n = chart[i];
      if (n.judged || n.lane !== lane) continue;
      var d = now - n.t;
      if (d < -WIN.ok) continue;
      if (Math.abs(d) <= WIN.ok && Math.abs(d) < Math.abs(bestD)) { bestNote = n; bestD = d; }
    }
    if (!bestNote) {
      if (!muted()) voice(110, 0.06, { type: 'sine', vol: 0.10 });
      return null;
    }
    var kind = judgeName(bestD) || 'ok';
    bestNote.judged = true; bestNote.hit = true; bestNote.kind = kind;
    judged++;
    accSum += WGT[kind];
    combo++;
    if (combo > maxCombo) maxCombo = combo;
    var mult = 1 + Math.min(3, Math.floor(combo / 10));
    score += PTS[kind] * mult;
    signal = Math.min(100, signal + (kind === 'perfect' ? 1.9 : kind === 'great' ? 1.3 : 0.5));
    judgeText = kind === 'perfect' ? 'PERFECT' : kind === 'great' ? 'GREAT' : 'GOOD';
    judgeCol = kind === 'perfect' ? '#7ef0c0' : kind === 'great' ? '#38e8ff' : '#ffb347';
    judgeAge = 0;
    playNote(bestNote.deg, kind);
    K.burst(laneX(lane), HIT, kind === 'perfect' ? 14 : 8,
            { color: LANE_COL[lane], speed: 7, up: 2, life: 0.5 });
    syncHud();
    return kind;
  }

  function playNote(deg, kind) {
    if (!ac || muted()) return;
    var f = degFreq(T.root * 2, deg);
    voice(f, kind === 'perfect' ? 0.34 : 0.24, { type: 'triangle', vol: kind === 'perfect' ? 0.26 : 0.2 });
    voice(f * 2, 0.12, { type: 'sine', vol: 0.08 });
  }

  function missing(n) {
    n.judged = true; n.hit = false; n.kind = 'miss';
    judged++; misses++; combo = 0; signal -= 4.3;
    judgeText = 'MISS'; judgeCol = '#ff4d6d'; judgeAge = 0;
    if (signal <= 0) { signal = 0; lose(); }
    syncHud();
  }

  function lose() {
    failed = true;
    finish();
  }

  function finish() {
    if (screen === 'over') return;
    screen = 'over';
    finishedAt = performance.now();
    var acc = judged ? accSum / judged : 0;
    var grade = failed ? 'F'
      : acc >= 0.97 ? 'S' : acc >= 0.93 ? 'A' : acc >= 0.85 ? 'B'
      : acc >= 0.74 ? 'C' : 'D';
    var bonus = failed ? 0 : Math.round(maxCombo / 4) + Math.round(signal * 6);
    score = Math.round(score + bonus);
    if (score > best) {
      best = score;
      try { localStorage.setItem(KEY, String(best)); } catch (e) {}
    }
    if (ovTitle) ovTitle.textContent = failed ? 'Signal lost' : 'Track cleared';
    if (ovScore) ovScore.textContent = String(score);
    if (ovNote) {
      ovNote.textContent = grade + ' · ' + Math.round(acc * 1000) / 10 + '% · ' +
        maxCombo + ' best combo · ' + T.name;
    }
    if (ov) ov.classList.remove('hide');
    K.fx(failed ? 'lose' : 'point');
    syncHud();
  }

  /* ------------------------------------------------------------- backing */
  var KICK = [1, 0, 0, 0, 0, 0, 0.8, 0, 1, 0, 0, 0, 0, 0, 0.9, 0];
  var SNARE = [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0.6];

  function schedule() {
    if (!ac || screen !== 'play') return;
    var stepDur = spb / 4, guard = 0;
    while (guard++ < 96) {
      var stepT = stepIdx * stepDur;
      var d = stepT - songT;
      if (d > 0.16) break;
      var at = ac.currentTime + Math.max(0, d);
      if (stepT < songT - 0.35) { stepIdx++; continue; }
      var step = stepIdx % 16, bar = Math.floor(stepIdx / 16);
      if (stepT >= countIn) {
        if (KICK[step]) {
          voice(140, 0.20, { type: 'sine', to: 46, vol: 0.34, at: at });
        }
        if (SNARE[step]) hit({ at: at, freq: 1900, q: 0.8, vol: 0.20, dur: 0.10 });
        if (step % 2 === 0) hit({ at: at, freq: 7800, q: 1.6, vol: 0.045, dur: 0.03 });
        if (step === 0 || step === 8 || step === 11) {
          var rootDeg = [0, 0, 2, 5][bar % 4];
          voice(degFreq(T.root / 2, rootDeg), stepDur * 1.7, { type: 'sawtooth', vol: 0.11, at: at });
        }
      }
      stepIdx++;
    }
  }

  /* --------------------------------------------------------------- update */
  function update(dt) {
    if (screen !== 'play') return;
    songT = clockNow();
    if (songT < 0) songT = 0;
    press = [0, 0, 0, 0];
    for (var i = 0; i < chart.length; i++) {
      var n = chart[i];
      if (n.judged) continue;
      if (songT > n.t + WIN.ok) missing(n);
      else if (songT < n.t - TRAVEL - 1) break;
    }
    if (judgeAge < 9) judgeAge += dt;
    schedule();
    if (songT > total) finish();
    if (screen === 'play' && T && T.id === 'overdrive' && songT > total - 3 && combo > 0) { /* nothing */ }
    syncHud();
  }

  /* ----------------------------------------------------------------- draw */
  function roundRect(c, px, py, pw, ph, r) {
    c.beginPath();
    c.moveTo(px + r, py);
    c.arcTo(px + pw, py, px + pw, py + ph, r);
    c.arcTo(px + pw, py + ph, px, py + ph, r);
    c.arcTo(px, py + ph, px, py, r);
    c.arcTo(px, py, px + pw, py, r);
    c.closePath();
  }

  function text(str, px, py, size, col, weight, align) {
    x.font = (weight || 700) + ' ' + size + 'px ' + FONT;
    x.textAlign = align || 'center';
    x.fillStyle = col;
    x.fillText(str, px, py);
  }

  function bg(t) {
    var g = x.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, '#05040f');
    g.addColorStop(0.55, '#080719');
    g.addColorStop(1, '#04030b');
    x.fillStyle = g; x.fillRect(0, 0, W, H);
    // slow perspective grid, breathing with the beat
    var beat = songT / spb;
    var pulse = 0.5 + 0.5 * Math.cos(beat * Math.PI * 2);
    x.save();
    x.globalAlpha = 0.10 + pulse * 0.06;
    x.strokeStyle = '#38e8ff'; x.lineWidth = 1;
    for (var i = 0; i <= 8; i++) {
      var yy = 120 + i * 130 + ((songT * 26) % 130);
      x.beginPath(); x.moveTo(0, yy); x.lineTo(W, yy); x.stroke();
    }
    for (i = 0; i <= 6; i++) {
      x.beginPath(); x.moveTo(i * 120, 0); x.lineTo(i * 120, H); x.stroke();
    }
    x.restore();
  }

  function drawMenu(time) {
    bg(time);
    var gx = x.createRadialGradient(W / 2, 250, 20, W / 2, 250, 420);
    gx.addColorStop(0, 'rgba(56,232,255,.22)');
    gx.addColorStop(1, 'rgba(56,232,255,0)');
    x.fillStyle = gx; x.fillRect(0, 0, W, 700);

    text('BEATLINE', W / 2, 190, 78, '#f4f2ff', 800);
    x.save();
    x.shadowColor = '#38e8ff'; x.shadowBlur = 34;
    text('BEATLINE', W / 2, 190, 78, 'rgba(56,232,255,.35)', 800);
    x.restore();
    text('four lanes · your keys are the melody', W / 2, 240, 20, '#8f8ab8', 600);

    for (var i = 0; i < TRACKS.length; i++) {
      var tr = TRACKS[i], yy = 320 + i * 176, on = i === sel;
      var col = tr.cover;
      x.save();
      roundRect(x, 40, yy, W - 80, 148, 22);
      x.fillStyle = on ? 'rgba(255,255,255,.07)' : 'rgba(255,255,255,.028)';
      x.fill();
      x.lineWidth = on ? 3 : 1;
      x.strokeStyle = on ? col : 'rgba(255,255,255,.10)';
      if (on) { x.shadowColor = col; x.shadowBlur = 26; }
      x.stroke();
      x.restore();
      x.fillStyle = col;
      roundRect(x, 68, yy + 44, 8, 60, 4); x.fill();
      text(tr.name, 96, yy + 62, 34, on ? '#fff' : '#cfcbf0', 800, 'left');
      text(tr.note, 96, yy + 96, 18, '#8f8ab8', 500, 'left');
      text(tr.bpm + ' BPM', W - 70, yy + 62, 22, col, 800, 'right');
      text(Math.round(tr.bars * 4 * 60 / tr.bpm) + 's', W - 70, yy + 96, 18, '#8f8ab8', 600, 'right');
    }

    // difficulty pills
    var pills = [['normal', 'NORMAL'], ['hard', 'HARD']];
    for (i = 0; i < 2; i++) {
      var pw = 150, px = W / 2 - 160 + i * 170, py = 866, on2 = pills[i][0] === diff;
      roundRect(x, px, py, pw, 58, 29);
      x.fillStyle = on2 ? 'rgba(56,232,255,.18)' : 'rgba(255,255,255,.04)';
      x.fill();
      x.strokeStyle = on2 ? '#38e8ff' : 'rgba(255,255,255,.12)'; x.lineWidth = on2 ? 2 : 1; x.stroke();
      text(pills[i][1], px + pw / 2, py + 38, 22, on2 ? '#eaf9ff' : '#8f8ab8', 800);
    }
    text('arrow keys or tap a track to choose', W / 2, 968, 17, '#6f6a96', 500);

    // start button
    var pulse = 0.5 + 0.5 * Math.sin(time * 2.4);
    x.save();
    roundRect(x, 120, 1000, W - 240, 96, 26);
    x.fillStyle = 'rgba(56,232,255,' + (0.14 + pulse * 0.10) + ')';
    x.fill();
    x.strokeStyle = '#38e8ff'; x.lineWidth = 2;
    x.shadowColor = '#38e8ff'; x.shadowBlur = 20 + pulse * 16;
    x.stroke();
    x.restore();
    text('START', W / 2, 1062, 40, '#eaf9ff', 800);

    text('D F J K · or tap the lanes', W / 2, 1150, 20, '#8f8ab8', 600);
    text('best ' + best.toLocaleString('en-US'), W / 2, 1196, 22, '#7ef0c0', 800);
    text('headphones help · nothing is downloaded', W / 2, 1240, 15, '#5f5a86', 500);
    K.draw(x);
  }

  function drawLanes() {
    for (var i = 0; i < LANES; i++) {
      var lx = X0 + i * LW;
      // rail: a soft column that brightens towards the hit line
      var rg = x.createLinearGradient(0, TOP - 30, 0, HIT + 40);
      rg.addColorStop(0, 'rgba(255,255,255,.012)');
      rg.addColorStop(0.75, LANE_COL[i] + '14');
      rg.addColorStop(1, LANE_COL[i] + '2e');
      x.fillStyle = rg;
      x.fillRect(lx + 14, TOP - 30, LW - 28, HIT - TOP + 70);
      // the flash of a pressed lane, rising from the line
      if (flash[i] > 0) {
        var fg = x.createLinearGradient(0, HIT, 0, HIT - 320);
        fg.addColorStop(0, LANE_COL[i]);
        fg.addColorStop(1, 'rgba(0,0,0,0)');
        x.save();
        x.globalAlpha = flash[i] * 0.22;
        x.fillStyle = fg;
        x.fillRect(lx + 14, HIT - 320, LW - 28, 320);
        x.restore();
      }
      // edges
      x.strokeStyle = 'rgba(255,255,255,.10)'; x.lineWidth = 1;
      x.beginPath(); x.moveTo(lx, TOP - 30); x.lineTo(lx, HIT + 40); x.stroke();
      // key button
      var on = press[i] > 0 || flash[i] > 0;
      x.save();
      roundRect(x, lx + 10, HIT + 46, LW - 20, 88, 20);
      x.fillStyle = on ? LANE_COL[i] : 'rgba(255,255,255,.05)';
      x.globalAlpha = on ? 0.55 : 1;
      x.fill();
      x.globalAlpha = 1;
      x.strokeStyle = on ? LANE_COL[i] : 'rgba(255,255,255,.14)';
      x.lineWidth = on ? 3 : 1.5;
      x.stroke();
      x.restore();
      text(LANE_KEY[i], lx + LW / 2, HIT + 104, 30,
           on ? '#04030b' : LANE_COL[i], 800);
    }
    // last lane edge
    x.strokeStyle = 'rgba(255,255,255,.10)';
    x.beginPath(); x.moveTo(X0 + LANES * LW, TOP - 30); x.lineTo(X0 + LANES * LW, HIT + 40); x.stroke();

    // hit line
    var glow = 0.45 + 0.55 * Math.abs(Math.sin(songT / spb * Math.PI));
    x.save();
    x.shadowColor = '#38e8ff'; x.shadowBlur = 22 * glow;
    x.strokeStyle = 'rgba(190,250,255,' + (0.55 + glow * 0.35) + ')';
    x.lineWidth = 4;
    x.beginPath(); x.moveTo(X0, HIT); x.lineTo(X0 + LANES * LW, HIT); x.stroke();
    x.restore();
  }

  function drawNotes() {
    for (var i = 0; i < chart.length; i++) {
      var n = chart[i];
      if (n.judged) continue;
      var d = n.t - songT;
      if (d > TRAVEL || d < -WIN.ok) continue;
      var py = HIT - (d / TRAVEL) * (HIT - TOP);
      var lx = laneX(n.lane);
      var near = Math.max(0, 1 - Math.abs(d) / WIN.great);
      x.save();
      x.globalAlpha = Math.min(1, (TRAVEL - d) * 6 + 0.25);
      // tail
      var tg = x.createLinearGradient(0, py - 70, 0, py);
      tg.addColorStop(0, 'rgba(255,255,255,0)');
      tg.addColorStop(1, LANE_COL[n.lane]);
      x.fillStyle = tg; x.globalAlpha *= 0.35;
      x.fillRect(lx - 8, py - 70, 16, 70);
      x.globalAlpha = Math.min(1, (TRAVEL - d) * 6 + 0.25);
      x.shadowColor = LANE_COL[n.lane]; x.shadowBlur = 18 + near * 22;
      roundRect(x, lx - 62, py - 13, 124, 26, 13);
      x.fillStyle = LANE_COL[n.lane];
      x.fill();
      if (near > 0.45) {
        roundRect(x, lx - 50, py - 8, 100, 16, 8);
        x.fillStyle = 'rgba(255,255,255,' + (0.25 + near * 0.7) + ')';
        x.fill();
      }
      x.restore();
    }
  }

  function drawPlay(time) {
    bg(time);
    drawLanes();
    drawNotes();

    // combo
    if (combo > 2) {
      x.save();
      x.globalAlpha = 0.9;
      text(String(combo), W / 2, HIT - 190, 96, 'rgba(255,255,255,.13)', 800);
      text('COMBO', W / 2, HIT - 156, 18, 'rgba(255,255,255,.10)', 800);
      x.restore();
    }

    // judgement
    if (judgeAge < 0.55) {
      var a = Math.max(0, 1 - judgeAge / 0.55);
      x.save(); x.globalAlpha = a;
      text(judgeText, W / 2, HIT + 172, 30, judgeCol, 800);
      x.restore();
    }

    // top: track, bpm, progress
    text(T.name, 40, 88, 28, '#f4f2ff', 800, 'left');
    text(T.bpm + ' BPM · ' + (diff === 'hard' ? 'HARD' : 'NORMAL'), 40, 120, 17, '#8f8ab8', 600, 'left');
    var pct = Math.max(0, Math.min(1, songT / total));
    x.fillStyle = 'rgba(255,255,255,.09)';
    roundRect(x, 40, 30, W - 80, 8, 4); x.fill();
    x.fillStyle = '#38e8ff';
    roundRect(x, 40, 30, Math.max(8, (W - 80) * pct), 8, 4); x.fill();
    text(Math.round(pct * 100) + '%', W - 40, 88, 20, '#8f8ab8', 700, 'right');

    // signal bar
    var sw = W - 120, sx = 60, sy = 1178;
    x.fillStyle = 'rgba(255,255,255,.08)';
    roundRect(x, sx, sy, sw, 16, 8); x.fill();
    var col = signal > 60 ? '#7ef0c0' : signal > 30 ? '#ffb347' : '#ff4d6d';
    x.fillStyle = col;
    roundRect(x, sx, sy, Math.max(10, sw * signal / 100), 16, 8); x.fill();
    text('SIGNAL', sx, sy - 10, 14, '#6f6a96', 700, 'left');
    text(Math.round(signal) + '%', sx + sw, sy - 10, 14, '#6f6a96', 700, 'right');

    K.draw(x);

    if (songT < countIn) {
      var left = Math.ceil((countIn - songT) / spb);
      x.save();
      x.globalAlpha = 0.9;
      text(String(Math.max(1, left)), W / 2, 560, 150, 'rgba(255,255,255,.10)', 800);
      text('GET READY', W / 2, 620, 28, 'rgba(255,255,255,.55)', 800);
      x.restore();
    }

    if (screen === 'pause') {
      x.fillStyle = 'rgba(4,3,12,.72)'; x.fillRect(0, 0, W, H);
      text('PAUSED', W / 2, 600, 64, '#f4f2ff', 800);
      text('tap or press P to continue', W / 2, 660, 22, '#8f8ab8', 600);
      text('the clock is stopped, not the track', W / 2, 700, 16, '#5f5a86', 500);
    }
  }

  var lastT = 0;
  function frame(now) {
    requestAnimationFrame(frame);
    var time = now / 1000;
    var dt = lastT ? Math.min(0.05, (now - lastT) / 1000) : 0.016;
    lastT = now;
    if (!document.hidden) {
      update(dt);
      K.update(dt);
      for (var fi = 0; fi < 4; fi++) flash[fi] = Math.max(0, flash[fi] - dt * 3.4);
    }
    if (screen === 'menu') drawMenu(time);
    else if (screen === 'over') { drawPlay(time); }
    else drawPlay(time);
  }

  /* ---------------------------------------------------------------- input */
  function local(ev) {
    var r = cv.getBoundingClientRect();
    return { x: (ev.clientX - r.left) * W / r.width, y: (ev.clientY - r.top) * H / r.height };
  }

  function laneAt(p) {
    if (p.x < X0 || p.x > X0 + LANES * LW) return -1;
    return Math.max(0, Math.min(3, Math.floor((p.x - X0) / LW)));
  }

  cv.addEventListener('pointerdown', function (ev) {
    ev.preventDefault();
    initAudio();
    if (ac && ac.state === 'suspended') { try { ac.resume(); } catch (e) {} }
    var p = local(ev);
    if (screen === 'menu') {
      for (var i = 0; i < TRACKS.length; i++) {
        var yy = 320 + i * 176;
        if (p.y >= yy && p.y <= yy + 148) { sel = i; flash[i] = 1; K.tone(520, 0.05, { vol: 0.12 }); return; }
      }
      if (p.y >= 866 && p.y <= 924) {
        var nx = p.x < W / 2 ? 'normal' : 'hard';
        if (nx !== diff) { diff = nx; K.tone(660, 0.05, { vol: 0.12 }); }
        return;
      }
      if (p.y >= 1000 && p.y <= 1096) { startTrack(sel); return; }
      if (p.y > 1096) { startTrack(sel); return; }
      return;
    }
    if (screen === 'pause') { pauseToggle(); return; }
    if (screen === 'over') {
      if (performance.now() - finishedAt > 700) reset();
      return;
    }
    var lane = laneAt(p);
    if (lane >= 0) tap(lane);
  }, { passive: false });

  document.addEventListener('keydown', function (ev) {
    var k = ev.key.toLowerCase();
    if (k === ' ' || k === 'enter') {
      if (screen === 'menu') { startTrack(sel); ev.preventDefault(); }
      else if (screen === 'over' && performance.now() - finishedAt > 500) reset();
      return;
    }
    if (screen === 'menu') {
      if (k === 'arrowdown' || k === 's') { sel = (sel + 1) % TRACKS.length; ev.preventDefault(); }
      else if (k === 'arrowup' || k === 'w') { sel = (sel + TRACKS.length - 1) % TRACKS.length; ev.preventDefault(); }
      else if (k === 'arrowleft' || k === 'arrowright') { diff = diff === 'normal' ? 'hard' : 'normal'; ev.preventDefault(); }
      else if (k === '1' || k === '2' || k === '3') { sel = +k - 1; ev.preventDefault(); }
      else if (k === 'h') { diff = diff === 'normal' ? 'hard' : 'normal'; ev.preventDefault(); }
      return;
    }
    if (k === 'p' || k === 'escape') { pauseToggle(); ev.preventDefault(); return; }
    if (k === 'r') { reset(); return; }
    var map = { d: 0, f: 1, j: 2, k: 3, arrowleft: 0, arrowdown: 1, arrowup: 2, arrowright: 3,
                a: 0, s: 1, l: 2, ';': 3 };
    if (map[k] != null) {
      if (!ev.repeat) tap(map[k]);
      ev.preventDefault();
    }
  });

  window.addEventListener('blur', function () {
    if (screen === 'play') pauseToggle();
  });

  window.MDN = Object.assign(window.MDN || {}, {
    restart: function () { reset(); },
    tap: function (lane) { return tap(lane); },
    start: function (i, d) {
      if (i != null) sel = i;
      if (d) diff = d;
      startTrack(sel);
    },
    state: function () {
      var next = null;
      for (var i = 0; i < chart.length; i++) { if (!chart[i].judged) { next = chart[i]; break; } }
      return {
        screen: screen, track: T ? T.id : null, diff: diff,
        score: Math.round(score), combo: combo, maxCombo: maxCombo,
        judged: judged, notes: chart.length, misses: misses,
        accuracy: judged ? Math.round(accSum / judged * 1000) / 10 : 100,
        signal: Math.round(signal * 10) / 10, song: Math.round(songT * 100) / 100,
        total: Math.round(total * 100) / 100,
        nextT: next ? Math.round(next.t * 1000) / 1000 : null,
        nextLane: next ? next.lane : null,
        nextY: next ? Math.round((HIT - ((next.t - songT) / TRAVEL) * (HIT - TOP))) : null,
        best: best, shortest: 0
      };
    }
  });

  reset();
  requestAnimationFrame(frame);
})();
