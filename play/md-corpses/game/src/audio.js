/**
 * Sound, synthesized. No files, no network, no dependency.
 *
 * Nothing is created until the first gesture: browsers block audio before
 * that, and a silent game should not cost a context on load. Every call is
 * guarded, so a broken audio stack can never break a run.
 */

const KEY_MUTE = "corpses.mute";
const KEY_AMB = "corpses.ambience";
const KEY_RAIN = "corpses.rain";

let ctx = null;
let master = null;
let noiseBuf = null;
let muted = readMuted();
let ambience = readAmbience();
let rainWanted = readRain();

// The cave itself: one wind bed, occasional drips, occasional distant falls.
// Nothing here exists before the first gesture, nothing runs outside a real
// browser, and every path is guarded so ambience can never break a run.
let ambBus = null;
let ambRunning = false;
let wind = null;
let rain = null;
let rainRunning = false;
let windTimer = 0;
let dripTimer = 0;
let thudTimer = 0;

function readMuted() {
  try {
    return localStorage.getItem(KEY_MUTE) === "1";
  } catch {
    return false;
  }
}

function saveMuted(value) {
  try {
    localStorage.setItem(KEY_MUTE, value ? "1" : "0");
  } catch {
    /* private mode: the choice just will not persist */
  }
}

/** Ambience is a setting, not a sound: absent means ON. */
function readAmbience() {
  try {
    return localStorage.getItem(KEY_AMB) !== "0";
  } catch {
    return true;
  }
}

function saveAmbience(value) {
  try {
    localStorage.setItem(KEY_AMB, value ? "1" : "0");
  } catch {
    /* private mode: the choice just will not persist */
  }
}

/** Rain answers to its own switch, and it too is ON unless told otherwise. */
function readRain() {
  try {
    return localStorage.getItem(KEY_RAIN) !== "0";
  } catch {
    return true;
  }
}

function saveRain(value) {
  try {
    localStorage.setItem(KEY_RAIN, value ? "1" : "0");
  } catch {
    /* private mode: the choice just will not persist */
  }
}

/** Create the context on the first real gesture. Returns null when unsupported. */
export function unlockAudio() {
  if (typeof window === "undefined") return null;
  if (ctx) {
    if (ctx.state === "suspended") {
      try {
        ctx.resume().catch(() => {});
      } catch {
        /* browsers may require a user gesture; pointerDown retries */
      }
    }
    return ctx;
  }
  const AC = window.AudioContext || window.webkitAudioContext;
  if (!AC) return null;
  try {
    ctx = new AC();
    master = ctx.createGain();
    master.gain.value = muted ? 0 : 0.5;
    master.connect(ctx.destination);

    ambBus = ctx.createGain();
    ambBus.gain.value = 0.9;
    ambBus.connect(master);

    const n = Math.floor(ctx.sampleRate * 0.5);
    noiseBuf = ctx.createBuffer(1, n, ctx.sampleRate);
    const data = noiseBuf.getChannelData(0);
    for (let i = 0; i < n; i++) data[i] = Math.random() * 2 - 1;
  } catch {
    ctx = null;
    master = null;
    noiseBuf = null;
    ambBus = null;
  }
  if (ctx && ctx.state === "suspended") {
    try {
      ctx.resume().catch(() => {});
    } catch {
      /* browsers may require a user gesture; pointerDown retries */
    }
  }
  syncAudioBeds(); // the cave and the rain start on entry; pointerDown retries if gated
  return ctx;
}

export function isMuted() {
  return muted;
}

export function setMuted(value) {
  muted = Boolean(value);
  saveMuted(muted);
  if (master && ctx) {
    const now = ctx.currentTime;
    master.gain.cancelScheduledValues(now);
    master.gain.setTargetAtTime(muted ? 0 : 0.5, now, 0.02);
  }
  syncAudioBeds(); // mute silences the beds too; unmute brings them back
  return muted;
}

export function isAmbience() {
  return ambience;
}

export function setAmbience(value) {
  ambience = Boolean(value);
  saveAmbience(ambience);
  syncAmbience();
  return ambience;
}

export function toggleAmbience() {
  return setAmbience(!ambience);
}

export function isRain() {
  return rainWanted;
}

/** Rain is independent of the cave: either one can fall on its own. */
export function setRain(value) {
  rainWanted = Boolean(value);
  saveRain(rainWanted);
  syncRain();
  return rainWanted;
}

export function toggleRain() {
  return setRain(!rainWanted);
}

export function toggleMute() {
  return setMuted(!muted);
}

/** For automated checks only; cheap and harmless. */
export function audioState() {
  return {
    muted,
    ambience,
    rain: rainRunning,
    running: ambRunning,
    ready: Boolean(ctx),
    state: ctx ? ctx.state : "none",
  };
}

function now() {
  return ctx ? ctx.currentTime : 0;
}

function noise(dur, filter, freq, q, peak, sweepTo) {
  if (!ctx || !noiseBuf) return;
  try {
    const t0 = now();
    const src = ctx.createBufferSource();
    src.buffer = noiseBuf;
    const bq = ctx.createBiquadFilter();
    bq.type = filter;
    bq.frequency.setValueAtTime(freq, t0);
    if (sweepTo) bq.frequency.exponentialRampToValueAtTime(sweepTo, t0 + dur);
    bq.Q.value = q;
    const g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.exponentialRampToValueAtTime(peak, t0 + Math.min(0.02, dur * 0.3));
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    src.connect(bq).connect(g).connect(master);
    src.start(t0);
    src.stop(t0 + dur + 0.02);
  } catch {
    /* audio must never throw into the loop */
  }
}

function tone(freq, dur, peak, type = "sine", toFreq = 0, delay = 0) {
  if (!ctx) return;
  try {
    const t0 = now() + delay;
    const osc = ctx.createOscillator();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, t0);
    if (toFreq) osc.frequency.exponentialRampToValueAtTime(toFreq, t0 + dur);
    const g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.exponentialRampToValueAtTime(peak, t0 + Math.min(0.03, dur * 0.25));
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    osc.connect(g).connect(master);
    osc.start(t0);
    osc.stop(t0 + dur + 0.02);
  } catch {
    /* ignore */
  }
}

function vibrate(ms) {
  if (muted || typeof navigator === "undefined" || !navigator.vibrate) return;
  try {
    navigator.vibrate(ms);
  } catch {
    /* some browsers refuse without a gesture */
  }
}

export const sfx = {
  /**
   * Air leaving the lungs. Power sets the volume and the sweep; `lift`
   * (0..1, how close you already are to the door) sets the pitch, so the
   * same gesture sounds higher and thinner as you climb. Reaching the top
   * is heard before it is seen.
   */
  jump(power = 1, lift = 0) {
    if (!ctx || muted) return;
    const p = Math.max(0.5, Math.min(1, power));
    const k = Math.max(0, Math.min(1, lift));
    const base = 300 + p * 420 + k * 460;
    noise(0.16, "bandpass", base, 1.1, 0.06 + p * 0.1, base * 2.4 + p * 600);
    if (k > 0.04) {
      // a faint rising body under the breath, only once you are near
      tone(240 + k * 240, 0.2, 0.028 * k + 0.012, "sine", 300 + k * 300);
    }
  },

  /** Bone hitting bone. Short, low, final. */
  death() {
    if (!ctx || muted) return;
    tone(150, 0.3, 0.2, "sine", 42);
    noise(0.26, "lowpass", 900, 0.8, 0.14, 160);
    vibrate(12);
  },

  /**
   * A body giving up a layer. `soft` is for the intermediate stages — a
   * whisper rather than a farewell — so a shaft of melting bodies does not
   * turn into a wall of noise.
   */
  dissolve(soft = false) {
    if (!ctx || muted) return;
    noise(soft ? 0.24 : 0.4, "bandpass", 1000, 0.9, soft ? 0.02 : 0.045, 2400);
  },

  /** Weight settling onto a corpse. */
  land() {
    if (!ctx || muted) return;
    noise(0.09, "lowpass", 420, 1, 0.06, 180);
    tone(96, 0.1, 0.05, "sine", 62);
  },

  /** The only reward in the game. */
  pin() {
    if (!ctx || muted) return;
    tone(620, 0.22, 0.07, "sine");
    tone(930, 0.26, 0.045, "sine", 0, 0.06);
  },

  /** The chain reached the door. One quiet rising fifth. */
  bridge() {
    if (!ctx || muted) return;
    tone(523, 0.5, 0.05, "sine");
    tone(784, 0.8, 0.035, "sine", 0, 0.09);
  },

  clear() {
    if (!ctx || muted) return;
    tone(196, 1.1, 0.055, "sine");
    tone(294, 1.2, 0.04, "sine", 0, 0.05);
    tone(392, 1.4, 0.035, "sine", 0, 0.1);
    vibrate([6, 40, 10]);
  },
};

// ────────────────────────────────────────────────────────────────────────────
//  THE CAVE  —  ambience. Off is a first-class state; on is the default.
//  A wind bed that never loops audibly, water that finds the dark on its own
//  schedule, and the occasional body you did not throw landing off to one
//  side. All of it synthesized, all of it guarded, none of it before a gesture.
// ────────────────────────────────────────────────────────────────────────────

function rand(a, b) {
  return a + Math.random() * (b - a);
}

function syncAmbience() {
  const shouldRun = Boolean(ctx && ambBus && ambience && !muted);
  if (shouldRun === ambRunning) return;
  if (shouldRun) startAmbience();
  else stopAmbience();
}

/** Rain is its own bed with its own switch, so it syncs on its own. */
function syncRain() {
  if (ctx && ambBus && rainWanted && !muted) startRain();
  else stopRain();
}

/** Entry, mute and the tab losing focus move both beds at once. */
function syncAudioBeds() {
  syncAmbience();
  syncRain();
}

function clearAmbTimers() {
  clearTimeout(windTimer);
  clearTimeout(dripTimer);
  clearTimeout(thudTimer);
  windTimer = dripTimer = thudTimer = 0;
}

function startAmbience() {
  if (!ctx || !ambBus || ambRunning) return;
  try {
    ambRunning = true;
    startWind();
    scheduleDrip(rand(3000, 9000));
    scheduleThud(rand(10000, 24000));
  } catch {
    ambRunning = false;
  }
}

function stopAmbience() {
  ambRunning = false;
  clearAmbTimers();
  stopWind();
}

// ── wind ────────────────────────────────────────────────────────────────────

/** Brown-ish noise: the hush of moving air, not the hiss of static. */
function startWind() {
  if (!ctx || !ambBus || wind) return;
  try {
    const n = Math.floor(ctx.sampleRate * 2.5);
    const buf = ctx.createBuffer(1, n, ctx.sampleRate);
    const data = buf.getChannelData(0);
    let last = 0;
    for (let i = 0; i < n; i++) {
      const white = Math.random() * 2 - 1;
      last = (last + 0.02 * white) / 1.02;
      data[i] = last * 3.5;
    }
    const src = ctx.createBufferSource();
    src.buffer = buf;
    src.loop = true;
    const filt = ctx.createBiquadFilter();
    filt.type = "lowpass";
    filt.frequency.value = 240;
    filt.Q.value = 0.4;
    const gain = ctx.createGain();
    const t0 = now();
    gain.gain.setValueAtTime(0.0001, t0);
    gain.gain.exponentialRampToValueAtTime(0.045, t0 + 3.5);
    src.connect(filt).connect(gain).connect(ambBus);
    src.start(t0);
    wind = { src, gain, filt };
    scheduleWindShift();
  } catch {
    wind = null;
  }
}

function stopWind() {
  if (!wind) return;
  try {
    const t = now();
    wind.gain.gain.cancelScheduledValues(t);
    wind.gain.gain.setTargetAtTime(0.0001, t, 0.25);
    wind.src.stop(t + 1.2);
  } catch {
    /* already gone */
  }
  wind = null;
}

/** The wind changes its mind every few seconds; sometimes it gusts. */
function scheduleWindShift() {
  clearTimeout(windTimer);
  if (!ambRunning || !wind) return;
  windTimer = setTimeout(() => {
    if (!ambRunning || !wind) return;
    try {
      const t = now();
      const gust = Math.random() < 0.35;
      wind.gain.gain.setTargetAtTime(
        gust ? rand(0.07, 0.1) : rand(0.025, 0.05),
        t,
        rand(0.8, 1.8),
      );
      wind.filt.frequency.setTargetAtTime(
        gust ? rand(380, 620) : rand(160, 320),
        t,
        rand(1.2, 2.6),
      );
    } catch {
      /* ignore */
    }
    scheduleWindShift();
  }, rand(2800, 6500));
}

// ── rain ────────────────────────────────────────────────────────────────────

/**
 * Rain falling somewhere above the shaft: a bed of high-passed noise, quiet
 * enough to sit under the wind. Drips are events; this is the weather.
 */
function startRain() {
  if (!ctx || !ambBus || rain) return;
  try {
    const n = Math.floor(ctx.sampleRate * 2.5);
    const buf = ctx.createBuffer(1, n, ctx.sampleRate);
    const data = buf.getChannelData(0);
    for (let i = 0; i < n; i++) data[i] = Math.random() * 2 - 1;

    const src = ctx.createBufferSource();
    src.buffer = buf;
    src.loop = true;
    const hp = ctx.createBiquadFilter();
    hp.type = "highpass";
    hp.frequency.value = 1400;
    const shimmer = ctx.createBiquadFilter();
    shimmer.type = "peaking";
    shimmer.frequency.value = 5200;
    shimmer.Q.value = 0.9;
    shimmer.gain.value = 5;
    const gain = ctx.createGain();

    const t0 = now();
    gain.gain.setValueAtTime(0.0001, t0);
    gain.gain.exponentialRampToValueAtTime(0.03, t0 + 0.6); // heard at once, no long swell
    src.connect(hp).connect(shimmer).connect(gain).connect(ambBus);
    src.start(t0 + 0.37); // offset from the wind, so the two never lock
    rain = { src, gain };
    rainRunning = true;
  } catch {
    rain = null;
  }
}

function stopRain() {
  if (!rain) return;
  try {
    const t = now();
    rain.gain.gain.cancelScheduledValues(t);
    rain.gain.gain.setTargetAtTime(0.0001, t, 0.08);
    rain.src.stop(t + 0.5);
  } catch {
    /* already gone */
  }
  rain = null;
  rainRunning = false;
}

// ── water ───────────────────────────────────────────────────────────────────

function scheduleDrip(delayMs) {
  clearTimeout(dripTimer);
  if (!ambRunning) return;
  dripTimer = setTimeout(() => {
    if (!ambRunning) return;
    drip(rand(-0.85, 0.85));
    scheduleDrip(rand(5000, 15000));
  }, delayMs);
}

/** A drop of water in the dark: a short glide down, a speck of splash. */
function drip(pan) {
  if (!ctx || !ambBus) return;
  try {
    const dest = panner(pan);
    if (!dest) return;
    const t0 = now();

    const osc = ctx.createOscillator();
    osc.type = "sine";
    osc.frequency.setValueAtTime(rand(1100, 1600), t0);
    osc.frequency.exponentialRampToValueAtTime(rand(320, 420), t0 + 0.11);
    const g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.exponentialRampToValueAtTime(0.035, t0 + 0.008);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.14);
    osc.connect(g).connect(dest);
    osc.start(t0);
    osc.stop(t0 + 0.16);

    if (noiseBuf) {
      const src = ctx.createBufferSource();
      src.buffer = noiseBuf;
      const bq = ctx.createBiquadFilter();
      bq.type = "bandpass";
      bq.frequency.value = rand(2600, 3600);
      bq.Q.value = 1.4;
      const ng = ctx.createGain();
      ng.gain.setValueAtTime(0.0001, t0 + 0.01);
      ng.gain.exponentialRampToValueAtTime(0.012, t0 + 0.03);
      ng.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.09);
      src.connect(bq).connect(ng).connect(dest);
      src.start(t0 + 0.01);
      src.stop(t0 + 0.11);
    }
  } catch {
    /* ignore */
  }
}

// ── distant falls ───────────────────────────────────────────────────────────

function scheduleThud(delayMs) {
  clearTimeout(thudTimer);
  if (!ambRunning) return;
  thudTimer = setTimeout(() => {
    if (!ambRunning) return;
    distantCorpse(Math.random() < 0.5 ? rand(-0.95, -0.55) : rand(0.55, 0.95));
    scheduleThud(rand(18000, 45000));
  }, delayMs);
}

function panner(pan) {
  try {
    if (ctx.createStereoPanner) {
      const p = ctx.createStereoPanner();
      p.pan.value = Math.max(-1, Math.min(1, pan));
      p.connect(ambBus);
      return p;
    }
  } catch {
    /* fall through to center */
  }
  try {
    const g = ctx.createGain();
    g.connect(ambBus);
    return g;
  } catch {
    return null;
  }
}

/** A body you did not throw, landing off the path — always one side only. */
function distantCorpse(pan) {
  if (!ctx || !ambBus) return;
  try {
    const dest = panner(pan);
    if (!dest) return;
    const t0 = now();

    const osc = ctx.createOscillator();
    osc.type = "sine";
    osc.frequency.setValueAtTime(rand(78, 92), t0);
    osc.frequency.exponentialRampToValueAtTime(44, t0 + 0.32);
    const g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, t0);
    g.gain.exponentialRampToValueAtTime(0.075, t0 + 0.012);
    g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.38);
    osc.connect(g).connect(dest);
    osc.start(t0);
    osc.stop(t0 + 0.4);

    if (noiseBuf) {
      const src = ctx.createBufferSource();
      src.buffer = noiseBuf;
      const bq = ctx.createBiquadFilter();
      bq.type = "lowpass";
      bq.frequency.setValueAtTime(520, t0);
      bq.frequency.exponentialRampToValueAtTime(140, t0 + 0.3);
      const ng = ctx.createGain();
      ng.gain.setValueAtTime(0.0001, t0);
      ng.gain.exponentialRampToValueAtTime(0.045, t0 + 0.015);
      ng.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.32);
      src.connect(bq).connect(ng).connect(dest);
      src.start(t0);
      src.stop(t0 + 0.34);

      // a small scatter of debris — bones settling after the fall
      for (let i = 0; i < 3; i++) {
        const dt = t0 + 0.1 + i * rand(0.05, 0.09);
        const tick = ctx.createBufferSource();
        tick.buffer = noiseBuf;
        const tf = ctx.createBiquadFilter();
        tf.type = "bandpass";
        tf.frequency.value = rand(900, 1800);
        tf.Q.value = 2.2;
        const tg = ctx.createGain();
        tg.gain.setValueAtTime(0.0001, dt);
        tg.gain.exponentialRampToValueAtTime(0.008, dt + 0.006);
        tg.gain.exponentialRampToValueAtTime(0.0001, dt + 0.05);
        tick.connect(tf).connect(tg).connect(dest);
        tick.start(dt);
        tick.stop(dt + 0.06);
      }
    }
  } catch {
    /* ignore */
  }
}

// A hidden tab has no right to keep the wind blowing.
if (typeof document !== "undefined" && document.addEventListener) {
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      stopAmbience();
      stopRain();
    } else {
      syncAudioBeds();
    }
  });
}
