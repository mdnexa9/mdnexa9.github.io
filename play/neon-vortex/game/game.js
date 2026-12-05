/* Neon Vortex — a 3D tunnel runner that runs entirely in the browser.
 *
 * No textures, no downloaded models, no sound files: the tunnel is rings of
 * light, the walls are cylinder arcs and the ship is a cone with a glow sprite.
 * Three.js is vendored next to this file, so the whole game is served from
 * this site.
 */
import * as THREE from './vendor/three.module.min.js';

/* ------------------------------------------------------------------ tuning */
const LANES = 12;                 // sectors around the tube
const TAU = Math.PI * 2;
const STEP = TAU / LANES;
const R = 6;                      // tunnel radius
const SHIP_R = 5.15;              // how far from the axis the ship rides
const CAM_Z = 8.6;                // camera distance down the tube
const SHIP_Z = 0;
const GATE_H = 2.4;               // depth of a wall
const HIT_Z = 1.4;                // depth window where a wall can hit you
const BASE_SPEED = 42;            // units per second at the start
const MAX_SPEED = 115;
const RAMP = 1.55;                // speed gained per second of a run
const GAP_TIME = 0.78;            // seconds between walls at the current speed
const RING_COUNT = 46;
const GATES = 16;
const ORBS = 26;
const SHIELDS = 3;

const COL = {
  bg: 0x06040f,
  ring: 0x1d3f7a,
  ringHot: 0x5ef2ff,
  rail: 0x123055,
  wall: 0xff2d95,
  wallEdge: 0xff8ec9,
  orb: 0x46f2c0,
  ship: 0x9ff7ff,
};

/* ------------------------------------------------------------------- dom */
const $ = (id) => document.getElementById(id);
const canvas = $('c');
const ui = {
  hud: $('hud'), score: $('ui-score'), speed: $('ui-speed'),
  combo: $('combo'), shields: [...document.querySelectorAll('#shields .sh')],
  menu: $('menu'), menuBest: $('menu-best'), start: $('btn-start'),
  over: $('over'), final: $('final'), best: $('f-best'), orbs: $('f-orbs'),
  topSpeed: $('f-speed'), again: $('btn-again'), name: $('name'),
  post: $('btn-post'), rank: $('r-rank'), flash: $('flash'),
};

/* --------------------------------------------------------------- renderer */
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
// A big phone screen at 2x is four times the pixels of the same canvas at 1x,
// and this scene is mostly overdraw; 1.5 keeps it sharp and keeps the frame
// budget free for the game itself.
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
const scene = new THREE.Scene();
scene.background = new THREE.Color(COL.bg);
scene.fog = new THREE.Fog(COL.bg, 30, 155);
const camera = new THREE.PerspectiveCamera(82, 1, 0.1, 300);
camera.position.set(0, 0, CAM_Z);

const glowTex = (() => {
  const s = 128, c = document.createElement('canvas');
  c.width = c.height = s;
  const ctx = c.getContext('2d');
  const g = ctx.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
  g.addColorStop(0, 'rgba(255,255,255,1)');
  g.addColorStop(0.28, 'rgba(255,255,255,.55)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, s, s);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
})();

/* ------------------------------------------------------------------ tunnel */
// Ring frames sliding towards the camera: they are the sense of speed.
const ringGeo = new THREE.TorusGeometry(R, 0.05, 4, LANES);
const rings = [];
for (let i = 0; i < RING_COUNT; i++) {
  const m = new THREE.Mesh(ringGeo, new THREE.MeshBasicMaterial({
    color: COL.ring, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false,
  }));
  m.position.z = 9 - i * 5;
  scene.add(m);
  rings.push(m);
}

// The tube body: a dark shell you are flying through. Without it the rings
// read as circles in empty space; with it the gaps in the walls read as holes.
{
  const g = new THREE.CylinderGeometry(R * 1.002, R * 1.002, 320, LANES, 1, true);
  g.rotateX(-Math.PI / 2);
  // Twelve long panels with a seam between them: the tube has a body now, and
  // the seams are the lines your eye follows down the tunnel.
  for (let l = 0; l < LANES; l++) {
    const pg = new THREE.CylinderGeometry(R * 0.996, R * 0.996, 320, 2, 1, true, l * STEP, STEP * 0.9);
    pg.rotateX(-Math.PI / 2);
    const panel = new THREE.Mesh(pg, new THREE.MeshBasicMaterial({
      color: l % 2 ? 0x0a1730 : 0x102a52, side: THREE.BackSide, transparent: true,
      opacity: l % 2 ? 0.5 : 0.78, depthWrite: false,
    }));
    panel.position.z = -150;
    panel.renderOrder = -1;
    scene.add(panel);
  }
}

// Twelve rails running down the tube: they read as walls without hiding the gaps.
{
  const pts = [];
  for (let i = 0; i < LANES; i++) {
    const a = i * STEP;
    const x = Math.sin(a) * R, y = Math.cos(a) * R;
    pts.push(new THREE.Vector3(x, y, 10), new THREE.Vector3(x, y, -230));
  }
  const g = new THREE.BufferGeometry().setFromPoints(pts);
  scene.add(new THREE.LineSegments(g, new THREE.LineBasicMaterial({
    color: 0x1d4f92, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false,
  })));
}

// The vanishing point gets a faint glow so the far end of the tube is not a
// hard little hole in the middle of the screen.
{
  const far = new THREE.Sprite(new THREE.SpriteMaterial({
    map: glowTex, color: 0x2bb7ff, transparent: true, opacity: 0.32,
    blending: THREE.AdditiveBlending, depthWrite: false,
  }));
  far.scale.set(46, 46, 1);
  far.position.z = -150;
  scene.add(far);
}

/* ----------------------------------------------------------------- streaks */
// Short dashes racing towards the camera: they are what actually sells speed.
const STREAKS = 90;
const streaks = [];
let streakGeo = null;
{
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(STREAKS * 6), 3));
  const lines = new THREE.LineSegments(g, new THREE.LineBasicMaterial({
    color: 0x9fe9ff, transparent: true, opacity: 0.55,
    blending: THREE.AdditiveBlending, depthWrite: false,
  }));
  lines.frustumCulled = false;
  scene.add(lines);
  streakGeo = g;
  for (let i = 0; i < STREAKS; i++) {
    streaks.push({ i, a: Math.random() * TAU, z: -Math.random() * 220, len: 2 + Math.random() * 6 });
  }
}

/* -------------------------------------------------------------------- ship */
const ship = new THREE.Group();
{
  const body = new THREE.Mesh(
    new THREE.ConeGeometry(0.34, 1.25, 4),
    new THREE.MeshBasicMaterial({ color: 0xe8ffff })
  );
  body.rotation.x = -Math.PI / 2;
  body.rotation.y = Math.PI / 4;
  ship.add(body);
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({
    map: glowTex, color: 0x5ef2ff, transparent: true, opacity: 0.9,
    blending: THREE.AdditiveBlending, depthWrite: false,
  }));
  glow.scale.set(2.1, 2.1, 1);
  glow.position.z = 0.15;
  ship.add(glow);
  for (const s of [-1, 1]) {
    const wing = new THREE.Mesh(
      new THREE.BoxGeometry(0.9, 0.06, 0.34),
      new THREE.MeshBasicMaterial({ color: 0x8ff6ff, transparent: true, opacity: 0.95 })
    );
    wing.position.set(s * 0.5, 0, 0.35);
    wing.rotation.z = s * 0.28;
    ship.add(wing);
  }
}
scene.add(ship);

/* ------------------------------------------------------------------- walls */
// Each gate owns one sector mesh per lane; lanes are switched on or off, so a
// wall of any shape costs no new geometry.
const gateGeo = new THREE.CylinderGeometry(R, R, GATE_H, 3, 1, true, 0, STEP * 1.02);
gateGeo.rotateX(-Math.PI / 2);
const wallMat = new THREE.MeshBasicMaterial({
  color: COL.wall, transparent: true, opacity: 0.92, side: THREE.DoubleSide, depthWrite: true,
});
const edgeMat = new THREE.LineBasicMaterial({
  color: COL.wallEdge, transparent: true, opacity: 0.95, blending: THREE.AdditiveBlending, depthWrite: false,
});
const edgeGeo = new THREE.EdgesGeometry(gateGeo);

const gates = [];
for (let i = 0; i < GATES; i++) {
  const g = new THREE.Group();
  g.visible = false;
  const sectors = [];
  for (let l = 0; l < LANES; l++) {
    const holder = new THREE.Group();
    const wall = new THREE.Mesh(gateGeo, wallMat);
    const edge = new THREE.LineSegments(edgeGeo, edgeMat);
    holder.add(wall, edge);
    holder.rotation.z = -l * STEP;
    holder.visible = false;
    g.add(holder);
    sectors.push(holder);
  }
  // A thin rim across the whole ring marks the plane of the wall early on.
  const rim = new THREE.Mesh(new THREE.TorusGeometry(R, 0.018, 3, LANES), new THREE.MeshBasicMaterial({
    color: 0xff6fb5, transparent: true, opacity: 0.5, blending: THREE.AdditiveBlending, depthWrite: false,
  }));
  g.add(rim);
  // A soft glow in the open gap: it tells the eye where to aim from far away.
  const aim = new THREE.Sprite(new THREE.SpriteMaterial({
    map: glowTex, color: 0x46f2c0, transparent: true, opacity: 0.75,
    blending: THREE.AdditiveBlending, depthWrite: false,
  }));
  aim.scale.set(1.5, 1.5, 1);
  g.add(aim);
  scene.add(g);
  gates.push({ obj: g, sectors, rim, aim, blocked: new Uint8Array(LANES), z: 0, live: false });
}

/* -------------------------------------------------------------------- orbs */
const orbGeo = new THREE.SphereGeometry(0.17, 10, 8);
const orbs = [];
for (let i = 0; i < ORBS; i++) {
  const g = new THREE.Group();
  const ball = new THREE.Mesh(orbGeo, new THREE.MeshBasicMaterial({ color: COL.orb }));
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({
    map: glowTex, color: 0x46f2c0, transparent: true, opacity: 0.85,
    blending: THREE.AdditiveBlending, depthWrite: false,
  }));
  halo.scale.set(1.5, 1.5, 1);
  g.add(ball, halo);
  g.visible = false;
  scene.add(g);
  orbs.push({ obj: g, z: 0, lane: 0, live: false });
}

/* ------------------------------------------------------------------ bursts */
const bursts = [];
for (let i = 0; i < 14; i++) {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({
    map: glowTex, color: 0xffffff, transparent: true, opacity: 0,
    blending: THREE.AdditiveBlending, depthWrite: false,
  }));
  s.visible = false;
  scene.add(s);
  bursts.push({ s, life: 0, max: 0.5, vx: 0, vy: 0, size: 1 });
}
function burst(x, y, z, color, size = 1.6, count = 4) {
  let used = 0;
  for (const b of bursts) {
    if (b.life > 0) continue;
    b.s.visible = true;
    b.s.material.color.setHex(color);
    b.s.position.set(x, y, z);
    b.life = b.max = 0.42 + Math.random() * 0.2;
    b.vx = (Math.random() - 0.5) * 6;
    b.vy = (Math.random() - 0.5) * 6;
    b.size = size * (0.7 + Math.random() * 0.6);
    if (++used >= count) break;
  }
}

/* ------------------------------------------------------------------- audio */
// Tiny synthesised blips — no audio files to download.
let actx = null;
function beep(freq, dur = 0.08, type = 'sine', gain = 0.05) {
  try {
    if (!actx) actx = new (window.AudioContext || window.webkitAudioContext)();
    if (actx.state === 'suspended') actx.resume();
    const o = actx.createOscillator(), g = actx.createGain();
    o.type = type;
    o.frequency.setValueAtTime(freq, actx.currentTime);
    g.gain.setValueAtTime(gain, actx.currentTime);
    g.gain.exponentialRampToValueAtTime(0.0001, actx.currentTime + dur);
    o.connect(g).connect(actx.destination);
    o.start();
    o.stop(actx.currentTime + dur);
  } catch (e) { /* audio is a bonus, never a requirement */ }
}

/* ------------------------------------------------------------------- state */
let state = 'menu';          // menu | playing | over
let dist = 0, score = 0, orbsHit = 0, shields = SHIELDS;
let speed = BASE_SPEED, topSpeed = BASE_SPEED;
let shipAngle = Math.PI, targetAngle = Math.PI;
let combo = 0, comboTimer = 0;
let invuln = 0, shake = 0, slowT = 0, elapsed = 0;
let posted = false;
let last = 0;

const bestKey = 'mdn-vortex-best';
const nameKey = 'mdn-vortex-name';
let best = Number(localStorage.getItem(bestKey) || 0);
ui.menuBest.textContent = best;

function clamp(x, a, b) { return x < a ? a : x > b ? b : x; }

function wallAt(gate, angle) {
  const a = ((angle % TAU) + TAU) % TAU;
  const lane = Math.floor(a / STEP) % LANES;
  return gate.blocked[lane] === 1;
}

function makeGatePattern(level) {
  // Higher levels leave a single lane open more often.
  const roll = Math.random();
  const free = level > 0.72 ? (roll < 0.62 ? 1 : 2)
    : level > 0.42 ? (roll < 0.32 ? 1 : roll < 0.8 ? 2 : 3)
      : (roll < 0.15 ? 2 : roll < 0.6 ? 3 : 4);
  const blocked = new Uint8Array(LANES).fill(1);
  const start = Math.floor(Math.random() * LANES);
  for (let i = 0; i < free; i++) blocked[(start + i) % LANES] = 0;
  return blocked;
}

function freeLanes(blocked) {
  const out = [];
  for (let i = 0; i < LANES; i++) if (!blocked[i]) out.push(i);
  return out;
}

function spawnGate(gate, z, level) {
  gate.blocked = makeGatePattern(level);
  gate.z = z;
  gate.live = true;
  gate.obj.position.z = z;
  gate.obj.visible = true;
  for (let l = 0; l < LANES; l++) gate.sectors[l].visible = gate.blocked[l] === 1;
  const open = freeLanes(gate.blocked);
  if (open.length) {
    // centre of the free run, so the aim glow sits in the hole and not at one edge
    let first = open[0];
    for (let i = 1; i < open.length; i++) {
      if (open[i] !== (open[i - 1] + 1) % LANES) { first = open[i]; break; }
    }
    const mid = (first + (open.length - 1) / 2) * STEP;
    gate.aim.position.set(Math.sin(mid) * SHIP_R, Math.cos(mid) * SHIP_R, 0);
    gate.aim.visible = true;
    gate.aim.scale.setScalar(1.2 + open.length * 0.18);
  } else {
    gate.aim.visible = false;
  }
  return gate;
}

function spawnOrb(orb, z, lane) {
  orb.z = z;
  orb.lane = lane;
  orb.live = true;
  orb.obj.visible = true;
  const a = lane * STEP;
  orb.obj.position.set(Math.sin(a) * SHIP_R, Math.cos(a) * SHIP_R, z);
}

function resetRun() {
  dist = 0; score = 0; orbsHit = 0; shields = SHIELDS;
  speed = BASE_SPEED; topSpeed = BASE_SPEED;
  shipAngle = Math.PI; targetAngle = Math.PI;
  combo = 0; comboTimer = 0; invuln = 0; shake = 0; slowT = 0; elapsed = 0;
  posted = false;
  for (const g of gates) { g.live = false; g.obj.visible = false; }
  for (const o of orbs) { o.live = false; o.obj.visible = false; }
  for (let i = 0; i < RING_COUNT; i++) rings[i].position.z = 9 - i * 5;
  paintHud(true);
  ui.post.disabled = false;
  ui.post.textContent = 'Post score';
  ui.rank.textContent = '';
}

function start() {
  resetRun();
  state = 'playing';
  ui.menu.classList.remove('on');
  ui.over.classList.remove('on');
  ui.hud.classList.remove('hidden');
  beep(520, 0.09, 'triangle', 0.05);
  beep(780, 0.12, 'triangle', 0.04);
}

function gameOver() {
  state = 'over';
  if (dist > best) {
    best = Math.round(dist);
    localStorage.setItem(bestKey, String(best));
  }
  ui.menuBest.textContent = best;
  ui.final.textContent = Math.round(dist);
  ui.best.textContent = best;
  ui.orbs.textContent = orbsHit;
  ui.topSpeed.textContent = Math.round(topSpeed * 2.2);
  ui.name.value = localStorage.getItem(nameKey) || '';
  ui.over.classList.add('on');
  ui.hud.classList.add('hidden');
  beep(300, 0.18, 'sawtooth', 0.06);
  beep(180, 0.3, 'sawtooth', 0.05);
}

function paintHud() {
  ui.score.textContent = Math.round(dist);
  const pct = clamp((speed - BASE_SPEED) / (MAX_SPEED - BASE_SPEED), 0, 1);
  ui.speed.style.width = (14 + pct * 86).toFixed(1) + '%';
  ui.shields.forEach((el, i) => el.classList.toggle('gone', i >= shields));
  if (combo > 1) {
    ui.combo.textContent = '×' + combo;
    ui.combo.classList.add('on');
  } else {
    ui.combo.classList.remove('on');
  }
}

/* ------------------------------------------------------------------ input */
function turn(dir) {
  if (state !== 'playing') return;
  targetAngle += dir * STEP;
  beep(660, 0.05, 'square', 0.025);
}

let pointer = null;
canvas.addEventListener('pointerdown', (e) => {
  if (state !== 'playing') return;
  pointer = { id: e.pointerId, x0: e.clientX, x: e.clientX, t: performance.now(), moved: 0 };
  canvas.setPointerCapture?.(e.pointerId);
}, { passive: true });

canvas.addEventListener('pointermove', (e) => {
  if (!pointer || e.pointerId !== pointer.id) return;
  const dx = e.clientX - pointer.x;
  pointer.x = e.clientX;
  pointer.moved += Math.abs(dx);
  targetAngle += dx * 0.0135;
}, { passive: true });

canvas.addEventListener('pointerup', (e) => {
  if (!pointer || e.pointerId !== pointer.id) return;
  const dt = performance.now() - pointer.t;
  if (pointer.moved < 12 && dt < 260) {
    // a tap: hop one lane towards the side that was tapped
    turn(pointer.x0 < window.innerWidth * 0.5 ? -1 : 1);
  }
  pointer = null;
}, { passive: true });
canvas.addEventListener('pointercancel', () => { pointer = null; }, { passive: true });

window.addEventListener('keydown', (e) => {
  const k = e.key.toLowerCase();
  if (k === 'arrowleft' || k === 'a') { turn(-1); e.preventDefault(); }
  else if (k === 'arrowright' || k === 'd') { turn(1); e.preventDefault(); }
  else if (k === ' ' || k === 'enter') {
    if (state === 'menu' || state === 'over') start();
    e.preventDefault();
  }
});

ui.start.addEventListener('click', start);
ui.again.addEventListener('click', start);

ui.post.addEventListener('click', () => {
  if (posted) return;
  const name = (ui.name.value || '').trim().slice(0, 14) || 'Player';
  localStorage.setItem(nameKey, name);
  const value = Math.round(dist);
  posted = true;
  ui.post.disabled = true;
  ui.post.textContent = 'Posted';
  let arcade = null;
  try {
    arcade = window.parent && window.parent !== window ? window.parent.MDN : null;
  } catch (e) { arcade = null; }
  if (arcade && typeof arcade.postScore === 'function') {
    ui.rank.textContent = 'Posting to the MD Nexa board…';
    arcade.postScore('neon-vortex', value, name).then((r) => {
      ui.rank.innerHTML = r && r.shared
        ? 'On the shared board · rank <b>#' + r.rank + '</b>'
        : 'Saved on this device only';
    }).catch(() => { ui.rank.textContent = 'Saved on this device only'; });
  } else {
    ui.rank.textContent = 'Saved on this device only';
  }
});

/* ---------------------------------------------------------------- sizing */
function resize() {
  const w = window.innerWidth, h = window.innerHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.fov = w / h < 1 ? 98 : 82;
  camera.updateProjectionMatrix();
}
window.addEventListener('resize', resize);
window.addEventListener('orientationchange', () => setTimeout(resize, 250));
resize();

/* ------------------------------------------------------------------- loop */
function hit() {
  shields -= 1;
  combo = 0;
  invuln = 1.5;
  shake = 1;
  slowT = 0.6;
  burst(ship.position.x, ship.position.y, SHIP_Z, 0xff2d95, 2.6, 6);
  ui.flash.style.opacity = '0.55';
  setTimeout(() => { ui.flash.style.opacity = '0'; }, 90);
  beep(150, 0.22, 'sawtooth', 0.07);
  navigator.vibrate?.(60);
  if (shields < 0) gameOver();
  else paintHud(true);
}

function collect(orb) {
  const px = orb.obj.position.x, py = orb.obj.position.y, pz = orb.z;
  orb.live = false;
  orb.obj.visible = false;
  orbsHit += 1;
  combo = Math.min(9, combo + 1);
  comboTimer = 3.6;
  dist += 6 + combo * 3;
  burst(px, py, pz, 0x46f2c0, 1.4, 3);
  beep(720 + combo * 45, 0.06, 'triangle', 0.035);
}

function update(dt) {
  elapsed += dt;
  const level = clamp(dist / 2600, 0, 1);

  if (state === 'playing') {
    speed = Math.min(MAX_SPEED, BASE_SPEED + elapsed * RAMP);
    if (slowT > 0) { speed *= 0.55; slowT -= dt; }
    topSpeed = Math.max(topSpeed, speed);
    dist += speed * dt * 0.55;

    // smooth steering, shortest way round the circle
    const delta = ((targetAngle - shipAngle + Math.PI) % TAU + TAU) % TAU - Math.PI;
    shipAngle += delta * Math.min(1, dt * 12);

    // walls
    for (const g of gates) {
      if (!g.live) continue;
      g.z += speed * dt;
      g.obj.position.z = g.z;
      if (g.z > 12) { g.live = false; g.obj.visible = false; continue; }
      if (Math.abs(g.z - SHIP_Z) < HIT_Z && invuln <= 0 && wallAt(g, shipAngle)) hit();
    }

    // keep the pipe ahead full
    let far = 20;
    for (const g of gates) if (g.live && g.z < far) far = g.z;
    const gap = Math.max(16, speed * GAP_TIME);
    while (far > -240) {
      far -= gap;
      const freeGate = gates.find((g) => !g.live);
      if (!freeGate) break;
      spawnGate(freeGate, far, level);
      if (Math.random() < 0.55) {
        const o = orbs.find((x) => !x.live);
        const lanes = freeLanes(freeGate.blocked);
        if (o && lanes.length) spawnOrb(o, far, lanes[(Math.random() * lanes.length) | 0]);
      }
    }

    // orbs
    for (const o of orbs) {
      if (!o.live) continue;
      o.z += speed * dt;
      o.obj.position.z = o.z;
      o.obj.rotation.y += dt * 2.4;
      if (o.z > 12) { o.live = false; o.obj.visible = false; continue; }
      if (Math.abs(o.z - SHIP_Z) < 1.5) {
        const a = o.lane * STEP;
        const dx = Math.sin(a) * SHIP_R - Math.sin(shipAngle) * SHIP_R;
        const dy = Math.cos(a) * SHIP_R - Math.cos(shipAngle) * SHIP_R;
        if (dx * dx + dy * dy < 2.4) collect(o);
      }
    }

    if (comboTimer > 0) {
      comboTimer -= dt;
      if (comboTimer <= 0) combo = 0;
    }
    if (invuln > 0) invuln -= dt;
    if (shake > 0) shake = Math.max(0, shake - dt * 2.4);
    paintHud();
  }

  // speed streaks: short dashes racing towards the camera
  {
    const arr = streakGeo.attributes.position.array;
    const rate = (state === 'playing' ? speed : 24) * dt * 1.5;
    for (const st of streaks) {
      st.z += rate;
      if (st.z > 9) { st.z -= 230; st.a = Math.random() * TAU; st.len = 2 + Math.random() * 6; }
      const sx = Math.sin(st.a) * (R - 1.1), sy = Math.cos(st.a) * (R - 1.1);
      const k = st.i * 6;
      arr[k] = sx; arr[k + 1] = sy; arr[k + 2] = st.z;
      arr[k + 3] = sx; arr[k + 4] = sy; arr[k + 5] = st.z - st.len;
    }
    streakGeo.attributes.position.needsUpdate = true;
  }

  // rings always drift, so the menu has life too
  for (const r of rings) {
    r.position.z += (state === 'playing' ? speed : 16) * dt;
    if (r.position.z > 10) r.position.z -= RING_COUNT * 5;
    const d = clamp(1 - Math.abs(r.position.z - 4) / 150, 0.12, 1);
    r.material.color.setHex(d > 0.55 ? COL.ringHot : COL.ring);
    r.material.opacity = 0.16 + d * 0.55;
  }

  // the ship bobs on the wall and leans into the turn
  const bobT = elapsed * 2.1;
  ship.position.set(
    Math.sin(shipAngle) * SHIP_R + Math.cos(shipAngle) * Math.sin(bobT) * 0.05,
    Math.cos(shipAngle) * SHIP_R - Math.sin(shipAngle) * Math.sin(bobT) * 0.05,
    SHIP_Z
  );
  ship.rotation.set(0, 0, -shipAngle);
  ship.visible = state !== 'over';
  if (invuln > 0) ship.visible = Math.floor(invuln * 14) % 2 === 0;
  ship.scale.setScalar(state === 'playing' ? 1.7 : 1.9);

  // camera: sits just inside the tube and sways towards the ship
  const sway = state === 'playing' ? 0.7 : 0.15;
  camera.position.x += (Math.sin(shipAngle) * sway - camera.position.x) * Math.min(1, dt * 3);
  camera.position.y += (Math.cos(shipAngle) * sway - camera.position.y) * Math.min(1, dt * 3);
  camera.position.z = CAM_Z;
  camera.lookAt(0, 0, -14);
  if (shake > 0) {
    camera.position.x += (Math.random() - 0.5) * shake * 0.9;
    camera.position.y += (Math.random() - 0.5) * shake * 0.9;
  }

  for (const b of bursts) {
    if (b.life <= 0) continue;
    b.life -= dt;
    const k = 1 - b.life / b.max;
    b.s.position.x += b.vx * dt;
    b.s.position.y += b.vy * dt;
    b.s.scale.setScalar(b.size * (0.5 + k * 1.4));
    b.s.material.opacity = Math.max(0, 1 - k);
    if (b.life <= 0) b.s.visible = false;
  }

  renderer.render(scene, camera);
}

function frame(t) {
  const dt = Math.min(0.05, (t - last) / 1000 || 0.016);
  last = t;
  update(dt);
  requestAnimationFrame(frame);
}
requestAnimationFrame((t) => { last = t; frame(t); });

document.addEventListener('visibilitychange', () => { last = performance.now(); });

/* Small hooks used by the cover job and the automated checks. */
window.__vxDebug = () => ({
  state, score: Math.round(dist), shields, combo, speed: Math.round(speed),
  angle: +shipAngle.toFixed(3), target: +targetAngle.toFixed(3),
  gates: gates.filter((g) => g.live).length,
  orbs: orbsHit, best,
});
window.__vxTest = {
  start,
  kill() { shields = 0; gameOver(); },
  boost() { dist += 250; },
  turn,
  angle: () => shipAngle,
};
