/**
 * Saved progress for MD Darkflow (the save key keeps its old name so that
 * players keep their level, best score and hints).
 *
 * There is one continuous 1..100 level progression now, so the save holds the
 * current level, the best score and the remaining hints. Older saves that used
 * separate difficulty tracks are migrated to the matching level number.
 */

import { MAX_LEVEL } from './logic.js';

export const SAVE_KEY = 'vektor:save:v3';
export const LEGACY_KEYS = ['vektor:save:v2'];
export const MAX_HEARTS = 3;
export const MAX_HINTS = 3;

const LEGACY_BEST_KEY = 'sahm:best';

function browserStorage() {
  try {
    return typeof window !== 'undefined' ? window.localStorage : null;
  } catch {
    return null;
  }
}

export function defaultSave() {
  return {
    version: 3,
    level: 1,
    best: 0,
    hints: MAX_HINTS,
    stars: {},
    /* Daily streak: the last day finished and how many days in a row. */
    daily: { last: '', streak: 0 },
    reminder: true,
  };
}

const DAY_RE = /^\d{4}-\d{2}-\d{2}$/;

function normalizeDaily(raw) {
  const last = typeof raw?.last === 'string' && DAY_RE.test(raw.last) ? raw.last : '';
  return { last, streak: last ? clampNumber(raw?.streak, 0, 9999, 0) : 0 };
}

/** UTC day key one day before `date`, so a streak can be read as unbroken. */
function previousDay(date) {
  const [year, month, day] = String(date).split('-').map(Number);
  const time = Date.UTC(year, (month || 1) - 1, day || 1) - 86_400_000;
  return new Date(time).toISOString().slice(0, 10);
}

const clampNumber = (value, lo, hi, fallback) => {
  const number = Number(value);
  if (!Number.isFinite(number)) return fallback;
  return Math.max(lo, Math.min(hi, Math.round(number)));
};

/** Stars earned by a level attempt: no mistakes = three stars. */
export function starsForErrors(errors = 0) {
  const count = clampNumber(errors, 0, 999, 0);
  if (count === 0) return 3;
  return count <= 2 ? 2 : 1;
}

/** Keep the best star rating seen for each level (1..100). */
function normalizeStars(raw) {
  const out = {};
  if (!raw || typeof raw !== 'object') return out;
  for (const [key, value] of Object.entries(raw)) {
    const level = clampNumber(key, 1, MAX_LEVEL, 0);
    if (!level || String(level) !== key) continue;
    out[key] = clampNumber(value, 1, 3, 3);
  }
  return out;
}

/** Merge a fresh rating into the saved table, keeping the higher one. */
export function recordStars(save, level, stars) {
  const key = String(clampNumber(level, 1, MAX_LEVEL, 1));
  const value = clampNumber(stars, 1, 3, 1);
  const table = { ...normalizeStars(save?.stars) };
  table[key] = Math.max(table[key] || 0, value);
  return { ...normalizeSave(save), stars: table };
}

/** Repair anything a hand-edited or outdated save file might contain. */
export function normalizeSave(raw) {
  const base = defaultSave();
  if (!raw || typeof raw !== 'object') return base;
  return {
    version: 3,
    level: clampNumber(raw.level, 1, MAX_LEVEL, 1),
    best: clampNumber(raw.best, 0, 9_999_999, 0),
    hints: clampNumber(raw.hints, 0, MAX_HINTS, MAX_HINTS),
    stars: normalizeStars(raw.stars),
    daily: normalizeDaily(raw.daily),
    reminder: raw.reminder !== false,
  };
}

/** Extend the daily streak when today's challenge was just finished. */
export function recordDailyDone(save, date) {
  const clean = normalizeSave(save);
  const day = String(date || '');
  if (!DAY_RE.test(day)) return clean;
  if (clean.daily.last === day) return clean;
  const streak = clean.daily.last === previousDay(day) ? clean.daily.streak + 1 : 1;
  return { ...clean, daily: { last: day, streak } };
}

/** The streak that is still alive on `today` (0 once a whole day was missed). */
export function dailyStreak(save, today) {
  const clean = normalizeSave(save);
  const day = String(today || '');
  if (!DAY_RE.test(day) || !clean.daily.last) return 0;
  return clean.daily.last === day || clean.daily.last === previousDay(day)
    ? clean.daily.streak
    : 0;
}

function readLegacy(storage) {
  for (const key of LEGACY_KEYS) {
    try {
      const raw = JSON.parse(storage?.getItem(key) || 'null');
      if (!raw || typeof raw !== 'object') continue;
      const fromDifficulty = raw.levels && typeof raw.levels === 'object'
        ? raw.levels[raw.difficulty]
        : null;
      return {
        level: clampNumber(fromDifficulty ?? raw.level, 1, MAX_LEVEL, 1),
        best: clampNumber(raw.best, 0, 9_999_999, 0),
        hints: clampNumber(raw.hints, 0, MAX_HINTS, MAX_HINTS),
        stars: normalizeStars(raw.stars),
      };
    } catch {
      /* try the next legacy key */
    }
  }
  return null;
}

export function loadSave(storage = browserStorage()) {
  let raw = null;
  try {
    raw = JSON.parse(storage?.getItem(SAVE_KEY) || 'null');
  } catch {
    raw = null;
  }

  if (raw) return normalizeSave(raw);

  const legacy = readLegacy(storage);
  if (legacy) return normalizeSave(legacy);

  const save = defaultSave();
  try {
    save.best = clampNumber(storage?.getItem(LEGACY_BEST_KEY), 0, 9_999_999, 0);
  } catch {
    /* storage may be blocked */
  }
  return save;
}

export function writeSave(save, storage = browserStorage()) {
  const clean = normalizeSave(save);
  try {
    storage?.setItem(SAVE_KEY, JSON.stringify(clean));
  } catch {
    /* storage may be blocked; the game keeps running in memory */
  }
  return clean;
}

/** Level progress for the menu meter. */
export function levelProgress(save) {
  const level = clampNumber(save?.level, 1, MAX_LEVEL, 1);
  return {
    level,
    total: MAX_LEVEL,
    ratio: level / MAX_LEVEL,
    complete: level >= MAX_LEVEL,
  };
}
