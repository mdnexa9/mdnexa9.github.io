/**
 * Pure game rules (no DOM).
 *
 * An arrow is a luminous path of 2–4 cells that ends in a head. The head
 * points in one of the four directions and the body trails behind it, often
 * turning once so the board mixes straight and curved arrows. Tapping an arrow sends the whole path out of the
 * board if the ray in front of its head is empty; otherwise it bounces and
 * costs a heart.
 *
 * Stages are not separate modes: the board grows with the level number and
 * the stage label (Easy, Normal, Hard) comes from the level range.
 */

export const DIRS = {
  up: { dr: -1, dc: 0, angle: -Math.PI / 2 },
  right: { dr: 0, dc: 1, angle: 0 },
  down: { dr: 1, dc: 0, angle: Math.PI / 2 },
  left: { dr: 0, dc: -1, angle: Math.PI },
};

export const DIR_KEYS = ['up', 'right', 'down', 'left'];

const OPPOSITE = { up: 'down', down: 'up', left: 'right', right: 'left' };
const TURN_LEFT = { up: 'left', left: 'down', down: 'right', right: 'up' };
const TURN_RIGHT = { up: 'right', right: 'down', down: 'left', left: 'up' };

export const keyOf = (r, c) => `${r}:${c}`;

const clampInt = (value, lo, hi) => Math.max(lo, Math.min(hi, Math.round(value)));
const inBounds = (r, c, rows, cols) => r >= 0 && r < rows && c >= 0 && c < cols;
const stepOf = (r, c, dir) => ({ r: r + DIRS[dir].dr, c: c + DIRS[dir].dc });

/** One continuous progression: Easy → Normal → Hard. */
export const MAX_LEVEL = 100;

export const STAGES = [
  { id: 'easy', name: 'Easy', from: 1, to: 5, accent: '#34d399' },
  { id: 'normal', name: 'Normal', from: 6, to: 15, accent: '#8ea6ff' },
  { id: 'hard', name: 'Hard', from: 16, to: MAX_LEVEL, accent: '#fb7185' },
];

export function stageForLevel(level) {
  const lv = clampInt(level, 1, MAX_LEVEL);
  return STAGES.find((stage) => lv >= stage.from && lv <= stage.to) || STAGES[STAGES.length - 1];
}

/**
 * Density target for the advanced boards (level 16+): the generator aims to
 * cover this share of the board with arrow cells. The calm 11×11 boards used
 * below that deliberately stay open, so strokes stay fat and tappable.
 */
export const TARGET_FILL = 0.75;

/** Smallest comfortable cell on a phone, in CSS pixels. */
export const MIN_CELL_PX = 13;

/** Easy and Normal share one calm 11×11 board; only Hard packs tighter. */
export const CALM_BOARD = 11;

export const DEFAULT_VIEWPORT = { width: 390, height: 720 };

/** Fixed silhouettes cycle in the same UTC order for every player's daily puzzle. */
export const DAILY_SHAPES = [
  {
    id: 'heart',
    name: 'Heart',
    icon: '♥',
    rows: [
      '..#####.....#####..',
      '.#######...#######.',
      '#########.#########',
      '###################',
      '###################',
      '###################',
      '.#################.',
      '..###############..',
      '...#############...',
      '....###########....',
      '.....#########.....',
      '......#######......',
      '.......#####.......',
      '........###........',
      '.........#.........',
    ],
  },
  {
    id: 'diamond',
    name: 'Diamond',
    icon: '◆',
    rows: [
      '.........#.........',
      '........###........',
      '.......#####.......',
      '......#######......',
      '.....#########.....',
      '....###########....',
      '...#############...',
      '..###############..',
      '.#################.',
      '###################',
      '.#################.',
      '..###############..',
      '...#############...',
      '....###########....',
      '.....#########.....',
      '......#######......',
      '.......#####.......',
      '........###........',
      '.........#.........',
    ],
  },
  {
    id: 'dog',
    name: 'Dog',
    icon: '🐕',
    rows: [
      '..#.............#..',
      '.##.............##.',
      '####...........####',
      '#####.........#####',
      '###################',
      '###################',
      '###################',
      '.#################.',
      '.#################.',
      '..###############..',
      '..#####.....#####..',
      '..#####.....#####..',
      '..###############..',
      '...#############...',
      '....###########....',
      '.....#########.....',
      '......#######......',
      '.......#####.......',
      '........###........',
    ],
  },
  {
    id: 'star',
    name: 'Star',
    icon: '★',
    rows: [
      '.........#.........',
      '........###........',
      '.......#####.......',
      '......#######......',
      '.....#########.....',
      '....###########....',
      '...#############...',
      '.#################.',
      '###################',
      '###################',
      '.#################.',
      '..###############..',
      '...#############...',
      '....###########....',
      '...#####...#####...',
      '..#####.....#####..',
      '.#####.......#####.',
      '###.............###',
    ],
  },
  {
    id: 'skull',
    name: 'Skull',
    icon: '☠',
    rows: [
      '......#######......',
      '....###########....',
      '...#############...',
      '..###############..',
      '.#################.',
      '.####..#####..####.',
      '.###....###....###.',
      '.###....###....###.',
      '.####..#####..####.',
      '.#################.',
      '.#######...#######.',
      '..######...######..',
      '...#############...',
      '....###########....',
      '....###########....',
      '....###.###.###....',
      '....###.###.###....',
      '.....##.###.##.....',
    ],
  },
  {
    id: 'crown',
    name: 'Crown',
    icon: '♛',
    rows: [
      '...#.....#.....#...',
      '...##...###...##...',
      '...##...###...##...',
      '..###############..',
      '..###############..',
      '.#################.',
      '###################',
      '###################',
      '###################',
      '###################',
      '.#################.',
      '..###############..',
      '...#############...',
      '....###########....',
      '.....#########.....',
    ],
  },
  {
    id: 'cross',
    name: 'Cross',
    icon: '✚',
    rows: [
      '......#######......',
      '......#######......',
      '......#######......',
      '......#######......',
      '......#######......',
      '###################',
      '###################',
      '###################',
      '###################',
      '###################',
      '......#######......',
      '......#######......',
      '......#######......',
      '......#######......',
      '......#######......',
    ],
  },
  {
    id: 'flower',
    name: 'Flower',
    icon: '✿',
    rows: [
      '........###........',
      '.......#####.......',
      '..##...#####...##..',
      '..###..#####..###..',
      '..####.#####.####..',
      '...#############...',
      '..###############..',
      '.#################.',
      '###################',
      '###################',
      '.#################.',
      '..###############..',
      '...#############...',
      '....###########....',
      '.....#########.....',
    ],
  },
];

const DAY_MS = 24 * 60 * 60 * 1000;

export function utcDayKey(date = new Date()) {
  return `${date.getUTCFullYear()}-${String(date.getUTCMonth() + 1).padStart(2, '0')}-${String(date.getUTCDate()).padStart(2, '0')}`;
}

function dailyDayNumber(dateKey) {
  const timestamp = Date.parse(`${dateKey}T00:00:00.000Z`);
  return Number.isFinite(timestamp) ? Math.floor(timestamp / DAY_MS) : 0;
}

export function dailyChallengeInfo(dateKey = utcDayKey()) {
  const day = dailyDayNumber(dateKey);
  return { date: dateKey, day, ...DAILY_SHAPES[((day % DAILY_SHAPES.length) + DAILY_SHAPES.length) % DAILY_SHAPES.length] };
}

function seededDailyRng(seed) {
  let state = seed >>> 0 || 1;
  return () => {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    return state / 0x100000000;
  };
}

/** How many deterministic boards the daily generator tries before it picks. */
const DAILY_ATTEMPTS = 36;

/**
 * Today's shared puzzle: a readable silhouette packed with long arrows.
 *
 * Candidates come from the reverse-solve placer, so every one is solvable.
 * The generator keeps the board that covers the silhouette best and that
 * starts with the fewest arrows already free — the picture fills in, and the
 * player has to hunt for the handful of arrows that can leave instead of
 * tapping through the board in any order.
 *
 * The daily player only gets three hearts, so its placer leans harder on
 * heads that look into the picture: an arrow aimed straight at the board edge
 * is free forever and turns the puzzle into target practice.
 */
/** Arrows whose head leaves the frame without crossing the picture: always free. */
function freeExitHeads(arrows, rows, cols, allowedCells) {
  let count = 0;
  for (const arrow of arrows) {
    const head = headOf(arrow);
    const { dr, dc } = DIRS[arrow.dir];
    const next = { r: head.r + dr, c: head.c + dc };
    const leaves =
      next.r < 0 || next.r >= rows || next.c < 0 || next.c >= cols ||
      !allowedCells.has(keyOf(next.r, next.c));
    if (leaves) count += 1;
  }
  return count;
}

export function generateDailyChallenge(dateKey = utcDayKey(), viewport = DEFAULT_VIEWPORT) {
  const info = dailyChallengeInfo(dateKey);
  const cols = info.rows[0].length;
  const rows = info.rows.length;
  const allowedCells = new Set();
  info.rows.forEach((line, r) => {
    [...line].forEach((tile, c) => {
      if (tile === '#') allowedCells.add(keyOf(r, c));
    });
  });

  const seed = (Math.imul(info.day + 1, 0x45d9f3b) ^ 0x6d2b79f5) >>> 0;
  const area = allowedCells.size;
  /* A daily is the one board that is meant to be hard: long strokes, heads
     buried inside the picture, and a starting position with almost nothing
     free, so the solving order has to be found rather than stumbled into. */
  const spec = { arrows: area, minLen: 4, maxLen: 7, openRayWeight: 120, openRayPush: 10, blockHead: 160 };

  /* Two-pass selection: keep the boards that fill the picture as well as the
     best one seen, then take the most locked of those. That keeps the
     silhouette readable while making the daily the hardest board in the game —
     the fewest arrows that can leave on the very first tap. */
  const candidates = [];
  for (let attempt = 0; attempt < DAILY_ATTEMPTS; attempt += 1) {
    const rng = seededDailyRng((seed + Math.imul(attempt + 1, 0x9e3779b1)) >>> 0);
    const arrows = placeArrows(cols, rows, spec, rng, allowedCells);
    if (arrows.length < 12) continue;
    const filled = arrows.reduce((total, arrow) => total + arrow.cells.length, 0);
    const coverage = filled / area;
    const result = solve(arrows, cols, rows);
    if (!result.solvable) continue;
    candidates.push({
      arrows,
      filled,
      coverage,
      order: result.order,
      open: freeArrows(arrows, cols, rows).length,
      exits: freeExitHeads(arrows, rows, cols, allowedCells),
    });
  }

  const bestCoverage = candidates.reduce((top, board) => Math.max(top, board.coverage), 0);
  const shortlist = candidates.filter((board) => board.coverage >= bestCoverage - 0.06);
  /* Arrows pointed straight out of the picture are free for the whole run, so
     they are weighted double when the most locked board is picked. */
  const cost = (board) => board.open + board.exits * 2;
  let best = shortlist.reduce((pick, board) => {
    if (!pick) return board;
    if (cost(board) !== cost(pick)) return cost(board) < cost(pick) ? board : pick;
    if (board.arrows.length !== pick.arrows.length) {
      return board.arrows.length > pick.arrows.length ? board : pick;
    }
    return board.coverage > pick.coverage ? board : pick;
  }, null);

  if (!best) {
    const arrows = placeArrows(cols, rows, { arrows: area, minLen: 2, maxLen: 4 }, seededDailyRng(seed), allowedCells);
    const filled = arrows.reduce((total, arrow) => total + arrow.cells.length, 0);
    best = {
      arrows,
      filled,
      coverage: filled / area,
      order: solve(arrows, cols, rows).order,
      open: freeArrows(arrows, cols, rows).length,
    };
  }

  return {
    date: info.date,
    shape: info.id,
    shapeName: info.name,
    shapeIcon: info.icon,
    shapeRows: info.rows,
    allowedCells,
    level: 1,
    stage: 'daily',
    cols,
    rows,
    arrows: best.arrows,
    target: best.arrows.length,
    fill: best.coverage,
    openArrows: best.open,
    cell: boardCellSize(viewport, cols, rows),
    solvable: true,
    solutionOrder: best.order,
  };
}

/** Same board-size base as the engine layout; callers can reduce it on inset boards. */
export function boardCellSize(viewport = DEFAULT_VIEWPORT, cols = 1, rows = 1) {
  const width = Math.max(240, Number(viewport?.width) || DEFAULT_VIEWPORT.width);
  const height = Math.max(320, Number(viewport?.height) || DEFAULT_VIEWPORT.height);
  const availW = Math.max(60, width - 32);
  const availH = Math.max(60, height - 20);
  return Math.min(availW / cols, availH / rows);
}

/** Biggest square board that still keeps cells readable on this screen. */
export function maxBoardSide(viewport = DEFAULT_VIEWPORT) {
  const side = Math.floor(boardCellSize(viewport) / MIN_CELL_PX);
  return clampInt(side, 5, 30);
}

/**
 * Board growth per level.
 *
 * Levels 1–15 play on one calm 11×11 grid with short arrows and wide lanes,
 * so the strokes read as thick neon and every cell is a comfortable tap
 * target. From level 16 the grid grows and the generator packs long
 * serpentine arrows tightly again — high density is reserved for the
 * advanced levels. The grid stays square and sized so cells never drop below
 * MIN_CELL_PX on the given screen.
 */
export function levelSpec(level, viewport = DEFAULT_VIEWPORT) {
  const lv = clampInt(level, 1, MAX_LEVEL);
  const minLen = lv <= 15 ? 2 : 4;
  const maxLen = lv <= 15 ? 4 : 9;

  let arrows;
  let side;
  if (lv <= 5) {
    // Beginner: a light 11×11 board, 20 → 24 arrows.
    arrows = 20 + (lv - 1);
    side = CALM_BOARD;
  } else if (lv <= 15) {
    // Intermediate: still 11×11, 26 → 30 arrows.
    arrows = 26 + Math.round(((lv - 6) / 9) * 4);
    side = CALM_BOARD;
  } else {
    // Advanced: 44 → 60 long arrows woven as tight as fits.
    const t = (lv - 16) / (MAX_LEVEL - 16);
    arrows = 44 + Math.round(Math.sqrt(t) * 16);
    const avgLen = (minLen + maxLen) / 2;
    const wanted = Math.round(Math.sqrt((arrows * avgLen) / TARGET_FILL));
    side = clampInt(wanted, CALM_BOARD + 1, maxBoardSide(viewport));
  }

  return {
    level: lv,
    cols: side,
    rows: side,
    arrows,
    minLen,
    maxLen,
    stage: stageForLevel(lv).id,
  };
}

/** Keys of the cells in front of a head, up to the edge. */
export function forwardRay(cols, rows, r, c, dir, limit = Infinity) {
  const { dr, dc } = DIRS[dir];
  const out = [];
  let rr = r + dr;
  let cc = c + dc;
  while (rr >= 0 && rr < rows && cc >= 0 && cc < cols && out.length < limit) {
    out.push(keyOf(rr, cc));
    rr += dr;
    cc += dc;
  }
  return out;
}

/** Is the ray from (r,c) toward dir free of everything in occ? */
export function rayClear(occ, cols, rows, r, c, dir, ignore = null) {
  const { dr, dc } = DIRS[dir];
  let rr = r + dr;
  let cc = c + dc;
  while (rr >= 0 && rr < rows && cc >= 0 && cc < cols) {
    const key = keyOf(rr, cc);
    if (occ.has(key) && !(ignore && ignore.has(key))) return false;
    rr += dr;
    cc += dc;
  }
  return true;
}

/** First occupied cell blocking the head, or null when the path is open. */
export function firstBlocker(occ, cols, rows, r, c, dir, ignore = null) {
  const { dr, dc } = DIRS[dir];
  let rr = r + dr;
  let cc = c + dc;
  let steps = 1;
  while (rr >= 0 && rr < rows && cc >= 0 && cc < cols) {
    const key = keyOf(rr, cc);
    if (occ.has(key) && !(ignore && ignore.has(key))) return { r: rr, c: cc, steps };
    rr += dr;
    cc += dc;
    steps += 1;
  }
  return null;
}

/** Cells the arrow needs to cross to leave the board from its head. */
export function exitSteps(cols, rows, r, c, dir) {
  const { dr, dc } = DIRS[dir];
  let rr = r;
  let cc = c;
  let steps = 0;
  do {
    rr += dr;
    cc += dc;
    steps += 1;
  } while (rr >= 0 && rr < rows && cc >= 0 && cc < cols);
  return steps;
}

export const headOf = (arrow) => arrow.cells[arrow.cells.length - 1];

export function cellsOf(arrow) {
  return arrow.cells;
}

/**
 * Full greedy solve: any arrow whose head path is open can be removed safely,
 * because removing arrows only frees cells. A failed solve means the board is
 * truly stuck.
 */
export function solve(arrows, cols, rows) {
  const live = new Map();
  for (const arrow of arrows) {
    for (const cell of arrow.cells) live.set(keyOf(cell.r, cell.c), arrow);
  }
  const left = new Set(arrows);
  const order = [];
  let moved = true;
  while (left.size > 0 && moved) {
    moved = false;
    for (const arrow of left) {
      const head = headOf(arrow);
      const own = new Set(arrow.cells.map((cell) => keyOf(cell.r, cell.c)));
      if (rayClear(live, cols, rows, head.r, head.c, arrow.dir, own)) {
        for (const cell of arrow.cells) live.delete(keyOf(cell.r, cell.c));
        left.delete(arrow);
        order.push(arrow);
        moved = true;
        break;
      }
    }
  }
  return { solvable: left.size === 0, order, remaining: left.size };
}

function shuffled(list, rng) {
  const out = list.slice();
  for (let i = out.length - 1; i > 0; i -= 1) {
    const j = Math.floor(rng() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

/**
 * Grow a body backwards from the head. The first step is always away from the
 * head direction (so the head points out along the final segment). Each body
 * then follows one of four stroke rhythms from the reference art: long runs,
 * serpentine combs (long arms joined by one-cell crossbars), tight
 * staircases, and expanding square spirals. The body may never enter the
 * head's exit ray, never cover another arrow, and never cross itself.
 */
function buildBody(occ, cols, rows, head, dir, minLen, maxLen, rng, allowedCells = null) {
  const used = new Set([keyOf(head.r, head.c)]);
  const noGo = new Set(forwardRay(cols, rows, head.r, head.c, dir));
  let prev = head;
  let backDir = OPPOSITE[dir];
  const body = [head];
  const wanted = minLen + Math.floor(rng() * (maxLen - minLen + 1));

  /* Pick the rhythm for this stroke. */
  const roll = rng();
  const mode = roll < 0.25 ? 'run' : roll < 0.55 ? 'comb' : roll < 0.75 ? 'stair' : 'spiral';

  let lastTurn = 0; // side of the previous bend: 1 (left), -1 (right)
  let straightRun = 1;
  let runTarget = 1; // straight cells wanted before the next bend
  let segIndex = 0; // completed segments, drives the spiral's growing arms
  let armLen = 3 + Math.floor(rng() * 3);

  for (let i = 1; i < wanted; i += 1) {
    const straight = stepOf(prev.r, prev.c, backDir);
    const leftDir = TURN_LEFT[backDir];
    const rightDir = TURN_RIGHT[backDir];
    const left = stepOf(prev.r, prev.c, leftDir);
    const right = stepOf(prev.r, prev.c, rightDir);

    const free = (cell) => {
      const key = keyOf(cell.r, cell.c);
      return (
        inBounds(cell.r, cell.c, rows, cols) &&
        (!allowedCells || allowedCells.has(key)) &&
        !occ.has(key) &&
        !used.has(key) &&
        !noGo.has(key)
      );
    };

    /* The first step back must be straight so the arrow head points along
       the final stroke, exactly like the reference art. */
    if (i === 1) {
      if (!free(straight)) break;
      body.push(straight);
      used.add(keyOf(straight.r, straight.c));
      prev = straight;
      straightRun = 2;
      runTarget =
        mode === 'run'
          ? 5 + Math.floor(rng() * 4)
          : mode === 'comb'
            ? armLen
            : mode === 'stair'
              ? 1 + Math.floor(rng() * 2)
              : 2;
      continue;
    }

    const straightOpt = free(straight) ? { cell: straight, dir: backDir, side: 0 } : null;
    const turnOpts = [];
    if (free(left)) turnOpts.push({ cell: left, dir: leftDir, side: 1 });
    if (free(right)) turnOpts.push({ cell: right, dir: rightDir, side: -1 });
    if (!straightOpt && turnOpts.length === 0) break;

    /* Bend once the straight segment has had its run; a blocked path forces
       the bend early. Runs bend rarely, everything else eagerly. */
    const reached = straightRun >= runTarget;
    const bendChance = mode === 'run' ? 0.3 : mode === 'stair' ? 0.8 : 0.9;
    const wantBend = !straightOpt || (reached && rng() < bendChance);
    let pick;

    if (wantBend && turnOpts.length > 0) {
      /* Combs flip direction at each crossbar (same side across the pair,
         opposite side for the next), stairs strictly alternate for the
         diagonal, spirals keep rotating the same way. */
      let preferred = 0;
      if (mode === 'comb') preferred = segIndex % 2 === 1 ? lastTurn : -lastTurn;
      else if (mode === 'stair') preferred = -lastTurn;
      else if (mode === 'spiral') preferred = lastTurn;
      let pool = turnOpts;
      if (preferred !== 0) {
        const matches = turnOpts.filter((option) => option.side === preferred);
        if (matches.length > 0) pool = matches;
      }
      pick = pool[Math.floor(rng() * pool.length)];
    } else if (straightOpt) {
      pick = straightOpt;
    } else {
      pick = turnOpts[Math.floor(rng() * turnOpts.length)];
    }

    body.push(pick.cell);
    used.add(keyOf(pick.cell.r, pick.cell.c));
    prev = pick.cell;
    straightRun = pick.side === 0 ? straightRun + 1 : 1;
    backDir = pick.dir;

    if (pick.side !== 0) {
      lastTurn = pick.side;
      segIndex += 1;
      if (mode === 'comb') {
        // Alternate long arms with one-cell crossbars — the ⊓⊔ fold pattern.
        runTarget = segIndex % 2 === 1 ? 1 : (armLen = 3 + Math.floor(rng() * 3));
      } else if (mode === 'stair') {
        runTarget = 1 + Math.floor(rng() * 2);
      } else if (mode === 'spiral') {
        runTarget = 2 + Math.floor(segIndex / 2);
      } else {
        runTarget = 5 + Math.floor(rng() * 4);
      }
    }
  }

  return body.reverse();
}

function freeCellsOf(occ, cols, rows, allowedCells = null) {
  const cells = [];
  for (let r = 0; r < rows; r += 1) {
    for (let c = 0; c < cols; c += 1) {
      const key = keyOf(r, c);
      if (!occ.has(key) && (!allowedCells || allowedCells.has(key))) cells.push({ r, c });
    }
  }
  return cells;
}

/**
 * Weights that turn a packed board into a puzzle: a body laid across an
 * earlier arrow's exit ray locks that arrow until the blocker leaves, and a
 * head aimed across open cells is a head later arrows can lock.
 */
const BLOCK_HEAD_WEIGHT = 60;
const BLOCK_CELL_WEIGHT = 8;
const OPEN_RAY_WEIGHT = 30;

/** Score a candidate: long bodies, locked arrows, and room to be locked later. */
function placementScore(added, body, arrows, cols, rows, occ, blockHeadWeight = BLOCK_HEAD_WEIGHT) {
  let score = body.length * 3;
  let blockedHeads = 0;
  let blockedCells = 0;

  for (const arrow of arrows) {
    const earlierHead = headOf(arrow);
    const { dr, dc } = DIRS[arrow.dir];
    let rr = earlierHead.r + dr;
    let cc = earlierHead.c + dc;
    let hit = 0;
    while (rr >= 0 && rr < rows && cc >= 0 && cc < cols) {
      if (added.has(keyOf(rr, cc))) hit += 1;
      rr += dr;
      cc += dc;
    }
    if (hit > 0) {
      blockedHeads += 1;
      blockedCells += hit;
    }
  }
  score += blockedHeads * blockHeadWeight + blockedCells * BLOCK_CELL_WEIGHT;

  /* Thin out the crowded border: bodies surrounded by free cells earn more,
     so the middle of the board fills instead of leaving a hollow centre. */
  for (const key of added) {
    const [r, c] = key.split(':').map(Number);
    let empties = 0;
    for (let dr = -1; dr <= 1; dr += 1) {
      for (let dc = -1; dc <= 1; dc += 1) {
        if ((!dr && !dc) || r + dr < 0 || r + dr >= rows || c + dc < 0 || c + dc >= cols) continue;
        if (!occ.has(keyOf(r + dr, c + dc))) empties += 1;
      }
    }
    score += empties * 1.1;
  }
  return score;
}

/**
 * Pick the best of a few random head/direction candidates. Every candidate
 * keeps the reverse-solve constraint: the ray in front of the head is clear
 * of every arrow placed so far.
 */
function candidatePlacement(occ, cols, rows, arrows, spec, rng, minLen, maxLen, tries, allowedCells = null) {
  const cells = freeCellsOf(occ, cols, rows, allowedCells);
  if (cells.length < 2) return null;

  let best = null;
  for (let attempt = 0; attempt < tries && cells.length > 0; attempt += 1) {
    const head = cells[Math.floor(rng() * cells.length)];
    const dir = DIR_KEYS[Math.floor(rng() * DIR_KEYS.length)];
    if ((allowedCells && !allowedCells.has(keyOf(head.r, head.c))) || !rayClear(occ, cols, rows, head.r, head.c, dir)) continue;
    const body = buildBody(occ, cols, rows, head, dir, minLen, maxLen, rng, allowedCells);
    if (body.length < 2) continue;
    const added = new Set(body.map((cell) => keyOf(cell.r, cell.c)));
    /* A head looking across open cells is the placement later arrows can lock;
       aiming into the empty margin of the board keeps it free forever. */
    let openRay = 0;
    const { dr, dc } = DIRS[dir];
    let rr = head.r + dr;
    let cc = head.c + dc;
    while (rr >= 0 && rr < rows && cc >= 0 && cc < cols) {
      const key = keyOf(rr, cc);
      if (occ.has(key) || (allowedCells && !allowedCells.has(key))) break;
      openRay += 1;
      rr += dr;
      cc += dc;
    }
    const openRayWeight = spec.openRayWeight ?? OPEN_RAY_WEIGHT;
    const openRayPush = spec.openRayPush ?? 0;
    const score =
      placementScore(added, body, arrows, cols, rows, occ, spec.blockHead) +
      openRay * openRayWeight +
      openRay * openRay * openRayPush;

    if (!best || score > best.score) best = { head, dir, body, score };
  }

  if (best) return best;

  /* Random sampling ran dry in a crowded corner: sweep every free cell. */
  outer: for (const head of shuffled(cells, rng)) {
    for (const dir of shuffled(DIR_KEYS, rng)) {
      if ((allowedCells && !allowedCells.has(keyOf(head.r, head.c))) || !rayClear(occ, cols, rows, head.r, head.c, dir)) continue;
      const body = buildBody(occ, cols, rows, head, dir, minLen, maxLen, rng, allowedCells);
      if (body.length < 2) continue;
      best = { head, dir, body };
      break outer;
    }
  }
  return best;
}

/**
 * Build the board in reverse solve order: an arrow is only placed when the ray
 * in front of its head is clear of every arrow placed before it. The reverse
 * placement order is therefore always a valid solution.
 */
function placeArrows(cols, rows, spec, rng, allowedCells = null) {
  const occ = new Set();
  const arrows = [];
  const guard = Math.max(240, spec.arrows * 60);

  /* Placements are scored towards the emptier pockets, so the middle of the
     board fills up instead of leaving a hollow centre with a packed border. */
  for (let step = 0; step < guard && arrows.length < spec.arrows; step += 1) {
    const best = candidatePlacement(occ, cols, rows, arrows, spec, rng, spec.minLen, spec.maxLen, 40, allowedCells);
    if (!best) break;
    commitPlacement(occ, arrows, best);
  }

  /* Tight boards: squeeze in short arrows so the level still reaches its
     arrow count and the surface stays packed. */
  for (let step = 0; step < guard && arrows.length < spec.arrows; step += 1) {
    const best = candidatePlacement(occ, cols, rows, arrows, spec, rng, 2, Math.max(2, spec.minLen - 2), 40, allowedCells);
    if (!best) break;
    commitPlacement(occ, arrows, best);
  }

  return arrows;
}

function commitPlacement(occ, arrows, best) {
  const arrow = { id: arrows.length, cells: best.body, dir: best.dir };
  for (const cell of best.body) occ.add(keyOf(cell.r, cell.c));
  arrows.push(arrow);
}

/** How evenly a board fills its middle compared with its border. */
function middleShare(arrows, cols, rows) {
  const r0 = Math.floor(rows / 3);
  const r1 = Math.ceil((rows * 2) / 3);
  const c0 = Math.floor(cols / 3);
  const c1 = Math.ceil((cols * 2) / 3);
  let middle = 0;
  let total = 0;
  for (const arrow of arrows) {
    for (const cell of arrow.cells) {
      total += 1;
      if (cell.r >= r0 && cell.r < r1 && cell.c >= c0 && cell.c < c1) middle += 1;
    }
  }
  const middleArea = (r1 - r0) * (c1 - c0);
  const outerArea = rows * cols - middleArea;
  if (!middleArea || !outerArea || !total) return 1;
  const middleDensity = middle / middleArea;
  const outerDensity = (total - middle) / outerArea;
  return outerDensity > 0 ? middleDensity / outerDensity : 1;
}

export function generateLevel(level, rng = Math.random, viewport = DEFAULT_VIEWPORT) {
  const base = levelSpec(level, viewport);
  /* The dense Hard boards aim their bodies across earlier heads, so most
     arrows start locked; the calm early boards keep their open feel and their
     generous fill. */
  const spec = base.level >= 16
    ? { ...base, blockHead: 150, openRayWeight: 110 }
    : base;
  let best = [];
  let bestScore = -Infinity;
  let fullBoards = 0;
  for (let attempt = 0; attempt < 8; attempt += 1) {
    const arrows = placeArrows(spec.cols, spec.rows, spec, rng);
    const cells = arrows.reduce((total, arrow) => total + arrow.cells.length, 0);
    /* Most arrows first, then most coverage, then the flattest spread — and
       fewer arrows already free, so the player has to find the order instead
       of tapping anything that happens to be open. */
    const open = freeArrows(arrows, spec.cols, spec.rows).length;
    const score =
      arrows.length * 1e6 +
      cells * 1e3 +
      clampInt(middleShare(arrows, spec.cols, spec.rows) * 5000, 0, 12000) -
      open * 900;
    if (score > bestScore) {
      bestScore = score;
      best = arrows;
    }
    if (arrows.length >= spec.arrows) {
      fullBoards += 1;
      if (fullBoards >= 2) break;
    }
  }

  const result = solve(best, spec.cols, spec.rows);
  const filled = best.reduce((total, arrow) => total + arrow.cells.length, 0);
  return {
    level: spec.level,
    stage: spec.stage,
    cols: spec.cols,
    rows: spec.rows,
    arrows: best,
    target: best.length,
    fill: filled / (spec.cols * spec.rows),
    cell: boardCellSize(viewport, spec.cols, spec.rows),
    solvable: result.solvable,
    solutionOrder: result.order,
  };
}

/** Arrows that can leave the board right now (used for hints and tests). */
export function freeArrows(arrows, cols, rows) {
  const occ = new Map();
  for (const arrow of arrows) {
    for (const cell of arrow.cells) occ.set(keyOf(cell.r, cell.c), arrow);
  }
  return arrows.filter((arrow) => {
    const head = headOf(arrow);
    const own = new Set(arrow.cells.map((cell) => keyOf(cell.r, cell.c)));
    return rayClear(occ, cols, rows, head.r, head.c, arrow.dir, own);
  });
}
