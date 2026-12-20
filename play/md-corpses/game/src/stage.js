import { mulberry32, clamp, lerp } from "./rng.js";

/** Logical design space. The renderer scales this to the viewport. */
export const VIEW = {
  W: 680,
  H: 1040,
  L: 86,          // inner left wall
  R: 594,         // inner right wall
  START_W: 156,
  SLAB_H: 14,
  BAND_LO: 190,   // shelf centres stay inside this band
  BAND_HI: 490,
};

export const THEMES = [
  { id: "ash",    sky: ["#070a10", "#0d1420", "#1a2634"], bone: "#e5e0d1", haze: "#22303f", glow: "#a8bed2", rust: "#6d3a33" },
  { id: "bone",   sky: ["#0a0a0b", "#151515", "#252320"], bone: "#eae2c9", haze: "#2b2925", glow: "#c8bd98", rust: "#70462f" },
  { id: "rust",   sky: ["#0c0807", "#181010", "#291a18"], bone: "#efd8c3", haze: "#38221f", glow: "#cf9a7a", rust: "#8c3b2c" },
  { id: "violet", sky: ["#08070d", "#130f20", "#211a32"], bone: "#e7dff3", haze: "#2a2240", glow: "#a895d8", rust: "#5b3a70" },
  { id: "deep",   sky: ["#05080a", "#081013", "#0f2026"], bone: "#daeeea", haze: "#16323a", glow: "#7fc3c0", rust: "#3a6870" },
];

/**
 * Highest a perfect jump can still climb at horizontal distance `d` with a
 * constant sideways `wind` (px/s², the same one World integrates). Solved from
 * the projectile equations over the flight time; anything above is unreachable
 * at any angle and power, which would make the stage unwinnable.
 */
export function maxRiseFor(d, wind = 0) {
  const v = 780; // PHYS.JUMP
  const g = 2450; // PHYS.G
  let best = -Infinity;
  for (let i = 1; i <= 160; i++) {
    const t = (i / 160) * 0.95;
    const vx = (d - 0.5 * wind * t * t) / t; // launch speed needed to arrive here
    if (Math.abs(vx) >= v) continue;
    const vy = Math.sqrt(v * v - vx * vx);
    const rise = vy * t - 0.5 * g * t * t;
    if (rise > best) best = rise;
  }
  return best;
}

/** A body is 18 tall, so feet start that far above the shelf top. */
const STAND_H = 18;

/** Breathing room left between the best possible arc and the required rise. */
const RISE_MARGIN = 22;

export function stageParams(i) {
  const s = Math.max(1, i | 0);
  return {
    anchors: Math.round(clamp(5 + (s - 1) * 0.9, 5, 11)),
    dy: [62, 78 + Math.min(14, s * 1.6)],
    dx: [128, 166 + Math.min(18, s * 3)],
    slabW: Math.round(clamp(66 - (s - 1) * 1.8, 50, 66)),
    decay: clamp(0.0064 + (s - 1) * 0.0011, 0.0064, 0.021),
    drain: clamp(0.09 + (s - 1) * 0.01, 0.09, 0.205),
    fogSpeed: s < 3 ? 0 : clamp((s - 2) * 2.4, 0, 17),
    wind: s < 5 ? 0 : (s % 2 ? 1 : -1) * clamp(130 + (s - 5) * 26, 0, 280),
    brittle: s >= 6 ? clamp(0.16 + (s - 6) * 0.06, 0, 0.45) : 0,
    theme: THEMES[(s - 1) % THEMES.length],
  };
}

/**
 * A stage is a vertical shaft of bone shelves. Every shelf is venomous:
 * touching it kills you. The only safe ground is the starting stone and
 * the bodies you leave behind.
 */
export function makeStage(index) {
  const s = Math.max(1, index | 0);
  const p = stageParams(s);
  const rng = mulberry32(0x9e3779b1 ^ Math.imul(s, 0x85ebca6b));

  const startX = VIEW.W / 2 + (rng() - 0.5) * 64;
  const start = { x: startX - VIEW.START_W / 2, y: 0, w: VIEW.START_W, h: 22 };
  const slabs = [];

  let cx = startX;
  let cy = 0;
  let dir = rng() < 0.5 ? -1 : 1;

  for (let i = 0; i < p.anchors; i++) {
    const half = p.slabW / 2;
    const lo = VIEW.BAND_LO;
    const hi = VIEW.BAND_HI;
    const mag = lerp(p.dx[0], p.dx[1], rng());
    // A shelf placed higher than the arc can reach is an unwinnable stage, so
    // the rise is capped by what the jump actually does at this distance.
    const reachable = maxRiseFor(mag, p.wind) - RISE_MARGIN + STAND_H;
    const dy = Math.min(lerp(p.dy[0], p.dy[1], rng()), Math.max(p.dy[0] * 0.6, reachable));

    let nx = cx + dir * mag;
    if (nx < lo || nx > hi) {
      dir *= -1;
      nx = cx + dir * mag;
    }
    nx = clamp(nx, lo, hi);

    // A shelf stacked straight above the last one cannot be climbed onto:
    // the body overhangs and the arc has nowhere to come down. Keep the zigzag open.
    if (Math.abs(nx - cx) < 110) {
      dir *= -1;
      nx = clamp(cx + dir * mag, lo, hi);
    }

    cy -= Math.round(dy);
    const brittle = rng() < p.brittle;
    slabs.push({
      id: i,
      cx: nx,
      x: nx - half,
      y: cy,
      w: p.slabW,
      h: VIEW.SLAB_H,
      decayMul: brittle ? 1.75 : 1,
      brittle,
    });

    cx = nx;
    if (rng() < 0.42) dir *= -1;
  }

  const last = slabs[slabs.length - 1];
  const gx = clamp(last.cx + (rng() - 0.5) * 150, VIEW.L + 74, VIEW.R - 74);
  const rise = 48 + rng() * 32;
  const goalBottom = last.y - rise;
  const goal = { cx: gx, x: gx - 27, y: goalBottom - 82, w: 54, h: 82 };

  return {
    index: s,
    theme: p.theme,
    params: p,
    start,
    startX,
    slabs,
    goal,
    decay: p.decay,
    drain: p.drain,
    wind: p.wind,
    fogStart: 300,
    fogEnd: 62,
    fogSpeed: p.fogSpeed,
    worldTop: goal.y - 250,
    worldBottom: 205,
    hint: s === 1,
  };
}
