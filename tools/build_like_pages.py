#!/usr/bin/env python3
"""Build the "games like ..." landing pages in both languages.

    play/games-like-minecraft/index.html      ar/play/games-like-minecraft/index.html
    play/games-like-2048/index.html           ar/play/games-like-2048/index.html

Each page answers one big search ("games like Minecraft", "ألعاب مثل ماين كرافت")
with free browser games that already live in the arcade, and links to them.

    python3 tools/build_like_pages.py
"""
import html
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAY = ROOT / "play"
AR = ROOT / "ar" / "play"
BASE = "https://mdnexa.online"
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "arcade_games"))
import build_genres as G  # noqa: E402

esc = html.escape

TOPICS = {
    "games-like-minecraft": {
        "games": ["voxel-musou", "sky-isles", "foundry", "hole-city"],
        "ar_word": "ألعاب مثل ماين كرافت",
        "en_word": "games like Minecraft",
        "ar_title": "ألعاب مثل ماين كرافت — العب مجانًا في المتصفح بدون تحميل | MD Nexa",
        "en_title": "Games Like Minecraft — Free in Your Browser, No Download | MD Nexa",
        "ar_desc": ("ألعاب مثل ماين كرافت مجانية في المتصفح: عالم مكعبات ثلاثي الأبعاد، جزر معلّقة للاستكشاف، "
                    "مصنع تعدين وإنتاج، وألعاب بناء أخرى. بدون تحميل وبدون حساب."),
        "en_desc": ("Free browser games like Minecraft: a 3D voxel world, floating islands to explore, "
                    "a mining factory and more. No download, no account, play on phone or desktop."),
        "ar_intro": ("تبحث عن لعبة مثل ماين كرافت تلعبها في المتصفح بلا تحميل؟ هذه ألعاب مجانية من أركيد MD Nexa "
                     "تجمع البناء والتنقيب والاستكشاف ثلاثي الأبعاد. افتح أي واحدة بنقرة، والعب على الجوال أو الكمبيوتر."),
        "en_intro": ("Looking for a Minecraft-style game that runs in the browser with no download? These free games "
                     "from the MD Nexa arcade bring building, mining and 3D exploring. Open any one in a tap, on phone or desktop."),
        "ar_faq": [
            ("هل توجد لعبة مثل ماين كرافت مجانية في المتصفح؟",
             "نعم. Voxel Musou لعبة عالم مكعبات ثلاثي الأبعاد، وSky Isles جزر معلّقة للاستكشاف، وFoundry مصنع تعدين وإنتاج. كلها مجانية في المتصفح."),
            ("هل تحتاج هذه الألعاب إلى تحميل أو حساب؟",
             "لا. تعمل في المتصفح مباشرة، بلا تثبيت وبلا حساب."),
            ("هل تعمل على الجوال؟",
             "نعم. كل الألعاب تُلعب على الجوال والكمبيوتر."),
        ],
        "en_faq": [
            ("Is there a free Minecraft-style game in the browser?",
             "Yes. Voxel Musou is a 3D voxel world, Sky Isles is a set of floating islands to explore, and Foundry is a mining and production game. All are free in the browser."),
            ("Do these games need a download or an account?",
             "No. They run in the browser, with no install and no account."),
            ("Do they work on a phone?",
             "Yes. Every game plays on phone and desktop."),
        ],
        "ar_picks": [
            ("voxel-musou", "عالم مكعبات ثلاثي الأبعاد ومعركة حشود: الأقرب إلى أسلوب ماين كرافت."),
            ("sky-isles", "استكشف تسع جزر ثلاثية الأبعاد معلّقة فوق السحاب."),
            ("foundry", "استخرج الخام واصهره وطوّر مصنعك حتى وأنت بعيد."),
        ],
        "en_picks": [
            ("voxel-musou", "A 3D voxel world and a crowd battle: the closest to the Minecraft style."),
            ("sky-isles", "Explore nine floating 3D islands above the clouds."),
            ("foundry", "Mine ore, smelt it and grow your factory while you are away."),
        ],
    },
    "games-like-super-mario": {
        "games": ["md-corpses", "neon-runner", "level-liar", "flip-rush", "riftjump"],
        "ar_word": "ألعاب مثل سوبر ماريو",
        "en_word": "games like Super Mario",
        "ar_title": "ألعاب مثل سوبر ماريو — ألعاب قفز ومنصات مجانية في المتصفح | MD Nexa",
        "en_title": "Games Like Super Mario — Free Platform Games in Your Browser | MD Nexa",
        "ar_desc": ("ألعاب مثل سوبر ماريو مجانية في المتصفح: قفز ومنصات بأسلوب الأركيد، عدّاء نيون، ألغاز قفز، "
                    "وألعاب جري سريعة. بدون تحميل وبدون حساب، وتعمل على الجوال."),
        "en_desc": ("Free browser games like Super Mario: arcade platforming, a neon rooftop runner, a trick jump puzzle "
                    "and fast runners. No download, no account, works on phone and desktop."),
        "ar_intro": ("تبحث عن لعبة قفز ومنصات مثل سوبر ماريو تعمل في المتصفح؟ هذه ألعاب مجانية من أركيد MD Nexa "
                     "بالقفز والجري والمنصات: تبدأ بنقرة واحدة، بلا تحميل، وتعمل على الجوال كما تعمل على الكمبيوتر."),
        "en_intro": ("Looking for a Super Mario-style platformer that runs in the browser? These free games from the MD Nexa arcade "
                     "are about jumping, running and platforms: one tap to start, no download, on phone or desktop."),
        "ar_faq": [
            ("هل توجد لعبة مثل سوبر ماريو مجانية في المتصفح؟",
             "نعم. MD Corpses لعبة منصات بأسلوب الأركيد، وNeon Runner عدّاء على الأسطح، وLevel Liar لغز قفز ومراحل. كلها مجانية في المتصفح."),
            ("هل تحتاج إلى تحميل أو حساب؟",
             "لا. تبدأ اللعبة بنقرة واحدة بلا تثبيت وبلا حساب."),
            ("هل تعمل على الجوال؟",
             "نعم. التحكم باللمس أو بلوحة المفاتيح حسب الجهاز."),
        ],
        "en_faq": [
            ("Is there a free Super Mario-style game in the browser?",
             "Yes. MD Corpses is an arcade platformer, Neon Runner is a rooftop runner, and Level Liar is a jump-and-level puzzle. All are free in the browser."),
            ("Do I need a download or an account?",
             "No. A game starts in one tap with no install and no account."),
            ("Do they work on a phone?",
             "Yes. You play with touch or with a keyboard, depending on the device."),
        ],
        "ar_picks": [
            ("md-corpses", "منصات بأسلوب الأركيد: اقفز بين المنصات وتجنب الفخاخ."),
            ("neon-runner", "عدّاء على الأسطح بنقرة: قفزة مزدوجة وتفادٍ للأشواك والدرونات."),
            ("level-liar", "لغز قفز ومنصات: المرحلة تخدعك، والحل في الملاحظة."),
        ],
        "en_picks": [
            ("md-corpses", "Arcade platforming: jump between platforms and dodge the traps."),
            ("neon-runner", "A one-tap rooftop runner: double jump and dodge spikes and drones."),
            ("level-liar", "A jump-and-platform puzzle: the level lies, and the answer is in watching closely."),
        ],
    },
    "games-like-temple-run": {
        "games": ["neon-runner", "flip-rush", "riftjump", "sky-hop"],
        "ar_word": "ألعاب مثل تمبل رن",
        "en_word": "games like Temple Run",
        "ar_title": "ألعاب مثل تمبل رن — ألعاب جري مجانية في المتصفح بلا تحميل | MD Nexa",
        "en_title": "Games Like Temple Run — Free Endless Runner Games Online | MD Nexa",
        "ar_desc": ("ألعاب مثل تمبل رن مجانية في المتصفح: عدّاء الأسطح، وقلب الجاذبية، وقفز الصدع، وقفزة السماء. "
                    "جري لا نهائي بنقرة واحدة، بدون تحميل وبدون حساب."),
        "en_desc": ("Free games like Temple Run: a rooftop runner, a gravity flipper, a rift jumper and a sky hopper. "
                    "Endless running in one tap, no download, no account, on phone and desktop."),
        "ar_intro": ("ألعاب جري لا نهائي تشبه تمبل رن، مجانية في المتصفح: اركض، اقفز، تفادَ العقبات، وطارد رقمك القياسي. "
                     "كلها من صنع MD Nexa، تبدأ بنقرة واحدة، وتعمل بدون إنترنت بعد أول زيارة."),
        "en_intro": ("Endless runners like Temple Run, free in the browser: run, jump, dodge and chase your own high score. "
                     "Every game here is made by MD Nexa, starts in one tap, and works offline after the first visit."),
        "ar_faq": [
            ("ما أفضل لعبة مثل تمبل رن؟",
             "Neon Runner عدّاء أسطح بقفزة مزدوجة، وFlip Rush تقلب الجاذبية للجري على السقف، وRiftjump تجري بزر واحد."),
            ("هل هي مجانية وبلا تحميل؟",
             "نعم. تعمل في المتصفح مباشرة، بلا تثبيت وبلا حساب."),
            ("هل تعمل بدون إنترنت؟",
             "ألعابنا تعمل بدون إنترنت بعد أول زيارة: افتحها مرة وأنت متصل فيحفظها المتصفح على جهازك."),
        ],
        "en_faq": [
            ("Which game is most like Temple Run?",
             "Neon Runner is a rooftop runner with a double jump, Flip Rush flips gravity to run on the ceiling, and Riftjump runs on one button."),
            ("Are they free with no download?",
             "Yes. They run in the browser, with no install and no account."),
            ("Do they work without internet?",
             "Our own games work offline after the first visit: open the game once while connected and the browser saves it on your device."),
        ],
        "ar_picks": [
            ("neon-runner", "عدّاء أسطح بنقرة: اقفز قفزة مزدوجة وتفادَ الأشواك والدرونات."),
            ("flip-rush", "اقلب الجاذبية واجرِ على السقف والأرض في لعبة جري سريعة."),
            ("riftjump", "جري بزر واحد: اضغط مطولًا لتقفز أعلى ونقرة أخرى في الهواء."),
        ],
        "en_picks": [
            ("neon-runner", "A one-tap rooftop runner: double jump and dodge spikes and drones."),
            ("flip-rush", "Flip gravity and run on the ceiling and the floor in a fast runner."),
            ("riftjump", "A one-button runner: hold to jump higher and tap again in the air."),
        ],
    },
    "games-like-candy-crush": {
        "games": ["prismfall", "echo-blocks", "echo-cosmos", "neon-stack", "2048", "hexapipes"],
        "ar_word": "ألعاب مثل كاندي كراش",
        "en_word": "games like Candy Crush",
        "ar_title": "ألعاب مثل كاندي كراش — ألعاب مطابقة ودمج مجانية في المتصفح | MD Nexa",
        "en_title": "Games Like Candy Crush — Free Match-3 and Puzzle Games Online | MD Nexa",
        "ar_desc": ("ألعاب مثل كاندي كراش مجانية في المتصفح: مطابقة ثلاثة بسقوط حقيقي، ألغاز مكعبات نيون، "
                    "دمج الكواكب، وأنابيب. بدون تحميل وبدون حساب."),
        "en_desc": ("Free games like Candy Crush: a match-3 with falling gems, neon block puzzles, a planet merge puzzle "
                    "and a pipe network. No download, no account, on phone and desktop."),
        "ar_intro": ("تحب المطابقة والدمج في كاندي كراش؟ هذه ألعاب مجانية من أركيد MD Nexa بنفس الفكرة: لوحة صغيرة، "
                     "مطابقة أو دمج، وسلسلة تفتح اللوح. تبدأ بنقرة واحدة وبلا مؤقت يطاردك."),
        "en_intro": ("Enjoy the matching and merging in Candy Crush? These free games from the MD Nexa arcade share the idea: "
                     "a small board, match or merge, and chains that open the level. One tap to start, no timer unless the game adds one."),
        "ar_faq": [
            ("هل توجد لعبة مطابقة مثل كاندي كراش مجانية؟",
             "نعم. Prismfall لعبة مطابقة ثلاثة بسقوط حقيقي وستة مستويات، وECHO: Blocks لوحة مكعبات نيون بسلسلة دمج."),
            ("هل الألعاب مجانية وبلا تحميل؟",
             "نعم، كلها في المتصفح بلا تثبيت وبلا حساب."),
            ("هل تعمل على الجوال؟",
             "نعم، باللمس أو بالسحب، وعلى الكمبيوتر بلوحة المفاتيح أو الفأرة."),
        ],
        "en_faq": [
            ("Is there a free match-3 game like Candy Crush?",
             "Yes. Prismfall is a match-3 with falling gems and six levels, and ECHO: Blocks is a neon tile board with chained merges."),
            ("Are the games free with no download?",
             "Yes. All of them are in the browser, with no install and no account."),
            ("Do they work on a phone?",
             "Yes, with touch or swipe, and with a keyboard or mouse on desktop."),
        ],
        "ar_picks": [
            ("prismfall", "مطابقة ثلاثة بسقوط حقيقي: ستة مستويات، وجواهر متفجرة، ومناشير تمسح لونًا كاملًا."),
            ("echo-blocks", "لوحة 8×8 من مكعبات النيون: املأ الصفوف والأعمدة وسلسل الدمج."),
            ("echo-cosmos", "ادمج الكواكب من أصغرها حتى تصل إلى الشمس دون أن تتجاوز الخط."),
        ],
        "en_picks": [
            ("prismfall", "A match-3 with falling gems: six levels, exploding gems and saws that clear a whole colour."),
            ("echo-blocks", "An 8x8 neon block board: fill rows and columns and chain merges."),
            ("echo-cosmos", "Merge planets from the smallest up to the Sun without crossing the line."),
        ],
    },
    "games-like-subway-surfers": {
        "games": ["neon-runner", "flip-rush", "riftjump", "sky-hop"],
        "ar_word": "ألعاب مثل سب وي سرفرز",
        "en_word": "games like Subway Surfers",
        "ar_title": "ألعاب مثل سب وي سرفرز — ألعاب جري لا نهائي مجانية في المتصفح | MD Nexa",
        "en_title": "Games Like Subway Surfers — Free Endless Runner Games Online | MD Nexa",
        "ar_desc": ("ألعاب مثل سب وي سرفرز مجانية في المتصفح: عدّاء أسطح بقفزة مزدوجة، وقلب جاذبية، وقفز الصدع، "
                    "وقفزة السماء. جري لا نهائي بنقرة واحدة، بدون تحميل وبدون حساب."),
        "en_desc": ("Free games like Subway Surfers: a rooftop runner with a double jump, a gravity flipper, a rift jumper "
                    "and a sky hopper. Endless running, one tap, no download and no account."),
        "ar_intro": ("تبحث عن لعبة جري لا نهائي مثل سب وي سرفرز تعمل في المتصفح؟ هذه أربع ألعاب من صنع MD Nexa "
                     "تجري وتقفز وتتفادى العقبات: تبدأ بنقرة واحدة، وتعمل على الجوال، وبعد أول زيارة تعمل بلا إنترنت."),
        "en_intro": ("Looking for an endless runner like Subway Surfers that runs in the browser? These four MD Nexa games "
                     "run, jump and dodge: one tap to start, playable on a phone, and they work offline after the first visit."),
        "ar_faq": [
            ("هل توجد لعبة مثل سب وي سرفرز مجانية في المتصفح؟",
             "نعم. Neon Runner عدّاء أسطح بقفزة مزدوجة، وFlip Rush تقلب الجاذبية للجري على السقف، وRiftjump تجري بزر واحد، وSky Hop للقفز بين المنصات."),
            ("هل تحتاج إلى تحميل أو حساب؟",
             "لا. تبدأ اللعبة بنقرة واحدة بلا تثبيت وبلا حساب."),
            ("هل تعمل على الجوال؟",
             "نعم. التحكم باللمس على الجوال، وبالأسهم أو المسافة على الكمبيوتر."),
        ],
        "en_faq": [
            ("Is there a free Subway Surfers-style game in the browser?",
             "Yes. Neon Runner is a rooftop runner with a double jump, Flip Rush flips gravity to run on the ceiling, Riftjump runs on one button, and Sky Hop jumps between platforms."),
            ("Do I need a download or an account?",
             "No. A game starts in one tap with no install and no account."),
            ("Do they work on a phone?",
             "Yes. You play with touch on a phone and with arrows or space on a keyboard."),
        ],
        "ar_picks": [
            ("neon-runner", "عدّاء أسطح بنقرة: اقفز قفزة مزدوجة وتفادَ الأشواك والدرونات وطارد رقمك القياسي."),
            ("flip-rush", "اقلب الجاذبية واجرِ على السقف والأرض في لعبة جري سريعة."),
            ("riftjump", "جري بزر واحد: اضغط مطولًا لتقفز أعلى ونقرة أخرى في الهواء."),
        ],
        "en_picks": [
            ("neon-runner", "A one-tap rooftop runner: double jump, dodge spikes and drones and chase your distance record."),
            ("flip-rush", "Flip gravity and run on the ceiling and the floor in a fast runner."),
            ("riftjump", "A one-button runner: hold to jump higher and tap again in the air."),
        ],
    },
    "games-like-tetris": {
        "games": ["hextris", "neon-stack", "echo-blocks", "2048"],
        "ar_word": "ألعاب مثل تتريس",
        "en_word": "games like Tetris",
        "ar_title": "ألعاب مثل تتريس — ألعاب مكعبات وألغاز مجانية في المتصفح | MD Nexa",
        "en_title": "Games Like Tetris — Free Block and Tile Puzzle Games Online | MD Nexa",
        "ar_desc": ("ألعاب مثل تتريس مجانية في المتصفح: هيكستريس السريع، برج المكدّس النيون، لوحة مكعبات 8×8، "
                    "ولوحة 2048. بدون تحميل وبدون حساب."),
        "en_desc": ("Free games like Tetris: fast Hextris, a neon stacking tower, an 8x8 block board and the 2048 sliding puzzle. "
                    "No download, no account, plays on phone and desktop."),
        "ar_intro": ("تحب ترتيب القطع قبل أن تصل إلى الأعلى؟ هذه ألعاب مجانية من أركيد MD Nexa بنفس فكرة تتريس: "
                     "قطع تسقط أو تتكدس، ولوحة تملؤها، وسرعة ترتفع كلما طال صمودك. تبدأ بنقرة واحدة."),
        "en_intro": ("Enjoy fitting the pieces before the board fills up? These free games from the MD Nexa arcade "
                     "follow the Tetris idea: falling or stacked blocks, a board to clear, and speed that climbs as you hold on. One tap to start."),
        "ar_faq": [
            ("هل توجد لعبة مثل تتريس مجانية في المتصفح؟",
             "نعم. Hextris لعبة قطع سداسية سريعة، وNeon Stack برج مكدّس، وECHO: Blocks لوحة مكعبات 8×8، و2048 اللوحة الكلاسيكية."),
            ("هل الألعاب مجانية وبلا تحميل؟",
             "نعم، كلها في المتصفح بلا تثبيت وبلا حساب."),
            ("هل تعمل على الجوال؟",
             "نعم، باللمس أو بالسحب، وعلى الكمبيوتر بلوحة المفاتيح."),
        ],
        "en_faq": [
            ("Is there a free Tetris-style game in the browser?",
             "Yes. Hextris is a fast hexagon block game, Neon Stack is a stacking tower, ECHO: Blocks is an 8x8 tile board, and 2048 is the sliding classic."),
            ("Are the games free with no download?",
             "Yes. All of them run in the browser, with no install and no account."),
            ("Do they work on a phone?",
             "Yes, with touch or swipe, and with a keyboard on desktop."),
        ],
        "ar_picks": [
            ("hextris", "لعبة قطع سداسية سريعة: لفّ السداسي ورتّب القطع قبل أن تفيض."),
            ("neon-stack", "برج مكدّس: أسقط القطع فوق بعضها ولا تدع البرج يميل."),
            ("echo-blocks", "لوحة 8×8 من مكعبات النيون: املأ الصفوف والأعمدة وسلسل الدمج."),
        ],
        "en_picks": [
            ("hextris", "A fast hexagon block game: rotate the hexagon and line up pieces before it overflows."),
            ("neon-stack", "A stacking tower: drop blocks on top of each other and keep the tower straight."),
            ("echo-blocks", "An 8x8 neon block board: fill rows and columns and chain merges."),
        ],
    },
    "games-like-crossy-road": {
        "games": ["sky-hop", "flip-rush", "neon-runner", "riftjump"],
        "ar_word": "ألعاب مثل كروسي رود",
        "en_word": "games like Crossy Road",
        "ar_title": "ألعاب مثل كروسي رود — ألعاب قفز سريعة مجانية في المتصفح | MD Nexa",
        "en_title": "Games Like Crossy Road — Free Hop and Runner Games Online | MD Nexa",
        "ar_desc": ("ألعاب مثل كروسي رود مجانية في المتصفح: قفزة السماء، وقلب الجاذبية، وعدّاء الأسطح، وقفز الصدع. "
                    "قفز بنقرة واحدة، بدون تحميل وبدون حساب."),
        "en_desc": ("Free games like Crossy Road: Sky Hop, Flip Rush, Neon Runner and Riftjump. One-tap hopping and running, "
                    "no download, no account, plays on phone and desktop."),
        "ar_intro": ("تحب لعبة القفز البسيطة التي تنتهي بضغطة خاطئة؟ هذه أربع ألعاب من صنع MD Nexa بنفس الروح: "
                     "قفزة أو نقرة، عقبة جديدة، ورقم قياسي تحاول تجاوزه. ابدأ بأي واحدة بنقرة."),
        "en_intro": ("Enjoy the simple hopping game that ends on one wrong tap? These four games by MD Nexa share that spirit: "
                     "one hop or tap, a new obstacle, and a score you try to beat. Start any one in a tap."),
        "ar_faq": [
            ("هل توجد لعبة مثل كروسي رود مجانية؟",
             "نعم. Sky Hop للقفز بين المنصات، وFlip Rush تقلب الجاذبية، وNeon Runner عدّاء أسطح، وRiftjump تجري بزر واحد. كلها مجانية في المتصفح."),
            ("هل تحتاج إلى تحميل أو حساب؟",
             "لا. تبدأ اللعبة بنقرة واحدة بلا تثبيت وبلا حساب."),
            ("هل تعمل على الجوال؟",
             "نعم. التحكم باللمس على الجوال، وبالمسافة أو الأسهم على الكمبيوتر."),
        ],
        "en_faq": [
            ("Is there a free game like Crossy Road?",
             "Yes. Sky Hop jumps between platforms, Flip Rush flips gravity, Neon Runner is a rooftop runner, and Riftjump runs on one button. All are free in the browser."),
            ("Do I need a download or an account?",
             "No. A game starts in one tap with no install and no account."),
            ("Do they work on a phone?",
             "Yes. You play with touch on a phone and with space or arrows on a keyboard."),
        ],
        "ar_picks": [
            ("sky-hop", "اقفز بين المنصات وتفادَ السقوط في لعبة قفز سريعة."),
            ("flip-rush", "اقلب الجاذبية واجرِ على السقف والأرض."),
            ("neon-runner", "عدّاء أسطح بقفزة مزدوجة وتفادٍ للأشواك والدرونات."),
        ],
        "en_picks": [
            ("sky-hop", "Jump between platforms and avoid the drop in a fast hopping game."),
            ("flip-rush", "Flip gravity and run on the ceiling and the floor."),
            ("neon-runner", "A rooftop runner with a double jump and spikes and drones to dodge."),
        ],
    },
    "games-like-drift-hunters": {
        "games": ["turbo-drift", "kart-royale", "pelican-ride", "hexgl", "baron", "skyline"],
        "ar_word": "ألعاب مثل درفت هانترز",
        "en_word": "games like Drift Hunters",
        "ar_title": "ألعاب مثل درفت هانترز — ألعاب سيارات وسباق مجانية في المتصفح | MD Nexa",
        "en_title": "Games Like Drift Hunters — Free Car and Racing Games Online | MD Nexa",
        "ar_desc": ("ألعاب مثل درفت هانترز مجانية في المتصفح: دريفت تيربو، كارت رويال، رحلة البجع، هيكس جي إل، "
                    "بارون، وسماء المدينة. سباق وانحراف بنقرة، بدون تحميل وبدون حساب."),
        "en_desc": ("Free games like Drift Hunters: Turbo Drift, Kart Royale, Pelican Coast Ride, HexGL, Baron and Skyline Flight. "
                    "Racing and drifting in the browser, no download, no account."),
        "ar_intro": ("تبحث عن لعبة سيارات ودريفت في المتصفح؟ هذه ست ألعاب سباق من أركيد MD Nexa: دريفت على الأسطح، "
                     "وكارت، وسباق فضائي، وطيران. اختر واحدة وابدأ فورًا على الجوال أو الكمبيوتر."),
        "en_intro": ("Looking for a car or drift game in the browser? These six racing games from the MD Nexa arcade cover "
                     "drifting, kart racing, a space racer and flight. Pick one and start right away on phone or desktop."),
        "ar_faq": [
            ("ما أفضل لعبة مثل درفت هانترز؟",
             "Turbo Drift للدريفت، وKart Royale لسباق الكارت، وHexGL لسباق مستقبلي سريع، وSkyline Flight لعبور البوابات بالطائرة."),
            ("هل الألعاب مجانية وبلا تحميل؟",
             "نعم، كلها في المتصفح بلا تثبيت وبلا حساب."),
            ("هل تعمل على الجوال؟",
             "نعم، باللمس، وبأزرار الأسهم على الكمبيوتر."),
        ],
        "en_faq": [
            ("Which game is most like Drift Hunters?",
             "Turbo Drift for drifting, Kart Royale for kart racing, HexGL for a fast futuristic racer, and Skyline Flight for flying through gates."),
            ("Are they free with no download?",
             "Yes. All of them run in the browser, with no install and no account."),
            ("Do they work on a phone?",
             "Yes, with touch, and with arrow keys on a keyboard."),
        ],
        "ar_picks": [
            ("turbo-drift", "دريفت وانحراف في المتصفح: تحكم بالسيارة وحاول ألا تفقد الطريق."),
            ("kart-royale", "سباق كارت سريع بين المنعطفات."),
            ("hexgl", "سباق مستقبلي بسرعة عالية."),
        ],
        "en_picks": [
            ("turbo-drift", "Drift and slide in the browser: steer the car and try to stay on the road."),
            ("kart-royale", "Fast kart racing through the corners."),
            ("hexgl", "A high-speed futuristic racer."),
        ],
    },
    "games-like-solitaire": {
        "games": ["solitaire", "mahjong-solitaire", "chess", "tic-tac-tactics"],
        "ar_word": "ألعاب مثل السوليتير",
        "en_word": "games like Solitaire",
        "ar_title": "ألعاب مثل السوليتير — ألعاب ورق وطاولة مجانية في المتصفح | MD Nexa",
        "en_title": "Games Like Solitaire — Free Card and Board Games Online | MD Nexa",
        "ar_desc": ("ألعاب مثل السوليتير مجانية في المتصفح: سوليتير الورق، وماهجونج سوليتير، وشطرنج، "
                    "وتكتيك إكس أو. بدون تحميل وبدون حساب، وتعمل على الجوال."),
        "en_desc": ("Free games like Solitaire: classic card solitaire, Mahjong Solitaire, Chess and Tic Tac Tactics. "
                    "No download, no account, plays on phone and desktop."),
        "ar_intro": ("ألعاب ورق وطاولة هادئة تشبه السوليتير، مجانية في المتصفح: رتّب الأوراق، وافتح قطع الماهجونج، "
                     "والعب شطرنج أو إكس أو. تبدأ بنقرة، وتحفظ نتيجتك على جهازك."),
        "en_intro": ("Quiet card and board games like Solitaire, free in the browser: sort the cards, clear the Mahjong tiles, "
                     "and play chess or tic-tac-toe. One tap to start, and your best score stays on your device."),
        "ar_faq": [
            ("هل توجد لعبة سوليتير مجانية في المتصفح؟",
             "نعم. Solitaire للعب الورق الكلاسيكي، وMahjong Solitaire لفتح قطع الماهجونج، مع شطرنج وتكتيك إكس أو."),
            ("هل تحتاج إلى تحميل أو حساب؟",
             "لا. كلها في المتصفح بلا تثبيت وبلا حساب."),
            ("هل تعمل على الجوال؟",
             "نعم، باللمس أو بالسحب."),
        ],
        "en_faq": [
            ("Is there a free Solitaire game in the browser?",
             "Yes. Solitaire for classic card play and Mahjong Solitaire to clear the tiles, plus Chess and Tic Tac Tactics."),
            ("Do I need a download or an account?",
             "No. They all run in the browser, with no install and no account."),
            ("Do they work on a phone?",
             "Yes, with touch or swipe."),
        ],
        "ar_picks": [
            ("solitaire", "سوليتير الورق الكلاسيكي: رتّب الأوراق بأربعة ألوان."),
            ("mahjong-solitaire", "ماهجونج سوليتير: طابق القطع الحرة وافتح اللوح."),
            ("chess", "شطرنج كامل ضد الكمبيوتر أو لاعب آخر."),
        ],
        "en_picks": [
            ("solitaire", "Classic card solitaire: sort the cards into four suits."),
            ("mahjong-solitaire", "Mahjong Solitaire: match free tiles and clear the board."),
            ("chess", "Full chess against the computer or another player."),
        ],
    },
    "games-like-simcity": {
        "games": ["micropolis", "kiosk", "shapez", "node-nine", "cinderwatch"],
        "ar_word": "ألعاب مثل سيم سيتي",
        "en_word": "games like SimCity",
        "ar_title": "ألعاب مثل سيم سيتي — ألعاب بناء وإدارة مجانية في المتصفح | MD Nexa",
        "en_title": "Games Like SimCity — Free City Building and Management Games | MD Nexa",
        "ar_desc": ("ألعاب مثل سيم سيتي مجانية في المتصفح: ميكروبوليس (نسخة سيم سيتي المفتوحة)، الكشك، شايبز، "
                    "العقدة التاسعة، وحراسة الجمر. بناء وإدارة بلا تحميل ولا حساب."),
        "en_desc": ("Free games like SimCity: MicropolisJS (the open-source SimCity), Kiosk, shapez, Node Nine and Cinderwatch. "
                    "Build and manage in the browser, no download, no account."),
        "ar_intro": ("تحب بناء مدينة أو مصنع وإدارة موارده؟ هذه خمس ألعاب مجانية من أركيد MD Nexa: مدينة كاملة في "
                     "MicropolisJS، وكشك تكبره، وخط إنتاج في shapez، واستراتيجية في Node Nine وCinderwatch."),
        "en_intro": ("Enjoy building a city or a factory and managing its resources? These five free games from the MD Nexa arcade "
                     "give you a full city in MicropolisJS, a kiosk to grow in Kiosk, a factory line in shapez, and strategy in Node Nine and Cinderwatch."),
        "ar_faq": [
            ("هل توجد لعبة مثل سيم سيتي مجانية؟",
             "نعم. MicropolisJS نسخة مفتوحة المصدر مستوحاة من سيم سيتي، ومعها Kiosk وشايبز وNode Nine وCinderwatch."),
            ("هل الألعاب مجانية وبلا تحميل؟",
             "نعم، تعمل في المتصفح بلا تثبيت وبلا حساب."),
            ("هل تعمل على الجوال؟",
             "نعم، مع شاشة لمس. شايبز وبعض الألعاب الطويلة أسهل على شاشة كبيرة."),
        ],
        "en_faq": [
            ("Is there a free SimCity-style game?",
             "Yes. MicropolisJS is the open-source city builder inspired by SimCity, with Kiosk, shapez, Node Nine and Cinderwatch."),
            ("Are they free with no download?",
             "Yes. They run in the browser, with no install and no account."),
            ("Do they work on a phone?",
             "Yes, with touch. shapez and some long sessions are easier on a big screen."),
        ],
        "ar_picks": [
            ("micropolis", "مدينة كاملة: طرق وضوء وميزانية ومحاكاة سكان — نسخة سيم سيتي المفتوحة."),
            ("kiosk", "ابدأ بكشك صغير ووسّعه حتى يصير مشروعًا."),
            ("shapez", "خط إنتاج: استخرج الأشكال واصنع منها أشكالًا أعقد."),
        ],
        "en_picks": [
            ("micropolis", "A full city: roads, power, budget and a population simulation — the open-source SimCity."),
            ("kiosk", "Start with a small kiosk and grow it into a business."),
            ("shapez", "A factory line: mine shapes and build them into more complex shapes."),
        ],
    },
    "games-like-doom": {
        "games": ["doom", "one-shot", "void-patrol", "ring-battle"],
        "ar_word": "ألعاب مثل دوم",
        "en_word": "games like Doom",
        "ar_title": "ألعاب مثل دوم — ألعاب تصويب مجانية في المتصفح بلا تحميل | MD Nexa",
        "en_title": "Games Like Doom — Free First-Person Shooter Games Online | MD Nexa",
        "ar_desc": ("ألعاب مثل دوم مجانية في المتصفح: Freedoom (متوافق مع دوم)، One Shot، Void Patrol، Ring Battle. "
                    "تصويب بنقرة، بدون تحميل وبدون حساب."),
        "en_desc": ("Free games like Doom: Freedoom (Doom-compatible), One Shot, Void Patrol and Ring Battle. "
                    "Shooters in the browser, no download, no account."),
        "ar_intro": ("تبحث عن لعبة تصويب مثيرة مثل دوم في المتصفح؟ هذه أربع ألعاب مجانية من أركيد MD Nexa: "
                     "Freedoom النسخة الحرة المتوافقة مع دوم، مع ألعاب تصويب سريعة بنقرة."),
        "en_intro": ("Looking for a shooter like Doom in the browser? These four free games from the MD Nexa arcade include "
                     "Freedoom, the free Doom-compatible game, plus fast one-tap shooters."),
        "ar_faq": [
            ("هل توجد لعبة مثل دوم مجانية في المتصفح؟",
             "نعم. Freedoom لعبة تصويب كاملة متوافقة مع دوم، مع One Shot وVoid Patrol وRing Battle."),
            ("هل تحتاج إلى تحميل أو حساب؟",
             "لا. تعمل في المتصفح بلا تثبيت وبلا حساب."),
            ("هل تعمل على الجوال؟",
             "نعم، لكن التصويب أسهل بالماوس ولوحة المفاتيح."),
        ],
        "en_faq": [
            ("Is there a free Doom-style game in the browser?",
             "Yes. Freedoom is a full Doom-compatible shooter, with One Shot, Void Patrol and Ring Battle."),
            ("Do I need a download or an account?",
             "No. They run in the browser, with no install and no account."),
            ("Do they work on a phone?",
             "Yes, but aiming is easier with a mouse and keyboard."),
        ],
        "ar_picks": [
            ("doom", "Freedoom: لعبة تصويب كاملة من منظور الشخص الأول، متوافقة مع دوم."),
            ("one-shot", "تصويب بنقرة: صوّب على الهدف واهدأ قبل الطلقة."),
            ("void-patrol", "دورية الفراغ: سباق وتصويب ضد أهداف متحركة."),
        ],
        "en_picks": [
            ("doom", "Freedoom: a full first-person shooter, Doom-compatible."),
            ("one-shot", "One-tap shooting: aim at the target and stay calm before the shot."),
            ("void-patrol", "Void Patrol: a fast shooter against moving targets."),
        ],
    },
    "games-like-2048": {
        "games": ["2048", "echo-blocks", "echo-cosmos", "prismfall", "neon-stack", "hexapipes"],
        "ar_word": "ألعاب مثل 2048",
        "en_word": "games like 2048",
        "ar_title": "ألعاب مثل 2048 — ألغاز دمج وأرقام مجانية في المتصفح | MD Nexa",
        "en_title": "Games Like 2048 — Free Merge and Number Puzzle Games | MD Nexa",
        "ar_desc": ("ألعاب مثل 2048 مجانية في المتصفح: 2048 الأصلية، ألغاز دمج المكعبات والكواكب، "
                    "ومطابقة الجواهر. بدون تحميل وبدون حساب."),
        "en_desc": ("Free browser games like 2048: the 2048 sliding puzzle, block and planet merge puzzles, "
                    "and a match-3 game. No download, no account, works on phone and desktop."),
        "ar_intro": ("لعبت 2048 وأعجبك الضغط البسيط والتفكير قبل كل حركة؟ هذه ألعاب مجانية من أركيد MD Nexa "
                     "تشبه 2048 في الفكرة: ألغاز دمج وأرقام ولوحات صغيرة، بلا مؤقت يطاردك."),
        "en_intro": ("Enjoyed 2048 and want another small board that makes you think before every move? "
                     "These free games from the MD Nexa arcade share the idea: merge and number puzzles that wait for you."),
        "ar_faq": [
            ("ما هي أفضل لعبة مثل 2048؟",
             "ECHO: Cosmos تدمج الكواكب في جرة زجاجية، وECHO: Blocks لوحة 8x8 بمكعبات نيون، و2048 نفسها موجودة مجانًا. ابدأ بـ 2048 إن كان لديك دقيقتان."),
            ("هل ألعاب 2048 مجانية؟",
             "نعم، كلها مجانية في المتصفح، بلا تحميل وبلا حساب."),
            ("هل تُلعب على الجوال؟",
             "نعم، باللمس أو بالسحب، وعلى الكمبيوتر بلوحة المفاتيح."),
        ],
        "en_faq": [
            ("Which game is most like 2048?",
             "ECHO: Cosmos merges planets in a glass jar, ECHO: Blocks is an 8x8 neon tile board, and 2048 itself is free here. Start with 2048 if you have two minutes."),
            ("Are these 2048-style games free?",
             "Yes. All of them are free in the browser, with no download and no account."),
            ("Do they play on a phone?",
             "Yes, with touch or swipe, and with the keyboard on desktop."),
        ],
        "ar_picks": [
            ("2048", "اللعبة الأصلية: لوحة 4×4، اسحب وادمج حتى تصل إلى 2048."),
            ("echo-blocks", "لوحة 8×8 من مكعبات النيون: املأ الصفوف والأعمدة وسلسل الدمج."),
            ("echo-cosmos", "ادمج الكواكب من أصغرها حتى تصل إلى الشمس دون أن تتجاوز الخط."),
        ],
        "en_picks": [
            ("2048", "The original: a 4x4 board, swipe and merge until you reach 2048."),
            ("echo-blocks", "An 8x8 neon block board: fill rows and columns and chain merges."),
            ("echo-cosmos", "Merge planets from the smallest up to the Sun without crossing the line."),
        ],
    },
}


def page(slug, topic, lang, rows_by_slug, ar_names):
    t = G.ARtext if lang == "ar" else G.EN
    games = [rows_by_slug[s] for s in topic["games"] if s in rows_by_slug]
    n = len(games)
    arcade = "/ar/play/" if lang == "ar" else "/play/"
    canonical = BASE + arcade + slug + "/"
    other = BASE + ("/play/" if lang == "ar" else "/ar/play/") + slug + "/"
    title = topic["ar_title"] if lang == "ar" else topic["en_title"]
    desc = topic["ar_desc"] if lang == "ar" else topic["en_desc"]
    word = topic["ar_word"] if lang == "ar" else topic["en_word"]
    intro = topic["ar_intro"] if lang == "ar" else topic["en_intro"]
    faqs = topic["ar_faq"] if lang == "ar" else topic["en_faq"]
    picks = topic["ar_picks"] if lang == "ar" else topic["en_picks"]

    ld = [
        {"@context": "https://schema.org", "@type": "CollectionPage",
         "name": word, "description": desc, "url": canonical, "inLanguage": lang,
         "isPartOf": {"@type": "WebSite", "name": "MD Nexa", "url": BASE + "/"},
         "mainEntity": {"@type": "ItemList", "numberOfItems": n,
                        "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                             "name": ar_names.get(g["slug"], g["title"]) if lang == "ar" else g["title"],
                                             "url": BASE + arcade + g["slug"] + "/"}
                                            for i, g in enumerate(games)]}},
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                        for q, a in faqs]},
        {"@context": "https://schema.org", "@type": "BreadcrumbList",
         "itemListElement": [
             {"@type": "ListItem", "position": 1, "name": "MD Nexa", "item": BASE + "/"},
             {"@type": "ListItem", "position": 2, "name": "Free games" if lang == "en" else "ألعاب مجانية",
              "item": BASE + arcade},
             {"@type": "ListItem", "position": 3, "name": word, "item": canonical}]},
    ]
    alts = [("ar", BASE + "/ar/play/" + slug + "/"), ("en", BASE + "/play/" + slug + "/"),
            ("x-default", BASE + "/play/" + slug + "/")]
    out = [G.head(lang, title=title, desc=desc, keywords=word + ", free games, browser games, no download, MD Nexa",
                  canonical=canonical, alts=alts, ld=ld, indexable=True)]

    picks_html = ""
    for i, (pslug, note) in enumerate(picks):
        g = rows_by_slug.get(pslug)
        if not g:
            continue
        name = ar_names.get(pslug, g["title"]) if lang == "ar" else g["title"]
        picks_html += ('<a class="card" href="%s%s/"><img src="/play/covers/%s.webp" alt="%s" loading="lazy" '
                       'decoding="async" width="480" height="360" '
                       'onerror="if(this.src.endsWith(&apos;.jpg&apos;))this.remove();else this.src=this.src.replace(&apos;.webp&apos;,&apos;.jpg&apos;)">'
                       '<span class="t"><b>%d. %s</b><p>%s</p></span></a>'
                       % (arcade, pslug, pslug, esc(name), i + 1, esc(name), esc(note)))
    cards = "".join(G.card(g, lang, ar_names) for g in games)
    faq_html = "".join("<p><b>%s</b>%s</p>" % (esc(q), esc(a)) for q, a in faqs)
    # Other "like" pages + genre hubs for internal links.
    other_links = "".join(
        '<a href="%s%s/">%s</a>' % (arcade, s, (v["ar_word"] if lang == "ar" else v["en_word"]))
        for s, v in TOPICS.items() if s != slug)
    genres = "".join(
        '<a href="%s%s/">%s</a>' % (arcade, s, a if lang == "ar" else e)
        for k, (s, e, a) in G.CATS.items()
        if any(g["category"] == k for g in games))
    if lang == "ar":
        cross = ('<a href="%s" hreflang="en" lang="en">English</a>' % other)
        h_how = "أفضل الخيارات"
        h_all = "كل الألعاب في القائمة (%d)" % n
        h_faq = "أسئلة"
        h_more = "تصفّح المزيد"
        h_genres = "حسب التصنيف"
        crumb2 = "ألعاب مجانية"
    else:
        cross = ('<a href="%s" hreflang="ar" lang="ar">العربية</a>' % other)
        h_how = "Top picks"
        h_all = "All %d games on this page" % n
        h_faq = "Questions"
        h_more = "More"
        h_genres = "By genre"
        crumb2 = "Free games"

    out.append(f"""<body class="arcade arcade-genre">
<main class="wrap">
<div class="top"><a class="brand" href="{arcade}" title="Back to the arcade"><img class="blogo" src="/assets/logo-badge.svg" alt="" width="26" height="26">MD Nexa</a>
<nav><a href="{arcade}">{esc(t['arcade'])}</a>
<a href="/{'ar/play/' if lang == 'ar' else 'play/'}offline-games/">{'تعمل بدون إنترنت' if lang == 'ar' else 'Works offline'}</a>
{cross}</nav></div>

<nav class="crumbs" aria-label="breadcrumb"><a href="/">MD Nexa</a><span>·</span>
<a href="{arcade}">{esc(t['arcade'])}</a><span>·</span><span>{esc(word)}</span></nav>

<header class="hero">
<p class="eyebrow"><i></i>{'ألعاب مجانية في المتصفح' if lang == 'ar' else 'Free browser games'}</p>
<h1>{esc(word)}</h1>
<p class="lead">{esc(intro)}</p>
<div class="stats"><div class="stat"><b>{n}</b>{'لعبة' if lang == 'ar' else 'games'}</div>
<div class="stat"><b>0</b>{'تحميل' if lang == 'ar' else 'downloads'}</div>
<div class="stat"><b>1</b>{'نقرة للعب' if lang == 'ar' else 'tap to play'}</div>
<div class="stat"><b>{'عربي' if lang == 'ar' else 'AR'}</b>{'واجهة كاملة' if lang == 'ar' else 'also in Arabic'}</div></div>
</header>

<h2>{esc(h_how)}</h2>
<div class="picks">{picks_html}</div>

<h2>{esc(h_all)}</h2>
<div class="grid">{cards}</div>

<h2>{esc(h_faq)}</h2>
<div class="faq">{faq_html}
<p style="margin:0;font-size:13px;color:#7c87a4">{esc(t['note'])}</p></div>

{f'<h2>{esc(h_more)}</h2><div class="genres">{other_links}</div>' if other_links else ''}

<h2>{esc(h_genres)}</h2>
<div class="genres">{genres}</div>

<footer><a href="/">{t['home']}</a> · <a href="{arcade}">{esc(t['arcade'])}</a> · {cross}</footer>
</main>
<script src="/play/points.js" defer></script>
</body>
</html>""")
    return "".join(out)


def main():
    rows = [g for g in json.loads((PLAY / "games.json").read_text(encoding="utf-8"))
            if (PLAY / g["slug"] / "play" / "index.html").exists() or (PLAY / g["slug"] / "index.html").exists()]
    rows_by_slug = {g["slug"]: g for g in rows}
    from i18n_ar import GAMES as ARG
    ar_names = {k: v[0] for k, v in ARG.items()}
    for slug, topic in TOPICS.items():
        for lang, folder in (("en", PLAY), ("ar", AR)):
            d = folder / slug
            d.mkdir(parents=True, exist_ok=True)
            (d / "index.html").write_text(page(slug, topic, lang, rows_by_slug, ar_names), encoding="utf-8")
        print("like page:", slug, "games:", len(topic["games"]))


if __name__ == "__main__":
    main()
