import { World, PHYS } from "./world.js";
import { makeStage } from "./stage.js";
import { Renderer } from "./render.js";
import { pickLang, applyLang, langByCode, langName, LANGS } from "./i18n.js";
import { showRewarded, isConfigured } from "./ads.js";
import { clamp } from "./rng.js";
import {
  sfx,
  unlockAudio,
  isMuted,
  toggleMute,
  isAmbience,
  toggleAmbience,
  isRain,
  toggleRain,
  audioState,
} from "./audio.js";
import { parseRecords, getRecord, recordClear } from "./records.js";
import { ADS_PER_LOOK, COSMETICS, adsWatched, equipCosmetic, parseStore, watchCosmeticAd } from "./store.js";

const KEY_STAGE = "corpses.stage";
const KEY_LANG = "corpses.lang";
const KEY_RECORDS = "corpses.records";
const KEY_CAMPAIGN_COMPLETE = "corpses.campaignComplete";
const KEY_ENDLESS = "corpses.endless";
const KEY_STORE = "corpses.store";
const STORY_CHAPTERS = 12;

const canvas = document.getElementById("game");
const titleEl = document.getElementById("title");
const heroArt = document.getElementById("heroArt");
const storyText = document.getElementById("storyText");
const roadCount = document.getElementById("roadCount");
const roadPieces = document.getElementById("roadPieces");
const journeyBtn = document.getElementById("journeyBtn");
const replayBtn = document.getElementById("replayBtn");
const endlessBtn = document.getElementById("endlessBtn");
const hudEl = document.getElementById("hud");
const stageNumEl = document.getElementById("stageNum");
const campaignCount = document.getElementById("campaignCount");
const campaignRoad = document.getElementById("campaignRoad");
const shopBtn = document.getElementById("shopBtn");
const sealBtn = document.getElementById("sealBtn");
const shopPanel = document.getElementById("shopPanel");
const shopClose = document.getElementById("shopClose");
const shopItems = document.getElementById("shopItems");
const shopHint = document.getElementById("shopHint");
const jumpBtn = document.getElementById("jumpBtn");
const joyEl = document.getElementById("joy");
const joyKnobEl = document.getElementById("joyKnob");
const settingsBtn = document.getElementById("settingsBtn");
const settingsPanel = document.getElementById("settingsPanel");
const settingsClose = document.getElementById("settingsClose");
const settingsKicker = document.getElementById("settingsKicker");
const settingsTitle = document.getElementById("settingsTitle");
const soundLabel = document.getElementById("soundLabel");
const soundName = document.getElementById("soundName");
const ambName = document.getElementById("ambName");
const rainName = document.getElementById("rainName");
const languageLabel = document.getElementById("languageLabel");
const langList = document.getElementById("langList");
const privacyLabel = document.getElementById("privacyLabel");
const privacyLink = document.getElementById("privacyLink");
const soundToggle = document.getElementById("soundToggle");
const ambToggle = document.getElementById("ambToggle");
const rainToggle = document.getElementById("rainToggle");
const privacyBtn = document.getElementById("privacyBtn");
const recEl = document.getElementById("rec");
const chainEl = document.getElementById("chain");
const toastEl = document.getElementById("toast");

const renderer = new Renderer(canvas);

let lang = pickLang(read(KEY_LANG));
let stageIndex = 1;
let world;
let started = false;
let campaignComplete = false;
let endlessMode = false;
let drag = null;
let aim = null;
let adBusy = false;
let shop = parseStore(read(KEY_STORE));
let toastTimer = 0;
let last = performance.now();
let records = parseRecords(read(KEY_RECORDS));
let finishedStage = 0;
let chainPips = [];
let chainState = "";

function read(key) {
  try {
    return localStorage.getItem(key);
  } catch {
    return null;
  }
}
function save(key, value) {
  try {
    localStorage.setItem(key, String(value));
  } catch {
    /* private mode — the game still plays */
  }
}

function bootStage(n) {
  stageIndex = Math.max(1, n | 0);
  world = new World(makeStage(stageIndex));
  drag = null;
  aim = null;
  hideJoy();
  finishedStage = 0;
  stageNumEl.textContent = String(stageIndex);
  const rec = getRecord(records, stageIndex);
  recEl.textContent = rec && rec.best != null ? `† ${rec.fewest ?? 0}   ${rec.best}″` : "";
  buildChain();
  buildCampaignRoad();
  renderShop();
  renderer.snap = true;
  save(KEY_STAGE, stageIndex);
}

/**
 * How far from the door you still are, without a single word: one pip per
 * shelf, lit once that shelf carries a body. The counter reaches the door
 * when the chain does, so progress is measured rather than guessed.
 */
function buildChain() {
  const n = world.stage.slabs.length;
  chainEl.textContent = "";
  chainPips = [];
  for (let i = 0; i < n; i++) {
    const pip = document.createElement("i");
    chainEl.appendChild(pip);
    chainPips.push(pip);
  }
  chainState = "";
  syncChain();
}

function buildCampaignRoad() {
  campaignCount.textContent = `${String(Math.min(stageIndex, STORY_CHAPTERS)).padStart(2, "0")} / ${String(STORY_CHAPTERS).padStart(2, "0")}`;
  campaignRoad.replaceChildren();
  for (let i = 0; i < STORY_CHAPTERS; i++) {
    const piece = document.createElement("i");
    if (i < stageIndex - 1 || campaignComplete) piece.classList.add("built");
    if (i === Math.min(stageIndex - 1, STORY_CHAPTERS - 1) && !campaignComplete) piece.classList.add("current");
    campaignRoad.appendChild(piece);
  }
  const overlayRoad = document.getElementById("roadPieces");
  const overlayCount = document.getElementById("roadCount");
  if (overlayCount) overlayCount.textContent = campaignCount.textContent;
  if (overlayRoad) {
    overlayRoad.replaceChildren(...Array.from(campaignRoad.children, (part) => {
      const copy = document.createElement("i");
      if (part.classList.contains("built")) copy.classList.add("built");
      if (part.classList.contains("current")) copy.classList.add("next");
      return copy;
    }));
  }
}

function syncChain() {
  let state = "";
  for (let i = 0; i < chainPips.length; i++) {
    const on = world.isCovered(i) ? "1" : "0";
    state += on;
    const pip = chainPips[i];
    if (pip.dataset.on !== on) {
      pip.dataset.on = on;
      pip.className = on === "1" ? "on" : "";
      if (on === "1" && chainState) {
        pip.classList.add("just");
        clearTimeout(pip._t);
        pip._t = setTimeout(() => pip.classList.remove("just"), 700);
      }
    }
  }
  chainState = state;
}

/** Fired once, the moment the goal is touched. */
function finishStage() {
  if (finishedStage === stageIndex) return;
  finishedStage = stageIndex;
  const res = recordClear(records, stageIndex, world.time, world.deaths);
  records = res.records;
  try {
    localStorage.setItem(KEY_RECORDS, JSON.stringify(records));
  } catch {
    /* private mode: the record just will not survive the tab */
  }
  recEl.textContent = `† ${res.record.fewest}   ${res.record.best}″`;
  if (stageIndex >= STORY_CHAPTERS && !campaignComplete) {
    campaignComplete = true;
    save(KEY_CAMPAIGN_COMPLETE, "1");
    started = false;
    campaignStory();
    hudEl.classList.add("title-mode");
    titleEl.classList.remove("hidden");
  }
  if (res.improvedTime && res.record.clears > 1) toast(`★ ${res.record.best}`);
}

function applyLanguage(l) {
  lang = l;
  applyLang(lang);
  save(KEY_LANG, lang.code);
  renderShop();
  renderSettings();
  if (world && !started) campaignStory();
}

function campaignStory() {
  const finalChapter = stageIndex >= STORY_CHAPTERS && campaignComplete;
  const story = finalChapter
    ? (lang.finale || lang.story || "He thought the well had no end. At the light, he heard the names of everyone he had left below. This climb was never only an escape. It was the way home.")
    : (lang.story || "He woke in a well with no memory of falling. Far above, a small light waited. Below him: silence. Those who came before had left a bridge of bones—and perhaps a way out.");
  storyText.textContent = story;
  roadCount.textContent = `${String(Math.min(stageIndex, STORY_CHAPTERS)).padStart(2, "0")} / ${String(STORY_CHAPTERS).padStart(2, "0")}`;
  buildCampaignRoad();
  roadPieces.replaceChildren();
  for (let i = 0; i < STORY_CHAPTERS; i++) {
    const piece = document.createElement("i");
    if (i < stageIndex - 1 || campaignComplete) piece.classList.add("built");
    if (i === Math.min(stageIndex - 1, STORY_CHAPTERS - 1) && !campaignComplete) piece.classList.add("next");
    roadPieces.appendChild(piece);
  }
  journeyBtn.hidden = campaignComplete;
  replayBtn.hidden = !campaignComplete;
  endlessBtn.hidden = !campaignComplete;
  if (heroArt) renderer.drawHero(heroArt);
}

function begin() {
  if (started) return;
  started = true;
  titleEl.classList.add("hidden");
  hudEl.classList.remove("title-mode");
}

journeyBtn.addEventListener("click", (e) => {
  e.stopPropagation();
  begin();
});

replayBtn.addEventListener("click", (e) => {
  e.stopPropagation();
  campaignComplete = false;
  endlessMode = false;
  save(KEY_CAMPAIGN_COMPLETE, "0");
  save(KEY_ENDLESS, "0");
  bootStage(1);
  campaignStory();
  begin();
});

endlessBtn.addEventListener("click", (e) => {
  e.stopPropagation();
  campaignComplete = true;
  endlessMode = true;
  save(KEY_ENDLESS, "1");
  bootStage(STORY_CHAPTERS + 1);
  begin();
});

function setPrivacyOptionsRequired(required) {
  privacyBtn.hidden = !required;
  privacyBtn.setAttribute("aria-hidden", required ? "false" : "true");
}

// Native UMP updates this after its consent-information request. On the web,
// there is no native privacy form and the entry point stays hidden.
window.__corpsesPrivacyOptionsRequired = setPrivacyOptionsRequired;

// A very fast consent callback could land before this module defined the hook
// above; polling the native flag for the first few seconds closes that race.
function pollPrivacyFlag() {
  if (!window.AndroidAds || typeof window.AndroidAds.isPrivacyOptionsRequired !== "function") return;
  setPrivacyOptionsRequired(window.AndroidAds.isPrivacyOptionsRequired());
}
pollPrivacyFlag();
let privacyPolls = 0;
const privacyTimer = setInterval(() => {
  pollPrivacyFlag();
  if (++privacyPolls >= 12) clearInterval(privacyTimer);
}, 500);

function toast(text) {
  toastEl.textContent = text;
  toastEl.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toastEl.classList.remove("show"), 1700);
}

// ------------------------------------------------------------------- pointer

/** 0 at the stone, 1 at the door. Drives how high a jump sounds. */
function progressToGoal() {
  if (!world) return 0;
  const door = world.stage.goal.y + world.stage.goal.h;
  const floor = world.stage.start.y;
  const span = floor - door;
  if (span <= 0) return 0;
  // y grows downward, so the height climbed is floor - player.y
  return clamp((floor - world.player.y) / span, 0, 1);
}

const TAP_PX = 10;

/**
 * The thumb no longer travels across the screen. Wherever it lands becomes
 * the centre of a floating joystick, and its throw is capped at JOY_R — the
 * direction and the power live inside that circle instead of under the
 * finger, so the hand never covers the climb.
 */
const JOY_R = 54;
const JOY_WALK = JOY_R * 0.6;

function powerFor(dist) {
  return clamp(dist / PHYS.DRAG_FULL, PHYS.MIN_POWER, PHYS.MAX_POWER);
}

/** Knob offset from the joystick centre, capped at the throw radius. */
function joyVector() {
  if (!drag) return null;
  const kx = drag.x - drag.sx;
  const ky = drag.y - drag.sy;
  const raw = Math.hypot(kx, ky);
  if (raw <= JOY_R || raw < 1e-4) return { kx, ky, len: raw };
  return { kx: (kx / raw) * JOY_R, ky: (ky / raw) * JOY_R, len: JOY_R };
}

/** Full-drag distance the knob deflection stands for — keeps the old feel. */
function joyPower(len) {
  return powerFor(len * (PHYS.DRAG_FULL / JOY_R));
}

function showJoy(x, y) {
  joyEl.style.transform = `translate3d(${x}px, ${y}px, 0)`;
  joyKnobEl.style.transform = "translate3d(0px, 0px, 0)";
  joyEl.classList.add("on");
}

function hideJoy() {
  joyEl.classList.remove("on");
}

function pointerDown(e) {
  unlockAudio(); // the first gesture is the only moment audio may start
  if (!started) {
    begin();
    return;
  }
  if (drag || !world.ready) return; // one finger only
  const x = e.clientX;
  const y = e.clientY;
  drag = { id: e.pointerId, sx: x, sy: y, x, y };
  showJoy(x, y);
  try {
    canvas.setPointerCapture(e.pointerId);
  } catch {
    /* older browsers */
  }
  aim = world.preview(0, -1, 0.92);
  e.preventDefault();
}

function pointerMove(e) {
  if (!drag || e.pointerId !== drag.id) return;
  drag.x = e.clientX;
  drag.y = e.clientY;
  const v = joyVector();
  joyKnobEl.style.transform = `translate3d(${v.kx}px, ${v.ky}px, 0)`;
  if (v.len < TAP_PX) {
    aim = world.preview(0, -1, 0.92);
  } else {
    aim = world.preview(v.kx, v.ky, joyPower(v.len));
  }
  e.preventDefault();
}

function pointerUp(e) {
  if (!drag || e.pointerId !== drag.id) return;
  const v = joyVector() || { kx: 0, ky: 0, len: 0 };
  drag = null;
  aim = null;
  hideJoy();
  world.setWalk(0);
  const power = joyPower(v.len);
  const lift = progressToGoal();
  const launched =
    v.len < TAP_PX ? world.launch(0, -1, 0.92) : world.launch(v.kx, v.ky, power);
  if (launched) sfx.jump(power, lift);
  e.preventDefault();
}

function pointerCancel() {
  drag = null;
  aim = null;
  hideJoy();
  world.setWalk(0);
}

/**
 * The transparent glyph under the thumb: the same straight-up leap a tap
 * used to give, fired the moment the glass is touched — and, because it is
 * its own element, usable with a second finger while the joystick steers.
 */
function jumpStraight() {
  if (!started || !world || !world.ready) return false;
  const launched = world.launch(0, -1, 0.92);
  if (launched) sfx.jump(PHYS.MIN_POWER, progressToGoal());
  return launched;
}

jumpBtn.addEventListener("pointerdown", (e) => {
  e.stopPropagation();
  e.preventDefault();
  unlockAudio();
  jumpStraight();
});

canvas.addEventListener("pointerdown", pointerDown);
canvas.addEventListener("pointermove", pointerMove);
canvas.addEventListener("pointerup", pointerUp);
canvas.addEventListener("pointercancel", pointerCancel);
canvas.addEventListener("contextmenu", (e) => e.preventDefault());

// ----------------------------------------------------------------------- ads

function persistStore() {
  save(KEY_STORE, JSON.stringify(shop));
}

function cosmeticLabel(id) {
  const fallback = { ash: "ASH VEIL", ember: "EMBER", violet: "VEIL OF DUSK", glacier: "GLACIER" };
  return lang[`cosmetic_${id}`] || fallback[id] || id;
}

/**
 * The ad that completes the price is the only caller: the look is already in
 * `shop.owned` by then, so this equips it and closes the deal.
 */
function unlockAndEquipCosmetic(id) {
  const result = equipCosmetic(shop, id);
  if (!result.ok) return result;
  shop = result.store;
  persistStore();
  renderShop();
  return result;
}

function renderShop() {
  // The renderer resolves the id to a colour itself; handing it a hex here
  // silently painted the base cloak whatever the player had equipped.
  renderer.heroCosmetic = shop.equipped;
  shopItems.replaceChildren();
  for (const item of COSMETICS) {
    const row = document.createElement("div");
    row.className = "shop-item";
    const swatch = document.createElement("i");
    swatch.className = "shop-swatch";
    swatch.style.setProperty("--swatch", item.color);
    const details = document.createElement("div");
    details.className = "shop-item-details";
    const name = document.createElement("strong");
    name.textContent = cosmeticLabel(item.id);
    details.append(name);
    const action = document.createElement("button");
    action.type = "button";
    action.className = "shop-item-action";
    const owned = shop.owned.includes(item.id);
    // A locked look costs two videos, so the button always says how far along
    // the player is instead of pretending one tap is enough.
    const progress = `${adsWatched(shop, item.id)}/${ADS_PER_LOOK}`;
    action.textContent = adBusy && !owned
      ? (lang.loading || "Loading…")
      : owned
        ? (shop.equipped === item.id ? (lang.equipped || "EQUIPPED") : (lang.equip || "EQUIP"))
        : `${lang.watchItem || "▶ WATCH AD"} · ${progress}`;
    action.disabled = adBusy || (owned && shop.equipped === item.id);
    action.addEventListener("click", () => {
      if (owned) {
        const res = equipCosmetic(shop, item.id);
        if (!res.ok) return;
        shop = res.store;
        persistStore();
        renderShop();
        return;
      }
      onAd(item.id);
    });
    row.append(swatch, details, action);
    shopItems.appendChild(row);
  }
  shopHint.textContent = lang.shopHint || "Two ads unlock each cloak color.";
}

async function onAd(id) {
  if (adBusy || !isConfigured() || shop.owned.includes(id)) return;
  adBusy = true;
  renderShop();
  try {
    const earned = await showRewarded(() => {});
    if (!earned) return;
    const step = watchCosmeticAd(shop, id);
    if (!step.ok) return;
    shop = step.store;
    persistStore();
    if (step.reason !== "unlocked") {
      // first video paid: keep the progress and say what is still owed
      toast(`${lang.adProgress || "ONE MORE AD TO UNLOCK THIS LOOK"} · ${step.watched}/${ADS_PER_LOOK}`);
      return;
    }
    const result = unlockAndEquipCosmetic(id);
    if (!result.ok) return;
    toast(lang.unlocked || "LOOK UNLOCKED");
  } catch {
    /* ad failures leave ownership and gameplay untouched */
  } finally {
    adBusy = false;
    renderShop();
  }
}

/**
 * One rewarded ad closes one spiked shelf: the closest one above the player.
 * The reward is asked for first; nothing changes if it never comes.
 */
async function onSealAd() {
  if (adBusy || !isConfigured() || !started || !world) return;
  const origin = world;
  const target = origin.sealTarget();
  if (!target) return;
  adBusy = true;
  sealBtn.classList.add("busy");
  try {
    const earned = await showRewarded(() => {});
    if (!earned) return;
    // The world can be replaced while the ad is on screen (the stage cleared),
    // and a corpse can cover the shelf. A paid seal must never land somewhere
    // else: the same shelf id exists in every stage.
    if (world !== origin) return;
    if (!origin.seal(target.id)) return;
    toast(lang.sealed || "SPIKES SEALED");
  } catch {
    /* a failed ad leaves the spikes exactly where they were */
  } finally {
    adBusy = false;
    sealBtn.classList.remove("busy");
  }
}

function openShop() {
  renderShop();
  shopPanel.hidden = false;
  shopBtn.setAttribute("aria-expanded", "true");
}

function closeShop() {
  shopPanel.hidden = true;
  shopBtn.setAttribute("aria-expanded", "false");
}

document.addEventListener("keydown", (e) => {
  if (e.key !== "Escape") return;
  if (!settingsPanel.hidden) closeSettings();
  if (!shopPanel.hidden) closeShop();
});

shopBtn.addEventListener("click", (e) => {
  e.stopPropagation();
  openShop();
});
sealBtn.addEventListener("click", (e) => {
  e.stopPropagation();
  e.preventDefault();
  unlockAudio();
  onSealAd();
});
shopClose.addEventListener("click", closeShop);
shopPanel.addEventListener("click", (e) => {
  if (e.target === shopPanel) closeShop();
});

// ------------------------------------------------------------------ settings

/**
 * The published policy. It is a web page, so Android must open it in the real
 * browser: the shell refuses to navigate itself off the game's origin.
 */
const PRIVACY_URL = "https://privacy-policy-md-corpses-1.vercel.app/";

function openExternal(url) {
  const shell = typeof window !== "undefined" ? window.AndroidShell : null;
  if (shell && typeof shell.openExternal === "function") {
    try {
      shell.openExternal(url);
      return;
    } catch {
      /* fall through to a tab */
    }
  }
  if (typeof window !== "undefined" && typeof window.open === "function") {
    window.open(url, "_blank", "noopener");
  }
}

/** One place paints the audio state, so the two switches can never disagree. */
function syncSoundUi() {
  const muted = isMuted();
  const amb = isAmbience();
  const falling = isRain();
  soundToggle.textContent = muted ? (lang.soundOff || "OFF") : (lang.soundOn || "ON");
  soundToggle.setAttribute("aria-pressed", muted ? "false" : "true");
  soundToggle.classList.toggle("on", !muted);
  rainToggle.textContent = falling ? (lang.soundOn || "ON") : (lang.soundOff || "OFF");
  rainToggle.setAttribute("aria-pressed", falling ? "true" : "false");
  rainToggle.classList.toggle("on", falling);
  ambToggle.textContent = amb ? (lang.soundOn || "ON") : (lang.soundOff || "OFF");
  ambToggle.setAttribute("aria-pressed", amb ? "true" : "false");
  ambToggle.classList.toggle("on", amb);
}

function renderSettings() {
  settingsTitle.textContent = lang.settings || "SETTINGS";
  settingsKicker.textContent = lang.settingsKicker || "SOUND · LANGUAGE · PRIVACY";
  soundLabel.textContent = lang.sound || "SOUND";
  languageLabel.textContent = lang.language || "LANGUAGE";
  privacyLabel.textContent = lang.privacy || "PRIVACY";
  soundName.textContent = lang.sound || "SOUND";
  rainName.textContent = lang.rain || "RAIN";
  ambName.textContent = lang.ambience || "CAVE AMBIENCE";
  privacyLink.textContent = lang.privacyPolicy || "PRIVACY POLICY";
  privacyBtn.textContent = lang.privacyOptions || "PRIVACY OPTIONS";
  settingsBtn.setAttribute("aria-label", lang.settings || "settings");
  syncSoundUi();
  langList.replaceChildren(...LANGS.map((option) => {
    const chip = document.createElement("button");
    chip.type = "button";
    chip.className = "lang-chip";
    chip.lang = option.code;
    chip.textContent = langName(option.code);
    chip.setAttribute("aria-pressed", option.code === lang.code ? "true" : "false");
    if (option.code === lang.code) chip.classList.add("active");
    chip.addEventListener("click", (e) => {
      e.stopPropagation();
      applyLanguage(langByCode(option.code));
    });
    return chip;
  }));
}

function openSettings() {
  renderSettings();
  settingsPanel.hidden = false;
  settingsBtn.setAttribute("aria-expanded", "true");
}

function closeSettings() {
  settingsPanel.hidden = true;
  settingsBtn.setAttribute("aria-expanded", "false");
}

settingsBtn.addEventListener("click", (e) => {
  e.stopPropagation();
  unlockAudio();
  openSettings();
});
settingsClose.addEventListener("click", closeSettings);
settingsPanel.addEventListener("click", (e) => {
  if (e.target === settingsPanel) closeSettings();
});

soundToggle.addEventListener("click", (e) => {
  e.stopPropagation();
  unlockAudio();
  toggleMute();
  syncSoundUi();
});

/** Rain has its own switch: it can fall while the cave stays silent, or the reverse. */
rainToggle.addEventListener("click", (e) => {
  e.stopPropagation();
  unlockAudio();
  toggleRain();
  syncSoundUi();
});

/** The cave is a setting like any other: ON unless the player says otherwise. */
ambToggle.addEventListener("click", (e) => {
  e.stopPropagation();
  unlockAudio();
  toggleAmbience();
  syncSoundUi();
});

privacyLink.addEventListener("click", (e) => {
  e.preventDefault();
  e.stopPropagation();
  openExternal(PRIVACY_URL);
});

privacyBtn.addEventListener("click", (e) => {
  e.stopPropagation();
  if (window.AndroidAds && typeof window.AndroidAds.showPrivacyOptions === "function") {
    window.AndroidAds.showPrivacyOptions();
  }
});

// ---------------------------------------------------------------------- loop

function frame(now) {
  requestAnimationFrame(frame);
  const dt = Math.min(0.05, Math.max(0, (now - last) / 1000));
  last = now;

  if (started) {
    if (drag && world.ready) {
      const v = joyVector();
      // a knob pushed sideways shuffles along the body; upward stays pure aim
      const sideways =
        Math.abs(v.kx) > JOY_WALK * 0.35 && Math.abs(v.kx) > Math.abs(v.ky) * 1.35;
      world.setWalk(sideways ? clamp(v.kx / JOY_WALK, -1, 1) : 0);
    } else {
      world.setWalk(0);
    }
    world.update(dt);
    const events = world.drainEvents();
    renderer.addEvents(events);
    for (const ev of events) {
      if (ev.type === "death") sfx.death();
      else if (ev.type === "land") sfx.land();
      else if (ev.type === "gone" || ev.type === "sink") sfx.dissolve(false);
      else if (ev.type === "shed") sfx.dissolve(true);
      else if (ev.type === "bridge") sfx.bridge();
      else if (ev.type === "seal") sfx.pin();
      else if (ev.type === "clear") sfx.clear();
    }
    if (events.some((ev) => ev.type === "respawn")) {
      drag = null;
      aim = null;
      hideJoy();
    }
    if (world.status === "clear") finishStage();
    if (world.status === "clear" && world.clearT > 0.85 && (stageIndex < STORY_CHAPTERS || endlessMode)) {
      bootStage(stageIndex + 1);
      if (!endlessMode) campaignStory();
    }
    syncChain();
  } else {
    world.drainEvents();
  }

  if (drag && world.ready) {
    const v = joyVector();
    if (v.len < TAP_PX) aim = world.preview(0, -1, 0.92);
    else aim = world.preview(v.kx, v.ky, joyPower(v.len));
  } else if (!drag) {
    aim = null;
  }

  renderer.draw(world, dt, { aim });
  // Nothing above the player to close → the seal glyph fades out of reach.
  sealBtn.classList.toggle("off", !started || !world || !world.sealTarget());
  if (!started && !titleEl.classList.contains("hidden")) renderer.drawHero(heroArt);
}

// --------------------------------------------------------------------- setup

applyLanguage(lang);

stageNumEl.textContent = "1";
const params = new URLSearchParams(location.search);
const startAt = Number(params.get("stage")) || Number(read(KEY_STAGE)) || 1;
bootStage(startAt);
if (params.has("stage")) {
  endlessMode = startAt > STORY_CHAPTERS;
  campaignComplete = endlessMode;
  begin();
} else {
  campaignComplete = read(KEY_CAMPAIGN_COMPLETE) === "1" || startAt > STORY_CHAPTERS;
  endlessMode = read(KEY_ENDLESS) === "1" && campaignComplete;
  if (endlessMode) {
    begin();
  } else {
    campaignStory();
    titleEl.classList.remove("hidden");
    hudEl.classList.add("title-mode");
  }
}
unlockAudio(); // ambience begins on opening; gesture fallback remains in pointerDown
syncSoundUi(); // reflect the stored audio state in the settings panel

window.addEventListener("resize", () => renderer.resize());
window.addEventListener("orientationchange", () => setTimeout(() => renderer.resize(), 120));
document.addEventListener("visibilitychange", () => {
  last = performance.now();
});

// Small hook for debugging / automated checks. Harmless in production.
window.__corpses = {
  get world() {
    return world;
  },
  get renderer() {
    return renderer;
  },
  bootStage,
  begin,
  applyLanguage,
  audioState,
  progressToGoal,
  get chain() {
    return chainPips.map((p) => p.classList.contains("on"));
  },
  get records() {
    return records;
  },
  get store() {
    return shop;
  },
  refreshShop: renderShop,
  refreshSettings: renderSettings,
  openSettings,
  closeSettings,
  get muted() {
    return isMuted();
  },
  get ambience() {
    return isAmbience();
  },
  get rain() {
    return isRain();
  },
  get started() {
    return started;
  },
};

requestAnimationFrame(frame);
