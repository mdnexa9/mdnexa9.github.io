import { clamp } from "./rng.js";
import { VIEW } from "./stage.js";

export const PHYS = {
  G: 2450,
  JUMP: 780,
  MIN_POWER: 0.56,
  MAX_POWER: 1,
  PW: 18,
  PH: 30,
  RESPAWN: 0.11,
  CORPSE_H: 18,
  DRAG_FULL: 168,
  STEP: 1 / 120,
  MAX_FALL: 1500,
};


export class World {
  constructor(stage) {
    this.stage = stage;
    this.corpses = [];
    this.solids = [];
    this.covered = new Set();
    this.sealed = new Set();
    this.events = [];
    this.time = 0;
    this.deaths = 0;
    this.nextId = 1;
    this.launched = false;
    this.fogY = stage.fogStart;
    this.status = "play";
    this.clearT = 0;
    this.respawnT = 0;
    this.deathAt = null;
    this.player = {
      x: stage.startX,
      y: stage.start.y,
      vx: 0,
      vy: 0,
      onGround: true,
      standing: null,
      face: 1,
    };
    this.rebuild();
  }

  // ---------------------------------------------------------------- geometry

  rebuild() {
    const s = this.stage;
    const solids = [{ x: s.start.x, y: s.start.y, w: s.start.w, h: s.start.h, kind: "start" }];
    const covered = new Set();
    for (const c of this.corpses) {
      if (c.dead || c.sinking) continue;
      covered.add(c.slabId);
      solids.push({
        x: c.x,
        y: c.y,
        w: c.w,
        h: c.h,
        kind: "corpse",
        corpseId: c.id,
        slabId: c.slabId,
        oneWay: true,
      });
    }
    // A sealed shelf is stone you can stand on: one rewarded ad per shelf.
    for (const slab of s.slabs) {
      if (!this.sealed.has(slab.id)) continue;
      solids.push({
        x: slab.x,
        y: slab.y,
        w: slab.w,
        h: slab.h,
        kind: "sealed",
        slabId: slab.id,
        oneWay: true,
      });
    }
    this.solids = solids;
    this.covered = covered;
  }

  isCovered(slabId) {
    return this.covered.has(slabId);
  }

  isSealed(slabId) {
    return this.sealed.has(slabId);
  }

  /** The closest shelf above the player that can still bite. */
  sealTarget() {
    let best = null;
    for (const slab of this.stage.slabs) {
      if (this.covered.has(slab.id) || this.sealed.has(slab.id)) continue;
      if (slab.y > this.player.y - 12) continue;
      if (!best || slab.y > best.y) best = slab;
    }
    return best;
  }

  /**
   * Close one shelf: its blades are sealed under a flat cap and the shelf turns
   * from a trap into ground. Nothing else changes — the climb is still yours.
   */
  seal(slabId) {
    const slab = this.stage.slabs.find((s) => s.id === slabId);
    // A shelf that already holds a body is safe ground: sealing it would spend
    // the reward on nothing.
    if (!slab || this.sealed.has(slab.id) || this.covered.has(slab.id)) return null;
    this.sealed.add(slab.id);
    this.rebuild();
    this.events.push({ type: "seal", x: slab.x + slab.w / 2, y: slab.y, slabId: slab.id });
    return slab;
  }

  /**
   * The chain is finished: the highest shelf holds a body, so the goal is
   * one jump away. This is the only "level complete" the game announces
   * before the win, and it needs no words.
   */
  get bridged() {
    const slabs = this.stage.slabs;
    return slabs.length > 0 && this.isCovered(slabs[slabs.length - 1].id);
  }

  _overlap(e, r, xPad = 0, yPad = 0) {
    const hw = PHYS.PW / 2 - xPad;
    return (
      e.x + hw > r.x &&
      e.x - hw < r.x + r.w &&
      e.y > r.y + yPad &&
      e.y - PHYS.PH < r.y + r.h - yPad
    );
  }

  /** Shuffle along the body you are standing on. -1..1, used while aiming. */
  setWalk(dir) {
    this.walkDir = clamp(dir || 0, -1, 1);
  }

  /**
   * Bone shelves are blades: they bite only when you come down on them.
   * Rising up through one is safe, so a shelf overhead is a bad landing,
   * not an instant ceiling of death.
   */
  _spikes(e, prevY) {
    if (e.vy < 0) return null;
    const hw = PHYS.PW / 2 - 4;
    for (const s of this.stage.slabs) {
      if (this.covered.has(s.id) || this.sealed.has(s.id)) continue;
      if (e.x + hw <= s.x || e.x - hw >= s.x + s.w) continue;
      if (prevY <= s.y + 0.5 && e.y >= s.y) return s;
    }
    return null;
  }

  /** Integrate one entity through gravity, wind, walls and solid bodies. */
  _advance(e, dt) {
    const half = PHYS.PW / 2;
    e.vy = Math.min(e.vy + PHYS.G * dt, PHYS.MAX_FALL);
    e.vx += this.stage.wind * dt;

    e.x += e.vx * dt;
    if (e.x < VIEW.L + half) {
      e.x = VIEW.L + half;
      e.vx = 0;
    } else if (e.x > VIEW.R - half) {
      e.x = VIEW.R - half;
      e.vx = 0;
    }
    for (const r of this.solids) {
      if (r.oneWay) continue;
      if (!this._overlap(e, r, 0, 2)) continue;
      if (e.vx > 0) e.x = r.x - half - 0.01;
      else if (e.vx < 0) e.x = r.x + r.w + half + 0.01;
      else e.x = r.x + r.w + half;
      e.vx = 0;
    }

    const prevY = e.y;
    e.y += e.vy * dt;
    e.onGround = false;
    e.standing = null;
    e.platform = null;
    for (const r of this.solids) {
      const hw = half - 1.5;
      if (e.x + hw <= r.x || e.x - hw >= r.x + r.w) continue;
      if (r.oneWay) {
        // bodies are soft: you push up through them and land on them
        if (e.vy >= 0 && prevY <= r.y + 0.5 && e.y >= r.y) {
          e.y = r.y;
          e.vy = 0;
          e.vx = 0;
          e.onGround = true;
          e.standing = r.corpseId ?? null;
          e.platform = r;
        }
        continue;
      }
      if (!this._overlap(e, r, 1.5, 0)) continue;
      if (e.vy >= 0) {
        e.y = r.y;
        e.vy = 0;
        e.vx = 0;
        e.onGround = true;
        e.standing = r.corpseId ?? null;
        e.platform = r;
      } else {
        e.y = r.y + r.h + PHYS.PH;
        e.vy = 0;
      }
    }
    if (e.standing && Math.abs(e.vx) > 4) e.face = e.vx > 0 ? 1 : -1;
  }

  // ------------------------------------------------------------------ input

  /** True when a jump can be committed right now. */
  get ready() {
    return this.status === "play" && this.player.onGround;
  }

  launch(dx, dy, power) {
    if (!this.ready) return false;
    const p = this.player;
    let len = Math.hypot(dx, dy);
    if (len < 1e-4) {
      dx = 0;
      dy = -1;
      len = 1;
    }
    const v = PHYS.JUMP * clamp(power, PHYS.MIN_POWER, PHYS.MAX_POWER);
    p.vx = (dx / len) * v;
    p.vy = (dy / len) * v;
    p.face = p.vx > 2 ? 1 : p.vx < -2 ? -1 : p.face;
    p.onGround = false;
    p.standing = null;
    this.launched = true;
    this.events.push({ type: "jump", x: p.x, y: p.y });
    return true;
  }

  /** Dotted arc used while the finger is down. */
  preview(dx, dy, power) {
    if (!this.ready) return null;
    let len = Math.hypot(dx, dy);
    if (len < 1e-4) {
      dx = 0;
      dy = -1;
      len = 1;
    }
    const v = PHYS.JUMP * clamp(power, PHYS.MIN_POWER, PHYS.MAX_POWER);
    const g = {
      x: this.player.x,
      y: this.player.y,
      vx: (dx / len) * v,
      vy: (dy / len) * v,
      onGround: false,
      standing: null,
      face: 1,
    };
    const points = [{ x: g.x, y: g.y }];
    let outcome = "flight";
    for (let i = 0; i < 190; i++) {
      const prevY = g.y;
      this._advance(g, 1 / 120);
      if (i % 2 === 0) points.push({ x: g.x, y: g.y });
      if (g.y > this.fogY) {
        outcome = "fog";
        break;
      }
      if (this._overlap(g, this.stage.goal, 4, 4)) {
        outcome = "goal";
        break;
      }
      if (this._spikes(g, prevY)) {
        outcome = "danger";
        break;
      }
      if (g.onGround && i > 6) {
        outcome = "ground";
        break;
      }
    }
    points.push({ x: g.x, y: g.y });
    if (points.length > 110) {
      const step = points.length / 110;
      const thin = [];
      for (let i = 0; i < 110; i++) thin.push(points[Math.floor(i * step)]);
      thin[thin.length - 1] = points[points.length - 1];
      return { points: thin, outcome };
    }
    return { points, outcome };
  }

  // ------------------------------------------------------------------- loop

  update(dt) {
    if (dt <= 0) return;
    let left = Math.min(dt, 0.06);
    while (left > 1e-6) {
      const h = Math.min(PHYS.STEP, left);
      this.step(h);
      left -= h;
    }
  }

  step(dt) {
    this.time += dt;
    this.decay(dt);

    const st = this.stage;
    if (st.fogSpeed > 0 && this.fogY > st.fogEnd) {
      this.fogY = Math.max(st.fogEnd, this.fogY - st.fogSpeed * dt);
    }

    if (this.status === "clear") {
      this.clearT += dt;
      return;
    }

    if (this.status === "dying") {
      this.respawnT -= dt;
      if (this.respawnT <= 0) this.respawn();
      return;
    }

    const p = this.player;
    if (p.onGround && this.walkDir && p.platform) {
      // shuffle along the body, but never step off it — jumps are how you leave
      const edge = 4;
      const nx = clamp(
        p.x + 132 * this.walkDir * dt,
        p.platform.x + edge,
        p.platform.x + p.platform.w - edge
      );
      p.x = clamp(nx, VIEW.L + PHYS.PW / 2, VIEW.R - PHYS.PW / 2);
      p.face = this.walkDir > 0 ? 1 : -1;
    }
    const prevY = p.y;
    const wasAir = !p.onGround;
    this._advance(p, dt);
    if (wasAir && p.onGround) {
      this.events.push({ type: "land", x: p.x, y: p.y, soft: Boolean(p.standing) });
    }

    const blade = this._spikes(p, prevY);
    if (blade) return this.die("slab", blade);
    if (p.vy < 0) {
      // pushing up through a bone shelf: a puff of old dust, no harm
      for (const s of st.slabs) {
        if (prevY >= s.y && p.y < s.y && p.x + 8 > s.x && p.x - 8 < s.x + s.w) {
          this.events.push({ type: "dust", x: p.x, y: s.y, n: 5 });
          break;
        }
      }
    }
    if (p.y - 6 > this.fogY) return this.die("fog");
    if (this._overlap(p, st.goal, 5, 5)) return this.clear();
  }

  decay(dt) {
    const p = this.player;
    let changed = false;
    for (const c of this.corpses) {
      if (c.dead) continue;
      let d = c.sinking ? 0.32 : this.stage.decay * c.decayMul;
      if (!c.sinking && p.onGround && p.standing === c.id) d += this.stage.drain;
      c.life -= d * dt;
      if (c.life <= 0) {
        c.life = 0;
        c.dead = true;
        changed = true;
        this.events.push({ type: c.sinking ? "sink" : "gone", x: c.x + c.w / 2, y: c.y });
        continue;
      }
      const layer = c.life > 0.62 ? 2 : c.life > 0.28 ? 1 : 0;
      if (layer < c.layer) {
        // a whole layer comes off at once — the melt has a moment, not a slope
        this.events.push({
          type: "shed",
          x: c.x + c.w / 2,
          y: c.y + 3,
          n: layer === 1 ? 11 : 18,
          layer,
        });
      }
      c.layer = layer;
    }
    if (changed) {
      this.corpses = this.corpses.filter((c) => !c.dead);
      this.rebuild();
    }
  }

  die(cause, slab) {
    if (this.status !== "play") return;
    const p = this.player;
    this.status = "dying";
    this.deaths += 1;
    this.deathAt = { x: p.x, y: p.y, cause, slabId: slab ? slab.id : -1 };
    this.respawnT = PHYS.RESPAWN;
    p.vx = 0;
    p.vy = 0;
    p.onGround = false;
    p.standing = null;

    if (cause === "slab" && slab) {
      this.addCorpse(slab, p.face);
      this.events.push({ type: "death", x: p.x, y: p.y, n: 14, slab: true });
    } else {
      this.corpses.push({
        id: this.nextId++,
        slabId: -1,
        x: p.x - 27,
        y: this.fogY - 9,
        w: 54,
        h: 10,
        life: 1,
        layer: 2,
        sinking: true,
        decayMul: 1,
        face: p.face,
      });
      this.events.push({ type: "death", x: p.x, y: p.y, n: 12, slab: false });
    }
  }

  addCorpse(slab, face) {
    const wasBridged = this.bridged;
    const w = Math.min(slab.w + 18, 110);
    const c = {
      id: this.nextId++,
      slabId: slab.id,
      x: slab.x + slab.w / 2 - w / 2,
      y: slab.y - PHYS.CORPSE_H,
      w,
      h: PHYS.CORPSE_H,
      life: 1,
      layer: 2,
      sinking: false,
      decayMul: slab.decayMul || 1,
      face: face >= 0 ? 1 : -1,
      born: this.time,
    };
    this.corpses.push(c);
    this.rebuild();
    if (!wasBridged && this.bridged) {
      this.events.push({
        type: "bridge",
        x: this.stage.goal.cx,
        y: this.stage.goal.y + this.stage.goal.h,
      });
    }
    return c;
  }

  respawn() {
    const p = this.player;
    p.x = this.stage.startX;
    p.y = this.stage.start.y;
    p.vx = 0;
    p.vy = 0;
    p.onGround = true;
    p.standing = null;
    this.status = "play";
    this.respawnT = 0;
    this.events.push({ type: "respawn", x: p.x, y: p.y });
  }

  clear() {
    if (this.status !== "play") return;
    this.status = "clear";
    this.clearT = 0;
    this.events.push({ type: "clear", x: this.stage.goal.cx, y: this.stage.goal.y + this.stage.goal.h });
  }

  // ------------------------------------------------------------------- misc

  clone() {
    const w = Object.create(World.prototype);
    w.stage = this.stage;
    w.corpses = this.corpses.map((c) => ({ ...c }));
    w.solids = this.solids.map((s) => ({ ...s }));
    w.covered = new Set(this.covered);
    w.sealed = new Set(this.sealed);
    w.events = [];
    w.time = this.time;
    w.deaths = this.deaths;
    w.nextId = this.nextId;
    w.launched = this.launched;
    w.fogY = this.fogY;
    w.status = this.status;
    w.clearT = this.clearT;
    w.respawnT = this.respawnT;
    w.deathAt = this.deathAt ? { ...this.deathAt } : null;
    w.player = { ...this.player };
    return w;
  }

  drainEvents() {
    const e = this.events;
    this.events = [];
    return e;
  }
}
