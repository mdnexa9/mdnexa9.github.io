export const DEFAULT_COSMETIC = "ash";

/** How many rewarded videos one locked look costs. Only cosmetics use this. */
export const ADS_PER_LOOK = 2;

export const COSMETICS = [
  { id: "ash", color: "#9fb6c9" },
  { id: "ember", color: "#dc8b63" },
  { id: "violet", color: "#c1a0ef" },
  { id: "glacier", color: "#79d5d0" },
];

/** The look a renderer should paint; an unknown id falls back to the base cloak. */
export function cosmeticById(id) {
  return COSMETICS.find((item) => item.id === id) || COSMETICS[0];
}

export function createStore() {
  return { owned: [DEFAULT_COSMETIC], equipped: DEFAULT_COSMETIC, watched: {} };
}

/** Ads already paid toward one look: 0..ADS_PER_LOOK (an owned look is done). */
export function adsWatched(store, id) {
  if (store.owned.includes(id)) return ADS_PER_LOOK;
  const n = store.watched ? Number(store.watched[id]) : 0;
  if (!Number.isFinite(n) || n <= 0) return 0;
  return Math.min(Math.floor(n), ADS_PER_LOOK - 1);
}

export function adsRemaining(store, id) {
  return ADS_PER_LOOK - adsWatched(store, id);
}

export function parseStore(raw) {
  let data;
  try {
    data = JSON.parse(raw || "null");
  } catch {
    return createStore();
  }
  if (!data || typeof data !== "object" || Array.isArray(data)) return createStore();
  const validIds = new Set(COSMETICS.map((item) => item.id));
  const owned = Array.isArray(data.owned)
    ? [...new Set(data.owned.filter((id) => validIds.has(id)))]
    : [];
  if (!owned.includes(DEFAULT_COSMETIC)) owned.unshift(DEFAULT_COSMETIC);
  // Partial progress on a look survives a reload: paying for the first video
  // and losing it to a closed tab would be taking money for nothing.
  const watched = {};
  const saved = data.watched && typeof data.watched === "object" ? data.watched : {};
  for (const [id, count] of Object.entries(saved)) {
    if (!validIds.has(id) || owned.includes(id)) continue;
    const n = Number(count);
    if (!Number.isFinite(n) || n <= 0) continue;
    watched[id] = Math.min(Math.floor(n), ADS_PER_LOOK - 1);
  }
  return {
    owned,
    equipped: owned.includes(data.equipped) ? data.equipped : DEFAULT_COSMETIC,
    watched,
  };
}

/**
 * Record one completed rewarded video toward a look.
 * Returns the next store plus whether the look is now owned.
 */
export function watchCosmeticAd(store, id) {
  if (!COSMETICS.some((cosmetic) => cosmetic.id === id)) {
    return { store, ok: false, reason: "unknown", watched: 0, remaining: ADS_PER_LOOK };
  }
  if (store.owned.includes(id)) {
    return { store, ok: false, reason: "owned", watched: ADS_PER_LOOK, remaining: 0 };
  }
  const watched = adsWatched(store, id) + 1;
  if (watched >= ADS_PER_LOOK) {
    const nextWatched = { ...store.watched };
    delete nextWatched[id];
    return {
      store: { ...store, owned: [...store.owned, id], watched: nextWatched },
      ok: true,
      reason: "unlocked",
      watched: ADS_PER_LOOK,
      remaining: 0,
    };
  }
  return {
    store: { ...store, watched: { ...store.watched, [id]: watched } },
    ok: true,
    reason: "progress",
    watched,
    remaining: ADS_PER_LOOK - watched,
  };
}

export function equipCosmetic(store, id) {
  if (!store.owned.includes(id)) return { store, ok: false };
  return { store: { ...store, equipped: id }, ok: true };
}
