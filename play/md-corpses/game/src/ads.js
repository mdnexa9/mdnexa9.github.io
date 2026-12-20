/**
 * ────────────────────────────────────────────────────────────────────────────
 *  THE ONLY PLACE IN THE PROJECT WHERE AD CONFIGURATION LIVES.
 *  The production unit id is filled here — nowhere else holds an ad id.
 * ────────────────────────────────────────────────────────────────────────────
 *
 *  Rules baked into this file:
 *   • Ads are optional. The game is complete and finishable with this disabled.
 *   • Rewarded video unlocks the selected cosmetic outfit in the in-game store.
 *   • No ad on death, no ad to unlock a stage, no interstitial or local view cap.
 *   • The SDK is loaded lazily, when the player chooses a locked outfit — never on boot.
 *   • Empty id, load failure, timeout, user cancel → silent false. Never throws,
 *     never grants an unlock, never blocks play.
 *
 *  Host contract (what a real SDK build must expose):
 *      window.CorpseAds = {
 *        showRewarded({ adUnitId }) => Promise<boolean>   // true only if earned
 *      }
 *  If the provider needs a script, set SDK_URL to its loader URL.
 */
export const ADS = {
  AD_UNIT_ID: "ca-app-pub-8746108598001179/4522662889", // Rewarded — the only unit in the game
  enabled: true,
  SDK_URL: "", // optional lazy-loaded SDK loader
  GLOBAL: "CorpseAds",
};

let sdkPromise = null;

function withTimeout(promise, ms) {
  return Promise.race([
    promise,
    new Promise((resolve) => setTimeout(() => resolve(null), ms)),
  ]);
}

/** Lazily inject the provider SDK. Resolves with the bridge, or null. */
function loadSdk() {
  if (sdkPromise) return sdkPromise;
  sdkPromise = new Promise((resolve) => {
    if (typeof window === "undefined" || typeof document === "undefined") {
      return resolve(null);
    }
    const bridge = () => (typeof window[ADS.GLOBAL] === "object" ? window[ADS.GLOBAL] : null);
    if (bridge()) return resolve(bridge());
    if (!ADS.SDK_URL) return resolve(null);

    const sc = document.createElement("script");
    sc.src = ADS.SDK_URL;
    sc.async = true;
    sc.onload = () => resolve(bridge());
    sc.onerror = () => resolve(null);
    document.head.appendChild(sc);
    setTimeout(() => resolve(bridge()), 12000);
  }).then((sdk) => {
    // a failed load is retried on the next press, never on boot
    if (!sdk) sdkPromise = null;
    return sdk;
  });
  return sdkPromise;
}

export function isConfigured() {
  return Boolean(ADS.enabled && ADS.AD_UNIT_ID);
}

/**
 * Single rewarded entry point. Never throws, never blocks the game.
 * @param {() => void} [onReward] runs only when the reward is earned.
 * @returns {Promise<boolean>}
 */
export async function showRewarded(onReward) {
  if (!isConfigured()) return false;

  let sdk = null;
  try {
    sdk = await withTimeout(loadSdk(), 15000);
  } catch {
    return false;
  }
  if (!sdk || typeof sdk.showRewarded !== "function") return false;

  let earned = false;
  try {
    earned = await sdk.showRewarded({ adUnitId: ADS.AD_UNIT_ID });
  } catch {
    return false;
  }

  if (earned === true) {
    try {
      if (typeof onReward === "function") onReward();
    } catch {
      /* the reward callback must never take the game down */
    }
    return true;
  }
  return false;
}
