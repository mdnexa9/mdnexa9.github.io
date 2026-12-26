#!/usr/bin/env python3
"""The page that stays behind when a game leaves the arcade.

Old links and search results still arrive at a retired game's address. This
page says plainly that the game is gone, gives the reason, and offers the
closest games that are still on the shelf, so the visit is not wasted.

It replaces the old zero-second meta-refresh stub, which sent every visitor
straight to /play/ before they could read anything.

Regenerate the pages of the games retired so far:

    python3 tools/retired_page.py voxelcraft almost-there

The retire scripts (retire_hosted.py, hosted_cull.py) call write() for each
game they remove, so a new retirement gets the same page.
"""
import html
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAY = ROOT / "play"
AR = ROOT / "ar" / "play"

# slug -> (English name, Arabic name) for games whose address is already retired.
NAMES = {
    "voxelcraft": ("Voxelcraft", "Voxelcraft"),
    "almost-there": ("Almost There", "Almost There"),
    "slay-the-web": ("Slay the Web", "Slay the Web"),
    "dino-run": ("Dino Run", "Dino Run"),
}

# Old games retired before the suggestion page existed: their original title and
# the arcade category they belonged to. The page picks similar live games of
# that category (see picks_for).
TITLES = {
    "air-war": "Aircraft War", "asteroid-field": "Asteroid Field", "astray": "Astray",
    "bitburner": "Bitburner", "block-out": "Block Out", "blockrain": "Blockrain",
    "brick-storm": "Brick Storm", "brickfall": "Brickfall", "bubble-shooter": "Bubble Pop",
    "city-builder": "City Builder", "clumsy-bird": "Clumsy Bird", "complicit": "Complicit",
    "crate-climber": "Crate Climber", "cube-range": "Cube Range", "dead-again": "Dead Again",
    "delta-strike": "Delta Strike", "doodle-jump": "Doodle Jump", "doom-clone": "Hell Corridor",
    "draughts": "Draughts", "elematter": "Elematter", "gauntlet": "Gauntlet",
    "gem-shift": "Gem Shift", "highway-404": "Highway 404", "invaders": "Alien Waves",
    "kaboom": "Kaboom", "littlecity": "Little City", "lumen-isles": "Lumen Isles",
    "luminous-lake": "Luminous Lake", "openttd": "OpenTTD", "orb-island": "Orb Island",
    "outrun-racer": "Outrun Racer", "pacman": "Pac-Man", "paddle-duel": "Paddle Duel",
    "particle-lab": "Particle Lab", "q1k3": "Q1K3", "radius-raid": "Radius Raid",
    "rainline": "Rainline", "six-and-seven": "Six and Seven", "snakes": "Snakes",
    "sokoban": "Sokoban", "space-huggers": "Space Huggers", "star-battle": "Star Battle",
    "stolen-sword": "Stolen Sword", "submersible": "Submersible Warship 2063",
    "sunset-drive": "Sunset Drive", "tap-tap-tap": "Tap Tap Tap", "tiny-world": "TinyWorld",
    "tower-ascent": "Tower Ascent", "tower-climb": "Tower Climb",
    "tower-defense": "Tower Defense", "tower-game": "Tower Game",
    "tropical-island": "Tropical Island", "unciv": "Unciv", "underrun": "Underrun",
    "watchtower": "Watchtower", "wordpluck": "Word Pluck", "xx142-b2": "xx142-b2.exe",
    "beatline": "Beatline", "flappy": "Flappy", "gloam": "Gloam", "inklands": "Inklands",
    "rampart": "Rampart", "skifree": "SkiFree", "prism-reaper": "Prism Reaper",
}

CATS = {
    "air-war": "action", "asteroid-field": "shooter", "astray": "puzzle",
    "bitburner": "idle", "block-out": "puzzle", "blockrain": "puzzle",
    "brick-storm": "action", "brickfall": "puzzle", "bubble-shooter": "match3",
    "city-builder": "tycoon", "clumsy-bird": "action", "complicit": "shooter",
    "crate-climber": "platformer", "cube-range": "shooter", "dead-again": "shooter",
    "delta-strike": "shooter", "doodle-jump": "runner", "doom-clone": "shooter",
    "draughts": "strategy", "elematter": "strategy", "gauntlet": "rpg",
    "gem-shift": "match3", "highway-404": "racing", "invaders": "shooter",
    "kaboom": "puzzle", "littlecity": "strategy", "lumen-isles": "action",
    "luminous-lake": "action", "openttd": "strategy", "orb-island": "action",
    "outrun-racer": "racing", "pacman": "action", "paddle-duel": "sports",
    "particle-lab": "puzzle", "q1k3": "shooter", "radius-raid": "shooter",
    "rainline": "racing", "six-and-seven": "shooter", "snakes": "action",
    "sokoban": "puzzle", "space-huggers": "platformer", "star-battle": "shooter",
    "stolen-sword": "platformer", "submersible": "shooter", "sunset-drive": "racing",
    "tap-tap-tap": "action", "tiny-world": "action", "tower-ascent": "platformer",
    "tower-climb": "platformer", "tower-defense": "strategy", "tower-game": "puzzle",
    "tropical-island": "action", "unciv": "strategy", "underrun": "shooter",
    "watchtower": "action", "wordpluck": "puzzle", "xx142-b2": "action",
    "beatline": "action", "flappy": "action", "gloam": "action", "inklands": "strategy",
    "rampart": "strategy", "skifree": "racing", "prism-reaper": "action",
    "slay-the-web": "rpg", "voxelcraft": "action", "almost-there": "horror", "dino-run": "runner",
}

# Category -> (English word, Arabic word) used in the search-result title and
# description of a retired page, so the snippet names the kind of game a
# visitor was looking for.
WORDS = {
    "action": ("action", "أكشن"), "shooter": ("shooter", "إطلاق نار"),
    "puzzle": ("puzzle", "ألغاز"), "idle": ("idle", "إنتاج تلقائي"),
    "match3": ("match-3", "مطابقة"), "tycoon": ("building", "بناء وإدارة"),
    "platformer": ("platformer", "قفز ومنصات"), "runner": ("runner", "جري"),
    "racing": ("racing", "سباق"), "rpg": ("RPG", "تقمص أدوار"),
    "strategy": ("strategy", "استراتيجية"), "sports": ("sports", "رياضة"),
    "horror": ("horror", "رعب"),
}

# Categories with fewer than three live games borrow from a close one, so every
# retired page still offers a row of three cards.
RELATED = {
    "match3": ["puzzle"], "tycoon": ["strategy", "idle"], "sports": ["action"],
    "cards": ["puzzle"], "horror": ["action"], "trivia": ["puzzle"],
    "runner": ["platformer"], "merge": ["puzzle"], "idle": ["tycoon"],
}

# slug -> (why the visitor came, [(slug, English line, Arabic line), ...]).
# The picks are hand-chosen so they really are close to the retired game.
PICKS = {
    "voxelcraft": (
        ("Looking for a voxel world to mine and build in? Try one of these free games instead:",
         "تبحث عن عالم مكعبات للتنقيب والبناء؟ جرّب إحدى هذه الألعاب المجانية بدلاً منها:"),
        [
            ("voxel-musou",
             "A 3D voxel world and a crowd battle, straight in the browser.",
             "عالم مكعبات ثلاثي الأبعاد ومعركة حشود داخل المتصفح."),
            ("sky-isles",
             "Explore nine floating 3D islands above the clouds.",
             "استكشف تسع جزر ثلاثية الأبعاد معلّقة فوق السحاب."),
            ("foundry",
             "Mine ore, smelt it and grow your factory while you are away.",
             "استخرج الخام واصهره وطوّر مصنعك حتى وأنت بعيد."),
        ],
    ),
    "almost-there": (
        ("Came for a short, atmospheric horror game? Try one of these free games instead:",
         "جئت من أجل لعبة رعب قصيرة بأجواء مميزة؟ جرّب إحدى هذه الألعاب المجانية بدلاً منها:"),
        [
            ("echo",
             "A 3D sonar horror game: see with sound in complete darkness.",
             "لعبة رعب ثلاثية الأبعاد بالسونار: أَبصِر بالصوت في الظلام الكامل."),
            ("night-ward",
             "First-person horror in a dark hospital ward: find four fuses and fix the lift.",
             "رعب بمنظور الشخص الأول في جناح مظلم: جد أربعة مصاهر وأصلح المصعد."),
            ("echo-survivors",
             "Neon arena survival in the ECHO world: dodge swarms and level up.",
             "نجاة في ساحة نيون بعالم ECHO: تفادَ الأسراب وارفع مستواك."),
        ],
    ),
    "slay-the-web": (
        ("Looking for a roguelike run to lose an evening to? Try one of these free games instead:",
         "تبحث عن لعبة روجلايك تسرق منك أمسية؟ جرّب إحدى هذه الألعاب المجانية بدلاً منها:"),
        [
            ("sunforge",
             "An action RPG: pick a class, clear a new dungeon each run and beat bosses.",
             "لعبة أدوار أكشن: اختر صنفك واملأ زنزانة جديدة كل محاولة واهزم الزعماء."),
            ("shattered-pixel-dungeon",
             "A classic roguelike dungeon crawler: every run is new and every death is a lesson.",
             "روجلايك كلاسيكي في الزنزانة: كل محاولة جديدة وكل موت درس."),
            ("loststorm",
             "A story-driven action RPG: click to move, fight through a storm-swept world and spend skill points.",
             "أكشن آر بي جي بقصة: انقر للتحرك وقاتل عبر عالم اجتاحته العاصفة ووزّع نقاط المهارات."),
        ],
    ),
    "dino-run": (
        ("Came to jump over cacti as a dinosaur? Try one of these free runner games instead:",
         "جئت لتقفز فوق الصبار بديناصور؟ جرّب إحدى ألعاب الجري المجانية هذه بدلاً منها:"),
        [
            ("neon-runner",
             "A one-tap rooftop runner: double jump, dodge spikes and drones and chase your distance record.",
             "جري على الأسطح بنقرة: اقفز قفزة مزدوجة وتفادَ الأشواك والدرونات وطارد رقمك القياسي."),
            ("flip-rush",
             "Flip gravity to run on the ceiling and the floor in a fast one-tap endless runner.",
             "اقلب الجاذبية واجرِ على السقف والأرض في لعبة جري سريعة بنقرة واحدة."),
            ("riftjump",
             "A one-button runner: hold to jump higher, tap again in the air and clear broken islands, spikes and drones.",
             "جري بزر واحد: اضغط مطولًا لتقفز أعلى ونقرة أخرى في الهواء لتجتاز الجزر المكسورة والأشواك والدرونات."),
        ],
    ),
}

DEFAULT_INTRO = (
    "These free games from the arcade are close in style — try one instead:",
    "هذه ألعاب مجانية من الأركيد قريبة منها — جرّب واحدة بدلاً منها:",
)

TEXT = {
    "en": {
        "lang": ' lang="en"',
        "kicker": "Retired game",
        "title": "{name} retired? Play free browser games like it | MD Nexa",
        "desc": "{name} has left MD Nexa Arcade. Play free browser games like it now: {names}. No download, no account.",
        "title_cat": "{name} retired? Play free {word} games in your browser | MD Nexa",
        "desc_cat": "{name} has left MD Nexa Arcade. Play free {word} games like it now: {names}. No download, no account.",
        "title_short": "{name} retired? Play free games like it | MD Nexa",
        "offline": "Good to know: every arcade game runs offline after the first visit. Open the game once while you are online, and it starts later with no connection.",
        "h1": "{name} is no longer part of MD Nexa Arcade",
        "p1": "{name} was a third-party (hosted) game. We removed it from the arcade, so this page no longer loads the game.",
        "all": "Browse all {total} free games",
        "home": "MD Nexa home",
        "canon": "https://mdnexa.online/play/",
        "play": "/play/",
        "home_url": "/",
        "prefix": "/play/",
    },
    "ar": {
        "lang": ' lang="ar" dir="rtl"',
        "kicker": "لعبة مُزالة",
        "title": "أُزيلت {name}؟ العب ألعابًا مجانية مشابهة في متصفحك | MD Nexa",
        "desc": "{name} لم تعد في أركيد MD Nexa. العب الآن ألعابًا مجانية مشابهة: {names}. بدون تحميل وبدون حساب.",
        "title_cat": "أُزيلت {name}؟ العب ألعاب {word} مجانية في متصفحك | MD Nexa",
        "desc_cat": "{name} لم تعد في أركيد MD Nexa. العب الآن ألعاب {word} مجانية مشابهة: {names}. بدون تحميل وبدون حساب.",
        "title_short": "أُزيلت {name}؟ العب ألعابًا مجانية مشابهة | MD Nexa",
        "offline": "معلومة مفيدة: كل ألعاب الأركيد تعمل بدون إنترنت بعد أول زيارة. افتح اللعبة مرة واحدة وأنت متصل، ثم شغّلها لاحقًا بلا اتصال.",
        "h1": "{name} لم تعد جزءًا من أركيد MD Nexa",
        "p1": "كانت {name} لعبة خارجية مستضافة. أزلناها من الأركيد، لذلك لم تعد هذه الصفحة تحمّل اللعبة.",
        "all": "تصفّح كل الألعاب المجانية ({total})",
        "home": "الرئيسية",
        "canon": "https://mdnexa.online/ar/play/",
        "play": "/ar/play/",
        "home_url": "/ar/",
        "prefix": "/ar/play/",
    },
}

CSS = """*{box-sizing:border-box}
body{margin:0;min-height:100vh;background:#05060f;color:#eef1f9;
font:16px/1.65 -apple-system,BlinkMacSystemFont,'Segoe UI',Tahoma,Arial,sans-serif;
background-image:radial-gradient(600px 320px at 50% -90px,rgba(78,213,255,.16),transparent 70%)}
main{max-width:820px;margin:0 auto;padding:30px 18px 56px}
a{color:#4ed5ff}
.kicker{margin:0 0 8px;font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:#8b93c7}
h1{margin:0 0 12px;font-size:clamp(24px,5vw,34px);line-height:1.22}
.lead{color:#c6cbe6;margin:0 0 6px;max-width:660px}
.tip{margin:14px 0 0;padding:11px 14px;border:1px solid rgba(78,213,255,.35);border-radius:12px;background:rgba(78,213,255,.08);color:#d7e6f2;font-size:15px;max-width:660px}
.ask{margin:24px 0 12px;font-weight:700}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.card{display:flex;flex-direction:column;border:1px solid rgba(255,255,255,.09);border-radius:14px;
overflow:hidden;background:#0b0e1e;text-decoration:none;color:inherit}
.card:hover,.card:focus-visible{border-color:rgba(78,213,255,.55)}
.card img{width:100%;aspect-ratio:1/1;object-fit:cover;display:block;background:#10142a}
.card .body{display:flex;flex-direction:column;gap:3px;padding:10px 12px 12px}
.card .t{font-weight:700;font-size:15px}
.card .n{font-size:13px;color:#aab1d4;line-height:1.45}
.cta{display:flex;flex-wrap:wrap;gap:10px;margin-top:24px}
.btn{display:inline-block;padding:11px 18px;border-radius:999px;font-weight:700;font-size:14px;
text-decoration:none;background:#4ed5ff;color:#04121a}
.btn.ghost{background:transparent;color:#eef1f9;border:1px solid rgba(255,255,255,.2)}
@media(max-width:560px){
.grid{grid-template-columns:1fr}
.card{flex-direction:row}
.card img{width:96px;height:96px;flex:0 0 96px;aspect-ratio:auto}
.card .body{padding:10px 12px}
}"""

# Retired runner games: visitors often search for the game "offline", so these
# pages say that the arcade works without a connection.
OFFLINE = {"dino-run", "doodle-jump"}

PAGE = """<!doctype html>
<html{lang}>
<head>
<meta charset="utf-8"><!-- Google tag (gtag.js) --><script async src="https://www.googletagmanager.com/gtm.js?id=GTM-T6RJDZLR"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());</script>
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="noindex,follow">
<link rel="canonical" href="{canon}">
<meta name="theme-color" content="#05060f">
<style>
{css}
</style>
<script src="/assets/track.js" defer></script>
</head>
<body>
<main>
<p class="kicker">{kicker}</p>
<h1>{h1}</h1>
<p class="lead">{p1}</p>
{offline}<p class="ask">{ask}</p>
<div class="grid">
{cards}
</div>
<div class="cta"><a class="btn" href="{play}">{all}</a><a class="btn ghost" href="{home_url}">{home}</a></div>
</main>
</body>
</html>
"""

CARD = ('<a class="card" href="{href}"><img src="/play/covers/{slug}.jpg" alt="" '
        'width="512" height="512"><span class="body">'
        '<span class="t">{title}</span><span class="n">{note}</span></span></a>')


def _rows():
    return json.loads((PLAY / "games.json").read_text(encoding="utf-8"))


def _ar_names():
    try:
        sys.path.insert(0, str(ROOT / "arcade_games"))
        from i18n_ar import GAMES
        return {k: v[0] for k, v in GAMES.items()}
    except Exception:  # noqa: BLE001 - Arabic names are a nice-to-have
        return {}


def picks_for(category, n=3):
    """The n best kept games of one category, our own games first."""
    out, seen = [], set()
    for cat in [category] + RELATED.get(category, []):
        rows = [g for g in _rows() if g.get("category") == cat]
        rows.sort(key=lambda g: (not g.get("own"), -(g.get("score") or 0)))
        for g in rows:
            if g["slug"] in seen:
                continue
            seen.add(g["slug"])
            out.append((g["slug"], "", ""))
            if len(out) >= n:
                return out
    return out


def _name(slug, lang):
    if slug in NAMES:
        return NAMES[slug][0 if lang == "en" else 1]
    title = TITLES.get(slug) or slug.replace("-", " ").title()
    return title if lang == "en" else title


def render(slug, lang, picks=None, intro=None, name=None, total=None):
    t = TEXT[lang]
    rows = {g["slug"]: g for g in _rows()}
    ar = _ar_names() if lang == "ar" else {}
    name = name or _name(slug, lang)
    if intro is None:
        intro = PICKS[slug][0] if slug in PICKS else DEFAULT_INTRO
    if picks is None:
        if slug in PICKS:
            picks = PICKS[slug][1]
        else:
            picks = picks_for(CATS[slug]) if slug in CATS else []
    cards = []
    names = []
    for item in picks:
        pick_slug, note_en, note_ar = item
        g = rows.get(pick_slug)
        if not g:
            continue
        title = (ar.get(pick_slug) or g["title"]) if lang == "ar" else g["title"]
        note = note_ar if lang == "ar" else note_en
        names.append(title)
        cards.append(CARD.format(
            href=t["prefix"] + pick_slug + "/", slug=html.escape(pick_slug),
            title=html.escape(title), note=html.escape(note)))
    intro_text = intro[1] if lang == "ar" else intro[0]
    total = total or len(rows)
    esc = html.escape
    words = WORDS.get(CATS.get(slug, ""))
    if words:
        title = t["title_cat"].format(name=name, word=words[0 if lang == "en" else 1])
        desc = t["desc_cat"].format(name=name, word=words[0 if lang == "en" else 1], names=", ".join(names))
    else:
        title = t["title"].format(name=name)
        desc = t["desc"].format(name=name, names=", ".join(names))
    if len(name) > 18:
        title = t["title_short"].format(name=name)
    return PAGE.format(
        lang=t["lang"], css=CSS,
        kicker=esc(t["kicker"]),
        title=esc(title),
        desc=esc(desc),
        canon=t["canon"],
        h1=esc(t["h1"].format(name=name)),
        p1=esc(t["p1"].format(name=name)),
        ask=esc(intro_text),
        offline=('<p class="tip">' + esc(t["offline"]) + '</p>\n') if slug in OFFLINE else '',
        cards="\n".join(cards),
        play=t["play"], home_url=t["home_url"],
        all=esc(t["all"].format(total=total)),
        home=esc(t["home"]),
    )


def write(slug, lang="en", **kw):
    """Write the retired page at the old address (and /play/ for English)."""
    text = render(slug, lang, **kw)
    if lang == "en":
        targets = (PLAY / slug / "index.html", PLAY / slug / "play" / "index.html")
    else:
        targets = (AR / slug / "index.html",)
    for p in targets:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    return targets


def main(slugs):
    for slug in slugs:
        write(slug, "en")
        write(slug, "ar")
        print("retired page:", slug)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("usage: retired_page.py <slug> [<slug> ...]")
    main(sys.argv[1:])
