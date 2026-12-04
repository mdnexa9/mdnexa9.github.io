/* MD Nexa game kit — sound, particles, screen shake and floating text.
 * Inlined before every game. No assets, no network: the audio is synthesised
 * with WebAudio and the effects are drawn on the game's own canvas.
 */
(function () {
  'use strict';

  var AC = window.AudioContext || window.webkitAudioContext;
  var ac = null, master = null, muted = false;
  try { muted = localStorage.getItem('mdn:mute') === '1'; } catch (e) {}

  function audio() {
    if (muted || !AC) return null;
    if (!ac) {
      try {
        ac = new AC();
        master = ac.createGain();
        master.gain.value = 0.3;
        master.connect(ac.destination);
      } catch (e) { ac = null; return null; }
    }
    if (ac.state === 'suspended') { try { ac.resume(); } catch (e) {} }
    return ac;
  }

  function tone(freq, dur, opt) {
    opt = opt || {};
    var a = audio(); if (!a) return;
    var t = a.currentTime;
    var o = a.createOscillator(), g = a.createGain();
    o.type = opt.type || 'sine';
    o.frequency.setValueAtTime(freq, t);
    if (opt.to) o.frequency.exponentialRampToValueAtTime(Math.max(24, opt.to), t + dur);
    var v = opt.vol == null ? 0.5 : opt.vol;
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(v, t + (opt.attack || 0.01));
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g); g.connect(master);
    o.start(t); o.stop(t + dur + 0.03);
  }

  function noise(dur, opt) {
    opt = opt || {};
    var a = audio(); if (!a) return;
    var t = a.currentTime, n = Math.floor(a.sampleRate * dur);
    var buf = a.createBuffer(1, n, a.sampleRate), d = buf.getChannelData(0);
    for (var i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n);
    var src = a.createBufferSource(); src.buffer = buf;
    var f = a.createBiquadFilter(); f.type = 'bandpass';
    f.frequency.value = opt.freq || 1400; f.Q.value = opt.q || 0.8;
    var g = a.createGain(); g.gain.value = opt.vol == null ? 0.35 : opt.vol;
    src.connect(f); f.connect(g); g.connect(master);
    src.start(t);
  }

  /* ---------- particles ---------- */
  var parts = [], pops = [];
  var shakeAmt = 0, shakeX = 0, shakeY = 0;

  function spawn(x, y, o) {
    o = o || {};
    parts.push({
      x: x, y: y,
      vx: (Math.random() - 0.5) * (o.speed || 5) + (o.vx || 0),
      vy: (Math.random() - 0.5) * (o.speed || 5) + (o.vy || 0) - (o.up || 0),
      life: o.life || 0.6, age: 0,
      size: o.size || (2 + Math.random() * 3),
      color: o.color || '#4ed5ff',
      gravity: o.gravity == null ? 14 : o.gravity,
      glow: o.glow !== false,
      spin: Math.random() * 6, square: !!o.square
    });
  }

  function burst(x, y, n, o) {
    o = o || {};
    for (var i = 0; i < n; i++) spawn(x, y, o);
  }

  function update(dt) {
    var i, p;
    for (i = parts.length - 1; i >= 0; i--) {
      p = parts[i];
      p.age += dt;
      if (p.age >= p.life) { parts.splice(i, 1); continue; }
      p.vy += p.gravity * dt;
      p.x += p.vx * dt * 60;
      p.y += p.vy * dt * 60;
      p.vx *= 0.985;
    }
    for (i = pops.length - 1; i >= 0; i--) {
      pops[i].age += dt;
      if (pops[i].age > pops[i].life) pops.splice(i, 1);
    }
    if (shakeAmt > 0) {
      shakeAmt = Math.max(0, shakeAmt - dt * 46);
      shakeX = (Math.random() - 0.5) * shakeAmt;
      shakeY = (Math.random() - 0.5) * shakeAmt;
    } else { shakeX = shakeY = 0; }
  }

  function draw(g) {
    var i, p, a;
    g.save();
    g.globalCompositeOperation = 'lighter';
    for (i = 0; i < parts.length; i++) {
      p = parts[i];
      a = 1 - p.age / p.life;
      g.globalAlpha = a;
      g.fillStyle = p.color;
      if (p.glow) { g.shadowColor = p.color; g.shadowBlur = 14 * a; }
      var s = p.size * (0.4 + a * 0.6);
      if (p.square) g.fillRect(p.x - s / 2, p.y - s / 2, s, s);
      else { g.beginPath(); g.arc(p.x, p.y, s, 0, 6.2832); g.fill(); }
    }
    g.restore();
    g.save();
    for (i = 0; i < pops.length; i++) {
      var t = pops[i];
      a = 1 - t.age / t.life;
      g.globalAlpha = a;
      g.fillStyle = t.color;
      g.font = '800 ' + t.size + 'px -apple-system,Segoe UI,Roboto,sans-serif';
      g.textAlign = 'center';
      g.shadowColor = t.color; g.shadowBlur = 16 * a;
      g.fillText(t.text, t.x, t.y - (1 - a) * 46);
    }
    g.restore();
  }

  function pop(x, y, text, color, size) {
    pops.push({ x: x, y: y, text: text, color: color || '#fff', size: size || 26, age: 0, life: 0.9 });
  }

  function shake(n) { shakeAmt = Math.min(26, shakeAmt + n); }

  function haptic(ms) {
    try { if (navigator.vibrate) navigator.vibrate(ms || 12); } catch (e) {}
  }

  function reset() { parts.length = 0; pops.length = 0; shakeAmt = 0; }

  /* ---------- sound toggle ---------- */
  function setMuted(m) {
    muted = !!m;
    try { localStorage.setItem('mdn:mute', muted ? '1' : '0'); } catch (e) {}
    var b = document.getElementById('snd');
    if (b) {
      b.setAttribute('aria-pressed', muted ? 'true' : 'false');
      b.title = muted ? 'Sound off' : 'Sound on';
      b.textContent = muted ? '🔇' : '🔊';
    }
  }
  function wireSound() {
    var b = document.getElementById('snd');
    if (!b) return;
    setMuted(muted);
    b.addEventListener('click', function () { setMuted(!muted); if (!muted) tone(660, 0.08, { vol: 0.3 }); });
  }

  // Browsers only allow audio after a gesture; resume on the first one.
  ['pointerdown', 'keydown', 'touchstart'].forEach(function (ev) {
    window.addEventListener(ev, function () { audio(); }, { once: true, passive: true });
  });

  window.Kit = {
    tone: tone, noise: noise,
    spawn: spawn, burst: burst, update: update, draw: draw, reset: reset,
    pop: pop, shake: shake, haptic: haptic,
    get shakeX() { return shakeX; },
    get shakeY() { return shakeY; },
    get muted() { return muted; },
    setMuted: setMuted, wireSound: wireSound,
    fx: function (name) {
      if (name === 'eat') { tone(600, 0.09, { type: 'square', to: 980, vol: 0.3 }); tone(1200, 0.06, { vol: 0.12 }); }
      else if (name === 'hit') { tone(220, 0.07, { type: 'square', to: 120, vol: 0.26 }); noise(0.05, { vol: 0.18, freq: 2200 }); }
      else if (name === 'break') { noise(0.09, { vol: 0.3, freq: 900 }); tone(300, 0.08, { to: 160, vol: 0.2 }); }
      else if (name === 'lose') { tone(320, 0.28, { type: 'sawtooth', to: 70, vol: 0.3 }); }
      else if (name === 'jump') { tone(420, 0.09, { type: 'triangle', to: 760, vol: 0.25 }); }
      else if (name === 'point') { tone(880, 0.08, { type: 'triangle', vol: 0.25 }); tone(1320, 0.1, { type: 'triangle', vol: 0.14 }); }
      else if (name === 'slice') { noise(0.06, { vol: 0.22, freq: 3200, q: 1.4 }); }
      else if (name === 'bomb') { noise(0.4, { vol: 0.55, freq: 260, q: 0.5 }); tone(90, 0.35, { type: 'sawtooth', to: 40, vol: 0.4 }); }
      else if (name === 'place') { tone(200, 0.06, { type: 'square', vol: 0.22 }); }
      else if (name === 'perfect') { tone(660, 0.07, { type: 'triangle', vol: 0.26 }); tone(990, 0.12, { type: 'triangle', vol: 0.2 }); }
    }
  };
})();
