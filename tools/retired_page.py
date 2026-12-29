#!/usr/bin/env python3
"""The page that stays behind when a game leaves the arcade.

Old links and search results still arrive at a retired game's address. This
page says plainly that the game is gone, gives the reason, and offers the
closest games that are still on the shelf, so the visit is not wasted.

It replaces the old zero-second meta-refresh stub, which sent every visitor
straight to /play/ before they could read anything.

Regenerate the pages of the games retired so far:

    python3 tools/retired_page.py voxelcraft almost-there

Regenerate every retired page in the arcade:

    python3 tools/retired_page.py --all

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
    "lumen-isles": (
        ("Came for a calm 3D world of floating islands? Play one of these free games now:",
         "جئت من أجل عالم ثلاثي الأبعاد هادئ من جزر عائمة؟ العب إحدى هذه الألعاب المجانية الآن:"),
        [
            ("sky-isles",
             "Explore nine floating 3D islands linked by rope bridges above the clouds.",
             "استكشف تسع جزر ثلاثية الأبعاد معلّقة فوق السحاب تربطها جسور حبال."),
            ("tiny-planet",
             "Run around a tiny 3D world that spins under your feet.",
             "اجرِ حول عالم ثلاثي الأبعاد صغير يدور تحت قدميك."),
            ("cayley",
             "Fly nine aircraft over a 3D landscape in a free flight simulator.",
             "طر بتسع طائرات فوق تضاريس ثلاثية الأبعاد في محاكي طيران مجاني."),
        ],
    ),
    "tiny-world": (
        ("Came to walk around a small 3D island? Play one of these free games now:",
         "جئت لتتجول في جزيرة ثلاثية الأبعاد صغيرة؟ العب إحدى هذه الألعاب المجانية الآن:"),
        [
            ("sky-isles",
             "Walk nine floating 3D islands above the clouds at your own pace.",
             "تجوّل بين تسع جزر ثلاثية الأبعاد معلّقة فوق السحاب بالوتيرة التي تريد."),
            ("tiny-planet",
             "A 3D endless runner on a tiny world that spins under your feet.",
             "لعبة جري لا نهائية ثلاثية الأبعاد على عالم صغير يدور تحت قدميك."),
            ("cayley",
             "Take off and cruise a 3D coast in a free flight simulator with nine aircraft.",
             "أقلع وحلّق فوق ساحل ثلاثي الأبعاد في محاكي طيران مجاني بتسع طائرات."),
        ],
    ),
    "littlecity": (
        ("Came to build and run a city? Play one of these free games now:",
         "جئت لتبني مدينة وتديرها؟ العب إحدى هذه الألعاب المجانية الآن:"),
        [
            ("micropolis",
             "The open-source city simulator: zone land, lay roads and set the tax rate.",
             "محاكي المدن مفتوح المصدر: خطّط الأرض ومدّ الطرق واضبط الضرائب."),
            ("kiosk",
             "A three-minute shop tycoon: serve the queue, then spend the tips on upgrades.",
             "إدارة متجر في ثلاث دقائق: اخدُم الطابور ثم أنفق البقشيش على التطوير."),
            ("node-nine",
             "A neon tower defence on a circuit board: four sentries against a never-ending swarm.",
             "دفاع أبراج نيون على لوحة إلكترونية: أربع نقاط مراقبة ضد سرب لا يتوقف."),
        ],
    ),
    "sunset-drive": (
        ("Came for a fast road race at sunset? Play one of these free racing games now:",
         "جئت من أجل سباق طريق سريع عند الغروب؟ العب إحدى ألعاب السباق المجانية الآن:"),
        [
            ("turbo-drift",
             "Weave through traffic on a neon highway and bank nitro for the boost.",
             "انسلّ بين السيارات على طريق نيون سريع واجمع النيترو للانطلاق."),
            ("hexgl",
             "An anti-gravity racer on a sky track with boost pads and lap times.",
             "سباق مضاد للجاذبية على مسار في السماء بمنصات تعزيز وأزمنة لفات."),
            ("kart-royale",
             "A 3D kart racer with drift, mini-turbos and items against seven rivals.",
             "سباق كارت ثلاثي الأبعاد مع انحراف وتعزيزات وأسلحة ضد سبعة منافسين."),
        ],
    ),
    "beatline": (
        ("Came for a rhythm game to chase a high score? Play one of these free arcade games now:",
         "جئت من أجل لعبة إيقاع لمطاردة أفضل نتيجة؟ العب إحدى هذه الألعاب المجانية الآن:"),
        [
            ("neon-vortex",
             "Our 3D tunnel runner: thread the gaps, catch orbs and keep the speed climbing.",
             "لعبة الجري في نفق ثلاثي الأبعاد: اعبر الفتحات والتقط الكرات وحافظ على تصاعد السرعة."),
            ("flip-rush",
             "A one-tap gravity-flip runner: find the rhythm and dodge neon spikes.",
             "جري بنقرة واحدة بقلب الجاذبية: اعثر على الإيقاع وتفادَ الأشواك النيون."),
            ("pulse-fighter",
             "A timing duel: punch, kick and block against a rival who telegraphs every attack.",
             "مبارزة توقيت: اضرب وارفس وصدّ خصمًا يكشف كل هجمة قبل وقوعها."),
        ],
    ),
    "tap-tap-tap": (
        ("Came for a quick one-finger reflex game? Play one of these free games now:",
         "جئت من أجل لعبة ردود فعل سريعة بإصبع واحد؟ العب إحدى هذه الألعاب المجانية الآن:"),
        [
            ("dodge",
             "Our reflex game: drag or use the arrow keys and stay clear of speeding blocks.",
             "لعبة ردود الفعل من صنعنا: اسحب أو استخدم الأسهم وابقَ بعيدًا عن المكعبات المتسارعة."),
            ("flip-rush",
             "A one-tap runner: tap to flip gravity and dodge neon spikes.",
             "جري بنقرة واحدة: انقر لقلب الجاذبية وتفادَ الأشواك النيون."),
            ("sky-hop",
             "Tap to lift a paper glider over a sunset city and ride the thermals.",
             "انقر لرفع طائرة ورقية فوق مدينة عند الغروب وامتطِ التيارات الدافئة."),
        ],
    ),
    "watchtower": (
        ("Came to build towers and hold the line? Play one of these free tower defence games now:",
         "جئت لتبني الأبراج وتصدّ الهجمات؟ العب إحدى ألعاب دفاع الأبراج المجانية الآن:"),
        [
            ("cinderwatch",
             "A 3D tower defence: four towers, twenty monsters and five lands.",
             "دفاع أبراج ثلاثي الأبعاد: أربعة أبراج وعشرون نوعًا من الوحوش وخمس أراضٍ."),
            ("node-nine",
             "A neon tower defence on a circuit board: four sentries, three levels each.",
             "دفاع أبراج نيون على لوحة إلكترونية: أربع نقاط مراقبة بثلاثة مستويات لكل منها."),
            ("emberhold",
             "Hold the last burning reactor through endless waves with three weapons and a dash.",
             "احمِ آخر مفاعل مشتعل عبر موجات لا تنتهي بثلاثة أسلحة وانطلاقة سريعة."),
        ],
    ),
    "wordpluck": (
        ("Came for a word game to test your speed? Play one of these free word and brain games now:",
         "جئت من أجل لعبة كلمات لاختبار سرعتك؟ العب إحدى ألعاب الكلمات والذهن المجانية الآن:"),
        [
            ("kalima",
             "A word game from us: guess the word one letter at a time, six tries a day.",
             "لعبة كلمات من صنعنا: خمّن الكلمة حرفًا حرفًا بست محاولات كل يوم."),
            ("trivault",
             "A daily trivia run: five questions, twenty seconds each, and a result you can share.",
             "جولة معلومات يومية: خمسة أسئلة بعشرين ثانية لكل سؤال ونتيجة قابلة للمشاركة."),
            ("echo-blocks",
             "A neon 8x8 block puzzle with musical combo chains.",
             "ألغاز مكعبات نيون 8×8 بسلاسل كومبو موسيقية."),
        ],
    ),
    "gauntlet": (
        ("Came to crawl a dungeon and level a hero? Play one of these free RPGs now:",
         "جئت لتستكشف زنزانة وتطوّر بطلًا؟ العب إحدى ألعاب تقمص الأدوار المجانية الآن:"),
        [
            ("shattered-pixel-dungeon",
             "The open-source dungeon roguelike: six heroes, 26 floors and hundreds of items.",
             "روجلايك الزنزانة مفتوح المصدر: ستة أبطال و26 طابقًا ومئات العناصر."),
            ("loststorm",
             "A 3D action RPG: click to fight, spend skill points and cross a storm-swept world.",
             "أكشن آر بي جي ثلاثي الأبعاد: انقر للقتال ووزّع نقاط المهارات واعبر عالمًا تجتاحه العاصفة."),
            ("sunforge",
             "Pick a class and clear a new isometric dungeon each run.",
             "اختر صنفك واملأ زنزانة جديدة كل محاولة."),
        ],
    ),
    "openttd": (
        ("Came to build networks and grow a business? Play one of these free management games now:",
         "جئت لتبني شبكات وتنمّي مشروعًا؟ العب إحدى ألعاب الإدارة المجانية الآن:"),
        [
            ("shapez",
             "The open-source factory game: cut, paint and merge shapes on belts.",
             "لعبة المصانع مفتوحة المصدر: قصّ ولوّن ودمج الأشكال على السيور."),
            ("micropolis",
             "The open-source city simulator: zone land, lay roads and set taxes.",
             "محاكي المدن مفتوح المصدر: خطّط الأرض ومدّ الطرق واضبط الضرائب."),
            ("kiosk",
             "A three-minute shop tycoon: serve the queue and spend the tips on upgrades.",
             "إدارة متجر في ثلاث دقائق: اخدُم الطابور وأنفق البقشيش على التطوير."),
        ],
    ),
    "unciv": (
        ("Came for a turn-based strategy game to sink hours into? Play one of these free strategy games now:",
         "جئت من أجل لعبة استراتيجية بالأدوار تغرق فيها ساعات؟ العب إحدى هذه الألعاب الاستراتيجية المجانية الآن:"),
        [
            ("micropolis",
             "Run a whole city: zone land, lay roads, set taxes and watch it grow.",
             "أدر مدينة كاملة: خطّط الأرض ومدّ الطرق واضبط الضرائب وشاهدها تنمو."),
            ("cinderwatch",
             "A 3D tower defence with an AI commander you can switch on.",
             "دفاع أبراج ثلاثي الأبعاد بقائد ذكاء اصطناعي يمكنك تشغيله."),
            ("node-nine",
             "A neon tower defence: four sentries and three levels each.",
             "دفاع أبراج نيون: أربع نقاط مراقبة بثلاثة مستويات لكل منها."),
        ],
    ),
    "draughts": (
        ("Came for a game of checkers on a board? Play one of these free board and puzzle games now:",
         "جئت من أجل لعبة ضامة على اللوح؟ العب إحدى ألعاب اللوح والألغاز المجانية الآن:"),
        [
            ("chess",
             "Full chess against the computer: drag to move and pick from five levels.",
             "شطرنج كامل ضد الكمبيوتر: اسحب للتحريك واختر من خمسة مستويات."),
            ("tic-tac-tactics",
             "Nine squares and an AI that never loses on hard.",
             "تسع مربعات وذكاء اصطناعي لا يخسر على الصعب."),
            ("mahjong-solitaire",
             "Classic mahjong solitaire with hints, undo and several layouts.",
             "محجونج كلاسيكي مع تلميحات وتراجع وتصاميم متعددة."),
        ],
    ),
    "rainline": (
        ("Came for a fast neon racer? Play one of these free racing games now:",
         "جئت من أجل سباق نيون سريع؟ العب إحدى ألعاب السباق المجانية الآن:"),
        [
            ("turbo-drift",
             "Weave through traffic on a neon highway and bank nitro for the boost.",
             "انسلّ بين السيارات على طريق نيون سريع واجمع النيترو للانطلاق."),
            ("hexgl",
             "An anti-gravity racer on a sky track with boost pads and lap times.",
             "سباق مضاد للجاذبية على مسار في السماء بمنصات تعزيز وأزمنة لفات."),
            ("pelican-ride",
             "A 3D endless coastal ride: a pelican on a bicycle down a sunny shore road.",
             "جولة ساحلية لا تنتهي ثلاثية الأبعاد: بجعة على دراجة على طريق ساحلي مشمس."),
        ],
    ),
    "luminous-lake": (
        ("Came for a calm, scenic place to unwind? Play one of these free games now:",
         "جئت من أجل مكان هادئ وجميل للاسترخاء؟ العب إحدى هذه الألعاب المجانية الآن:"),
        [
            ("sky-isles",
             "Explore nine floating 3D islands above the clouds at your own pace.",
             "استكشف تسع جزر ثلاثية الأبعاد معلّقة فوق السحاب بالوتيرة التي تريد."),
            ("cayley",
             "A free flight simulator: take off, cruise the coast and land nine aircraft.",
             "محاكي طيران مجاني: أقلع وحلّق فوق الساحل وهبط بتسع طائرات."),
            ("tiny-planet",
             "Hop ridges and collect crystals on a tiny 3D world that spins under your feet.",
             "اقفز فوق التلال واجمع الكريستالات على عالم ثلاثي الأبعاد صغير يدور تحت قدميك."),
        ],
    ),
    "bitburner": (
        ("Came for an idle game that grows while you are away? Play one of these free idle games now:",
         "جئت من أجل لعبة إنتاج تلقائي تكبر وأنت بعيد؟ العب إحدى هذه الألعاب المجانية الآن:"),
        [
            ("foundry",
             "Our idle game: eight machines, a tap upgrade and ore that arrives while the page is closed.",
             "لعبة الإنتاج التلقائي من صنعنا: ثماني آلات وترقية بالنقر وخام يصل حتى والصفحة مغلقة."),
            ("antimatter-dimensions",
             "Eight dimensions buying each other, then boosts, galaxies and infinity.",
             "ثمانية أبعاد تشتري بعضها ثم تعزيزات ومجرّات ولا نهاية."),
            ("space-company",
             "Mine metal, build machines that mine for you and research the next tier.",
             "استخرج المعدن وابنِ آلات تستخرجه عنك وابحث في المستوى التالي."),
        ],
    ),
}

DEFAULT_INTRO = (
    "These free games from the arcade are close in style — try one instead:",
    "هذه ألعاب مجانية من الأركيد قريبة منها — جرّب واحدة بدلاً منها:",
)

# Hand-written search titles for the few retired pages that Google shows.
# {name} and {names} are filled in, like the default titles in TEXT.
HEAD = {
    "dino-run": {
        "en": ("Dino Run Offline — Play Free Dino Runner Games in Your Browser | MD Nexa",
               "Dino Run has left MD Nexa Arcade. Play free dino runner and endless runner games instead: {names}. No download, no account."),
        "ar": ("Dino Run أوفلاين — العب ألعاب جري الديناصور المجانية في متصفحك | MD Nexa",
               "Dino Run لم تعد في أركيد MD Nexa. العب الآن ألعاب جري الديناصور وألعاب الجري اللانهائية بدلاً منها: {names}. بدون تحميل وبدون حساب."),
    },
    "slay-the-web": {
        "en": ("Slay the Web retired — play 3 free RPGs in your browser | MD Nexa",
               "Slay the Web has left MD Nexa Arcade. Play free RPGs like it now: {names}. No download, no account."),
        "ar": ("Slay the Web أُزيلت؟ 3 ألعاب تقمص أدوار مجانية بديلة في المتصفح | MD Nexa",
               "Slay the Web لم تعد في أركيد MD Nexa. العب بدلها ألعاب تقمص أدوار مجانية في متصفحك: {names}. بدون تحميل وبدون حساب."),
    },
    "skifree": {
        "en": ("SkiFree — Play Free Ski Games and Outrun the Yeti | MD Nexa",
               "SkiFree has left MD Nexa Arcade. Play free racing games instead: {names}. No download, no account."),
        "ar": ("SkiFree — العب ألعاب تزلج وسباق مجانية وانجُ من وحش الثلج | MD Nexa",
               "SkiFree لم تعد في أركيد MD Nexa. العب الآن ألعاب سباق مجانية بدلاً منها: {names}. بدون تحميل وبدون حساب."),
    },
    "unciv": {
        "en": ("Unciv retired — play free 4X strategy games in your browser | MD Nexa",
               "Unciv has left MD Nexa Arcade. Play free turn-based strategy games like it now: {names}. No download, no account."),
    },
    "bitburner": {
        "en": ("Bitburner retired — free idle games to play in your browser | MD Nexa",
               "Bitburner has left MD Nexa Arcade. Play free idle games like it now: {names}. No download, no account."),
    },
}

TEXT = {
    "en": {
        "lang": ' lang="en"',
        "kicker": "Retired game",
        "next_kicker": "Closest game still in the arcade — play it now",
        "next_btn": "▶ Play {title} now",
        "next_about": "More about {title}",
        "more": "More free games like it — every card starts the game right away:",
        "card_play": "▶ Play now",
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
        "guide_title": "About {name}",
        "faq_title": "Questions",
        "play": "/play/",
        "home_url": "/",
        "prefix": "/play/",
    },
    "ar": {
        "lang": ' lang="ar" dir="rtl"',
        "kicker": "لعبة مُزالة",
        "next_kicker": "أقرب لعبة ما زالت في الأركيد — العبها الآن",
        "next_btn": "▶ العب {title} الآن",
        "next_about": "المزيد عن {title}",
        "more": "المزيد من الألعاب المجانية المشابهة — كل بطاقة تبدأ اللعب فورًا:",
        "card_play": "▶ العب الآن",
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
        "guide_title": "عن {name}",
        "faq_title": "أسئلة",
        "play": "/ar/play/",
        "home_url": "/ar/",
        "prefix": "/ar/play/",
    },
}

CSS = """*{box-sizing:border-box}
.guide p{margin:0 0 12px;color:#c6cbe6;max-width:700px}
.guide h2{font-size:17px;margin:22px 0 8px}
details.faq{margin:6px 0 0;border:1px solid rgba(255,255,255,.1);border-radius:12px;padding:10px 14px;max-width:700px;background:#0b0e1e}
details.faq summary{cursor:pointer;font-weight:700;color:#eef1f9}
details.faq p{margin:8px 0 0;color:#c6cbe6;font-size:15px}
body{margin:0;min-height:100vh;background:#05060f;color:#eef1f9;
font:16px/1.65 -apple-system,BlinkMacSystemFont,'Segoe UI',Tahoma,Arial,sans-serif;
background-image:radial-gradient(600px 320px at 50% -90px,rgba(78,213,255,.16),transparent 70%)}
main{max-width:820px;margin:0 auto;padding:30px 18px 56px}
a{color:#4ed5ff}
.kicker{margin:0 0 8px;font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:#8b93c7}
h1{margin:0 0 12px;font-size:clamp(24px,5vw,34px);line-height:1.22}
.lead{color:#c6cbe6;margin:0 0 6px;max-width:660px}
.tip{margin:14px 0 0;padding:11px 14px;border:1px solid rgba(78,213,255,.35);border-radius:12px;background:rgba(78,213,255,.08);color:#d7e6f2;font-size:15px;max-width:660px}
.ask{margin:22px 0 0;font-weight:700}
.next{margin:14px 0 4px;padding:16px;border:1px solid rgba(78,213,255,.45);border-radius:18px;
background:linear-gradient(160deg,rgba(78,213,255,.14),rgba(11,14,30,.95));max-width:660px}
.next .nk{margin:0 0 12px;font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#8fe3ff}
.next .top{display:flex;gap:14px;align-items:center}
.next img{width:104px;height:104px;flex:0 0 104px;border-radius:14px;object-fit:cover;background:#10142a}
.next .meta{display:flex;flex-direction:column;gap:4px}
.next .nt{font-size:19px;font-weight:800;line-height:1.25}
.next .star{font-size:13px;font-weight:700;color:#ffd166;white-space:nowrap}
.next .nn{font-size:14px;color:#c6cbe6;line-height:1.5}
.next .go{display:flex;align-items:center;justify-content:center;gap:8px;margin-top:14px;padding:14px 20px;
border-radius:14px;background:#4ed5ff;color:#04121a;font-weight:800;font-size:17px;text-decoration:none}
.next .go:hover,.next .go:focus-visible{background:#7ae2ff}
.next .about{display:inline-block;margin-top:10px;font-size:13px;color:#9fb4d6}
.more{margin:20px 0 10px;font-weight:700;font-size:15px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px}
.card{display:flex;flex-direction:column;border:1px solid rgba(255,255,255,.09);border-radius:14px;
overflow:hidden;background:#0b0e1e;text-decoration:none;color:inherit}
.card:hover,.card:focus-visible{border-color:rgba(78,213,255,.55)}
.card img{width:100%;aspect-ratio:1/1;object-fit:cover;display:block;background:#10142a}
.card .body{display:flex;flex-direction:column;gap:3px;padding:10px 12px 12px}
.card .t{font-weight:700;font-size:15px}
.card .n{font-size:13px;color:#aab1d4;line-height:1.45}
.card .go{align-self:flex-start;margin-top:6px;padding:5px 12px;border-radius:999px;
background:#4ed5ff;color:#04121a;font-weight:800;font-size:13px}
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

# Retired games people still search for by name. These pages are in the normal
# Google index (the rest of the retired pages stay noindex,follow) and carry a
# short guide and FAQ, so the search arrives on a page that answers it.
INDEXABLE = {"dino-run", "doodle-jump", "pacman", "flappy", "skifree", "slay-the-web"}

# slug -> {"en": [paragraph, ...], "ar": [paragraph, ...]}
GUIDE = {
    "dino-run": {
        "en": [
            "Dino Run was the little runner from the Chrome offline page: a dinosaur on a desert road, cacti and birds coming from the right, one key to jump and one key to duck. It ran well because the whole game was a few kilobytes of canvas code.",
            "The version on MD Nexa was a hosted copy of an open-source remake. It has left the arcade, and the three runners on this page are our own: they start in one tap, keep working offline after the first visit, and run on a phone as well as a keyboard.",
        ],
        "ar": [
            "Dino Run هي لعبة الجري الصغيرة التي ظهرت في صفحة Chrome بلا إنترنت: ديناصور على طريق صحراوي، وصبار وطيور قادمة من اليمين، وزر للقفز وزر للانحناء. نجحت لأن اللعبة كلها كانت بضعة كيلوبايتات من كود الرسم.",
            "النسخة التي كانت على MD Nexa كانت نسخة مستضافة من إعادة صنع مفتوحة المصدر. أزلناها من الأركيد، وألعاب الجري الثلاث في هذه الصفحة من صنعنا: تبدأ بنقرة واحدة، وتعمل بدون إنترنت بعد أول زيارة، وتعمل على الجوال كما تعمل مع لوحة المفاتيح.",
        ],
    },
    "doodle-jump": {
        "en": [
            "Doodle Jump sent a long-nosed creature up a paper notebook page, bouncing from platform to platform while the camera climbed. The trick was in the tilt and the swipe: you steered the jump, not the landing.",
            "The arcade version was a hosted remake and has been removed. The games on this page are our own vertical runners and jumpers: free in the browser, no download, and playable with one finger on a phone.",
        ],
        "ar": [
            "Doodle Jump كانت لعبة تصعد بمخلوق طويل الأنف على صفحة دفتر: تنقّز من منصة إلى منصة بينما تصعد الكاميرا. سرّها في الإمالة والسحب: أنت تتحكم بالقفزة لا بالهبوط.",
            "النسخة التي كانت في الأركيد كانت إعادة صنع مستضافة وقد أزلناها. الألعاب في هذه الصفحة من صنعنا: ألعاب قفز وجري عمودية، مجانية في المتصفح، بلا تحميل، وتُلعب بإصبع واحد على الجوال.",
        ],
    },
    "pacman": {
        "en": [
            "Pac-Man is the 1980 maze chase: clear the dots, eat a power pellet, turn the tables on the ghosts, and learn their paths. The arcade copy was a hosted browser clone and has been removed.",
            "The games on this page are free browser alternatives from our own arcade: maze and reflex games that start in one tap, work on a phone, and keep your best score on your device.",
        ],
        "ar": [
            "Pac-Man هي مطاردة المتاهة من 1980: اجمع النقاط، والتقط الكرة الكبيرة، واقلب الطاولة على الأشباح، وتعلّم مساراتها. النسخة التي كانت في الأركيد كانت لعبة مستضافة في المتصفح وقد أزلناها.",
            "الألعاب في هذه الصفحة بدائل مجانية من أركيدنا: ألعاب متاهة وردود فعل سريعة تبدأ بنقرة واحدة، وتعمل على الجوال، وتحفظ أفضل نتيجة على جهازك.",
        ],
    },
    "flappy": {
        "en": [
            "Flappy was the one-button game everyone copied after 2013: tap to flap, pass the pipes, and accept that a score of 8 is a good day.",
            "The copy on MD Nexa was a hosted remake and has left the arcade. The games on this page are our own one-tap reflex games: free, no install, and quick to restart after a crash.",
        ],
        "ar": [
            "Flappy هي لعبة الزر الواحد التي قلّدها الجميع بعد 2013: انقر لترفرف، واعبر الأنابيب، واقبل أن نتيجة 8 يوم جيد.",
            "النسخة التي كانت على MD Nexa كانت إعادة صنع مستضافة وقد أُزيلت من الأركيد. الألعاب في هذه الصفحة ألعاب ردود فعل بنقرة واحدة من صنعنا: مجانية، بلا تثبيت، وسريعة إعادة البدء بعد الخسارة.",
        ],
    },
    "skifree": {
        "en": [
            "SkiFree is the 1991 downhill game: slalom between the flags, and watch out for the snow monster that chased you at the end. Many players remember the monster more than the skiing.",
            "The arcade version was a hosted copy and has been removed. The racing games on this page are free in the browser, all open-source or built here: a downhill and drift feel, and quick to start on a phone.",
        ],
        "ar": [
            "SkiFree هي لعبة التزلج من 1991: مرّ بين الأعلام، واحترس من وحش الثلج الذي يطاردك في النهاية. كثيرون يتذكرون الوحش أكثر من التزلج.",
            "نسخة الأركيد كانت لعبة مستضافة وقد أزلناها. ألعاب السباق في هذه الصفحة مجانية في المتصفح، مفتوحة المصدر أو مستضافة هنا: إحساس بالتزلج والانحراف، وسريعة البدء على الجوال.",
        ],
    },
    "slay-the-web": {
        "en": [
            "Slay the Web was a small browser deck-builder: pick cards, build a deck, and fight through a run that changes each time. Roguelike decks are slow to learn and fast to love.",
            "The arcade link was a hosted open-source game and has been removed. The games on this page are free roguelike and dungeon runs in the browser, open-source and built here: no account and no download.",
        ],
        "ar": [
            "Slay the Web كانت لعبة بناء أوراق صغيرة في المتصفح: اختر بطاقاتك، وابنِ رزمتك، وقاتل في جولة تتغير كل مرة. أوراق الروجلايك تستغرق وقتًا لتتعلمها، وتحبها سريعًا.",
            "الرابط في الأركيد كان للعبة مستضافة مفتوحة المصدر وقد أزيل. الألعاب في هذه الصفحة روجلايك وزنانق مجانية في المتصفح، مفتوحة المصدر ومستضافة هنا: بلا حساب وبلا تحميل.",
        ],
    },
}

FAQ = {
    "en": [
        ("Can I still play {name} on MD Nexa?",
         "No. {name} was a hosted third-party game and has been removed. The games on this page are free browser alternatives that work today."),
        ("Do these games need a download or an account?",
         "No. They run in the browser on phone and desktop, free, with no account and no install."),
        ("Do they work without internet?",
         "Our own games work offline after the first visit: open the game once while online and the browser saves it on your device."),
    ],
    "ar": [
        ("هل أستطيع لعب {name} على MD Nexa؟",
         "لا. {name} كانت لعبة مستضافة من طرف آخر وقد أزلناها. الألعاب في هذه الصفحة بدائل مجانية في المتصفح تعمل اليوم."),
        ("هل تحتاج هذه الألعاب إلى تحميل أو حساب؟",
         "لا. تعمل في المتصفح على الجوال والكمبيوتر، مجانية، بلا حساب وبلا تثبيت."),
        ("هل تعمل بدون إنترنت؟",
         "ألعابنا تعمل بدون إنترنت بعد أول زيارة: افتح اللعبة مرة وأنت متصل فيحفظها المتصفح على جهازك."),
    ],
}

BASE = "https://mdnexa.online"

PAGE = """<!doctype html>
<html{lang}>
<head>
<meta charset="utf-8"><!-- Google tag (gtag.js) --><script async src="https://www.googletagmanager.com/gtm.js?id=GTM-T6RJDZLR"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());</script>
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{robots}
{canon_block}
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
{offline}{top}
{guide}
<div class="cta"><a class="btn" href="{play}">{all}</a><a class="btn ghost" href="{home_url}">{home}</a></div>
</main>
</body>
</html>
"""

CARD = ('<a class="card" href="{href}"><img src="/play/covers/{slug}.jpg" alt="" '
        'width="512" height="512"><span class="body">'
        '<span class="t">{title}</span><span class="n">{note}</span>'
        '<span class="go">{play_label}</span></span></a>')


def _rows():
    return json.loads((PLAY / "games.json").read_text(encoding="utf-8"))


def _ar_data():
    try:
        sys.path.insert(0, str(ROOT / "arcade_games"))
        from i18n_ar import GAMES
        return GAMES
    except Exception:  # noqa: BLE001 - Arabic names are a nice-to-have
        return {}


def _ar_names():
    return {k: v[0] for k, v in _ar_data().items()}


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


def _play_href(t, slug, lang):
    """One tap into the game: the /play/ shell when it exists, else the game page."""
    shell = (PLAY / slug / "play" / "index.html").is_file()
    if lang == "ar":
        return BASE + "/play/" + slug + ("/play/" if shell else "/") + "?lang=ar"
    return t["prefix"] + slug + ("/play/" if shell else "/")


def render(slug, lang, picks=None, intro=None, name=None, total=None):
    t = TEXT[lang]
    rows = {g["slug"]: g for g in _rows()}
    ar = _ar_names() if lang == "ar" else {}
    ar_blurb = {k: v[1] for k, v in _ar_data().items() if len(v) > 1} if lang == "ar" else {}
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
    items = []
    for item in picks:
        pick_slug, note_en, note_ar = item
        g = rows.get(pick_slug)
        if not g:
            continue
        title = (ar.get(pick_slug) or g["title"]) if lang == "ar" else g["title"]
        note = note_ar if lang == "ar" else note_en
        if not note:
            note = ar_blurb.get(pick_slug, "") if lang == "ar" else g.get("blurb", "")
        names.append(title)
        items.append((pick_slug, title, note, g))
    intro_text = intro[1] if lang == "ar" else intro[0]
    total = total or len(rows)
    esc = html.escape
    top = []
    if items:
        top.append('<p class="ask">%s</p>' % esc(intro_text))
        pick_slug, title, note, g = items[0]
        score = g.get("score")
        star = (' <span class="star">★ %.1f</span>' % score) if isinstance(score, (int, float)) else ""
        top.append(
            '<div class="next"><p class="nk">%s</p><div class="top">'
            '<img src="/play/covers/%s.jpg" alt="" width="512" height="512">'
            '<div class="meta"><span class="nt">%s%s</span><span class="nn">%s</span></div></div>'
            '<a class="go" href="%s">%s</a><a class="about" href="%s">%s</a></div>'
            % (esc(t["next_kicker"]), esc(pick_slug), esc(title), star, esc(note),
               esc(_play_href(t, pick_slug, lang)), esc(t["next_btn"].format(title=title)),
               esc(t["prefix"] + pick_slug + "/"), esc(t["next_about"].format(title=title))))
        if len(items) > 1:
            top.append('<p class="more">%s</p>' % esc(t["more"]))
            for pick_slug, title, note, g in items[1:]:
                cards.append(CARD.format(
                    href=esc(_play_href(t, pick_slug, lang)), slug=esc(pick_slug),
                    title=esc(title), note=esc(note), play_label=esc(t["card_play"])))
            top.append('<div class="grid">\n%s\n</div>' % "\n".join(cards))
    top_html = "\n".join(top)
    words = WORDS.get(CATS.get(slug, ""))
    if words:
        title = t["title_cat"].format(name=name, word=words[0 if lang == "en" else 1])
        desc = t["desc_cat"].format(name=name, word=words[0 if lang == "en" else 1], names=", ".join(names))
    else:
        title = t["title"].format(name=name)
        desc = t["desc"].format(name=name, names=", ".join(names))
    if len(name) > 18:
        title = t["title_short"].format(name=name)
    head = HEAD.get(slug, {}).get(lang)
    if head:
        title = head[0].format(name=name, names=", ".join(names))
        desc = head[1].format(name=name, names=", ".join(names))
    indexable = slug in INDEXABLE
    if indexable:
        self_url = BASE + ("/ar/play/" if lang == "ar" else "/play/") + slug + "/"
        en_url = BASE + "/play/" + slug + "/"
        ar_url = BASE + "/ar/play/" + slug + "/"
        robots = '<meta name="robots" content="index,follow,max-image-preview:large">'
        canon_block = '\n'.join([
            '<link rel="canonical" href="%s">' % self_url,
            '<link rel="alternate" hreflang="ar" href="%s">' % ar_url,
            '<link rel="alternate" hreflang="en" href="%s">' % en_url,
            '<link rel="alternate" hreflang="x-default" href="%s">' % en_url,
        ])
        guide_html = ['<div class="guide"><h2>%s</h2>' % esc(t["guide_title"].format(name=name))]
        for para in GUIDE.get(slug, {}).get(lang, []):
            guide_html.append('<p>%s</p>' % esc(para))
        faqs = [(q.format(name=name), a.format(name=name)) for q, a in FAQ[lang]]
        guide_html.append('<h2>%s</h2>' % esc(t["faq_title"]))
        for q, a in faqs:
            guide_html.append('<details class="faq"><summary>%s</summary><p>%s</p></details>' % (esc(q), esc(a)))
        guide_html.append('</div>')
        ld = {"@context": "https://schema.org", "@type": "ItemList", "name": name,
              "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": it[1], "url": t["prefix"] + it[0] + "/"}
                                  for i, it in enumerate(items)]}
        ld2 = {"@context": "https://schema.org", "@type": "FAQPage",
               "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                              for q, a in faqs]}
        ld3 = {"@context": "https://schema.org", "@type": "BreadcrumbList",
               "itemListElement": [
                   {"@type": "ListItem", "position": 1, "name": "MD Nexa", "item": BASE + "/"},
                   {"@type": "ListItem", "position": 2, "name": "MD Nexa Arcade", "item": BASE + t["play"]},
                   {"@type": "ListItem", "position": 3, "name": name, "item": self_url}]}
        guide = '\n'.join(guide_html) + '\n' + '\n'.join(
            '<script type="application/ld+json">%s</script>'
            % json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in (ld, ld2, ld3))
    else:
        robots = '<meta name="robots" content="noindex,follow">'
        canon_block = '<link rel="canonical" href="%s">' % t["canon"]
        guide = ''
    return PAGE.format(
        lang=t["lang"], css=CSS,
        kicker=esc(t["kicker"]),
        title=esc(title),
        desc=esc(desc),
        robots=robots,
        canon_block=canon_block,
        guide=guide,
        h1=esc(t["h1"].format(name=name)),
        p1=esc(t["p1"].format(name=name)),
        top=top_html,
        offline=('<p class="tip">' + esc(t["offline"]) + '</p>\n') if slug in OFFLINE else '',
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


def all_retired():
    """Every slug whose English address already holds a retired-game page."""
    marker = '<p class="kicker">%s</p>' % html.escape(TEXT["en"]["kicker"])
    out = []
    for d in sorted(PLAY.iterdir()):
        f = d / "index.html"
        if not f.is_file() or d.name in ("covers", "game"):
            continue
        try:
            head = f.read_text(encoding="utf-8", errors="replace")[:6000]
        except OSError:
            continue
        if marker in head:
            out.append(d.name)
    return out


def main(slugs):
    if slugs == ["--all"]:
        slugs = all_retired()
    for slug in slugs:
        write(slug, "en")
        write(slug, "ar")
        print("retired page:", slug)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("usage: retired_page.py <slug> [<slug> ...] | --all")
    main(sys.argv[1:])
