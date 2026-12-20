/**
 * Small Web Audio engine (no audio files).
 * Every effect is synthesized: arrow launch, score chime, bounce, damage,
 * hint ping, level clear, victory fanfare and game over.
 */

const STORAGE_KEY = 'vektor:muted';
const RAIN_KEY = 'vektor:rain';
const MASTER_GAIN = 0.7;
/** Level of the rain bed relative to the master gain. */
const RAIN_LEVEL = 0.085;

function readMuted() {
  try {
    return localStorage.getItem(STORAGE_KEY) === '1';
  } catch {
    return false;
  }
}

function writeMuted(value) {
  try {
    localStorage.setItem(STORAGE_KEY, value ? '1' : '0');
  } catch {
    /* storage may be blocked; sound should still work */
  }
}

function readRain() {
  try {
    return localStorage.getItem(RAIN_KEY) === '1';
  } catch {
    return false;
  }
}

function writeRain(value) {
  try {
    localStorage.setItem(RAIN_KEY, value ? '1' : '0');
  } catch {
    /* storage may be blocked; the ambience still works for this session */
  }
}

export class AudioEngine {
  constructor() {
    this.ctx = null;
    this.master = null;
    this.comp = null;
    this.noiseBuffer = null;
    this.muted = readMuted();
    this.rainOn = readRain();
    this.rainSource = null;
    this.rainGain = null;
    this.rainSwell = null;
  }

  get isRainOn() {
    return this.rainOn;
  }

  get isMuted() {
    return this.muted;
  }

  get t() {
    return this.ctx.currentTime;
  }

  unlock() {
    const ctx = this.ensure();
    if (ctx && ctx.state === 'suspended') ctx.resume();
    /* The ambience can only start on a user gesture, so the saved setting
       takes effect the first time the player touches the screen. */
    if (this.rainOn && !this.rainSource) this.startRain();
  }

  ensure() {
    if (this.ctx) return this.ctx;
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return null;

    this.ctx = new AudioCtx();
    this.comp = this.ctx.createDynamicsCompressor();
    this.comp.threshold.value = -18;
    this.comp.knee.value = 24;
    this.comp.ratio.value = 3;
    this.comp.attack.value = 0.003;
    this.comp.release.value = 0.25;

    this.master = this.ctx.createGain();
    this.master.gain.value = this.muted ? 0 : MASTER_GAIN;
    this.master.connect(this.comp).connect(this.ctx.destination);
    this.noiseBuffer = this.buildNoise();

    return this.ctx;
  }

  setMuted(value) {
    this.muted = Boolean(value);
    writeMuted(this.muted);
    if (this.master) {
      this.master.gain.setTargetAtTime(this.muted ? 0 : MASTER_GAIN, this.ctx.currentTime, 0.02);
    }
    return this.muted;
  }

  toggleMuted() {
    if (this.ctx) this.unlock();
    return this.setMuted(!this.muted);
  }

  buildNoise() {
    const ctx = this.ctx;
    const length = Math.floor(ctx.sampleRate * 0.8);
    const buffer = ctx.createBuffer(1, length, ctx.sampleRate);
    const data = buffer.getChannelData(0);
    for (let i = 0; i < length; i += 1) data[i] = Math.random() * 2 - 1;
    return buffer;
  }

  /* ------------------------------- helpers ------------------------------- */

  ready() {
    if (this.muted) return null;
    const ctx = this.ensure();
    if (!ctx) return null;
    if (ctx.state === 'suspended') ctx.resume();
    return ctx;
  }

  panner(pan) {
    if (typeof this.ctx.createStereoPanner !== 'function') return null;
    const node = this.ctx.createStereoPanner();
    node.pan.value = Math.max(-1, Math.min(1, pan));
    return node;
  }

  connect(gain, pan) {
    const panNode = this.panner(pan);
    if (panNode) gain.connect(panNode).connect(this.master);
    else gain.connect(this.master);
  }

  noise(t, { type = 'bandpass', from, to, q = 1, peak = 0.3, attack = 0.01, dur = 0.3, pan = 0 }) {
    const src = this.ctx.createBufferSource();
    src.buffer = this.noiseBuffer;
    const filter = this.ctx.createBiquadFilter();
    filter.type = type;
    filter.Q.value = q;
    filter.frequency.setValueAtTime(from, t);
    if (to && to !== from) filter.frequency.exponentialRampToValueAtTime(to, t + dur);
    const gain = this.ctx.createGain();
    gain.gain.setValueAtTime(0.0001, t);
    gain.gain.exponentialRampToValueAtTime(peak, t + attack);
    gain.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    src.connect(filter).connect(gain);
    this.connect(gain, pan);
    src.start(t);
    src.stop(t + dur + 0.05);
  }

  tone(t, { freq, to, type = 'sine', peak = 0.2, attack = 0.008, dur = 0.2, pan = 0 }) {
    const osc = this.ctx.createOscillator();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, t);
    if (to) osc.frequency.exponentialRampToValueAtTime(to, t + dur);
    const gain = this.ctx.createGain();
    gain.gain.setValueAtTime(0.0001, t);
    gain.gain.exponentialRampToValueAtTime(peak, t + attack);
    gain.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    osc.connect(gain);
    this.connect(gain, pan);
    osc.start(t);
    osc.stop(t + dur + 0.05);
  }

  chord(t, freqs, { type = 'triangle', peak = 0.12, dur = 0.5, spread = 0 } = {}) {
    freqs.forEach((freq, i) => {
      this.tone(t + i * spread, { freq, type, peak, dur });
    });
  }

  /* -------------------------------- rain --------------------------------- */

  /** Four seconds of shaped noise: a muffled floor plus brighter splashes,
      so the loop reads as weather instead of static. */
  buildRainBuffer() {
    const ctx = this.ctx;
    const length = Math.floor(ctx.sampleRate * 4);
    const buffer = ctx.createBuffer(1, length, ctx.sampleRate);
    const data = buffer.getChannelData(0);
    let last = 0;
    for (let i = 0; i < length; i += 1) {
      const white = Math.random() * 2 - 1;
      last = 0.86 * last + 0.14 * white;
      data[i] = last * 1.7;
    }
    for (let drop = 0; drop < 110; drop += 1) {
      const at = Math.floor(Math.random() * (length - 2000));
      const amp = 0.1 + Math.random() * 0.22;
      for (let k = 0; k < 1400; k += 1) {
        data[at + k] += (Math.random() * 2 - 1) * amp * Math.exp(-k / 300);
      }
    }
    return buffer;
  }

  startRain() {
    const ctx = this.ensure();
    if (!ctx) return false;
    if (ctx.state === 'suspended') ctx.resume();
    if (this.rainSource) return true;

    const source = ctx.createBufferSource();
    source.buffer = this.buildRainBuffer();
    source.loop = true;

    const low = ctx.createBiquadFilter();
    low.type = 'lowpass';
    low.frequency.value = 1500;
    low.Q.value = 0.5;
    const high = ctx.createBiquadFilter();
    high.type = 'highpass';
    high.frequency.value = 220;

    const gain = ctx.createGain();
    gain.gain.value = 0.0001;

    /* A very slow swell keeps the bed breathing like real rain. */
    const swell = ctx.createOscillator();
    swell.type = 'sine';
    swell.frequency.value = 0.11;
    const depth = ctx.createGain();
    depth.gain.value = RAIN_LEVEL * 0.3;
    swell.connect(depth).connect(gain.gain);

    source.connect(high).connect(low).connect(gain).connect(this.master);
    source.start();
    swell.start();
    gain.gain.setTargetAtTime(RAIN_LEVEL, ctx.currentTime, 0.8);

    this.rainSource = source;
    this.rainGain = gain;
    this.rainSwell = swell;
    return true;
  }

  stopRain() {
    if (!this.rainSource) return;
    const ctx = this.ctx;
    const source = this.rainSource;
    const gain = this.rainGain;
    const swell = this.rainSwell;
    this.rainSource = null;
    this.rainGain = null;
    this.rainSwell = null;
    if (!ctx) return;
    gain.gain.setTargetAtTime(0.0001, ctx.currentTime, 0.2);
    const stopAt = ctx.currentTime + 1.2;
    try {
      source.stop(stopAt);
      swell.stop(stopAt);
    } catch {
      /* already stopped */
    }
  }

  setRain(value) {
    this.rainOn = Boolean(value);
    writeRain(this.rainOn);
    if (this.rainOn) this.startRain();
    else this.stopRain();
    return this.rainOn;
  }

  toggleRain() {
    if (this.ctx) this.unlock();
    return this.setRain(!this.rainOn);
  }

  /* ------------------------------- effects ------------------------------- */

  /** Arrow sliding out: airy sweep plus a soft pluck. */
  launch(dir = 'up') {
    if (!this.ready()) return;
    const pan = dir === 'left' ? -0.55 : dir === 'right' ? 0.55 : 0;
    const t = this.t;
    this.noise(t, { from: 640, to: 3600, q: 0.8, peak: 0.2, dur: 0.3, pan });
    const base = dir === 'down' ? 460 : dir === 'up' ? 720 : 560;
    this.tone(t, { freq: base, to: base * 0.42, type: 'triangle', peak: 0.06, dur: 0.2, pan });
  }

  /** Combo chime; rises with the streak. */
  score(combo = 1) {
    if (!this.ready()) return;
    const t = this.t;
    const step = Math.min(combo - 1, 5);
    const freq = 660 * Math.pow(2, step / 12);
    this.tone(t, { freq, type: 'sine', peak: 0.1, dur: 0.16 });
    this.tone(t + 0.045, { freq: freq * 1.5, type: 'sine', peak: 0.055, dur: 0.14 });
    this.noise(t, { type: 'highpass', from: 4200, to: 6200, peak: 0.05, dur: 0.12 });
  }

  /** Arrow hitting another arrow: deep thud plus metallic knock. */
  bounce() {
    if (!this.ready()) return;
    const t = this.t;
    this.tone(t, { freq: 210, to: 58, type: 'sine', peak: 0.5, dur: 0.24 });
    this.noise(t, { type: 'lowpass', from: 2800, to: 520, q: 0.7, peak: 0.32, dur: 0.14 });
    this.tone(t + 0.02, { freq: 940, to: 520, type: 'square', peak: 0.06, dur: 0.12 });
    this.tone(t + 0.12, { freq: 150, to: 84, type: 'sine', peak: 0.16, dur: 0.2 });
  }

  /** Losing a heart: two falling notes. */
  hurt() {
    if (!this.ready()) return;
    const t = this.t;
    this.tone(t, { freq: 520, to: 390, type: 'triangle', peak: 0.16, dur: 0.14 });
    this.tone(t + 0.12, { freq: 390, to: 196, type: 'triangle', peak: 0.15, dur: 0.28 });
    this.noise(t + 0.02, { type: 'lowpass', from: 900, to: 300, peak: 0.1, dur: 0.25 });
  }

  /** Hint: bright two-note ping. */
  hint() {
    if (!this.ready()) return;
    const t = this.t;
    this.tone(t, { freq: 1180, type: 'sine', peak: 0.12, dur: 0.2 });
    this.tone(t + 0.09, { freq: 1770, type: 'sine', peak: 0.09, dur: 0.28 });
  }

  /** Level cleared: rising arpeggio with a soft shimmer. */
  levelClear() {
    if (!this.ready()) return;
    const t = this.t;
    [523.25, 659.25, 783.99, 1046.5, 1318.5].forEach((freq, i) => {
      this.tone(t + i * 0.075, { freq, type: 'triangle', peak: 0.13, dur: 0.36 });
    });
    this.noise(t + 0.03, { type: 'highpass', from: 2800, to: 6400, peak: 0.075, dur: 0.4 });
  }

  /** Every level finished: bigger fanfare. */
  victory() {
    if (!this.ready()) return;
    const t = this.t;
    this.chord(t, [392, 523.25, 659.25], { type: 'sawtooth', peak: 0.055, dur: 0.6 });
    [523.25, 659.25, 783.99, 1046.5].forEach((freq, i) => {
      this.tone(t + 0.22 + i * 0.1, { freq, type: 'triangle', peak: 0.14, dur: 0.4 });
    });
    this.noise(t + 0.24, { type: 'highpass', from: 3200, to: 7000, peak: 0.08, dur: 0.5 });
  }

  /** Rewarded video collected. */
  reward() {
    if (!this.ready()) return;
    const t = this.t;
    [523.25, 659.25, 783.99, 1046.5, 1318.5].forEach((freq, i) => {
      this.tone(t + i * 0.08, { freq, type: 'sine', peak: 0.13, dur: 0.42 });
    });
    this.noise(t, { type: 'highpass', from: 3600, to: 7200, peak: 0.06, dur: 0.35 });
  }

  /** Out of hearts: low sad chord. */
  fail() {
    if (!this.ready()) return;
    const t = this.t;
    this.chord(t, [220, 261.63, 311.13], { type: 'sine', peak: 0.11, dur: 0.9, spread: 0.03 });
    this.tone(t + 0.18, { freq: 110, to: 74, type: 'triangle', peak: 0.12, dur: 0.9 });
  }

  /** UI click. */
  ui() {
    if (!this.ready()) return;
    this.tone(this.t, { freq: 760, to: 1180, type: 'sine', peak: 0.06, dur: 0.07 });
  }
}
