/**
 * Every word the player reads lives here.
 * The game itself is almost wordless: numerals, glyphs and gestures.
 * Existing HUD strings plus short campaign text, title, tagline and shop labels.
 */
export const LANGS = [
  { code: "ar", dir: "rtl", title: "الجثث", tag: "اسحب. مُت. انهض.", pin: "شاهد إعلاناً لفتح مظهر", pinned: "تم فتح المظهر", adCoins: "شاهد إعلاناً لفتح مظهر", shop: "المتجر", shopTitle: "خزانة البئر", shopKicker: "اختر لون عباءتك", shopHint: "شاهد إعلانين لفتح كل لون جديد لعباءتك.", watchItem: "▶ شاهد إعلاناً", adProgress: "شاهد إعلاناً آخر لفتح هذا المظهر", unlocked: "تم فتح المظهر", close: "إغلاق", equip: "ارتدِ", equipped: "مُجهّز", loading: "جارٍ التحميل…", cosmetic_ash: "رماد", cosmetic_ember: "جمر", cosmetic_violet: "شفق بنفسجي", cosmetic_glacier: "جليد", story: "استيقظ في بئرٍ لا يتذكّر كيف سقط فيها. في الأعلى ضوءٌ صغير، وتحت قدميه صمتٌ ينتظر. كل من سبقه ترك جسراً من عظامه… وربما ترك له طريقاً إلى الخروج.", finale: "ظنّ أن البئر لا نهاية لها. لكنه حين بلغ الضوء، سمع أسماء من تركهم خلفه. هذا الطريق لم يكن صعوداً فقط؛ كان عودةً إلى البيت.", begin: "ابدأ الصعود", replay: "أعد الرحلة", endless: "واصل إلى ما لا نهاية", sealed: "أُغلق الشوك", settings: "الإعدادات", settingsKicker: "الصوت · اللغة · الخصوصية", sound: "الصوت", soundOn: "مُشغَّل", soundOff: "مُغلق", rain: "صوت المطر", ambience: "صدى البئر", language: "اللغة", privacy: "الخصوصية", privacyPolicy: "سياسة الخصوصية", privacyOptions: "خيارات الخصوصية" },
  { code: "en", dir: "ltr", title: "CORPSES", tag: "DRAG. DIE. RISE.", pin: "WATCH AN AD TO UNLOCK A LOOK", pinned: "LOOK UNLOCKED", adCoins: "WATCH AN AD TO UNLOCK A LOOK", shop: "shop", shopTitle: "THE RELIQUARY", shopKicker: "CHOOSE YOUR CLOAK", shopHint: "Two ads unlock each cloak color.", watchItem: "▶ WATCH AD", adProgress: "ONE MORE AD TO UNLOCK THIS LOOK", unlocked: "LOOK UNLOCKED", close: "close", equip: "EQUIP", equipped: "EQUIPPED", loading: "Loading…", cosmetic_ash: "ASH VEIL", cosmetic_ember: "EMBER", cosmetic_violet: "VEIL OF DUSK", cosmetic_glacier: "GLACIER", story: "He woke in a well with no memory of falling. Far above, a small light waited. Below him: silence. Those who came before had left a bridge of bones—and perhaps a way out.", finale: "He thought the well had no end. At the light, he heard the names of everyone he had left below. This climb was never only an escape. It was the way home.", begin: "BEGIN THE CLIMB", replay: "REPLAY THE JOURNEY", endless: "KEEP CLIMBING", sealed: "SPIKES SEALED", settings: "SETTINGS", settingsKicker: "SOUND · LANGUAGE · PRIVACY", sound: "SOUND", soundOn: "ON", soundOff: "OFF", rain: "RAIN", ambience: "CAVE AMBIENCE", language: "LANGUAGE", privacy: "PRIVACY", privacyPolicy: "PRIVACY POLICY", privacyOptions: "PRIVACY OPTIONS" },
  { code: "fr", dir: "ltr", title: "CADAVRES", tag: "GLISSE. MEURS. MONTE.",  pin: "FIXER",      pinned: "FIXÉE" },
  { code: "es", dir: "ltr", title: "CADÁVERES", tag: "ARRASTRA. MUERE. SUBE.", pin: "FIJAR",     pinned: "FIJADA" },
  { code: "de", dir: "ltr", title: "LEICHEN", tag: "ZIEH. STIRB. STEIG.",     pin: "FIXIEREN",   pinned: "FIXIERT" },
  { code: "it", dir: "ltr", title: "CADAVERI", tag: "TRASCINA. MUORI. SALI.", pin: "FISSA",      pinned: "FISSA" },
  { code: "pt", dir: "ltr", title: "CADÁVERES", tag: "ARRASTA. MORRE. SOBE.", pin: "FIXAR",      pinned: "FIXA" },
  { code: "ru", dir: "ltr", title: "ТРУПЫ",   tag: "ТЯНИ. УМРИ. ВСТАНЬ.",     pin: "ЗАКРЕПИТЬ",  pinned: "ЗАКРЕПЛЕНО" },
  { code: "tr", dir: "ltr", title: "CESETLER", tag: "SÜRÜKLE. ÖL. YÜKSEL.",   pin: "SABİTLE",    pinned: "SABİT" },
  { code: "fa", dir: "rtl", title: "جنازه‌ها", tag: "بکش. بمیر. برخیز.",       pin: "تثبیت",      pinned: "تثبیت شد" },
  { code: "hi", dir: "ltr", title: "शव",      tag: "खींचो। मरो। उठो।",        pin: "टिकाओ",      pinned: "टिका" },
  { code: "ja", dir: "ltr", title: "死体",     tag: "引く。死ぬ。登る。",        pin: "留める",      pinned: "留めた" },
  { code: "ko", dir: "ltr", title: "시체",     tag: "끌어라. 죽어라. 올라라.",   pin: "고정",        pinned: "고정됨" },
  { code: "zh", dir: "ltr", title: "尸骸",     tag: "拖。死。升。",             pin: "固定",        pinned: "已固定" },
  { code: "he", dir: "rtl", title: "גופות",   tag: "גרור. מות. עלה.",         pin: "קבע",        pinned: "מקובע" },
  { code: "pl", dir: "ltr", title: "TRUPY",   tag: "PRZECIĄGNIJ. GIŃ. WSTAŃ.", pin: "PRZYPNIJ",   pinned: "PRZYPIĘTA" },
  { code: "uk", dir: "ltr", title: "ТРУПИ",   tag: "ТЯГНИ. ПОМРИ. ЗІЙДИ.",    pin: "ЗАКРІПИ",    pinned: "ЗАКРІПЛЕНО" },
  { code: "nl", dir: "ltr", title: "LICHAMEN", tag: "SLEEP. STERF. STIJG.",    pin: "VAST",       pinned: "VASTGEZET" },
  { code: "id", dir: "ltr", title: "JASAD",   tag: "TARIK. MATI. NAIK.",      pin: "SEMATKAN",   pinned: "TERSEMAT" },
  { code: "vi", dir: "ltr", title: "XÁC",     tag: "KÉO. CHẾT. LÊN.",         pin: "GHIM",       pinned: "ĐÃ GHIM" },
  { code: "th", dir: "ltr", title: "ศพ",      tag: "ลาก. ตาย. ขึ้น.",           pin: "ปักหมุด",     pinned: "ปักแล้ว" },
];

const TINY = {
  ar: "AR", en: "EN", fr: "FR", es: "ES", de: "DE", it: "IT", pt: "PT", ru: "RU",
  tr: "TR", fa: "FA", hi: "HI", ja: "JA", ko: "KO", zh: "ZH", he: "HE", pl: "PL",
  uk: "UK", nl: "NL", id: "ID", vi: "VI", th: "TH",
};

/**
 * Every language named in its own script: a player who reads only Thai must
 * not have to find Thailand in an English list.
 */
export const LANG_NAMES = {
  ar: "العربية", en: "English", fr: "Français", es: "Español", de: "Deutsch",
  it: "Italiano", pt: "Português", ru: "Русский", tr: "Türkçe", fa: "فارسی",
  hi: "हिन्दी", ja: "日本語", ko: "한국어", zh: "中文", he: "עברית", pl: "Polski",
  uk: "Українська", nl: "Nederlands", id: "Indonesia", vi: "Tiếng Việt", th: "ไทย",
};

export function langName(code) {
  return LANG_NAMES[code] || String(code || "").toUpperCase();
}

export function langByCode(code) {
  return LANGS.find((l) => l.code === code) || LANGS[0];
}

/**
 * The first launch speaks English, matching the title already painted in
 * index.html; a saved choice always wins. All 21 languages stay one tap away
 * on the language button, so a player who reads Arabic is never stuck.
 */
export function pickLang(saved) {
  if (saved && LANGS.some((l) => l.code === saved)) return langByCode(saved);
  return langByCode("en");
}

export function nextLang(lang) {
  const i = LANGS.findIndex((l) => l.code === lang.code);
  return LANGS[(i + 1) % LANGS.length];
}

export function tinyCode(lang) {
  return TINY[lang.code] || lang.code.toUpperCase();
}

export function applyLang(lang, root = document.documentElement) {
  root.lang = lang.code;
  root.dir = lang.dir;
  const title = document.getElementById("tTitle");
  const tag = document.getElementById("tTag");
  if (title)    title.textContent = lang.title;
  if (tag) tag.textContent = lang.tag;
  const storyText = document.getElementById("storyText");
  if (storyText) storyText.textContent = lang.story || "He woke in a well with no memory of falling. Far above, a small light waited. Below him: silence. Those who came before had left a bridge of bones—and perhaps a way out.";
  const shopBtn = document.getElementById("shopBtn");
  const shopTitle = document.getElementById("shopTitle");
  const shopHint = document.getElementById("shopHint");
  const shopKicker = document.querySelector(".shop-kicker");
  const shopClose = document.getElementById("shopClose");
  if (shopBtn) shopBtn.setAttribute("aria-label", lang.shop || "shop");
  if (shopTitle) shopTitle.textContent = lang.shopTitle || "THE RELIQUARY";
  if (shopHint) shopHint.textContent = lang.shopHint || "Two ads unlock each cloak color.";
  if (shopKicker) shopKicker.textContent = lang.shopKicker || "CHOOSE YOUR CLOAK";
  if (shopClose) shopClose.setAttribute("aria-label", lang.close || "close");
  const shopItems = document.getElementById("shopItems");
  if (shopItems && window.__corpses?.refreshShop) window.__corpses.refreshShop();
  const journeyBtn = document.getElementById("journeyBtn");
  const replayBtn = document.getElementById("replayBtn");
  const endlessBtn = document.getElementById("endlessBtn");
  if (journeyBtn) journeyBtn.textContent = lang.begin || "BEGIN THE CLIMB";
  if (replayBtn) replayBtn.textContent = lang.replay || "REPLAY THE JOURNEY";
  if (endlessBtn) endlessBtn.textContent = lang.endless || "KEEP CLIMBING";
  document.body.classList.toggle("spaced", lang.dir === "ltr");
}
