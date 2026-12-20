import { VIEW } from "./stage.js";
import { clamp, lerp } from "./rng.js";
import { PHYS } from "./world.js";
import { cosmeticById } from "./store.js";

const TAU = Math.PI * 2;

function rgb(hex) {
  const h = hex.replace("#", "");
  return [
    parseInt(h.slice(0, 2), 16),
    parseInt(h.slice(2, 4), 16),
    parseInt(h.slice(4, 6), 16),
  ];
}
function rgba(hex, a) {
  const [r, g, b] = rgb(hex);
  return `rgba(${r},${g},${b},${a})`;
}
function mix(a, b, t) {
  const A = rgb(a);
  const B = rgb(b);
  return `rgb(${Math.round(lerp(A[0], B[0], t))},${Math.round(lerp(A[1], B[1], t))},${Math.round(
    lerp(A[2], B[2], t)
  )})`;
}

export class Renderer {
  constructor(canvas) {
    this.canvas = canvas;
    this.ctx = canvas.getContext("2d", { alpha: false });
    this.dpr = 1;
    this.w = 0;
    this.h = 0;
    this.cam = 0;
    this.camInit = false;
    this.snap = true;
    this.s = 1;
    this.ox = 0;
    this.oy = 0;
    this.t = 0;
    this.parts = [];
    this.impacts = [];
    this.motes = [];
    this.rain = [];
    this.fallers = [];
    this.fallerWait = 2.4;
    this.shake = 0;
    this.flash = 0;
    this.resize();
    this.seedMotes();
    this.seedRain();
  }

  resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2.5);
    const w = window.innerWidth;
    const h = window.innerHeight;
    this.dpr = dpr;
    this.w = w;
    this.h = h;
    this.canvas.width = Math.round(w * dpr);
    this.canvas.height = Math.round(h * dpr);
    this.canvas.style.width = w + "px";
    this.canvas.style.height = h + "px";
    const s = Math.min(w / VIEW.W, h / VIEW.H);
    this.s = s;
    this.ox = (w - VIEW.W * s) / 2;
    this.oy = (h - VIEW.H * s) / 2;
  }

  seedMotes() {
    this.motes = [];
    for (let i = 0; i < 54; i++) {
      this.motes.push({
        x: Math.random(),
        y: Math.random(),
        r: 0.6 + Math.random() * 1.7,
        v: 6 + Math.random() * 16,
        p: Math.random() * TAU,
        a: 0.05 + Math.random() * 0.16,
      });
    }
  }

  worldToScreen(x, y) {
    return {
      x: this.ox + x * this.s,
      y: this.oy + (y - this.cam) * this.s,
    };
  }

  addEvents(events) {
    for (const e of events) {
      if (e.type === "respawn") {
        this.snap = true;
        this.flash = Math.max(this.flash, 0.13);
      } else if (e.type === "death") {
        this.shake = 0.22;
        this.burst(e.x, e.y - 14, e.n || 10, "dust");
        // A short ring at the exact contact point, so a death is readable
        // even though the respawn is almost immediate.
        this.impacts.push({ x: e.x, y: e.y, t: 0 });
      } else if (e.type === "land") {
        if (e.soft) this.burst(e.x, e.y, 3, "dust");
      } else if (e.type === "bridge") {
        this.flash = Math.max(this.flash, 0.1);
        this.burst(e.x, e.y, 18, "spark");
      } else if (e.type === "shed") {
        // a whole layer comes off at once: the moment of melting, made visible
        this.burst(e.x, e.y, e.n || 10, "ash");
        this.impacts.push({ x: e.x, y: e.y, t: 0 });
      } else if (e.type === "dust") {
        this.burst(e.x, e.y, e.n || 5, "dust");
      } else if (e.type === "gone") {
        this.burst(e.x, e.y, 10, "ash");
      } else if (e.type === "sink") {
        this.burst(e.x, e.y, 6, "ash");
      } else if (e.type === "clear") {
        this.flash = Math.max(this.flash, 0.22);
        this.burst(e.x, e.y, 26, "spark");
      }
    }
  }

  burst(x, y, n, kind) {
    for (let i = 0; i < n; i++) {
      const a = Math.random() * TAU;
      const sp = kind === "spark" ? 30 + Math.random() * 120 : 10 + Math.random() * 70;
      this.parts.push({
        x,
        y,
        vx: Math.cos(a) * sp,
        vy: Math.sin(a) * sp - (kind === "spark" ? 30 : 10),
        life: 0,
        max: kind === "spark" ? 1.1 + Math.random() * 0.7 : 0.7 + Math.random() * 0.9,
        r: kind === "spark" ? 0.9 + Math.random() * 1.4 : 0.8 + Math.random() * 2,
        kind,
      });
    }
  }

  camera(world, dt) {
    const st = world.stage;
    let lo = st.worldTop - 40;
    let hi = st.worldBottom + 40 - VIEW.H;
    if (lo > hi) {
      const mid = (st.worldTop + st.worldBottom) / 2 - VIEW.H / 2;
      lo = hi = mid;
    }
    const target = clamp(world.player.y - VIEW.H * 0.66, Math.min(lo, hi), Math.max(lo, hi));
    if (!this.camInit || this.snap) {
      this.cam = target;
      this.camInit = true;
      this.snap = false;
    } else {
      this.cam += (target - this.cam) * Math.min(1, dt * 7.5);
    }
  }

  draw(world, dt, ui = {}) {
    const ctx = this.ctx;
    const th = world.stage.theme;
    this.t += dt;
    this.camera(world, dt);
    this.shake = Math.max(0, this.shake - dt);
    this.flash = Math.max(0, this.flash - dt * 1.8);

    const dpr = this.dpr;
    const s = this.s;
    const ox = this.ox;
    const oy = this.oy;
    const w = this.w;
    const h = this.h;

    // ---- screen-space base
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const g = ctx.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, th.sky[0]);
    g.addColorStop(0.45, th.sky[1]);
    g.addColorStop(1, th.sky[2]);
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, w, h);

    const halo = ctx.createRadialGradient(w * 0.5, h * 0.34, 0, w * 0.5, h * 0.34, Math.max(w, h) * 0.7);
    halo.addColorStop(0, rgba(th.glow, 0.07));
    halo.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = halo;
    ctx.fillRect(0, 0, w, h);

    this.drawBackdrop(ctx, th, w, h);

    // ---- world transform
    const shakeX = this.shake > 0 ? (Math.random() - 0.5) * 10 * this.shake : 0;
    const shakeY = this.shake > 0 ? (Math.random() - 0.5) * 10 * this.shake : 0;
    ctx.setTransform(
      dpr * s,
      0,
      0,
      dpr * s,
      dpr * (ox + shakeX * s),
      dpr * (oy + shakeY * s - this.cam * s)
    );

    this.drawShaft(ctx, th, world.stage);
    this.drawGoal(ctx, world, th);
    for (const slab of world.stage.slabs) this.drawSlab(ctx, slab, th, world);
    for (const c of world.corpses) this.drawCorpse(ctx, c, th, world.player.standing);
    this.drawStart(ctx, world, th);
    if (world.stage.hint && !world.launched) this.drawHint(ctx, world, th);
    this.drawFog(ctx, world, th);
    if (world.status !== "dying") this.drawPlayer(ctx, world, th);
    if (ui.aim) this.drawAim(ctx, world, ui.aim, th);

    this.drawParticles(ctx, world, th, dt);

    // ---- overlay
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    this.drawMotes(ctx, th, dt, w, h, world.stage);
    this.drawWeather(ctx, dt, w, h, th, world.stage);
    // bodies fall past the camera; they are weather, not a shelf or a corpse
    this.drawFallers(ctx, dt, w, h, th);

    const vig = ctx.createRadialGradient(
      w * 0.5,
      h * 0.48,
      Math.min(w, h) * 0.24,
      w * 0.5,
      h * 0.5,
      Math.max(w, h) * 0.82
    );
    vig.addColorStop(0, "rgba(0,0,0,0)");
    vig.addColorStop(1, "rgba(0,0,0,0.72)");
    ctx.fillStyle = vig;
    ctx.fillRect(0, 0, w, h);

    if (this.flash > 0) {
      ctx.fillStyle = rgba(th.bone, Math.min(0.4, this.flash));
      ctx.fillRect(0, 0, w, h);
    }
  }

  // ---------------------------------------------------------------- backdrop

  drawBackdrop(ctx, th, w, h) {
    const s = this.s;
    const shaftL = this.ox + VIEW.L * s;
    const shaftR = this.ox + VIEW.R * s;

    ctx.save();
    // distant arches beyond the shaft walls
    ctx.strokeStyle = rgba(th.bone, 0.035);
    ctx.lineWidth = 1;
    const rows = Math.ceil(h / (150 * s)) + 2;
    const base = ((this.cam * 0.22 * s) % (150 * s)) - 150 * s;
    for (let i = 0; i < rows; i++) {
      const y = base + i * 150 * s;
      for (const side of [0, 1]) {
        const x = side ? shaftR + 34 * s : shaftL - 34 * s;
        const dir = side ? 1 : -1;
        ctx.beginPath();
        ctx.moveTo(x, y + 60 * s);
        ctx.lineTo(x, y + 30 * s);
        ctx.quadraticCurveTo(x + dir * 18 * s, y + 4 * s, x + dir * 44 * s, y + 30 * s);
        ctx.lineTo(x + dir * 44 * s, y + 60 * s);
        ctx.stroke();
      }
    }
    ctx.restore();

    // links of old chain hanging in the void, far outside the shaft
    const drift = ((this.cam * 0.12 * s) % 28 + 28) % 28;
    ctx.lineWidth = 1;
    for (const fx of [0.06, 0.115, 0.885, 0.94]) {
      const x = w * fx;
      for (let y = -28 + drift; y < h; y += 28) {
        const sway = Math.sin(y * 0.011 + this.t * 0.4 + fx * 9) * 3;
        ctx.strokeStyle = rgba(th.bone, 0.045);
        ctx.beginPath();
        ctx.moveTo(x + sway, y);
        ctx.lineTo(x + sway * 0.8, y + 12);
        ctx.stroke();
        ctx.strokeStyle = rgba(th.bone, 0.022);
        ctx.beginPath();
        ctx.ellipse(x + sway * 0.85, y + 14, 2.4, 3.6, 0.2, 0, TAU);
        ctx.stroke();
      }
    }

    // side falloff
    const side = ctx.createLinearGradient(0, 0, w, 0);
    side.addColorStop(0, "rgba(0,0,0,0.55)");
    side.addColorStop(0.28, "rgba(0,0,0,0)");
    side.addColorStop(0.72, "rgba(0,0,0,0)");
    side.addColorStop(1, "rgba(0,0,0,0.55)");
    ctx.fillStyle = side;
    ctx.fillRect(0, 0, w, h);
  }

  drawMotes(ctx, th, dt, w, h, stage) {
    ctx.save();
    const wind = stage ? stage.wind : 0;
    const drift = (wind / 340) * 0.045;
    for (const m of this.motes) {
      m.y -= (m.v * dt) / h;
      m.p += dt * 0.7;
      if (drift) {
        m.x += drift * dt;
        if (m.x > 1.04) m.x -= 1.08;
        else if (m.x < -0.04) m.x += 1.08;
      }
      if (m.y < -0.05) {
        m.y = 1.05;
        m.x = Math.random();
      }
      const x = (m.x + Math.sin(m.p) * 0.012) * w;
      const y = m.y * h;
      ctx.fillStyle = rgba(th.bone, m.a * 0.7);
      ctx.beginPath();
      ctx.arc(x, y, m.r, 0, TAU);
      ctx.fill();
      if (Math.abs(wind) > 200) {
        // the same speck drags a thin tail once the shaft has wind in it
        ctx.strokeStyle = rgba(th.bone, m.a * 0.35);
        ctx.lineWidth = 0.7;
        ctx.beginPath();
        ctx.moveTo(x, y);
        ctx.lineTo(x - Math.sign(wind) * (3 + m.r * 3), y + 0.4);
        ctx.stroke();
      }
    }
    ctx.restore();
  }

  // ------------------------------------------------------------------- shaft

  drawShaft(ctx, th, stage) {
    const top = this.cam - 80;
    const bot = this.cam + VIEW.H + 80;

    const lg = ctx.createLinearGradient(VIEW.L - 90, 0, VIEW.L + 10, 0);
    lg.addColorStop(0, "rgba(0,0,0,0)");
    lg.addColorStop(0.6, rgba(th.sky[0], 0.6));
    lg.addColorStop(1, rgba(th.haze, 0.34));
    ctx.fillStyle = lg;
    ctx.fillRect(VIEW.L - 90, top, 100, bot - top);

    const rg = ctx.createLinearGradient(VIEW.R + 90, 0, VIEW.R - 10, 0);
    rg.addColorStop(0, "rgba(0,0,0,0)");
    rg.addColorStop(0.6, rgba(th.sky[0], 0.6));
    rg.addColorStop(1, rgba(th.haze, 0.34));
    ctx.fillStyle = rg;
    ctx.fillRect(VIEW.R - 10, top, 100, bot - top);

    ctx.strokeStyle = rgba(th.bone, 0.09);
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(VIEW.L + 0.5, top);
    ctx.lineTo(VIEW.L + 0.5, bot);
    ctx.moveTo(VIEW.R - 0.5, top);
    ctx.lineTo(VIEW.R - 0.5, bot);
    ctx.stroke();

    // wall striations
    const step = 96;
    const start = Math.floor(top / step) * step;
    ctx.strokeStyle = rgba(th.bone, 0.028);
    for (let y = start; y < bot; y += step) {
      ctx.beginPath();
      ctx.moveTo(VIEW.L - 26, y);
      ctx.lineTo(VIEW.L, y + 3);
      ctx.moveTo(VIEW.R, y + 1);
      ctx.lineTo(VIEW.R + 26, y - 2);
      ctx.stroke();
    }

    // long threads of dust hanging in the shaft
    const vstep = 250;
    const vs = Math.floor(top / vstep) * vstep - vstep;
    ctx.lineWidth = 1;
    for (let y = vs; y < bot + vstep; y += vstep) {
      for (const [x, len, seed] of [
        [VIEW.L + 58, 92, 1.3],
        [VIEW.R - 72, 128, 2.1],
        [VIEW.L + 176, 66, 3.4],
        [VIEW.R - 208, 84, 4.2],
      ]) {
        const yy = y + ((seed * 71) % 110);
        const sway = Math.sin(this.t * 0.5 + seed * 3) * 4;
        ctx.strokeStyle = rgba(th.bone, 0.045);
        ctx.beginPath();
        ctx.moveTo(x, yy);
        ctx.quadraticCurveTo(x + sway * 0.4, yy + len * 0.55, x + sway, yy + len);
        ctx.stroke();
      }
    }

    // wind, drawn as streaks so the drift is legible
    if (stage && stage.wind !== 0) {
      const dir = Math.sign(stage.wind);
      const span = VIEW.R - VIEW.L;
      ctx.save();
      ctx.globalCompositeOperation = "lighter";
      for (let i = 0; i < 16; i++) {
        const seed = i * 97.13;
        const y = top + ((seed * 53) % (bot - top));
        const speed = 40 + (i % 5) * 22;
        const raw = seed + dir * this.t * speed;
        const x = VIEW.L + (((raw % span) + span) % span);
        const len = (14 + (i % 4) * 9) * dir;
        ctx.strokeStyle = rgba(th.glow, 0.05 + (i % 3) * 0.02);
        ctx.lineWidth = 0.8;
        ctx.beginPath();
        ctx.moveTo(x, y);
        ctx.lineTo(x + len, y);
        ctx.stroke();
      }
      ctx.restore();
    }

    // mist sheets moving through the shaft
    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    for (let i = 0; i < 4; i++) {
      const yy = this.cam + 140 + i * 260 + Math.sin(this.t * 0.15 + i) * 30;
      const xx = VIEW.W / 2 + Math.sin(this.t * 0.09 + i * 2.1) * 90;
      const mist = ctx.createRadialGradient(xx, yy, 10, xx, yy, 330);
      mist.addColorStop(0, rgba(th.haze, 0.1));
      mist.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = mist;
      ctx.fillRect(xx - 340, yy - 120, 680, 240);
    }
    ctx.restore();
  }

  drawStart(ctx, world, th) {
    const st = world.stage.start;
    const g = ctx.createLinearGradient(0, st.y, 0, st.y + 46);
    g.addColorStop(0, rgba(th.bone, 0.16));
    g.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.moveTo(st.x, st.y);
    ctx.lineTo(st.x + st.w, st.y);
    ctx.lineTo(st.x + st.w + 12, st.y + 40);
    ctx.lineTo(st.x - 12, st.y + 40);
    ctx.closePath();
    ctx.fill();

    ctx.strokeStyle = rgba(th.bone, 0.4);
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(st.x, st.y + 0.5);
    ctx.lineTo(st.x + st.w, st.y + 0.5);
    ctx.stroke();

    // small tether of light
    const p = 0.4 + Math.sin(this.t * 1.2) * 0.1;
    ctx.fillStyle = rgba(th.bone, 0.1 * p);
    ctx.beginPath();
    ctx.ellipse(st.x + st.w / 2, st.y - 3, st.w * 0.4, 6, 0, 0, TAU);
    ctx.fill();
  }

  drawSlab(ctx, slab, th, world) {
    const covered = world.covered.has(slab.id);
    const sealed = world.isSealed(slab.id);
    const safe = covered || sealed;
    const cx = slab.x + slab.w / 2;
    const pulse = 0.5 + 0.5 * Math.sin(this.t * 1.6 + slab.id * 1.7);

    // glow under
    const gl = ctx.createRadialGradient(cx, slab.y + 8, 2, cx, slab.y + 8, slab.w * 0.85);
    gl.addColorStop(0, rgba(th.rust, safe ? 0.03 : 0.16 + pulse * 0.08));
    gl.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = gl;
    ctx.fillRect(cx - slab.w * 0.9, slab.y - 50, slab.w * 1.8, 140);

    // spikes — a sealed shelf is a flat cap instead, stone where blades were
    const n = 5;
    const sw = slab.w / n;
    ctx.beginPath();
    ctx.moveTo(slab.x, slab.y + 4);
    if (!sealed) {
      for (let i = 0; i < n; i++) {
        const x0 = slab.x + i * sw;
        const hh = 9 + ((i * 7 + slab.id * 5) % 9);
        ctx.lineTo(x0 + sw * 0.18, slab.y + 2);
        ctx.lineTo(x0 + sw * 0.48, slab.y - hh);
        ctx.lineTo(x0 + sw * 0.72, slab.y + 2);
      }
    }
    ctx.lineTo(slab.x + slab.w, slab.y + 4);
    ctx.lineTo(slab.x + slab.w - 3, slab.y + slab.h + 6);
    ctx.quadraticCurveTo(cx, slab.y + slab.h + 14, slab.x + 3, slab.y + slab.h + 6);
    ctx.closePath();

    const body = ctx.createLinearGradient(0, slab.y - 16, 0, slab.y + slab.h + 10);
    body.addColorStop(0, "#14161c");
    body.addColorStop(0.55, mix(th.sky[1], th.rust, covered ? 0.06 : 0.16));
    body.addColorStop(1, rgba(th.sky[0], 0.95));
    ctx.fillStyle = body;
    ctx.fill();

    ctx.strokeStyle = rgba(th.bone, safe ? 0.07 : 0.26 + pulse * 0.16);
    ctx.lineWidth = 1.1;
    ctx.stroke();

    if (sealed) {
      // the cap that closed the blades, drawn as a calm band of light
      ctx.fillStyle = rgba(th.glow, 0.05 + pulse * 0.04);
      ctx.fillRect(slab.x + 2, slab.y - 3, slab.w - 4, 4);
      ctx.strokeStyle = rgba(th.glow, 0.34 + pulse * 0.22);
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(slab.x + 2, slab.y + 0.5);
      ctx.lineTo(slab.x + slab.w - 2, slab.y + 0.5);
      ctx.stroke();
    }

    if (!safe) {
      ctx.strokeStyle = rgba(th.rust, 0.5 + pulse * 0.3);
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.moveTo(slab.x + 6, slab.y + 3);
      ctx.quadraticCurveTo(cx, slab.y + 9, slab.x + slab.w - 6, slab.y + 3);
      ctx.stroke();
    }

    if (slab.brittle && !sealed) {
      ctx.strokeStyle = rgba(th.rust, 0.5);
      ctx.beginPath();
      ctx.moveTo(slab.x + slab.w * 0.3, slab.y + 3);
      ctx.lineTo(slab.x + slab.w * 0.45, slab.y + 9);
      ctx.lineTo(slab.x + slab.w * 0.6, slab.y + 5);
      ctx.stroke();
    }
  }

  drawCorpse(ctx, c, th, world_standing = null) {
    const life = c.life;
    if (life <= 0.001) return;
    const cx = c.x + c.w / 2;
    const baseY = c.y + c.h;
    const alpha = c.sinking ? clamp(life, 0, 1) * 0.4 : 0.3 + 0.7 * life;
    const layer = c.layer;
    const bone = th.bone;
    const W = c.w;

    ctx.save();

    // pale breath around the body
    const halo = ctx.createRadialGradient(cx, baseY - 7, 1, cx, baseY - 7, c.w * 0.7);
    halo.addColorStop(0, rgba(bone, 0.22 * alpha));
    halo.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.ellipse(cx, baseY - 7, c.w * 0.7, 26, 0, 0, TAU);
    ctx.fill();

    // contact shadow on the shelf
    ctx.fillStyle = "rgba(0,0,0,0.45)";
    ctx.beginPath();
    ctx.ellipse(cx, baseY + 1.5, W * 0.42, 4, 0, 0, TAU);
    ctx.fill();

    // How much body is left: a thin rule under the corpse that shortens as it
    // melts, and shortens faster while you stand on it. The tradeoff between
    // crossing now and draining what you built stops being an abstraction.
    if (!c.sinking) {
      const span = W * 0.46;
      const left = cx - span / 2;
      const y = baseY + 6;
      ctx.fillStyle = rgba("#000000", 0.5);
      ctx.fillRect(left, y, span, 1.6);
      const frac = clamp(c.life, 0, 1);
      const draining = world_standing === c.id;
      ctx.fillStyle = draining
        ? rgba(th.rust, 0.72)
        : rgba(th.bone, 0.34 + 0.4 * frac);
      ctx.fillRect(left, y, span * frac, 1.6);
    }

    ctx.translate(cx, baseY);
    ctx.scale(c.face, 1);
    ctx.lineCap = "round";
    ctx.lineJoin = "round";

    if (layer === 2) {
      // a body on its side: thick, soft limbs so it reads at a glance
      const skin = rgba(bone, 0.55 * alpha);
      const edge = rgba(bone, 0.8 * alpha);

      ctx.save();
      ctx.scale(0.8, 1);

      const limbs = [
        { w: 5.4, pts: [[0.12, -8.4], [0.26, -5.4], [0.31, -0.8]] },
        { w: 6.2, pts: [[0.13, -10], [0.27, -11.6], [0.35, -5]] },
        { w: 4.6, pts: [[-0.14, -10], [-0.07, -4], [-0.15, 4.6]] },
        { w: 10.5, pts: [[-0.2, -9.4], [0, -11.2], [0.14, -9.6]] },
      ];
      const trace = (pts) => {
        ctx.beginPath();
        ctx.moveTo(pts[0][0] * W, pts[0][1]);
        if (pts.length === 3) {
          ctx.quadraticCurveTo(pts[1][0] * W, pts[1][1], pts[2][0] * W, pts[2][1]);
        } else {
          for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0] * W, pts[i][1]);
        }
        ctx.stroke();
      };

      // dark seams first, then the pale flesh on top
      ctx.strokeStyle = "rgba(5,7,11,0.9)";
      for (const l of limbs) {
        ctx.lineWidth = l.w + 2.6;
        trace(l.pts);
      }
      ctx.strokeStyle = skin;
      for (const l of limbs) {
        ctx.lineWidth = l.w;
        trace(l.pts);
      }

      // head, clearly separated by the neck
      ctx.beginPath();
      ctx.moveTo(-W * 0.25, -10.6);
      ctx.lineTo(-W * 0.31, -11.8);
      ctx.strokeStyle = "rgba(5,7,11,0.9)";
      ctx.lineWidth = 5.4;
      ctx.stroke();
      ctx.strokeStyle = skin;
      ctx.lineWidth = 3.2;
      ctx.stroke();

      ctx.beginPath();
      ctx.arc(-W * 0.36, -12.4, 5.6, 0, TAU);
      ctx.fillStyle = "rgba(5,7,11,0.9)";
      ctx.fill();
      ctx.beginPath();
      ctx.arc(-W * 0.36, -12.4, 4.9, 0, TAU);
      ctx.fillStyle = rgba(bone, 0.42 * alpha);
      ctx.fill();
      ctx.strokeStyle = edge;
      ctx.lineWidth = 1.1;
      ctx.stroke();

      // ribs / the line of the spine
      ctx.strokeStyle = rgba(bone, 0.3 * alpha);
      ctx.lineWidth = 0.8;
      ctx.beginPath();
      ctx.moveTo(-W * 0.18, -12.8);
      ctx.quadraticCurveTo(W * 0.0, -13.6, W * 0.14, -11.6);
      ctx.stroke();
      for (let i = 0; i < 3; i++) {
        const x = -W * 0.12 + i * W * 0.09;
        ctx.beginPath();
        ctx.moveTo(x, -12.6);
        ctx.quadraticCurveTo(x + 1, -8.4, x - 1.4, -6);
        ctx.stroke();
      }

      ctx.restore();

      // faint soul wisp
      const wisp = 0.4 + 0.6 * Math.sin(this.t * 1.1 + c.id * 2);
      ctx.strokeStyle = rgba(th.glow, 0.1 * wisp * alpha);
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(-W * 0.34, -15);
      ctx.quadraticCurveTo(-W * 0.3, -23, -W * 0.38, -29);
      ctx.stroke();
    } else if (layer === 1) {
      // spine and skull
      ctx.strokeStyle = rgba(bone, 0.7 * alpha);
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.moveTo(-W * 0.24, -9.5);
      ctx.quadraticCurveTo(0, -8.4, W * 0.22, -6.6);
      ctx.stroke();

      ctx.beginPath();
      ctx.arc(-W * 0.33, -10.6, 3.9, 0, TAU);
      ctx.fillStyle = rgba(bone, 0.14 * alpha);
      ctx.fill();
      ctx.strokeStyle = rgba(bone, 0.72 * alpha);
      ctx.lineWidth = 1.1;
      ctx.stroke();

      // ribs hanging off the spine
      ctx.strokeStyle = rgba(bone, 0.42 * alpha);
      ctx.lineWidth = 0.9;
      for (let i = 0; i < 4; i++) {
        const x = -W * 0.16 + i * W * 0.1;
        ctx.beginPath();
        ctx.moveTo(x, -8.6);
        ctx.quadraticCurveTo(x + 2, -5, x - 2, -2);
        ctx.stroke();
      }
      // leg bones
      ctx.strokeStyle = rgba(bone, 0.4 * alpha);
      ctx.beginPath();
      ctx.moveTo(W * 0.2, -6.6);
      ctx.lineTo(W * 0.38, -2);
      ctx.stroke();
    } else {
      // only the skull is left, the rest is dust
      ctx.beginPath();
      ctx.arc(-W * 0.3, -4.6, 3.2, 0, TAU);
      ctx.fillStyle = rgba(bone, 0.1 * alpha);
      ctx.fill();
      ctx.strokeStyle = rgba(bone, 0.55 * alpha);
      ctx.lineWidth = 1;
      ctx.stroke();
      ctx.strokeStyle = rgba(bone, 0.24 * alpha);
      ctx.beginPath();
      ctx.moveTo(-W * 0.14, -2.6);
      ctx.lineTo(W * 0.26, -1.6);
      ctx.stroke();
      ctx.fillStyle = rgba(bone, 0.16 * alpha);
      for (let i = 0; i < 3; i++) {
        ctx.beginPath();
        ctx.arc(-W * 0.1 + i * W * 0.16, -1.2, 0.9, 0, TAU);
        ctx.fill();
      }
    }

    ctx.restore();

  }

  drawGoal(ctx, world, th) {
    const g = world.stage.goal;
    const cx = g.cx;
    const cy = g.y + g.h / 2;
    const bridged = world.bridged;
    const pulse = 0.6 + 0.4 * Math.sin(this.t * (bridged ? 1.6 : 0.9));
    const near = clamp(1 - Math.abs(world.player.y - g.y) / 700, 0, 1);
    const open = bridged ? 1 : 0;

    ctx.save();
    ctx.globalCompositeOperation = "lighter";

    const halo = ctx.createRadialGradient(cx, cy, 2, cx, cy, 170 + open * 60);
    halo.addColorStop(0, rgba(th.glow, (0.3 + open * 0.15) * pulse + 0.1 * near));
    halo.addColorStop(0.5, rgba(th.glow, 0.07 + open * 0.05));
    halo.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = halo;
    ctx.fillRect(cx - 240, cy - 260, 480, 520);

    if (bridged) {
      // the bridge is finished: a quiet beam from the last body to the door
      const last = world.stage.slabs[world.stage.slabs.length - 1];
      const bx = last.cx;
      const by = last.y - 20;
      const beam = ctx.createLinearGradient(bx, by, cx, g.y + g.h);
      beam.addColorStop(0, rgba(th.bone, 0.0));
      beam.addColorStop(0.5, rgba(th.bone, 0.05 + 0.04 * pulse));
      beam.addColorStop(1, rgba(th.bone, 0.0));
      ctx.strokeStyle = beam;
      ctx.lineWidth = 10;
      ctx.beginPath();
      ctx.moveTo(bx, by);
      ctx.lineTo(cx, g.y + g.h);
      ctx.stroke();
    }

    const core = ctx.createLinearGradient(cx - 20, 0, cx + 20, 0);
    core.addColorStop(0, "rgba(0,0,0,0)");
    core.addColorStop(0.5, rgba(th.bone, 0.5 + 0.24 * pulse));
    core.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = core;
    ctx.beginPath();
    ctx.ellipse(cx, cy, 17, g.h * 0.5, 0, 0, TAU);
    ctx.fill();

    ctx.strokeStyle = rgba(th.bone, 0.5 + 0.3 * pulse);
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.ellipse(cx, cy, 5 + Math.sin(this.t * 1.4) * 1.2, g.h * 0.36, 0, 0, TAU);
    ctx.stroke();
    ctx.restore();

    // rising ash
    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    for (let i = 0; i < 9; i++) {
      const ph = (this.t * 0.16 + i * 0.137) % 1;
      const y = g.y + g.h + 30 - ph * 150;
      const x = cx + Math.sin(this.t * 0.8 + i * 2.4) * 16;
      ctx.fillStyle = rgba(th.bone, (1 - ph) * 0.35);
      ctx.beginPath();
      ctx.arc(x, y, 0.8 + (1 - ph) * 1.1, 0, TAU);
      ctx.fill();
    }
    ctx.restore();
  }

  drawFog(ctx, world, th) {
    const fy = world.fogY;
    if (fy > this.cam + VIEW.H + 100) return;
    const bottom = Math.max(this.cam + VIEW.H + 120, fy + 420);

    const g = ctx.createLinearGradient(0, fy - 34, 0, fy + 160);
    g.addColorStop(0, "rgba(0,0,0,0)");
    g.addColorStop(0.18, rgba(th.haze, 0.42));
    g.addColorStop(0.45, rgba(th.haze, 0.86));
    g.addColorStop(1, rgba(th.sky[0], 0.98));
    ctx.fillStyle = g;
    ctx.fillRect(VIEW.L - 70, fy - 34, VIEW.R - VIEW.L + 140, bottom - fy + 34);

    // bright meniscus
    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    ctx.strokeStyle = rgba(th.glow, 0.18);
    ctx.lineWidth = 1.4;
    ctx.beginPath();
    for (let x = VIEW.L - 70; x <= VIEW.R + 70; x += 18) {
      const y = fy - 6 + Math.sin(x * 0.02 + this.t * 0.9) * 5;
      if (x === VIEW.L - 70) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.stroke();

    for (let i = 0; i < 3; i++) {
      const off = 14 + i * 26;
      ctx.fillStyle = rgba(th.glow, 0.035);
      ctx.beginPath();
      for (let x = VIEW.L - 80; x <= VIEW.R + 80; x += 16) {
        const y = fy + off + Math.sin(x * 0.014 + this.t * (0.6 + i * 0.2) + i) * 9;
        if (x === VIEW.L - 80) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.lineTo(VIEW.R + 80, bottom);
      ctx.lineTo(VIEW.L - 80, bottom);
      ctx.closePath();
      ctx.fill();
    }
    ctx.restore();
  }

  drawHint(ctx, world, th) {
    const slab = world.stage.slabs[0];
    if (!slab) return;
    const p = world.player;
    const pulse = (Math.sin(this.t * 1.5) + 1) / 2;
    const tx = slab.x + slab.w / 2;
    const ty = slab.y - 14;

    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    ctx.fillStyle = rgba(th.glow, 0.06 + pulse * 0.07);
    ctx.beginPath();
    ctx.ellipse(tx, ty, slab.w * 0.55, 16, 0, 0, TAU);
    ctx.fill();

    ctx.setLineDash([2, 7]);
    ctx.lineDashOffset = -this.t * 22;
    ctx.strokeStyle = rgba(th.bone, 0.22);
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(p.x, p.y - 34);
    ctx.quadraticCurveTo((p.x + tx) / 2, Math.min(p.y, ty) - 120, tx, ty - 10);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.restore();
  }

  drawPlayer(ctx, world, th) {
    const p = world.player;
    const t = this.t;
    const cosmetic = cosmeticById(this.heroCosmetic);
    const onGround = p.onGround;
    const breathe = onGround ? Math.sin(t * 2.1) * 0.8 : 0;
    const vy = p.vy;
    const lean = clamp(p.vx / 700, -1, 1) * 0.18;
    const stretch = onGround ? 0 : clamp(vy / 1500, -0.16, 0.18);

    ctx.save();
    ctx.translate(p.x, p.y + breathe);

    // aura first, under everything
    const aur = ctx.createRadialGradient(0, -18, 1, 0, -18, 44);
    aur.addColorStop(0, rgba(th.glow, 0.1));
    aur.addColorStop(0.5, rgba(th.glow, 0.035));
    aur.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = aur;
    ctx.fillRect(-46, -62, 92, 80);

    if (onGround) {
      ctx.fillStyle = "rgba(0,0,0,0.5)";
      ctx.beginPath();
      ctx.ellipse(0, 1, 13, 3.4, 0, 0, TAU);
      ctx.fill();
      ctx.fillStyle = rgba(th.glow, 0.1);
      ctx.beginPath();
      ctx.ellipse(0, 0.5, 17, 3.6, 0, 0, TAU);
      ctx.fill();
    }

    ctx.scale(p.face, 1);
    ctx.rotate(lean * p.face);
    ctx.scale(1 - stretch * 0.55, 1 + stretch);
    ctx.lineCap = "round";
    ctx.lineJoin = "round";

    // scarf: two pale strands lagging behind the body
    const sway = Math.sin(t * 2.6) * 3.4;
    const trail = clamp(-p.vx * 0.03, -16, 16);
    ctx.strokeStyle = rgba(th.bone, 0.4);
    ctx.lineWidth = 1.7;
    ctx.beginPath();
    ctx.moveTo(-1.6, -27.6);
    ctx.quadraticCurveTo(-12 + trail * 0.4 + sway, -32, -20 + trail + sway, -23 + Math.sin(t * 2.1) * 3);
    ctx.stroke();
    ctx.strokeStyle = rgba(th.glow, 0.22);
    ctx.lineWidth = 1.1;
    ctx.beginPath();
    ctx.moveTo(-2.8, -24.8);
    ctx.quadraticCurveTo(-11 + trail * 0.3, -26, -17 + trail * 0.8 + sway, -17);
    ctx.stroke();

    // cloak: a narrow wandering figure with a pointed hood
    const grad = ctx.createLinearGradient(-8, -38, 7, 0);
    grad.addColorStop(0, "#03050a");
    grad.addColorStop(0.5, mix("#0a0e15", cosmetic.color, 0.34));
    grad.addColorStop(1, rgba(cosmetic.color, 0.62));
    ctx.beginPath();
    ctx.moveTo(-5.8, 0);
    ctx.quadraticCurveTo(-8.4, -10, -7.6, -20);
    ctx.quadraticCurveTo(-6.8, -27.4, -3.2, -32.6);
    ctx.quadraticCurveTo(-1.4, -35.2, 0.4, -37.8);
    ctx.quadraticCurveTo(2.8, -33.2, 4, -28.4);
    ctx.quadraticCurveTo(8, -17.4, 6.6, -7.6);
    ctx.quadraticCurveTo(6.2, -2.6, 5.6, 0);
    ctx.quadraticCurveTo(2.4, 2.2, 0, 2);
    ctx.quadraticCurveTo(-2.8, 2.2, -5.8, 0);
    ctx.closePath();
    ctx.fillStyle = grad;
    ctx.fill();
    ctx.strokeStyle = rgba(cosmetic.color, 0.52);
    ctx.lineWidth = 0.9;
    ctx.stroke();

    // rim light along the leading edge, fading into the hem
    const rim = ctx.createLinearGradient(0, -38, 0, -6);
    rim.addColorStop(0, rgba(cosmetic.color, 0.95));
    rim.addColorStop(0.55, rgba(cosmetic.color, 0.5));
    rim.addColorStop(1, rgba(cosmetic.color, 0.05));
    ctx.beginPath();
    ctx.moveTo(0.6, -37.4);
    ctx.quadraticCurveTo(3.2, -33.2, 4.4, -28.6);
    ctx.quadraticCurveTo(8.4, -17, 7.2, -7.4);
    ctx.strokeStyle = rim;
    ctx.lineWidth = 1;
    ctx.stroke();

    // a fold in the cloth
    ctx.strokeStyle = "rgba(0,0,0,0.55)";
    ctx.lineWidth = 1.4;
    ctx.beginPath();
    ctx.moveTo(-3.6, -20);
    ctx.quadraticCurveTo(-1, -10, -2.2, -1);
    ctx.stroke();

    // hood opening
    ctx.fillStyle = "rgba(0,0,0,0.82)";
    ctx.beginPath();
    ctx.ellipse(0.4, -29.6, 4.5, 5.5, 0.16, 0, TAU);
    ctx.fill();
    ctx.strokeStyle = rgba(th.glow, 0.34);
    ctx.lineWidth = 0.9;
    ctx.stroke();

    // eyes
    ctx.fillStyle = rgba(th.bone, 0.94);
    ctx.beginPath();
    ctx.arc(1.5, -30.2, 0.7, 0, TAU);
    ctx.arc(3.2, -29.7, 0.55, 0, TAU);
    ctx.fill();

    // little feet
    ctx.strokeStyle = "rgba(0,0,0,0.95)";
    ctx.lineWidth = 2.6;
    ctx.beginPath();
    ctx.moveTo(-2.6, 0.6);
    ctx.lineTo(-2.2, 1.6);
    ctx.moveTo(2.4, 0.6);
    ctx.lineTo(2.9, 1.6);
    ctx.stroke();

    ctx.restore();
  }

  drawHero(canvas) {
    const rect = canvas.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.max(1, rect.width);
    const h = Math.max(1, rect.height);
    const pixelWidth = Math.round(w * dpr);
    const pixelHeight = Math.round(h * dpr);
    if (canvas.width !== pixelWidth) canvas.width = pixelWidth;
    if (canvas.height !== pixelHeight) canvas.height = pixelHeight;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);
    const cx = w * 0.5;
    const cy = h * 0.53;
    const scale = Math.min(w / 250, h / 235, 1.45);

    const halo = ctx.createRadialGradient(cx, cy - 28 * scale, 4, cx, cy - 18 * scale, 110 * scale);
    halo.addColorStop(0, "rgba(159,182,201,0.2)");
    halo.addColorStop(0.45, "rgba(100,129,159,0.1)");
    halo.addColorStop(1, "rgba(5,7,12,0)");
    ctx.fillStyle = halo;
    ctx.fillRect(0, 0, w, h);

    ctx.save();
    ctx.translate(cx, cy + 7 * scale);
    ctx.scale(scale * 2.05, scale * 2.05);
    const time = this.t;
    const th = { bone: "#e7e2d4", glow: cosmeticById(this.heroCosmetic).color };
    const bob = Math.sin(time * 2.1) * 0.8;
    ctx.translate(0, bob);

    // A soft pool of light keeps the original hooded wanderer legible on cover.
    const aura = ctx.createRadialGradient(0, -18, 2, 0, -18, 46);
    aura.addColorStop(0, "rgba(159,182,201,0.24)");
    aura.addColorStop(0.5, "rgba(159,182,201,0.07)");
    aura.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = aura;
    ctx.fillRect(-48, -67, 96, 82);

    ctx.save();
    ctx.globalAlpha = 0.9;
    ctx.strokeStyle = "rgba(231,226,212,0.84)";
    ctx.lineWidth = 1.45;
    ctx.beginPath();
    ctx.moveTo(-2, -28); ctx.quadraticCurveTo(-16, -31, -27, -20);
    ctx.moveTo(-4, -25); ctx.quadraticCurveTo(-17, -24, -23, -15);
    ctx.stroke();
    const cloak = ctx.createLinearGradient(-8, -38, 7, 0);
    cloak.addColorStop(0, "#111722");
    cloak.addColorStop(0.5, "#293342");
    cloak.addColorStop(1, "#9fb6c9");
    ctx.beginPath();
    ctx.moveTo(-5.8, 0); ctx.quadraticCurveTo(-8.4, -10, -7.6, -20);
    ctx.quadraticCurveTo(-6.8, -27.4, -3.2, -32.6); ctx.quadraticCurveTo(-1.4, -35.2, 0.4, -37.8);
    ctx.quadraticCurveTo(2.8, -33.2, 4, -28.4); ctx.quadraticCurveTo(8, -17.4, 6.6, -7.6);
    ctx.quadraticCurveTo(6.2, -2.6, 5.6, 0); ctx.quadraticCurveTo(2.4, 2.2, 0, 2);
    ctx.quadraticCurveTo(-2.8, 2.2, -5.8, 0); ctx.closePath();
    ctx.fillStyle = cloak; ctx.fill();
    ctx.strokeStyle = "rgba(203,220,234,0.82)"; ctx.lineWidth = 0.85; ctx.stroke();
    ctx.fillStyle = "rgba(2,4,8,0.92)";
    ctx.beginPath(); ctx.ellipse(0.4, -29.6, 4.5, 5.5, 0.16, 0, TAU); ctx.fill();
    ctx.fillStyle = "#f4efdf";
    ctx.beginPath(); ctx.arc(1.5, -30.2, 0.85, 0, TAU); ctx.arc(3.2, -29.7, 0.7, 0, TAU); ctx.fill();
    ctx.strokeStyle = "rgba(0,0,0,0.95)"; ctx.lineWidth = 2.6;
    ctx.beginPath(); ctx.moveTo(-2.6, 0.6); ctx.lineTo(-2.2, 1.6); ctx.moveTo(2.4, 0.6); ctx.lineTo(2.9, 1.6); ctx.stroke();
    ctx.restore();

    // A broken stair of bones rises behind the character toward a distant light.
    ctx.globalAlpha = 0.48;
    ctx.strokeStyle = "rgba(205,218,229,0.36)";
    ctx.lineWidth = 0.8;
    ctx.beginPath();
    ctx.moveTo(-62, 5); ctx.lineTo(-43, 5); ctx.lineTo(-35, -3);
    ctx.moveTo(31, -12); ctx.lineTo(47, -12); ctx.lineTo(57, -21);
    ctx.moveTo(-47, -31); ctx.lineTo(-33, -31); ctx.lineTo(-25, -39);
    ctx.stroke();
    ctx.restore();

    const doorY = Math.max(20, cy - 115 * scale);
    const glow = ctx.createRadialGradient(cx, doorY, 0, cx, doorY, 44 * scale);
    glow.addColorStop(0, "rgba(231,226,212,0.22)");
    glow.addColorStop(1, "rgba(231,226,212,0)");
    ctx.fillStyle = glow;
    ctx.fillRect(cx - 48 * scale, doorY - 48 * scale, 96 * scale, 96 * scale);
    ctx.strokeStyle = "rgba(231,226,212,0.66)";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.ellipse(cx, doorY, 4.5 * scale, 16 * scale, 0, 0, TAU);
    ctx.stroke();
  }

  drawAim(ctx, world, aim, th) {
    const pts = aim.points;
    if (!pts || pts.length < 2) return;
    const color =
      aim.outcome === "danger" ? th.rust : aim.outcome === "goal" ? th.bone : th.glow;

    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    for (let i = 1; i < pts.length; i++) {
      const p = pts[i];
      const a = (1 - i / pts.length) * 0.5 + 0.05;
      ctx.fillStyle = rgba(color, a);
      ctx.beginPath();
      ctx.arc(p.x, p.y, i % 3 === 0 ? 1.6 : 1.05, 0, TAU);
      ctx.fill();
    }
    const end = pts[pts.length - 1];
    ctx.strokeStyle = rgba(color, 0.5);
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.arc(end.x, end.y, 6 + Math.sin(this.t * 5) * 1.2, 0, TAU);
    ctx.stroke();
    ctx.restore();
  }

  // ------------------------------------------------------------------ weather

  seedRain() {
    this.rain = [];
    for (let i = 0; i < 120; i++) this.rain.push(this.makeDrop(true));
    this.fallers = [];
    this.fallerWait = 1.8 + Math.random() * 2.4;
  }

  makeDrop(anywhere) {
    return {
      x: Math.random(),
      y: anywhere ? Math.random() : -0.02 - Math.random() * 0.06,
      len: 9 + Math.random() * 26,
      sp: 0.55 + Math.random() * 0.8, // screen heights per second
      a: 0.05 + Math.random() * 0.09,
      w: 0.55 + Math.random() * 0.5,
    };
  }

  makeFaller() {
    // Most come down outside the shaft, past the walls, where they cannot be
    // mistaken for a shelf or a corpse; a few cross the shaft itself.
    const gutter = Math.random() < 0.55;
    return {
      x: gutter
        ? Math.random() < 0.5
          ? 0.02 + Math.random() * 0.1
          : 0.88 + Math.random() * 0.1
        : 0.16 + Math.random() * 0.68,
      y: -0.16,
      vy: 0.14 + Math.random() * 0.16,
      size: 0.032 + Math.random() * 0.02,
      face: Math.random() < 0.5 ? -1 : 1,
      baseRot: (Math.random() - 0.5) * 0.5,
      sway: 0.18 + Math.random() * 0.3,
      spin: Math.random() * TAU,
      spinRate: 0.5 + Math.random() * 1.5,
      a: 0.12 + Math.random() * 0.1,
      rot: 0,
    };
  }

  drawFallers(ctx, dt, w, h, th) {
    this.fallerWait -= dt;
    if (this.fallerWait <= 0 && this.fallers.length < 3) {
      this.fallers.push(this.makeFaller());
      this.fallerWait = 2.4 + Math.random() * 4.6;
    }
    for (let i = this.fallers.length - 1; i >= 0; i--) {
      const f = this.fallers[i];
      f.y += f.vy * dt;
      f.spin += f.spinRate * dt;
      f.rot = f.baseRot + Math.sin(f.spin) * f.sway;
      if (f.y > 1.14) {
        this.fallers.splice(i, 1);
        continue;
      }
      this.drawFaller(ctx, f, w, h, th);
    }
  }

  /**
   * Rain, in screen space: weather belongs to the room, not to the shaft, so it
   * must not scroll with the camera. It is decoration — nothing here touches
   * the simulation, and it is cheap enough to run in a phone WebView.
   */
  drawWeather(ctx, dt, w, h, th, stage) {
    const wind = stage ? stage.wind : 0;
    const slant = (0.18 + Math.min(0.3, Math.abs(wind) / 340 * 0.3)) * (wind < 0 ? -1 : 1);

    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    ctx.lineCap = "round";
    for (const d of this.rain) {
      d.y += d.sp * dt;
      d.x += d.sp * slant * dt * 0.5;
      if (d.y > 1.02 || d.x < -0.06 || d.x > 1.06) Object.assign(d, this.makeDrop(false));
      const px = d.x * w;
      const py = d.y * h;
      ctx.strokeStyle = rgba(th.bone, d.a);
      ctx.lineWidth = d.w;
      ctx.beginPath();
      ctx.moveTo(px, py);
      ctx.lineTo(px + slant * d.len, py - d.len);
      ctx.stroke();
    }
    ctx.restore();
  }

  drawFaller(ctx, f, w, h, th) {
    const L = h * f.size;
    ctx.save();
    ctx.translate(f.x * w, f.y * h);
    ctx.rotate(f.rot);
    ctx.scale(f.face, 1);
    ctx.lineCap = "round";

    // the air they came through, dragged above them
    ctx.strokeStyle = rgba(th.bone, f.a * 0.3);
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(-L * 0.08, -L * 0.78);
    ctx.quadraticCurveTo(-L * 0.22, -L * 1.25, -L * 0.04, -L * 1.75);
    ctx.stroke();

    const ink = rgba(th.bone, f.a);
    ctx.fillStyle = ink;
    ctx.strokeStyle = ink;

    // head
    ctx.beginPath();
    ctx.arc(0, -L * 0.62, L * 0.105, 0, TAU);
    ctx.fill();

    // torso
    ctx.lineWidth = L * 0.105;
    ctx.beginPath();
    ctx.moveTo(0, -L * 0.5);
    ctx.lineTo(0, -L * 0.1);
    ctx.stroke();

    // arms thrown upward by the fall
    ctx.lineWidth = L * 0.07;
    ctx.beginPath();
    ctx.moveTo(0, -L * 0.44);
    ctx.lineTo(-L * 0.26, -L * 0.64);
    ctx.moveTo(0, -L * 0.44);
    ctx.lineTo(L * 0.28, -L * 0.7);
    ctx.stroke();

    // legs trailing
    ctx.beginPath();
    ctx.moveTo(0, -L * 0.1);
    ctx.lineTo(-L * 0.19, L * 0.36);
    ctx.moveTo(0, -L * 0.1);
    ctx.lineTo(L * 0.16, L * 0.4);
    ctx.stroke();

    ctx.restore();
  }

  drawParticles(ctx, world, th, dt) {
    const parts = this.parts;

    for (let i = this.impacts.length - 1; i >= 0; i--) {
      const im = this.impacts[i];
      im.t += dt;
      const k = im.t / 0.34;
      if (k >= 1) {
        this.impacts.splice(i, 1);
        continue;
      }
      ctx.save();
      ctx.globalCompositeOperation = "lighter";
      ctx.strokeStyle = rgba(th.bone, (1 - k) * 0.5);
      ctx.lineWidth = 1.6 * (1 - k) + 0.4;
      ctx.beginPath();
      ctx.arc(im.x, im.y, 4 + k * 34, 0, TAU);
      ctx.stroke();
      ctx.restore();
    }
    for (let i = parts.length - 1; i >= 0; i--) {
      const p = parts[i];
      p.life += dt;
      if (p.life >= p.max) {
        parts.splice(i, 1);
        continue;
      }
      const k = p.life / p.max;
      p.x += p.vx * dt;
      p.y += p.vy * dt;
      p.vy += (p.kind === "spark" ? -40 : 210) * dt;
      p.vx *= 1 - dt * 1.2;
      p.vy *= 1 - dt * 0.6;

      let a = (1 - k) * (p.kind === "spark" ? 0.7 : 0.55);
      if (p.kind === "ash") a *= 0.8;
      ctx.save();
      if (p.kind !== "dust") ctx.globalCompositeOperation = "lighter";
      ctx.fillStyle = rgba(th.bone, a);
      ctx.beginPath();
      ctx.arc(p.x, p.y, Math.max(0.3, p.r * (1 - k * 0.6)), 0, TAU);
      ctx.fill();
      ctx.restore();
    }
  }
}
