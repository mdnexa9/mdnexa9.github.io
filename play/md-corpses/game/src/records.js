/**
 * One line of history per stage. The only thing an endless game can honestly
 * call progress: how few bodies it cost you, and how fast.
 *
 * Pure functions so the headless tests can exercise them without a DOM.
 */

export const MAX_STAGES = 240;

function round(n) {
  return Math.round(n * 10) / 10;
}

export function emptyRecord() {
  return { best: null, fewest: null, clears: 0 };
}

/** Tolerant parse: junk, null or a tampered value all become an empty table. */
export function parseRecords(raw) {
  if (!raw) return {};
  let data;
  try {
    data = JSON.parse(raw);
  } catch {
    return {};
  }
  if (!data || typeof data !== "object" || Array.isArray(data)) return {};
  const out = {};
  for (const [key, value] of Object.entries(data)) {
    const stage = Number(key);
    if (!Number.isInteger(stage) || stage < 1) continue;
    if (!value || typeof value !== "object") continue;
    const best = Number(value.best);
    const fewest = Number(value.fewest);
    out[String(stage)] = {
      best: Number.isFinite(best) && best > 0 ? round(best) : null,
      fewest: Number.isFinite(fewest) && fewest >= 0 ? Math.round(fewest) : null,
      clears: Number.isFinite(Number(value.clears)) ? Math.max(0, Math.round(Number(value.clears))) : 0,
    };
  }
  return out;
}

export function getRecord(records, stage) {
  return records[String(stage | 0)] || null;
}

/**
 * Fold one clear into the table. Prunes the oldest stages so storage stays
 * bounded even after a thousand runs.
 */
export function recordClear(records, stage, seconds, deaths) {
  const key = String(Math.max(1, stage | 0));
  const prev = records[key] || emptyRecord();
  const next = {
    best: prev.best == null ? round(seconds) : Math.min(prev.best, round(seconds)),
    fewest: prev.fewest == null ? Math.max(0, Math.round(deaths)) : Math.min(prev.fewest, Math.max(0, Math.round(deaths))),
    clears: prev.clears + 1,
  };
  const out = { ...records, [key]: next };

  const keys = Object.keys(out);
  if (keys.length > MAX_STAGES) {
    keys
      .sort((a, b) => Number(a) - Number(b))
      .slice(0, keys.length - MAX_STAGES)
      .forEach((k) => delete out[k]);
  }

  return {
    records: out,
    record: next,
    improvedTime: prev.best == null || next.best < prev.best,
    improvedBodies: prev.fewest == null || next.fewest < prev.fewest,
  };
}
