#!/usr/bin/env python3
"""Build the "games like ..." landing pages in both languages.

    play/<slug>/index.html        English, e.g. /play/games-like-tetris/
    ar/play/<slug>/index.html     Arabic,  e.g. /ar/play/games-like-tetris/

Each page answers one big search ("games like Minecraft", "ألعاب مثل ماين كرافت")
with free browser games that already live in the arcade, and links to them.

The same run also puts a link to every like page in the genre row of both arcade
home pages (play/index.html and ar/play/index.html), so nobody has to edit them
by hand when a topic is added.

    python3 tools/build_like_pages.py
"""
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAY = ROOT / "play"
AR = ROOT / "ar" / "play"
BASE = "https://mdnexa.online"
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "arcade_games"))
import build_genres as G  # noqa: E402

esc = html.escape

# slug -> games + one block per language: word, title, desc, intro, faq, picks
TOPICS = {
    'games-like-kingdom-rush': {
        'games': ['cinderwatch', 'node-nine'],
        'en': {
            'word': 'games like Kingdom Rush',
            'title': 'Games Like Kingdom Rush — Free Tower Defence Games in Your Browser | MD Nexa',
            'desc': 'Free tower defence games like Kingdom Rush: Cinderwatch (3D, four towers, five lands) and Node Nine, a neon defence on a circuit board. No download, no account.',
            'intro': 'Looking for a tower defence that fits in a browser tab? Two free games from the MD Nexa arcade follow the Kingdom Rush idea: place towers along the road, upgrade them between waves, and watch what gets through. One click to start, no install and no account.',
            'faq': [('Is there a free game like Kingdom Rush in the browser?',
                     'Yes. Cinderwatch is a 3D tower defence with four towers, twenty kinds of monster and five lands. Node Nine is a neon tower defence on a circuit board with four sentries and three levels each.'),
                    ('Do these tower defence games need a download or an account?',
                     'No. Both run in the browser tab, with no install and no account. Progress stays on the device.'),
                    ('Do they work on a phone?',
                     'Both open in a modern phone browser. Cinderwatch is a 3D game and plays best on a computer or a tablet.')],
            'picks': [('cinderwatch',
                       'A 3D tower defence: four towers, twenty monster types and five lands, with an AI commander you can take over from.'),
                      ('node-nine',
                       'A neon tower defence on a circuit board: four sentries, three levels each and a swarm that never stops.')]},
        'ar': {'word': 'ألعاب مثل Kingdom Rush',
               'title': 'ألعاب مثل Kingdom Rush — ألعاب دفاع عن الأبراج مجانية في المتصفح | MD Nexa',
               'desc': 'ألعاب دفاع عن الأبراج مثل Kingdom Rush مجانية في المتصفح: Cinderwatch بثلاثة أبعاد وأربعة أبراج وخمس أراضٍ، وNode Nine على لوحة دائرة نيون. بدون تحميل وبدون حساب.',
               'intro': 'تبحث عن لعبة دفاع عن الأبراج تعمل في المتصفح؟ لعبتان مجانيتان من أركيد MD Nexa تسيران على فكرة Kingdom Rush: ضع الأبراج على الطريق، وطوّرها بين الموجات، وشاهد ما ينجح في العبور. بضغطة واحدة، بلا تثبيت وبلا حساب.',
               'faq': [('هل توجد لعبة مثل Kingdom Rush مجانية في المتصفح؟',
                        'نعم. Cinderwatch دفاع عن الأبراج بثلاثة أبعاد بأربعة أبراج وعشرين نوعًا من الوحوش وخمس أراضٍ، وNode Nine دفاع نيون على لوحة دائرة بأربع نقاط مراقبة وثلاثة مستويات لكل منها.'),
                       ('هل تحتاج ألعاب الدفاع عن الأبراج إلى تحميل أو حساب؟',
                        'لا. كلتاهما تعملان في تبويب المتصفح، بلا تثبيت وبلا حساب، والتقدم يبقى على الجهاز.'),
                       ('هل تعملان على الهاتف؟',
                        'تفتحان في متصفح الهاتف الحديث. Cinderwatch لعبة ثلاثية الأبعاد وتلعب أفضل على حاسوب أو جهاز لوحي.')],
               'picks': [('cinderwatch',
                          'دفاع عن الأبراج بثلاثة أبعاد: أربعة أبراج وعشرون نوعًا من الوحوش وخمس أراضٍ، مع قائد ذكاء اصطناعي يمكنك تولّي قيادته.'),
                         ('node-nine',
                          'دفاع نيون على لوحة دائرة: أربع نقاط مراقبة وثلاثة مستويات لكل منها وسرب لا يتوقف.')]}
    },
    'games-like-geometry-dash': {
        'games': ['neon-runner', 'level-liar', 'flip-rush', 'neon-vortex'],
        'en': {
            'word': 'games like Geometry Dash',
            'title': 'Games Like Geometry Dash — Free Neon Runner and Jump Games | MD Nexa',
            'desc': 'Free games like Geometry Dash: a rooftop runner with a double jump, a 100-room trap platformer, a gravity-flip runner and a neon tunnel run. No download, no account.',
            'intro': 'Want a fast one-tap runner like Geometry Dash? These four games run in the browser: jump and double jump over a neon city, flip between floor and ceiling, thread a spinning neon tunnel, or work through 100 rooms where the floor and the door lie.',
            'faq': [
                ('Is there a free game like Geometry Dash in the browser?',
                 'Yes. Neon Runner, Flip Rush, Neon Vortex and Level Liar are free browser games with one-tap or simple controls and fast restarts.'),
                ('Which one is closest to Geometry Dash?',
                 'Flip Rush is a one-tap runner where each tap flips gravity. Neon Runner and Neon Vortex are fast timed runs, and Level Liar adds 100 trap rooms to learn.'),
                ('Do they work on a phone?',
                 'Yes. All four use taps or drags, so they work with touch and with a keyboard.'),
            ],
            'picks': [
                ('neon-runner', 'A rooftop run over a neon city: jump, double jump and dodge spikes.'),
                ('flip-rush', 'A one-tap endless runner: each tap flips gravity between floor and ceiling.'),
                ('level-liar', 'A 100-room trap platformer where the floor, the door and the signs lie.'),
                ('neon-vortex', 'A 3D tunnel runner: spin around a neon tube and thread the gaps.'),
            ],
        },
        'ar': {
            'word': 'ألعاب مثل جيومتري داش',
            'title': 'ألعاب مثل جيومتري داش — ألعاب جري وقفز نيون مجانية في المتصفح | MD Nexa',
            'desc': 'ألعاب مثل جيومتري داش مجانية في المتصفح: عدّاء فوق سطح مدينة نيون بقفزة مزدوجة، ومنصات فخّ من 100 غرفة، وقلب للجاذبية، ونفق نيون. بدون تحميل وبدون حساب.',
            'intro': 'تبحث عن لعبة جري سريعة بضغطة واحدة مثل جيومتري داش؟ هذه أربع ألعاب تعمل في المتصفح: اقفز فوق مدينة نيون، أو اقلب الجاذبية بين الأرض والسقف، أو دُر داخل نفق نيون، أو تجاوز 100 غرفة تخدعك أرضها وبابها.',
            'faq': [
                ('هل توجد لعبة مثل جيومتري داش مجانية في المتصفح؟',
                 'نعم. عدّاء النيون، وفلب رش، والدوّامة النيون، والمستوى الكاذب ألعاب مجانية في المتصفح بتحكم بسيط وإعادة سريعة.'),
                ('أيّها أقرب إلى جيومتري داش؟',
                 'فلب رش لعبة جري لا نهائية بضغطة واحدة تقلب الجاذبية في كل ضغطة. وعدّاء النيون والدوّامة النيون جري سريع، والمستوى الكاذب يضيف 100 غرفة فخّ.'),
                ('هل تعمل على الجوال؟',
                 'نعم. الأربع تعمل باللمس وبالضغط على الشاشة، وتعمل أيضًا بلوحة المفاتيح.'),
            ],
            'picks': [
                ('neon-runner', 'جري فوق أسطح مدينة نيون: قفزة وقفزة مزدوجة وتفادٍ للأشواك.'),
                ('flip-rush', 'جري لا نهائي بضغطة واحدة: كل ضغطة تقلب الجاذبية بين الأرض والسقف.'),
                ('level-liar', 'منصات فخّ من 100 غرفة: الأرض تختفي والباب يهرب واللافتات تكذب.'),
                ('neon-vortex', 'عدّاء داخل نفق نيون ثلاثي الأبعاد: دُر حول الأنبوب واعبر الفتحات.'),
            ],
        },
    },
    'games-like-plants-vs-zombies': {
        'games': ['cinderwatch', 'node-nine', 'emberhold'],
        'en': {
            'word': 'games like Plants vs Zombies',
            'title': 'Games Like Plants vs Zombies — Free Tower Defense Games Online | MD Nexa',
            'desc': 'Free tower defense games like Plants vs Zombies: a 3D defence with four towers and twenty monsters, a neon circuit-board defence and a reactor hold. No download, no account.',
            'intro': 'Want a tower defense game like Plants vs Zombies? Cinderwatch puts four towers and twenty kinds of monster across five lands. Node Nine is a neon defence on a circuit board, and Emberhold asks you to hold the last burning reactor through endless waves.',
            'faq': [
                ('Is there a free tower defense game like Plants vs Zombies online?',
                 'Yes. Cinderwatch, Node Nine and Emberhold are free tower defense games that run in the browser.'),
                ('Which one is closest to Plants vs Zombies?',
                 'Cinderwatch: you place four kinds of tower on five lands and pick the right mix for each wave of twenty monster types.'),
                ('Do I need a download or an account?',
                 'No. All three run in the browser, with no install and no account.'),
            ],
            'picks': [
                ('cinderwatch', 'A 3D tower defense: four towers, twenty monsters and five lands.'),
                ('node-nine', 'A neon tower defense on a circuit board: four sentries, three levels each.'),
                ('emberhold', 'Hold the last burning reactor through endless waves with three weapons.'),
            ],
        },
        'ar': {
            'word': 'ألعاب مثل بلانتس ضد زومبي',
            'title': 'ألعاب مثل بلانتس ضد زومبي — ألعاب دفاع عن الأبراج مجانية في المتصفح | MD Nexa',
            'desc': 'ألعاب دفاع عن الأبراج مثل بلانتس ضد زومبي، مجانية في المتصفح: دفاع ثلاثي الأبعاد بأربعة أبراج وعشرين وحشًا، ودفاع نيون على لوحة دوائر، وحماية مفاعل. بدون تحميل وبدون حساب.',
            'intro': 'تبحث عن لعبة دفاع عن الأبراج مثل بلانتس ضد زومبي؟ حراسة الجمر فيها أربعة أبراج وعشرون نوعًا من الوحوش على خمس أراضٍ. والعقدة التاسعة دفاع نيون على لوحة دوائر، وإمبرهولد يطلب منك حماية آخر مفاعل عبر موجات لا تنتهي.',
            'faq': [
                ('هل توجد لعبة دفاع عن الأبراج مجانية مثل بلانتس ضد زومبي في المتصفح؟',
                 'نعم. حراسة الجمر والعقدة التاسعة وإمبرهولد ألعاب دفاع عن الأبراج مجانية في المتصفح.'),
                ('أيّها أقرب إلى بلانتس ضد زومبي؟',
                 'حراسة الجمر: تضع أربعة أنواع من الأبراج على خمس أراضٍ، وتختار الخلط الصحيح لكل موجة من عشرين نوعًا من الوحوش.'),
                ('هل تحتاج إلى تحميل أو حساب؟',
                 'لا. الثلاث تعمل في المتصفح بلا تثبيت وبلا حساب.'),
            ],
            'picks': [
                ('cinderwatch', 'دفاع عن الأبراج ثلاثي الأبعاد: أربعة أبراج وعشرون وحشًا وخمس أراضٍ.'),
                ('node-nine', 'دفاع نيون على لوحة دوائر: أربع وحدات بثلاثة مستويات لكل واحدة.'),
                ('emberhold', 'احمِ آخر مفاعل عبر موجات لا تنتهي بثلاثة أسلحة.'),
            ],
        },
    },
    'games-like-cookie-clicker': {
        'games': ['foundry', 'space-company', 'antimatter-dimensions'],
        'en': {
            'word': 'games like Cookie Clicker',
            'title': 'Games Like Cookie Clicker — Free Idle and Clicker Games Online | MD Nexa',
            'desc': 'Free idle games like Cookie Clicker: a foundry with eight machines, a space company that mines for you, and one of the deepest idle games ever made. Runs while the page is closed.',
            'intro': 'Want an idle game like Cookie Clicker? Foundry starts with a tap and grows to eight machines that keep producing. Space Company moves your mining operation from mine to planet, and Antimatter Dimensions turns eight dimensions into hundreds of hours of progress.',
            'faq': [
                ('Is there a free idle game like Cookie Clicker?',
                 'Yes. Foundry, Space Company and Antimatter Dimensions are free browser idle games: they keep earning while the page is closed.'),
                ('Do idle games keep running when I close the tab?',
                 'Foundry keeps producing ore while the page is closed, and Space Company saves your progress in the browser. Come back later and collect.'),
                ('Do I need an account?',
                 'No. Your progress stays in your browser on your device.'),
            ],
            'picks': [
                ('foundry', 'An idle game with eight machines, a tap upgrade and ore that arrives while you are away.'),
                ('space-company', 'A deep idle game: mine metal, build machines, research and move to another planet.'),
                ('antimatter-dimensions', 'Eight dimensions that buy each other, then boosts, galaxies and resets.'),
            ],
        },
        'ar': {
            'word': 'ألعاب مثل كوكي كليكر',
            'title': 'ألعاب مثل كوكي كليكر — ألعاب خمول ونقر مجانية في المتصفح | MD Nexa',
            'desc': 'ألعاب خمول مثل كوكي كليكر، مجانية في المتصفح: مسبك بثماني آلات، وشركة فضاء تستخرج لك المعدن، ومن أعمق ألعاب الخمول. تعمل وصفحة اللعبة مغلقة.',
            'intro': 'تبحث عن لعبة خمول مثل كوكي كليكر؟ المسبك تبدأ بنقرة وتكبر إلى ثماني آلات تنتج وحدها. وشركة الفضاء تنقل عمليتك من منجم إلى كوكب، وأبعاد المادة المضادة تحوّل ثمانية أبعاد إلى مئات الساعات من التقدّم.',
            'faq': [
                ('هل توجد لعبة خمول مجانية مثل كوكي كليكر؟',
                 'نعم. المسبك وشركة الفضاء وأبعاد المادة المضادة ألعاب خمول مجانية في المتصفح: تنتج وهي مغلقة.'),
                ('هل تستمر ألعاب الخمول عندما أغلق الصفحة؟',
                 'المسبك يبقي إنتاج الخام حتى وصفحة اللعبة مغلقة، وشركة الفضاء تحفظ تقدّمك في متصفحك. ارجع لاحقًا واجمع.'),
                ('هل أحتاج إلى حساب؟',
                 'لا. تقدّمك يبقى في متصفحك على جهازك.'),
            ],
            'picks': [
                ('foundry', 'لعبة خمول بثماني آلات وترقية نقر وخام يصل حتى وأنت بعيد.'),
                ('space-company', 'لعبة خمول عميقة: استخرج المعدن وابنِ الآلات وابحث وانتقل إلى كوكب آخر.'),
                ('antimatter-dimensions', 'ثمانية أبعاد ينتج كل منها الذي قبله، ثم تعزيزات ومجرات وإعادة تشغيل.'),
            ],
        },
    },
    'games-like-asphalt': {
        'games': ['kart-royale', 'hexgl', 'turbo-drift'],
        'en': {
            'word': 'games like Asphalt',
            'title': 'Games Like Asphalt — Free 3D Racing Games Online | MD Nexa',
            'desc': 'Free racing games like Asphalt: a 3D kart racer with drifts and items, an anti-gravity sky racer, and a neon highway drift run. No download, no account.',
            'intro': 'Want a fast racing game like Asphalt? Kart Royale is a 3D kart race against seven rivals with drifts, mini-turbos and items. HexGL is an anti-gravity racer on a sky track, and Turbo Drift is a neon highway where drifting fills your nitro.',
            'faq': [
                ('Is there a free racing game like Asphalt in the browser?',
                 'Yes. Kart Royale, HexGL and Turbo Drift are free 3D racing games that run in the browser.'),
                ('Which one has drifting and nitro?',
                 'Turbo Drift: weave through traffic, fill the nitro by drifting, then boost. Kart Royale also gives you mini-turbos when you drift.'),
                ('Do they work on a phone?',
                 'HexGL and Kart Royale play best with a keyboard. Turbo Drift works with touch, and a bigger screen helps.'),
            ],
            'picks': [
                ('kart-royale', 'A 3D kart racer: drift for mini-turbos, use items and beat seven rivals.'),
                ('hexgl', 'An anti-gravity racer on a sky track with boost pads and lap times.'),
                ('turbo-drift', 'Weave through traffic on a neon highway and bank nitro by drifting.'),
            ],
        },
        'ar': {
            'word': 'ألعاب مثل أسفلت',
            'title': 'ألعاب مثل أسفلت — ألعاب سباق ثلاثية الأبعاد مجانية في المتصفح | MD Nexa',
            'desc': 'ألعاب سباق مثل أسفلت، مجانية في المتصفح: سباق كارت ثلاثي الأبعاد بانزلاق وعناصر، وسباق مضاد للجاذبية في السماء، وطريق نيون سريع. بدون تحميل وبدون حساب.',
            'intro': 'تبحث عن لعبة سباق سريعة مثل أسفلت؟ كارت رويال سباق كارت ثلاثي الأبعاد أمام سبعة خصوم مع انزلاق وتيربو مصغّر وعناصر. وهيكس جي إل سباق مضاد للجاذبية على مسار في السماء، ودريفت تيربو طريق نيون يملأ النيترو بالانزلاق.',
            'faq': [
                ('هل توجد لعبة سباق مجانية مثل أسفلت في المتصفح؟',
                 'نعم. كارت رويال وهيكس جي إل ودريفت تيربو ألعاب سباق ثلاثية الأبعاد مجانية في المتصفح.'),
                ('أيّها فيه انزلاق ونيترو؟',
                 'دريفت تيربو: اشق بين السيارات، واملأ النيترو بالانزلاق، ثم انطلق. وكارت رويال يعطيك تيربو مصغّرًا عند الانزلاق أيضًا.'),
                ('هل تعمل على الجوال؟',
                 'هيكس جي إل وكارت رويال أفضل بلوحة المفاتيح. ودريفت تيربو يعمل باللمس، والشاشة الكبيرة تساعد.'),
            ],
            'picks': [
                ('kart-royale', 'سباق كارت ثلاثي الأبعاد: انزلق لتحصل على تيربو مصغّر واستخدم العناصر وتجاوز سبعة خصوم.'),
                ('hexgl', 'سباق مضاد للجاذبية على مسار في السماء مع معزّزات سرعة وأزمنة لفّات.'),
                ('turbo-drift', 'اشق بين السيارات على طريق نيون واملأ النيترو بالانزلاق.'),
            ],
        },
    },
    'games-like-chess': {
        'games': ['chess', 'tic-tac-tactics', 'mahjong-solitaire'],
        'en': {
            'word': 'games like Chess',
            'title': 'Games Like Chess — Free Board and Strategy Games Online | MD Nexa',
            'desc': 'Free board and thinking games like Chess: a full game against the computer with five levels, tic-tac-toe with an unbeatable hard AI, and Mahjong Solitaire. No download, no account.',
            'intro': 'Want a board game like Chess you can play alone? Chess here is a full game against the computer with five search depths, from friendly to punishing. Tic Tac Tactics adds a small board with an unbeatable hard AI, and Mahjong Solitaire is a tile-matching classic for a longer sit.',
            'faq': [
                ('Can I play chess against the computer for free?',
                 'Yes. Chess is a full game against the computer: you play White, drag to move, and five search depths set how hard it plays.'),
                ('Is there a smaller thinking game like tic-tac-toe?',
                 'Yes. Tic Tac Tactics has nine squares, three difficulties, and an AI on hard that has never lost a game.'),
                ('Do I need an account?',
                 'No. All three run in the browser, with no install and no account.'),
            ],
            'picks': [
                ('chess', 'Full chess against the computer with five search depths, from friendly to punishing.'),
                ('tic-tac-tactics', 'Nine squares, three difficulties and an AI on hard that never lost a game.'),
                ('mahjong-solitaire', 'Classic mahjong solitaire: 144 tiles, hints, undo and several layouts.'),
            ],
        },
        'ar': {
            'word': 'ألعاب مثل الشطرنج',
            'title': 'ألعاب مثل الشطرنج — ألعاب طاولة وتفكير مجانية في المتصفح | MD Nexa',
            'desc': 'ألعاب طاولة وتفكير مثل الشطرنج، مجانية في المتصفح: مباراة كاملة أمام الحاسوب بخمسة مستويات، وإكس أو بذكاء لا يخسر على الصعب، وماهجونغ سوليتير. بدون تحميل وبدون حساب.',
            'intro': 'تبحث عن لعبة طاولة مثل الشطرنج تلعبها وحدك؟ الشطرنج هنا مباراة كاملة أمام الحاسوب بخمسة مستويات بحث، من ودود إلى قاسٍ. وتكتيك إكس أو يضيف لوحة صغيرة بذكاء لا يُهزم على الصعب، وماهجونغ سوليتير لعبة مطابقة بلاطات كلاسيكية لوقت أطول.',
            'faq': [
                ('هل يمكنني لعب الشطرنج أمام الحاسوب مجانًا؟',
                 'نعم. الشطرنج مباراة كاملة أمام الحاسوب: تلعب بالأبيض، وتسحب القطعة لتحريكها، وخمسة مستويات بحث تحدد صعوبة الخصم.'),
                ('هل توجد لعبة تفكير أصغر مثل إكس أو؟',
                 'نعم. تكتيك إكس أو فيه تسع خانات وثلاثة مستويات، وذكاء اصطناعي على الصعب لم يخسر قط.'),
                ('هل أحتاج إلى حساب؟',
                 'لا. الثلاث تعمل في المتصفح بلا تثبيت وبلا حساب.'),
            ],
            'picks': [
                ('chess', 'مباراة شطرنج كاملة أمام الحاسوب بخمسة مستويات بحث، من ودود إلى قاسٍ.'),
                ('tic-tac-tactics', 'تسع خانات وثلاثة مستويات وذكاء اصطناعي على الصعب لم يخسر قط.'),
                ('mahjong-solitaire', 'ماهجونغ سوليتير الكلاسيكية: 144 بلاطة وتلميح وتراجع وخرائط متعددة.'),
            ],
        },
    },
    'games-like-8-ball-pool': {
        'games': ['classic-pool', 'neon-bowling', 'brick-breaker'],
        'en': {
            'word': 'games like 8 Ball Pool',
            'title': 'Games Like 8 Ball Pool — Free Pool and Ball Games Online | MD Nexa',
            'desc': 'Free games like 8 Ball Pool: an eight-ball pool table with real cue physics, a neon bowling lane and a brick breaker. No download, no account.',
            'intro': 'Looking for a pool game in the browser? Classic Pool is a free eight-ball table with real cue physics, spin and a computer opponent. Neon Bowling and Brick Breaker add two more ball games for a short break.',
            'faq': [
                ('Is there a free 8 Ball Pool-style game?',
                 'Yes. Classic Pool is a free eight-ball table with real cue physics, spin you can put on the ball, and a computer opponent.'),
                ('Do I need a download or an account?',
                 'No. The games run in the browser, with no install and no account.'),
                ('Do they work on a phone?',
                 'Yes, with touch. Aiming a shot is easier on a bigger screen.'),
            ],
            'picks': [
                ('classic-pool', 'An eight-ball table with real cue physics, spin and a computer opponent.'),
                ('neon-bowling', 'Drag to set the angle and power, then let the pins fall.'),
                ('brick-breaker', 'A paddle, a ball and a wall of neon bricks.'),
            ],
        },
        'ar': {
            'word': 'ألعاب مثل 8 بول بول',
            'title': 'ألعاب مثل 8 بول بول — ألعاب بلياردو وكرة مجانية في المتصفح | MD Nexa',
            'desc': 'ألعاب مثل 8 بول بول مجانية في المتصفح: طاولة بلياردو ثماني الكرات بفيزياء حقيقية، وبولينج النيون، وكاسر الطوب. بدون تحميل وبدون حساب.',
            'intro': 'تبحث عن لعبة بلياردو في المتصفح؟ بلياردو كلاسيكي طاولة ثماني كرات مجانية بفيزياء حقيقية ودوران للكرة وخصم كمبيوتر. ومعها بولينج النيون وكاسر الطوب للاستراحة القصيرة.',
            'faq': [
                ('هل توجد لعبة بلياردو مجانية في المتصفح؟',
                 'نعم. بلياردو كلاسيكي طاولة ثماني كرات مجانية بفيزياء حقيقية ودوران للكرة وخصم كمبيوتر، ومعها بولينج النيون وكاسر الطوب.'),
                ('هل تحتاج إلى تحميل أو حساب؟',
                 'لا. تعمل في المتصفح بلا تثبيت وبلا حساب.'),
                ('هل تعمل على الجوال؟',
                 'نعم، باللمس. وتصويب الكرة أسهل على شاشة كبيرة.'),
            ],
            'picks': [
                ('classic-pool', 'طاولة ثماني كرات بفيزياء حقيقية ودوران للكرة وخصم كمبيوتر.'),
                ('neon-bowling', 'اسحب لتحدد الزاوية والقوة ثم اترك الكرات تسقط.'),
                ('brick-breaker', 'مضرب وكرة وجدار من طوب النيون.'),
            ],
        },
    },
    'games-like-wordle': {
        'games': ['kalima', 'trivault', 'md-darkflow'],
        'en': {
            'word': 'games like Wordle',
            'title': 'Games Like Wordle — Free Word and Daily Puzzle Games | MD Nexa',
            'desc': 'Free games like Wordle: Kalima, an Arabic word game with six tries, a daily trivia run and a daily arrow puzzle. No download, no account.',
            'intro': 'Looking for a word puzzle like Wordle? Kalima is our Arabic word game: one letter at a time, six tries, and everyday words. Trivault and MD Darkflow add two more daily brain games.',
            'faq': [
                ('Is there a free Wordle-style game in Arabic?',
                 'Yes. Kalima is our Arabic word game: guess the word one letter at a time in six tries.'),
                ('Do I need a download or an account?',
                 'No. The games run in the browser, free, with no install and no account.'),
                ('Is there a new puzzle for each day?',
                 'Trivault gives everyone the same five questions each day, and MD Darkflow has a daily challenge. Kalima gives you a word to work out in six tries.'),
            ],
            'picks': [
                ('kalima', 'An Arabic word game: one letter at a time and six tries.'),
                ('trivault', 'A daily trivia run: five questions and twenty seconds each.'),
                ('md-darkflow', 'A neon arrow puzzle with 100 levels and a daily challenge.'),
            ],
        },
        'ar': {
            'word': 'ألعاب مثل ووردل',
            'title': 'ألعاب مثل ووردل — ألعاب كلمات وألغاز يومية مجانية بالعربية | MD Nexa',
            'desc': 'ألعاب مثل ووردل مجانية في المتصفح: كلمة، لعبة الكلمات العربية بست محاولات، وأسئلة يومية، وألغاز أسهم بتحدٍ يومي. بدون تحميل وبدون حساب.',
            'intro': 'تبحث عن لعبة كلمات مثل ووردل؟ «كلمة» هي لعبة الكلمات العربية من صنعنا: حرف واحد في كل مرة، ست محاولات، وكلمات من الحياة اليومية. ومعها Trivault وMD Darkflow لتحدٍ يومي.',
            'faq': [
                ('هل توجد لعبة مثل ووردل بالعربية؟',
                 'نعم. «كلمة» لعبة كلمات عربية: خمّن الكلمة حرفًا واحدًا في كل مرة خلال ست محاولات.'),
                ('هل تحتاج إلى تحميل أو حساب؟',
                 'لا. الألعاب مجانية في المتصفح، بلا تثبيت وبلا حساب.'),
                ('هل يوجد لغز جديد كل يوم؟',
                 'Trivault يعرض نفس الأسئلة الخمسة على الجميع كل يوم، وMD Darkflow فيه تحدٍ يومي، و«كلمة» تعطيك كلمة لتخمينها في ست محاولات.'),
            ],
            'picks': [
                ('kalima', 'لعبة كلمات عربية: حرف واحد في كل مرة وست محاولات.'),
                ('trivault', 'أسئلة يومية: خمسة أسئلة وعشرون ثانية لكل سؤال.'),
                ('md-darkflow', 'ألغاز أسهم نيون: 100 مستوى وتحدٍ يومي.'),
            ],
        },
    },
    'games-like-minecraft': {'games': ['voxel-musou', 'sky-isles', 'foundry', 'hole-city'],
                          'en': {'word': 'games like Minecraft',
                                 'title': 'Games Like Minecraft — Free in Your Browser, No Download | MD Nexa',
                                 'desc': 'Free browser games like Minecraft: a 3D voxel world, floating islands to '
                                         'explore, a mining factory and more. No download, no account, play on phone '
                                         'or desktop.',
                                 'intro': 'Looking for a Minecraft-style game that runs in the browser with no '
                                          'download? These free games from the MD Nexa arcade bring building, mining '
                                          'and 3D exploring. Open any one in a tap, on phone or desktop.',
                                 'faq': [('Is there a free Minecraft-style game in the browser?',
                                          'Yes. Voxel Musou is a 3D voxel world, Sky Isles is a set of floating '
                                          'islands to explore, and Foundry is a mining and production game. All are '
                                          'free in the browser.'),
                                         ('Do these games need a download or an account?',
                                          'No. They run in the browser, with no install and no account.'),
                                         ('Do they work on a phone?', 'Yes. Every game plays on phone and desktop.')],
                                 'picks': [('voxel-musou',
                                            'A 3D voxel world and a crowd battle: the closest to the Minecraft '
                                            'style.'),
                                           ('sky-isles', 'Explore nine floating 3D islands above the clouds.'),
                                           ('foundry',
                                            'Mine ore, smelt it and grow your factory while you are away.')]},
                          'ar': {'word': 'ألعاب مثل ماين كرافت',
                                 'title': 'ألعاب مثل ماين كرافت — العب مجانًا في المتصفح بدون تحميل | MD Nexa',
                                 'desc': 'ألعاب مثل ماين كرافت مجانية في المتصفح: عالم مكعبات ثلاثي الأبعاد، جزر '
                                         'معلّقة للاستكشاف، مصنع تعدين وإنتاج، وألعاب بناء أخرى. بدون تحميل وبدون '
                                         'حساب.',
                                 'intro': 'تبحث عن لعبة مثل ماين كرافت تلعبها في المتصفح بلا تحميل؟ هذه ألعاب مجانية '
                                          'من أركيد MD Nexa تجمع البناء والتنقيب والاستكشاف ثلاثي الأبعاد. افتح أي '
                                          'واحدة بنقرة، والعب على الجوال أو الكمبيوتر.',
                                 'faq': [('هل توجد لعبة مثل ماين كرافت مجانية في المتصفح؟',
                                          'نعم. Voxel Musou لعبة عالم مكعبات ثلاثي الأبعاد، وSky Isles جزر معلّقة '
                                          'للاستكشاف، وFoundry مصنع تعدين وإنتاج. كلها مجانية في المتصفح.'),
                                         ('هل تحتاج هذه الألعاب إلى تحميل أو حساب؟',
                                          'لا. تعمل في المتصفح مباشرة، بلا تثبيت وبلا حساب.'),
                                         ('هل تعمل على الجوال؟', 'نعم. كل الألعاب تُلعب على الجوال والكمبيوتر.')],
                                 'picks': [('voxel-musou',
                                            'عالم مكعبات ثلاثي الأبعاد ومعركة حشود: الأقرب إلى أسلوب ماين كرافت.'),
                                           ('sky-isles', 'استكشف تسع جزر ثلاثية الأبعاد معلّقة فوق السحاب.'),
                                           ('foundry', 'استخرج الخام واصهره وطوّر مصنعك حتى وأنت بعيد.')]}},
 'games-like-super-mario': {'games': ['md-corpses', 'neon-runner', 'level-liar', 'flip-rush', 'riftjump'],
                            'en': {'word': 'games like Super Mario',
                                   'title': 'Games Like Super Mario — Free Platform Games in Your Browser | MD Nexa',
                                   'desc': 'Free browser games like Super Mario: arcade platforming, a neon rooftop '
                                           'runner, a trick jump puzzle and fast runners. No download, no account, '
                                           'works on phone and desktop.',
                                   'intro': 'Looking for a Super Mario-style platformer that runs in the browser? '
                                            'These free games from the MD Nexa arcade are about jumping, running and '
                                            'platforms: one tap to start, no download, on phone or desktop.',
                                   'faq': [('Is there a free Super Mario-style game in the browser?',
                                            'Yes. MD Corpses is an arcade platformer, Neon Runner is a rooftop '
                                            'runner, and Level Liar is a jump-and-level puzzle. All are free in the '
                                            'browser.'),
                                           ('Do I need a download or an account?',
                                            'No. A game starts in one tap with no install and no account.'),
                                           ('Do they work on a phone?',
                                            'Yes. You play with touch or with a keyboard, depending on the device.')],
                                   'picks': [('md-corpses',
                                              'Arcade platforming: jump between platforms and dodge the traps.'),
                                             ('neon-runner',
                                              'A one-tap rooftop runner: double jump and dodge spikes and drones.'),
                                             ('level-liar',
                                              'A jump-and-platform puzzle: the level lies, and the answer is in '
                                              'watching closely.')]},
                            'ar': {'word': 'ألعاب مثل سوبر ماريو',
                                   'title': 'ألعاب مثل سوبر ماريو — ألعاب قفز ومنصات مجانية في المتصفح | MD Nexa',
                                   'desc': 'ألعاب مثل سوبر ماريو مجانية في المتصفح: قفز ومنصات بأسلوب الأركيد، عدّاء '
                                           'نيون، ألغاز قفز، وألعاب جري سريعة. بدون تحميل وبدون حساب، وتعمل على '
                                           'الجوال.',
                                   'intro': 'تبحث عن لعبة قفز ومنصات مثل سوبر ماريو تعمل في المتصفح؟ هذه ألعاب '
                                            'مجانية من أركيد MD Nexa بالقفز والجري والمنصات: تبدأ بنقرة واحدة، بلا '
                                            'تحميل، وتعمل على الجوال كما تعمل على الكمبيوتر.',
                                   'faq': [('هل توجد لعبة مثل سوبر ماريو مجانية في المتصفح؟',
                                            'نعم. MD Corpses لعبة منصات بأسلوب الأركيد، وNeon Runner عدّاء على '
                                            'الأسطح، وLevel Liar لغز قفز ومراحل. كلها مجانية في المتصفح.'),
                                           ('هل تحتاج إلى تحميل أو حساب؟',
                                            'لا. تبدأ اللعبة بنقرة واحدة بلا تثبيت وبلا حساب.'),
                                           ('هل تعمل على الجوال؟',
                                            'نعم. التحكم باللمس أو بلوحة المفاتيح حسب الجهاز.')],
                                   'picks': [('md-corpses', 'منصات بأسلوب الأركيد: اقفز بين المنصات وتجنب الفخاخ.'),
                                             ('neon-runner',
                                              'عدّاء على الأسطح بنقرة: قفزة مزدوجة وتفادٍ للأشواك والدرونات.'),
                                             ('level-liar', 'لغز قفز ومنصات: المرحلة تخدعك، والحل في الملاحظة.')]}},
 'games-like-temple-run': {'games': ['neon-runner', 'flip-rush', 'riftjump', 'sky-hop'],
                           'en': {'word': 'games like Temple Run',
                                  'title': 'Games Like Temple Run — Free Endless Runner Games Online | MD Nexa',
                                  'desc': 'Free games like Temple Run: a rooftop runner, a gravity flipper, a rift '
                                          'jumper and a sky hopper. Endless running in one tap, no download, no '
                                          'account, on phone and desktop.',
                                  'intro': 'Endless runners like Temple Run, free in the browser: run, jump, dodge '
                                           'and chase your own high score. Every game here is made by MD Nexa, '
                                           'starts in one tap, and works offline after the first visit.',
                                  'faq': [('Which game is most like Temple Run?',
                                           'Neon Runner is a rooftop runner with a double jump, Flip Rush flips '
                                           'gravity to run on the ceiling, and Riftjump runs on one button.'),
                                          ('Are they free with no download?',
                                           'Yes. They run in the browser, with no install and no account.'),
                                          ('Do they work without internet?',
                                           'Our own games work offline after the first visit: open the game once '
                                           'while connected and the browser saves it on your device.')],
                                  'picks': [('neon-runner',
                                             'A one-tap rooftop runner: double jump and dodge spikes and drones.'),
                                            ('flip-rush',
                                             'Flip gravity and run on the ceiling and the floor in a fast runner.'),
                                            ('riftjump',
                                             'A one-button runner: hold to jump higher and tap again in the air.')]},
                           'ar': {'word': 'ألعاب مثل تمبل رن',
                                  'title': 'ألعاب مثل تمبل رن — ألعاب جري مجانية في المتصفح بلا تحميل | MD Nexa',
                                  'desc': 'ألعاب مثل تمبل رن مجانية في المتصفح: عدّاء الأسطح، وقلب الجاذبية، وقفز '
                                          'الصدع، وقفزة السماء. جري لا نهائي بنقرة واحدة، بدون تحميل وبدون حساب.',
                                  'intro': 'ألعاب جري لا نهائي تشبه تمبل رن، مجانية في المتصفح: اركض، اقفز، تفادَ '
                                           'العقبات، وطارد رقمك القياسي. كلها من صنع MD Nexa، تبدأ بنقرة واحدة، '
                                           'وتعمل بدون إنترنت بعد أول زيارة.',
                                  'faq': [('ما أفضل لعبة مثل تمبل رن؟',
                                           'Neon Runner عدّاء أسطح بقفزة مزدوجة، وFlip Rush تقلب الجاذبية للجري على '
                                           'السقف، وRiftjump تجري بزر واحد.'),
                                          ('هل هي مجانية وبلا تحميل؟',
                                           'نعم. تعمل في المتصفح مباشرة، بلا تثبيت وبلا حساب.'),
                                          ('هل تعمل بدون إنترنت؟',
                                           'ألعابنا تعمل بدون إنترنت بعد أول زيارة: افتحها مرة وأنت متصل فيحفظها '
                                           'المتصفح على جهازك.')],
                                  'picks': [('neon-runner',
                                             'عدّاء أسطح بنقرة: اقفز قفزة مزدوجة وتفادَ الأشواك والدرونات.'),
                                            ('flip-rush', 'اقلب الجاذبية واجرِ على السقف والأرض في لعبة جري سريعة.'),
                                            ('riftjump',
                                             'جري بزر واحد: اضغط مطولًا لتقفز أعلى ونقرة أخرى في الهواء.')]}},
 'games-like-candy-crush': {'games': ['prismfall', 'echo-blocks', 'echo-cosmos', 'neon-stack', '2048', 'hexapipes'],
                            'en': {'word': 'games like Candy Crush',
                                   'title': 'Games Like Candy Crush — Free Match-3 and Puzzle Games Online | MD Nexa',
                                   'desc': 'Free games like Candy Crush: a match-3 with falling gems, neon block '
                                           'puzzles, a planet merge puzzle and a pipe network. No download, no '
                                           'account, on phone and desktop.',
                                   'intro': 'Enjoy the matching and merging in Candy Crush? These free games from '
                                            'the MD Nexa arcade share the idea: a small board, match or merge, and '
                                            'chains that open the level. One tap to start, no timer unless the game '
                                            'adds one.',
                                   'faq': [('Is there a free match-3 game like Candy Crush?',
                                            'Yes. Prismfall is a match-3 with falling gems and six levels, and ECHO: '
                                            'Blocks is a neon tile board with chained merges.'),
                                           ('Are the games free with no download?',
                                            'Yes. All of them are in the browser, with no install and no account.'),
                                           ('Do they work on a phone?',
                                            'Yes, with touch or swipe, and with a keyboard or mouse on desktop.')],
                                   'picks': [('prismfall',
                                              'A match-3 with falling gems: six levels, exploding gems and saws that '
                                              'clear a whole colour.'),
                                             ('echo-blocks',
                                              'An 8x8 neon block board: fill rows and columns and chain merges.'),
                                             ('echo-cosmos',
                                              'Merge planets from the smallest up to the Sun without crossing the '
                                              'line.')]},
                            'ar': {'word': 'ألعاب مثل كاندي كراش',
                                   'title': 'ألعاب مثل كاندي كراش — ألعاب مطابقة ودمج مجانية في المتصفح | MD Nexa',
                                   'desc': 'ألعاب مثل كاندي كراش مجانية في المتصفح: مطابقة ثلاثة بسقوط حقيقي، ألغاز '
                                           'مكعبات نيون، دمج الكواكب، وأنابيب. بدون تحميل وبدون حساب.',
                                   'intro': 'تحب المطابقة والدمج في كاندي كراش؟ هذه ألعاب مجانية من أركيد MD Nexa '
                                            'بنفس الفكرة: لوحة صغيرة، مطابقة أو دمج، وسلسلة تفتح اللوح. تبدأ بنقرة '
                                            'واحدة وبلا مؤقت يطاردك.',
                                   'faq': [('هل توجد لعبة مطابقة مثل كاندي كراش مجانية؟',
                                            'نعم. Prismfall لعبة مطابقة ثلاثة بسقوط حقيقي وستة مستويات، وECHO: '
                                            'Blocks لوحة مكعبات نيون بسلسلة دمج.'),
                                           ('هل الألعاب مجانية وبلا تحميل؟',
                                            'نعم، كلها في المتصفح بلا تثبيت وبلا حساب.'),
                                           ('هل تعمل على الجوال؟',
                                            'نعم، باللمس أو بالسحب، وعلى الكمبيوتر بلوحة المفاتيح أو الفأرة.')],
                                   'picks': [('prismfall',
                                              'مطابقة ثلاثة بسقوط حقيقي: ستة مستويات، وجواهر متفجرة، ومناشير تمسح '
                                              'لونًا كاملًا.'),
                                             ('echo-blocks',
                                              'لوحة 8×8 من مكعبات النيون: املأ الصفوف والأعمدة وسلسل الدمج.'),
                                             ('echo-cosmos',
                                              'ادمج الكواكب من أصغرها حتى تصل إلى الشمس دون أن تتجاوز الخط.')]}},
 'games-like-subway-surfers': {'games': ['neon-runner', 'flip-rush', 'riftjump', 'sky-hop'],
                               'en': {'word': 'games like Subway Surfers',
                                      'title': 'Games Like Subway Surfers — Free Endless Runner Games Online | MD '
                                               'Nexa',
                                      'desc': 'Free games like Subway Surfers: a rooftop runner with a double jump, '
                                              'a gravity flipper, a rift jumper and a sky hopper. Endless running, '
                                              'one tap, no download and no account.',
                                      'intro': 'Looking for an endless runner like Subway Surfers that runs in the '
                                               'browser? These four MD Nexa games run, jump and dodge: one tap to '
                                               'start, playable on a phone, and they work offline after the first '
                                               'visit.',
                                      'faq': [('Is there a free Subway Surfers-style game in the browser?',
                                               'Yes. Neon Runner is a rooftop runner with a double jump, Flip Rush '
                                               'flips gravity to run on the ceiling, Riftjump runs on one button, '
                                               'and Sky Hop jumps between platforms.'),
                                              ('Do I need a download or an account?',
                                               'No. A game starts in one tap with no install and no account.'),
                                              ('Do they work on a phone?',
                                               'Yes. You play with touch on a phone and with arrows or space on a '
                                               'keyboard.')],
                                      'picks': [('neon-runner',
                                                 'A one-tap rooftop runner: double jump, dodge spikes and drones and '
                                                 'chase your distance record.'),
                                                ('flip-rush',
                                                 'Flip gravity and run on the ceiling and the floor in a fast '
                                                 'runner.'),
                                                ('riftjump',
                                                 'A one-button runner: hold to jump higher and tap again in the '
                                                 'air.')]},
                               'ar': {'word': 'ألعاب مثل سب وي سرفرز',
                                      'title': 'ألعاب مثل سب وي سرفرز — ألعاب جري لا نهائي مجانية في المتصفح | MD '
                                               'Nexa',
                                      'desc': 'ألعاب مثل سب وي سرفرز مجانية في المتصفح: عدّاء أسطح بقفزة مزدوجة، '
                                              'وقلب جاذبية، وقفز الصدع، وقفزة السماء. جري لا نهائي بنقرة واحدة، بدون '
                                              'تحميل وبدون حساب.',
                                      'intro': 'تبحث عن لعبة جري لا نهائي مثل سب وي سرفرز تعمل في المتصفح؟ هذه أربع '
                                               'ألعاب من صنع MD Nexa تجري وتقفز وتتفادى العقبات: تبدأ بنقرة واحدة، '
                                               'وتعمل على الجوال، وبعد أول زيارة تعمل بلا إنترنت.',
                                      'faq': [('هل توجد لعبة مثل سب وي سرفرز مجانية في المتصفح؟',
                                               'نعم. Neon Runner عدّاء أسطح بقفزة مزدوجة، وFlip Rush تقلب الجاذبية '
                                               'للجري على السقف، وRiftjump تجري بزر واحد، وSky Hop للقفز بين '
                                               'المنصات.'),
                                              ('هل تحتاج إلى تحميل أو حساب؟',
                                               'لا. تبدأ اللعبة بنقرة واحدة بلا تثبيت وبلا حساب.'),
                                              ('هل تعمل على الجوال؟',
                                               'نعم. التحكم باللمس على الجوال، وبالأسهم أو المسافة على الكمبيوتر.')],
                                      'picks': [('neon-runner',
                                                 'عدّاء أسطح بنقرة: اقفز قفزة مزدوجة وتفادَ الأشواك والدرونات وطارد '
                                                 'رقمك القياسي.'),
                                                ('flip-rush',
                                                 'اقلب الجاذبية واجرِ على السقف والأرض في لعبة جري سريعة.'),
                                                ('riftjump',
                                                 'جري بزر واحد: اضغط مطولًا لتقفز أعلى ونقرة أخرى في الهواء.')]}},
 'games-like-tetris': {'games': ['hextris', 'neon-stack', 'echo-blocks', '2048'],
                       'en': {'word': 'games like Tetris',
                              'title': 'Games Like Tetris — Free Block and Tile Puzzle Games Online | MD Nexa',
                              'desc': 'Free games like Tetris: fast Hextris, a neon stacking tower, an 8x8 block '
                                      'board and the 2048 sliding puzzle. No download, no account, plays on phone '
                                      'and desktop.',
                              'intro': 'Enjoy fitting the pieces before the board fills up? These free games from '
                                       'the MD Nexa arcade follow the Tetris idea: falling or stacked blocks, a '
                                       'board to clear, and speed that climbs as you hold on. One tap to start.',
                              'faq': [('Is there a free Tetris-style game in the browser?',
                                       'Yes. Hextris is a fast hexagon block game, Neon Stack is a stacking tower, '
                                       'ECHO: Blocks is an 8x8 tile board, and 2048 is the sliding classic.'),
                                      ('Are the games free with no download?',
                                       'Yes. All of them run in the browser, with no install and no account.'),
                                      ('Do they work on a phone?',
                                       'Yes, with touch or swipe, and with a keyboard on desktop.')],
                              'picks': [('hextris',
                                         'A fast hexagon block game: rotate the hexagon and line up pieces before it '
                                         'overflows.'),
                                        ('neon-stack',
                                         'A stacking tower: drop blocks on top of each other and keep the tower '
                                         'straight.'),
                                        ('echo-blocks',
                                         'An 8x8 neon block board: fill rows and columns and chain merges.')]},
                       'ar': {'word': 'ألعاب مثل تتريس',
                              'title': 'ألعاب مثل تتريس — ألعاب مكعبات وألغاز مجانية في المتصفح | MD Nexa',
                              'desc': 'ألعاب مثل تتريس مجانية في المتصفح: هيكستريس السريع، برج المكدّس النيون، لوحة '
                                      'مكعبات 8×8، ولوحة 2048. بدون تحميل وبدون حساب.',
                              'intro': 'تحب ترتيب القطع قبل أن تصل إلى الأعلى؟ هذه ألعاب مجانية من أركيد MD Nexa '
                                       'بنفس فكرة تتريس: قطع تسقط أو تتكدس، ولوحة تملؤها، وسرعة ترتفع كلما طال '
                                       'صمودك. تبدأ بنقرة واحدة.',
                              'faq': [('هل توجد لعبة مثل تتريس مجانية في المتصفح؟',
                                       'نعم. Hextris لعبة قطع سداسية سريعة، وNeon Stack برج مكدّس، وECHO: Blocks '
                                       'لوحة مكعبات 8×8، و2048 اللوحة الكلاسيكية.'),
                                      ('هل الألعاب مجانية وبلا تحميل؟', 'نعم، كلها في المتصفح بلا تثبيت وبلا حساب.'),
                                      ('هل تعمل على الجوال؟',
                                       'نعم، باللمس أو بالسحب، وعلى الكمبيوتر بلوحة المفاتيح.')],
                              'picks': [('hextris', 'لعبة قطع سداسية سريعة: لفّ السداسي ورتّب القطع قبل أن تفيض.'),
                                        ('neon-stack', 'برج مكدّس: أسقط القطع فوق بعضها ولا تدع البرج يميل.'),
                                        ('echo-blocks',
                                         'لوحة 8×8 من مكعبات النيون: املأ الصفوف والأعمدة وسلسل الدمج.')]}},
 'games-like-crossy-road': {'games': ['sky-hop', 'flip-rush', 'neon-runner', 'riftjump'],
                            'en': {'word': 'games like Crossy Road',
                                   'title': 'Games Like Crossy Road — Free Hop and Runner Games Online | MD Nexa',
                                   'desc': 'Free games like Crossy Road: Sky Hop, Flip Rush, Neon Runner and '
                                           'Riftjump. One-tap hopping and running, no download, no account, plays on '
                                           'phone and desktop.',
                                   'intro': 'Enjoy the simple hopping game that ends on one wrong tap? These four '
                                            'games by MD Nexa share that spirit: one hop or tap, a new obstacle, and '
                                            'a score you try to beat. Start any one in a tap.',
                                   'faq': [('Is there a free game like Crossy Road?',
                                            'Yes. Sky Hop jumps between platforms, Flip Rush flips gravity, Neon '
                                            'Runner is a rooftop runner, and Riftjump runs on one button. All are '
                                            'free in the browser.'),
                                           ('Do I need a download or an account?',
                                            'No. A game starts in one tap with no install and no account.'),
                                           ('Do they work on a phone?',
                                            'Yes. You play with touch on a phone and with space or arrows on a '
                                            'keyboard.')],
                                   'picks': [('sky-hop',
                                              'Jump between platforms and avoid the drop in a fast hopping game.'),
                                             ('flip-rush', 'Flip gravity and run on the ceiling and the floor.'),
                                             ('neon-runner',
                                              'A rooftop runner with a double jump and spikes and drones to '
                                              'dodge.')]},
                            'ar': {'word': 'ألعاب مثل كروسي رود',
                                   'title': 'ألعاب مثل كروسي رود — ألعاب قفز سريعة مجانية في المتصفح | MD Nexa',
                                   'desc': 'ألعاب مثل كروسي رود مجانية في المتصفح: قفزة السماء، وقلب الجاذبية، '
                                           'وعدّاء الأسطح، وقفز الصدع. قفز بنقرة واحدة، بدون تحميل وبدون حساب.',
                                   'intro': 'تحب لعبة القفز البسيطة التي تنتهي بضغطة خاطئة؟ هذه أربع ألعاب من صنع MD '
                                            'Nexa بنفس الروح: قفزة أو نقرة، عقبة جديدة، ورقم قياسي تحاول تجاوزه. '
                                            'ابدأ بأي واحدة بنقرة.',
                                   'faq': [('هل توجد لعبة مثل كروسي رود مجانية؟',
                                            'نعم. Sky Hop للقفز بين المنصات، وFlip Rush تقلب الجاذبية، وNeon Runner '
                                            'عدّاء أسطح، وRiftjump تجري بزر واحد. كلها مجانية في المتصفح.'),
                                           ('هل تحتاج إلى تحميل أو حساب؟',
                                            'لا. تبدأ اللعبة بنقرة واحدة بلا تثبيت وبلا حساب.'),
                                           ('هل تعمل على الجوال؟',
                                            'نعم. التحكم باللمس على الجوال، وبالمسافة أو الأسهم على الكمبيوتر.')],
                                   'picks': [('sky-hop', 'اقفز بين المنصات وتفادَ السقوط في لعبة قفز سريعة.'),
                                             ('flip-rush', 'اقلب الجاذبية واجرِ على السقف والأرض.'),
                                             ('neon-runner', 'عدّاء أسطح بقفزة مزدوجة وتفادٍ للأشواك والدرونات.')]}},
 'games-like-drift-hunters': {'games': ['turbo-drift', 'kart-royale', 'pelican-ride', 'hexgl', 'baron', 'skyline'],
                              'en': {'word': 'games like Drift Hunters',
                                     'title': 'Games Like Drift Hunters — Free Car and Racing Games Online | MD Nexa',
                                     'desc': 'Free games like Drift Hunters: Turbo Drift, Kart Royale, Pelican Coast '
                                             'Ride, HexGL, Baron and Skyline Flight. Racing and drifting in the '
                                             'browser, no download, no account.',
                                     'intro': 'Looking for a car or drift game in the browser? These six racing '
                                              'games from the MD Nexa arcade cover drifting, kart racing, a space '
                                              'racer and flight. Pick one and start right away on phone or desktop.',
                                     'faq': [('Which game is most like Drift Hunters?',
                                              'Turbo Drift for drifting, Kart Royale for kart racing, HexGL for a '
                                              'fast futuristic racer, and Skyline Flight for flying through gates.'),
                                             ('Are they free with no download?',
                                              'Yes. All of them run in the browser, with no install and no account.'),
                                             ('Do they work on a phone?',
                                              'Yes, with touch, and with arrow keys on a keyboard.')],
                                     'picks': [('turbo-drift',
                                                'Drift and slide in the browser: steer the car and try to stay on '
                                                'the road.'),
                                               ('kart-royale', 'Fast kart racing through the corners.'),
                                               ('hexgl', 'A high-speed futuristic racer.')]},
                              'ar': {'word': 'ألعاب مثل درفت هانترز',
                                     'title': 'ألعاب مثل درفت هانترز — ألعاب سيارات وسباق مجانية في المتصفح | MD '
                                              'Nexa',
                                     'desc': 'ألعاب مثل درفت هانترز مجانية في المتصفح: دريفت تيربو، كارت رويال، رحلة '
                                             'البجع، هيكس جي إل، بارون، وسماء المدينة. سباق وانحراف بنقرة، بدون '
                                             'تحميل وبدون حساب.',
                                     'intro': 'تبحث عن لعبة سيارات ودريفت في المتصفح؟ هذه ست ألعاب سباق من أركيد MD '
                                              'Nexa: دريفت على الأسطح، وكارت، وسباق فضائي، وطيران. اختر واحدة وابدأ '
                                              'فورًا على الجوال أو الكمبيوتر.',
                                     'faq': [('ما أفضل لعبة مثل درفت هانترز؟',
                                              'Turbo Drift للدريفت، وKart Royale لسباق الكارت، وHexGL لسباق مستقبلي '
                                              'سريع، وSkyline Flight لعبور البوابات بالطائرة.'),
                                             ('هل الألعاب مجانية وبلا تحميل؟',
                                              'نعم، كلها في المتصفح بلا تثبيت وبلا حساب.'),
                                             ('هل تعمل على الجوال؟', 'نعم، باللمس، وبأزرار الأسهم على الكمبيوتر.')],
                                     'picks': [('turbo-drift',
                                                'دريفت وانحراف في المتصفح: تحكم بالسيارة وحاول ألا تفقد الطريق.'),
                                               ('kart-royale', 'سباق كارت سريع بين المنعطفات.'),
                                               ('hexgl', 'سباق مستقبلي بسرعة عالية.')]}},
 'games-like-solitaire': {'games': ['solitaire', 'mahjong-solitaire', 'chess', 'tic-tac-tactics'],
                          'en': {'word': 'games like Solitaire',
                                 'title': 'Games Like Solitaire — Free Card and Board Games Online | MD Nexa',
                                 'desc': 'Free games like Solitaire: classic card solitaire, Mahjong Solitaire, '
                                         'Chess and Tic Tac Tactics. No download, no account, plays on phone and '
                                         'desktop.',
                                 'intro': 'Quiet card and board games like Solitaire, free in the browser: sort the '
                                          'cards, clear the Mahjong tiles, and play chess or tic-tac-toe. One tap to '
                                          'start, and your best score stays on your device.',
                                 'faq': [('Is there a free Solitaire game in the browser?',
                                          'Yes. Solitaire for classic card play and Mahjong Solitaire to clear the '
                                          'tiles, plus Chess and Tic Tac Tactics.'),
                                         ('Do I need a download or an account?',
                                          'No. They all run in the browser, with no install and no account.'),
                                         ('Do they work on a phone?', 'Yes, with touch or swipe.')],
                                 'picks': [('solitaire', 'Classic card solitaire: sort the cards into four suits.'),
                                           ('mahjong-solitaire',
                                            'Mahjong Solitaire: match free tiles and clear the board.'),
                                           ('chess', 'Full chess against the computer or another player.')]},
                          'ar': {'word': 'ألعاب مثل السوليتير',
                                 'title': 'ألعاب مثل السوليتير — ألعاب ورق وطاولة مجانية في المتصفح | MD Nexa',
                                 'desc': 'ألعاب مثل السوليتير مجانية في المتصفح: سوليتير الورق، وماهجونج سوليتير، '
                                         'وشطرنج، وتكتيك إكس أو. بدون تحميل وبدون حساب، وتعمل على الجوال.',
                                 'intro': 'ألعاب ورق وطاولة هادئة تشبه السوليتير، مجانية في المتصفح: رتّب الأوراق، '
                                          'وافتح قطع الماهجونج، والعب شطرنج أو إكس أو. تبدأ بنقرة، وتحفظ نتيجتك على '
                                          'جهازك.',
                                 'faq': [('هل توجد لعبة سوليتير مجانية في المتصفح؟',
                                          'نعم. Solitaire للعب الورق الكلاسيكي، وMahjong Solitaire لفتح قطع '
                                          'الماهجونج، مع شطرنج وتكتيك إكس أو.'),
                                         ('هل تحتاج إلى تحميل أو حساب؟', 'لا. كلها في المتصفح بلا تثبيت وبلا حساب.'),
                                         ('هل تعمل على الجوال؟', 'نعم، باللمس أو بالسحب.')],
                                 'picks': [('solitaire', 'سوليتير الورق الكلاسيكي: رتّب الأوراق بأربعة ألوان.'),
                                           ('mahjong-solitaire', 'ماهجونج سوليتير: طابق القطع الحرة وافتح اللوح.'),
                                           ('chess', 'شطرنج كامل ضد الكمبيوتر أو لاعب آخر.')]}},
 'games-like-simcity': {'games': ['micropolis', 'kiosk', 'shapez', 'node-nine', 'cinderwatch'],
                        'en': {'word': 'games like SimCity',
                               'title': 'Games Like SimCity — Free City Building and Management Games | MD Nexa',
                               'desc': 'Free games like SimCity: MicropolisJS (the open-source SimCity), Kiosk, '
                                       'shapez, Node Nine and Cinderwatch. Build and manage in the browser, no '
                                       'download, no account.',
                               'intro': 'Enjoy building a city or a factory and managing its resources? These five '
                                        'free games from the MD Nexa arcade give you a full city in MicropolisJS, a '
                                        'kiosk to grow in Kiosk, a factory line in shapez, and strategy in Node Nine '
                                        'and Cinderwatch.',
                               'faq': [('Is there a free SimCity-style game?',
                                        'Yes. MicropolisJS is the open-source city builder inspired by SimCity, with '
                                        'Kiosk, shapez, Node Nine and Cinderwatch.'),
                                       ('Are they free with no download?',
                                        'Yes. They run in the browser, with no install and no account.'),
                                       ('Do they work on a phone?',
                                        'Yes, with touch. shapez and some long sessions are easier on a big '
                                        'screen.')],
                               'picks': [('micropolis',
                                          'A full city: roads, power, budget and a population simulation — the '
                                          'open-source SimCity.'),
                                         ('kiosk', 'Start with a small kiosk and grow it into a business.'),
                                         ('shapez',
                                          'A factory line: mine shapes and build them into more complex shapes.')]},
                        'ar': {'word': 'ألعاب مثل سيم سيتي',
                               'title': 'ألعاب مثل سيم سيتي — ألعاب بناء وإدارة مجانية في المتصفح | MD Nexa',
                               'desc': 'ألعاب مثل سيم سيتي مجانية في المتصفح: ميكروبوليس (نسخة سيم سيتي المفتوحة)، '
                                       'الكشك، شايبز، العقدة التاسعة، وحراسة الجمر. بناء وإدارة بلا تحميل ولا حساب.',
                               'intro': 'تحب بناء مدينة أو مصنع وإدارة موارده؟ هذه خمس ألعاب مجانية من أركيد MD '
                                        'Nexa: مدينة كاملة في MicropolisJS، وكشك تكبره، وخط إنتاج في shapez، '
                                        'واستراتيجية في Node Nine وCinderwatch.',
                               'faq': [('هل توجد لعبة مثل سيم سيتي مجانية؟',
                                        'نعم. MicropolisJS نسخة مفتوحة المصدر مستوحاة من سيم سيتي، ومعها Kiosk '
                                        'وشايبز وNode Nine وCinderwatch.'),
                                       ('هل الألعاب مجانية وبلا تحميل؟', 'نعم، تعمل في المتصفح بلا تثبيت وبلا حساب.'),
                                       ('هل تعمل على الجوال؟',
                                        'نعم، مع شاشة لمس. شايبز وبعض الألعاب الطويلة أسهل على شاشة كبيرة.')],
                               'picks': [('micropolis',
                                          'مدينة كاملة: طرق وضوء وميزانية ومحاكاة سكان — نسخة سيم سيتي المفتوحة.'),
                                         ('kiosk', 'ابدأ بكشك صغير ووسّعه حتى يصير مشروعًا.'),
                                         ('shapez', 'خط إنتاج: استخرج الأشكال واصنع منها أشكالًا أعقد.')]}},
 'games-like-doom': {'games': ['doom', 'one-shot', 'void-patrol', 'ring-battle'],
                     'en': {'word': 'games like Doom',
                            'title': 'Games Like Doom — Free First-Person Shooter Games Online | MD Nexa',
                            'desc': 'Free games like Doom: Freedoom (Doom-compatible), One Shot, Void Patrol and '
                                    'Ring Battle. Shooters in the browser, no download, no account.',
                            'intro': 'Looking for a shooter like Doom in the browser? These four free games from the '
                                     'MD Nexa arcade include Freedoom, the free Doom-compatible game, plus fast '
                                     'one-tap shooters.',
                            'faq': [('Is there a free Doom-style game in the browser?',
                                     'Yes. Freedoom is a full Doom-compatible shooter, with One Shot, Void Patrol '
                                     'and Ring Battle.'),
                                    ('Do I need a download or an account?',
                                     'No. They run in the browser, with no install and no account.'),
                                    ('Do they work on a phone?',
                                     'Yes, but aiming is easier with a mouse and keyboard.')],
                            'picks': [('doom', 'Freedoom: a full first-person shooter, Doom-compatible.'),
                                      ('one-shot',
                                       'One-tap shooting: aim at the target and stay calm before the shot.'),
                                      ('void-patrol', 'Void Patrol: a fast shooter against moving targets.')]},
                     'ar': {'word': 'ألعاب مثل دوم',
                            'title': 'ألعاب مثل دوم — ألعاب تصويب مجانية في المتصفح بلا تحميل | MD Nexa',
                            'desc': 'ألعاب مثل دوم مجانية في المتصفح: Freedoom (متوافق مع دوم)، One Shot، Void '
                                    'Patrol، Ring Battle. تصويب بنقرة، بدون تحميل وبدون حساب.',
                            'intro': 'تبحث عن لعبة تصويب مثيرة مثل دوم في المتصفح؟ هذه أربع ألعاب مجانية من أركيد MD '
                                     'Nexa: Freedoom النسخة الحرة المتوافقة مع دوم، مع ألعاب تصويب سريعة بنقرة.',
                            'faq': [('هل توجد لعبة مثل دوم مجانية في المتصفح؟',
                                     'نعم. Freedoom لعبة تصويب كاملة متوافقة مع دوم، مع One Shot وVoid Patrol وRing '
                                     'Battle.'),
                                    ('هل تحتاج إلى تحميل أو حساب؟', 'لا. تعمل في المتصفح بلا تثبيت وبلا حساب.'),
                                    ('هل تعمل على الجوال؟', 'نعم، لكن التصويب أسهل بالماوس ولوحة المفاتيح.')],
                            'picks': [('doom', 'Freedoom: لعبة تصويب كاملة من منظور الشخص الأول، متوافقة مع دوم.'),
                                      ('one-shot', 'تصويب بنقرة: صوّب على الهدف واهدأ قبل الطلقة.'),
                                      ('void-patrol', 'دورية الفراغ: سباق وتصويب ضد أهداف متحركة.')]}},
 'games-like-2048': {'games': ['2048', 'echo-blocks', 'echo-cosmos', 'prismfall', 'neon-stack', 'hexapipes'],
                     'en': {'word': 'games like 2048',
                            'title': 'Games Like 2048 — Free Merge and Number Puzzle Games | MD Nexa',
                            'desc': 'Free browser games like 2048: the 2048 sliding puzzle, block and planet merge '
                                    'puzzles, and a match-3 game. No download, no account, works on phone and '
                                    'desktop.',
                            'intro': 'Enjoyed 2048 and want another small board that makes you think before every '
                                     'move? These free games from the MD Nexa arcade share the idea: merge and '
                                     'number puzzles that wait for you.',
                            'faq': [('Which game is most like 2048?',
                                     'ECHO: Cosmos merges planets in a glass jar, ECHO: Blocks is an 8x8 neon tile '
                                     'board, and 2048 itself is free here. Start with 2048 if you have two minutes.'),
                                    ('Are these 2048-style games free?',
                                     'Yes. All of them are free in the browser, with no download and no account.'),
                                    ('Do they play on a phone?',
                                     'Yes, with touch or swipe, and with the keyboard on desktop.')],
                            'picks': [('2048', 'The original: a 4x4 board, swipe and merge until you reach 2048.'),
                                      ('echo-blocks',
                                       'An 8x8 neon block board: fill rows and columns and chain merges.'),
                                      ('echo-cosmos',
                                       'Merge planets from the smallest up to the Sun without crossing the line.')]},
                     'ar': {'word': 'ألعاب مثل 2048',
                            'title': 'ألعاب مثل 2048 — ألغاز دمج وأرقام مجانية في المتصفح | MD Nexa',
                            'desc': 'ألعاب مثل 2048 مجانية في المتصفح: 2048 الأصلية، ألغاز دمج المكعبات والكواكب، '
                                    'ومطابقة الجواهر. بدون تحميل وبدون حساب.',
                            'intro': 'لعبت 2048 وأعجبك الضغط البسيط والتفكير قبل كل حركة؟ هذه ألعاب مجانية من أركيد '
                                     'MD Nexa تشبه 2048 في الفكرة: ألغاز دمج وأرقام ولوحات صغيرة، بلا مؤقت يطاردك.',
                            'faq': [('ما هي أفضل لعبة مثل 2048؟',
                                     'ECHO: Cosmos تدمج الكواكب في جرة زجاجية، وECHO: Blocks لوحة 8x8 بمكعبات نيون، '
                                     'و2048 نفسها موجودة مجانًا. ابدأ بـ 2048 إن كان لديك دقيقتان.'),
                                    ('هل ألعاب 2048 مجانية؟', 'نعم، كلها مجانية في المتصفح، بلا تحميل وبلا حساب.'),
                                    ('هل تُلعب على الجوال؟',
                                     'نعم، باللمس أو بالسحب، وعلى الكمبيوتر بلوحة المفاتيح.')],
                            'picks': [('2048', 'اللعبة الأصلية: لوحة 4×4، اسحب وادمج حتى تصل إلى 2048.'),
                                      ('echo-blocks', 'لوحة 8×8 من مكعبات النيون: املأ الصفوف والأعمدة وسلسل الدمج.'),
                                      ('echo-cosmos',
                                       'ادمج الكواكب من أصغرها حتى تصل إلى الشمس دون أن تتجاوز الخط.')]}},
    'games-like-vampire-survivors': {
        'games': ['echo-survivors', 'void-patrol', 'emberhold'],
        'en': {
            'word': 'games like Vampire Survivors',
            'title': 'Games Like Vampire Survivors — Free Survival Arena Games Online | MD Nexa',
            'desc': 'Free games like Vampire Survivors: a neon survival arena where your ship auto-fires, a drag-to-fly shooter against endless waves, and a reactor defence with three weapons. No download, no account.',
            'intro': 'Want a survival arena that throws waves at you while your weapons fire on their own? ECHO: Survivors is a fast neon arena: drag to move, grab crates, pulse the swarm away and beat the giant bosses. Void Patrol lets the ship fire by itself while you drag to fly, and Emberhold holds the last burning reactor through endless waves with a Harrow every fifth wave.',
            'faq': [
                ('Is there a free game like Vampire Survivors in the browser?',
                 'Yes. ECHO: Survivors, Void Patrol and Emberhold are free browser games where you focus on moving while your weapons do most of the firing.'),
                ('Which one is closest to Vampire Survivors?',
                 'ECHO: Survivors. Your ship fires on its own while you drag to dodge the swarm, grab crates and take down giant bosses.'),
                ('Do they work on a phone?',
                 'Yes. All three use drag or tap controls, so they work with touch and with a keyboard.'),
            ],
            'picks': [
                ('echo-survivors', 'A fast neon survival arena: drag to move, auto-fire, grab crates and beat giant bosses.'),
                ('void-patrol', 'Drag to fly, let the ship fire by itself and hold the line as the waves get harder.'),
                ('emberhold', 'Hold the last reactor through endless waves with three weapons and a dash.'),
            ],
        },
        'ar': {
            'word': 'ألعاب مثل فامباير سرفايفرز',
            'title': 'ألعاب مثل فامباير سرفايفرز — ألعاب نجاة وموجات مجانية في المتصفح | MD Nexa',
            'desc': 'ألعاب مثل فامباير سرفايفرز مجانية في المتصفح: ساحة نجاة نيون تُطلق النار تلقائيًا، ومركبة تتحكم بها بالسحب بينما تطلق هي، ودفاع عن مفاعل بثلاثة أسلحة. بدون تحميل وبدون حساب.',
            'intro': 'تبحث عن لعبة نجاة ترمي عليك موجات لا تنتهي بينما أسلحتك تطلق وحدها؟ إيكو: الناجون ساحة نيون سريعة: اسحب للحركة، والتقط الصناديق، وابعد الحشد بنبضة، واهزم الرؤساء الكبار. ودورية الفراغ تترك السفينة تطلق وحدها بينما تسحب أنت للطيران، وإمبرهولد يحمي آخر مفاعل عبر موجات لا تنتهي.',
            'faq': [
                ('هل توجد لعبة مثل فامباير سرفايفرز مجانية في المتصفح؟',
                 'نعم. إيكو: الناجون ودورية الفراغ وإمبرهولد ألعاب مجانية في المتصفح تركّز فيها على الحركة بينما يتولى السلاح الإطلاق.'),
                ('أيها أقرب إلى فامباير سرفايفرز؟',
                 'إيكو: الناجون. سفينتك تطلق النار وحدها بينما تسحب للهرب من الحشد، وتلتقط الصناديق وتهزم الرؤساء الكبار.'),
                ('هل تعمل على الجوال؟',
                 'نعم. الثلاث تعمل بالسحب واللمس، وتعمل أيضًا بلوحة المفاتيح.'),
            ],
            'picks': [
                ('echo-survivors', 'ساحة نجاة نيون سريعة: اسحب للحركة، إطلاق تلقائي، والتقط الصناديق واهزم الرؤساء.'),
                ('void-patrol', 'اسحب للطيران ودع السفينة تطلق وحدها، واصمد مع اشتداد الموجات.'),
                ('emberhold', 'احمِ آخر مفاعل عبر موجات لا تنتهي بثلاثة أسلحة وانطلاقة سريعة.'),
            ],
        },
    },
    'games-like-factorio': {
        'games': ['shapez', 'foundry', 'space-company'],
        'en': {
            'word': 'games like Factorio',
            'title': 'Games Like Factorio — Free Factory and Idle Automation Games | MD Nexa',
            'desc': 'Free factory games like Factorio: cut, paint and merge shapes on belts, run eight idle machines that mine while you are away, and mine metal across planets. No download, no account.',
            'intro': 'Want to build a factory that runs by itself? shapez is the closest match: cut, paint and merge shapes on belts until the hub gets the exact shape it asks for. Foundry is an idle game with eight machines that keep mining ore while the page is closed, and Space Company takes the same idea to space: mine metal, build machines that mine for you and research the next tier.',
            'faq': [
                ('Is there a free game like Factorio in the browser?',
                 'Yes. shapez, Foundry and Space Company are free browser games about belts, machines and ore that keeps arriving.'),
                ('Which one is closest to Factorio?',
                 'shapez. You lay out belts, cut, paint and merge shapes, and rebuild the line every time the hub asks for a new shape.'),
                ('Do they work offline?',
                 'Foundry is made by MD Nexa and works offline after the first visit. shapez and Space Company are hosted from other sites and need a connection.'),
            ],
            'picks': [
                ('shapez', 'The open-source factory game: cut, paint and merge shapes on belts until the hub gets the shape it wants.'),
                ('foundry', 'An idle game with eight machines and ore that keeps arriving while the page is closed.'),
                ('space-company', 'Mine metal, build machines that mine for you, then move the factory to another planet.'),
            ],
        },
        'ar': {
            'word': 'ألعاب مثل فاكتوريو',
            'title': 'ألعاب مثل فاكتوريو — ألعاب مصنع وأتمتة مجانية في المتصفح | MD Nexa',
            'desc': 'ألعاب مصنع مثل فاكتوريو مجانية في المتصفح: قصّ الأشكال وطلاؤها ودمجها على سيور، وثماني آلات تعدّن وأنت بعيد، وتعدين المعادن بين الكواكب. بدون تحميل وبدون حساب.',
            'intro': 'تبحث عن مصنع يعمل وحده؟ شايبز هي الأقرب: قصّ الأشكال واطلِها وادمجها على السيور حتى يصل إلى المركز الشكل الذي يطلبه بالضبط. والمسبك لعبة إنتاج تلقائي بثماني آلات تعدّن الخام حتى وأنت بعيد، وشركة الفضاء تنقل الفكرة إلى الفضاء: عدّن المعدن وابنِ آلات تعدّن بدلك وابحث عن الطبقة التالية.',
            'faq': [
                ('هل توجد لعبة مثل فاكتوريو مجانية في المتصفح؟',
                 'نعم. شايبز والمسبك وشركة الفضاء ألعاب مجانية في المتصفح عن السيور والآلات والخام.'),
                ('أيها أقرب إلى فاكتوريو؟',
                 'شايبز. تمدّ السيور وتقصّ الأشكال وتطليها وتدمجها، وتعيد بناء الخط كلما طلب المركز شكلًا جديدًا.'),
                ('هل تعمل بدون إنترنت؟',
                 'المسبك من صنع MD Nexa ويعمل بدون إنترنت بعد أول زيارة. وشايبز وشركة الفضاء مستضافتان من موقع آخر وتحتاجان اتصالًا.'),
            ],
            'picks': [
                ('shapez', 'لعبة المصنع مفتوحة المصدر: قصّ الأشكال وطلاؤها ودمجها على السيور حتى يصل الشكل المطلوب.'),
                ('foundry', 'لعبة إنتاج تلقائي بثماني آلات وخام يصل حتى والمتصفح مغلق.'),
                ('space-company', 'عدّن المعدن وابنِ آلات تعدّن بدلك، ثم انقل المصنع إلى كوكب آخر.'),
            ],
        },
    },
    'games-like-slay-the-spire': {
        'games': ['shattered-pixel-dungeon', 'sunforge'],
        'en': {
            'word': 'games like Slay the Spire',
            'title': 'Games Like Slay the Spire — Free Roguelike Dungeon RPG Games | MD Nexa',
            'desc': 'Free roguelike games like Slay the Spire: a pixel dungeon run with six heroes and 26 floors, and an isometric action RPG with classes, procedural depths and bosses. No download, no account.',
            'intro': 'Looking for a run-based RPG like Slay the Spire? These two roguelike games run in the browser. Shattered Pixel Dungeon is the open-source roguelike: pick one of six heroes, go down 26 floors and try again with what you learned. Sunforge is an isometric action RPG: choose a class, descend through procedural depths and fight elite packs and bosses.',
            'faq': [
                ('Is there a free game like Slay the Spire in the browser?',
                 'Yes. Shattered Pixel Dungeon and Sunforge are free browser roguelike games: every run is different and a loss starts a new run.'),
                ('Are they card games too?',
                 'No. Both are roguelike dungeon RPGs with the same short run and new run rhythm, not deck builders.'),
                ('Do they work on a phone?',
                 'Shattered Pixel Dungeon is played one step at a time and works well on a phone. Sunforge is a 3D game and plays best with a mouse and keyboard.'),
            ],
            'picks': [
                ('shattered-pixel-dungeon', 'The open-source roguelike: six heroes, 26 floors and hundreds of items, one step at a time.'),
                ('sunforge', 'An isometric action RPG: pick a class and fight through procedural depths, elite packs and bosses.'),
            ],
        },
        'ar': {
            'word': 'ألعاب مثل سلاي ذا سباير',
            'title': 'ألعاب مثل سلاي ذا سباير — ألعاب روجلايك وزنانق مجانية في المتصفح | MD Nexa',
            'desc': 'ألعاب روجلايك مثل سلاي ذا سباير مجانية في المتصفح: جولة بكسلية بستة أبطال و26 طابقًا، ولعبة أكشن ثلاثية الأبعاد بفئات وطوابق عشوائية وزعماء. بدون تحميل وبدون حساب.',
            'intro': 'تبحث عن لعبة تقمص أدوار بجولات مثل سلاي ذا سباير؟ هاتان لعبتا روجلايك تعملان في المتصفح. شاترد بكسل دانجن هي الروجلايك مفتوحة المصدر: اختر واحدًا من ستة أبطال، وانزل 26 طابقًا، وأعد المحاولة بما تعلمته. وصن فورج لعبة أكشن ثلاثية الأبعاد: اختر فئة وانزل في طوابق عشوائية وقاتل مجموعات وزعماء.',
            'faq': [
                ('هل توجد لعبة مثل سلاي ذا سباير مجانية في المتصفح؟',
                 'نعم. شاترد بكسل دانجن وصن فورج لعبتا روجلايك مجانيتان في المتصفح: كل جولة مختلفة والخسارة بداية جولة جديدة.'),
                ('هل هما لعبتا بطاقات أيضًا؟',
                 'لا. كلتاهما لعبتا روجلايك وزنانق بنفس إيقاع الجولة القصيرة وإعادة البدء، وليستا لعبتي بناء رزم بطاقات.'),
                ('هل تعملان على الجوال؟',
                 'شاترد بكسل دانجن تُلعب خطوة بخطوة وتناسب الجوال. وصن فورج لعبة ثلاثية الأبعاد وتناسب الفأرة ولوحة المفاتيح أكثر.'),
            ],
            'picks': [
                ('shattered-pixel-dungeon', 'الروجلايك مفتوحة المصدر: ستة أبطال و26 طابقًا ومئات الأدوات، خطوة بخطوة.'),
                ('sunforge', 'أكشن ثلاثي الأبعاد: اختر فئة وقاتل عبر طوابق عشوائية ومجموعات وزعماء.'),
            ],
        },
    },
    'games-like-suika': {
        'games': ['merge-lab', 'doubloon', 'echo-cosmos'],
        'en': {
            'word': 'games like Suika Game',
            'title': 'Games Like Suika — Free Physics Merge Puzzle Games Online | MD Nexa',
            'desc': 'Free merge games like Suika: drop blobs into a tilting physics bowl, merge coins from copper to gold, and merge planets in a glass jar. No download, no account.',
            'intro': 'Looking for a physics merge game like Suika? Merge Lab drops blobs into a tilting bowl: identical blobs merge, the pile shifts and the bowl fills up. Doubloon merges twelve ranks of coin, and ECHO: Cosmos drops planets into a glass jar where twins join into a bigger world.',
            'faq': [
                ('Is there a free game like Suika in the browser?',
                 'Yes. Merge Lab, Doubloon and ECHO: Cosmos are free browser merge games with touch and mouse controls.'),
                ('Which one plays most like Suika?',
                 'Merge Lab. You drop pieces into a container with real physics, identical pieces merge, and the space fills up as you go.'),
                ('Do they work on a phone?',
                 'Yes. All three are made for taps and drags, so they run on a phone and on a desktop.'),
            ],
            'picks': [
                ('merge-lab', 'Drop blobs into a tilting physics bowl: identical blobs merge and the pile keeps shifting.'),
                ('doubloon', 'A merge puzzle with twelve ranks of coin and a board that fills as you climb.'),
                ('echo-cosmos', 'Drop planets into a glass jar, merge twins and grow a small world.'),
            ],
        },
        'ar': {
            'word': 'ألعاب مثل سويكا',
            'title': 'ألعاب مثل سويكا — ألعاب دمج فيزيائية مجانية في المتصفح | MD Nexa',
            'desc': 'ألعاب دمج مثل سويكا مجانية في المتصفح: أسقط الكتل في وعاء فيزيائي مائل، وادمج العملات من النحاس إلى الذهب، وادمج الكواكب في جرة زجاجية. بدون تحميل وبدون حساب.',
            'intro': 'تبحث عن لعبة دمج فيزيائية مثل سويكا؟ مختبر الدمج يسقط الكتل في وعاء مائل: المتشابه يندمج والكومة تنزاح والوعاء يمتلئ. ودبلون يدمج اثنتي عشرة رتبة من العملات، وإيكو: الكون يسقط الكواكب في جرة زجاجية حيث يندمج المتشابهان في عالم أكبر.',
            'faq': [
                ('هل توجد لعبة مثل سويكا مجانية في المتصفح؟',
                 'نعم. مختبر الدمج ودبلون وإيكو: الكون ألعاب دمج مجانية في المتصفح تعمل باللمس وبالفأرة.'),
                ('أيها أقرب إلى سويكا؟',
                 'مختبر الدمج. تسقط القطع في وعاء بفيزياء حقيقية، والمتشابه يندمج، والمساحة تمتلئ تدريجيًا.'),
                ('هل تعمل على الجوال؟',
                 'نعم. الثلاث مصممة للّمس والسحب، فتعمل على الجوال وعلى الحاسوب.'),
            ],
            'picks': [
                ('merge-lab', 'أسقط الكتل في وعاء مائل: المتشابه يندمج والكومة تتحرك بفيزياء حقيقية.'),
                ('doubloon', 'لغز دمج باثنتي عشرة رتبة من العملات ولوحة تمتلئ كلما تقدمت.'),
                ('echo-cosmos', 'أسقط الكواكب في جرة زجاجية وادمج المتشابهين وكبّر عالمك.'),
            ],
        },
    },
    'games-like-block-blast': {
        'games': ['echo-blocks', '2048', 'neon-stack'],
        'en': {
            'word': 'games like Block Blast',
            'title': 'Games Like Block Blast — Free Block Puzzle Games Online | MD Nexa',
            'desc': 'Free block puzzles like Block Blast: an 8x8 neon board, the 2048 sliding tile puzzle and a one-tap stacker. No download, no account, works offline.',
            'intro': 'Want a block puzzle like Block Blast? ECHO: Blocks gives you an 8x8 neon board: drag pieces, fill rows and columns, chain combos and unlock new styles. 2048 is the sliding tile classic, and Neon Stack drops one block at a time: land it clean and keep the tower thin.',
            'faq': [
                ('Is there a free game like Block Blast in the browser?',
                 'Yes. ECHO: Blocks is an 8x8 block puzzle made by MD Nexa, and 2048 and Neon Stack are free browser puzzles too.'),
                ('Which one is closest to Block Blast?',
                 'ECHO: Blocks. You drag different pieces onto an 8x8 board and clear full rows and columns for combos.'),
                ('Do they work offline?',
                 'Yes. All three are MD Nexa games and keep running without a connection after the first visit.'),
            ],
            'picks': [
                ('echo-blocks', 'An 8x8 neon block puzzle: drag pieces, clear rows and columns and chain combos.'),
                ('2048', 'The sliding tile classic: merge equal numbers and reach 2048.'),
                ('neon-stack', 'One tap drops a sliding block: land it clean and keep the tower thin.'),
            ],
        },
        'ar': {
            'word': 'ألعاب مثل بلوك بلاست',
            'title': 'ألعاب مثل بلوك بلاست — ألعاب مكعبات وألغاز مجانية في المتصفح | MD Nexa',
            'desc': 'ألعاب مكعبات مثل بلوك بلاست مجانية في المتصفح: لوحة نيون 8×8، ولغز 2048 المنزلق، ولعبة تكديس بنقرة. بدون تحميل وبدون حساب، وتعمل بدون إنترنت.',
            'intro': 'تبحث عن لعبة مكعبات مثل بلوك بلاست؟ إيكو: المكعبات تعطيك لوحة نيون 8×8: اسحب القطع، واملأ الصفوف والأعمدة، واجمع الكومبو وافتح أشكالًا جديدة. و2048 هي لغز الأرقام المنزلقة الكلاسيكي، والمكدّس النيون يسقط مكعبًا واحدًا في كل نقرة: أنزله بدقة وحافظ على البرج رفيعًا.',
            'faq': [
                ('هل توجد لعبة مثل بلوك بلاست مجانية في المتصفح؟',
                 'نعم. إيكو: المكعبات لغز مكعبات 8×8 من صنع MD Nexa، و2048 والمكدّس النيون ألغاز مجانية في المتصفح أيضًا.'),
                ('أيها أقرب إلى بلوك بلاست؟',
                 'إيكو: المكعبات. تسحب قطعًا مختلفة إلى لوحة 8×8 وتصفّي الصفوف والأعمدة الكاملة لتجمع كومبو.'),
                ('هل تعمل بدون إنترنت؟',
                 'نعم. الثلاث من صنع MD Nexa وتعمل بدون اتصال بعد أول زيارة.'),
            ],
            'picks': [
                ('echo-blocks', 'لغز مكعبات نيون 8×8: اسحب القطع واملأ الصفوف والأعمدة واجمع الكومبو.'),
                ('2048', 'لغز الأرقام المنزلق الكلاسيكي: ادمج المتساوي ووصل إلى 2048.'),
                ('neon-stack', 'نقرة واحدة تسقط مكعبًا منزلقًا: أنزله بدقة وحافظ على البرج رفيعًا.'),
            ],
        },
    },
    'games-like-angry-birds': {
        'games': ['gravity-well', 'one-shot'],
        'en': {
            'word': 'games like Angry Birds',
            'title': 'Games Like Angry Birds — Free Slingshot and Physics Games | MD Nexa',
            'desc': 'Free physics games like Angry Birds: slingshot an orb around a planet and bounce arrows off trees. No download, no account.',
            'intro': 'Want a slingshot physics game like Angry Birds? Gravity Well is a slingshot puzzle: pull the orb back, let the planet bend its path and reach the portal. One Shot is a ricochet puzzle shooter: drag to aim and bounce arrows off the trees to hit the target.',
            'faq': [
                ('Is there a free game like Angry Birds in the browser?',
                 'Yes. Gravity Well and One Shot are free browser physics puzzles with drag-to-aim controls.'),
                ('Are they the same as Angry Birds?',
                 'No. Both use aim-and-release physics puzzle play, but with an orb and a slingshot in Gravity Well and arrows in One Shot.'),
                ('Do they work on a phone?',
                 'Yes. Both use drag controls and work on touch screens.'),
            ],
            'picks': [
                ('gravity-well', 'Slingshot the orb, let the planet bend its path, and reach the portal.'),
                ('one-shot', 'A ricochet puzzle shooter: drag to aim, bounce arrows off trees and hit the target.'),
            ],
        },
        'ar': {
            'word': 'ألعاب مثل أنغري بيردز',
            'title': 'ألعاب مثل أنغري بيردز — ألغاز فيزياء ومقلاع مجانية في المتصفح | MD Nexa',
            'desc': 'ألعاب فيزياء مثل أنغري بيردز مجانية في المتصفح: أطلق كرة بالمقلاع حول كوكب، واجعل الأسهم ترتد عن الأشجار. بدون تحميل وبدون حساب.',
            'intro': 'تبحث عن لعبة مقلاع وفيزياء مثل أنغري بيردز؟ بئر الجاذبية لغز بالمقلاع: اسحب الكرة إلى الخلف واترك الكوكب يحني مسارها حتى تصل إلى البوابة. وون شوت لعبة تصويب بالارتداد: اسحب للتصويب واجعل الأسهم ترتد عن الأشجار لتصيب الهدف.',
            'faq': [
                ('هل توجد لعبة مثل أنغري بيردز مجانية في المتصفح؟',
                 'نعم. بئر الجاذبية وون شوت ألغاز فيزياء مجانية في المتصفح تعمل بالسحب والتصويب.'),
                ('هل هما نفس أنغري بيردز؟',
                 'لا. كلتاهما تعتمد على التصويب والإطلاق، لكن بئر الجاذبية بكرة ومقلاع وون شوت بالسهام.'),
                ('هل تعملان على الجوال؟',
                 'نعم. كلتاهما تعمل بالسحب وتناسب شاشة اللمس.'),
            ],
            'picks': [
                ('gravity-well', 'أطلق الكرة بالمقلاع ودع الكوكب يحني مسارها حتى البوابة.'),
                ('one-shot', 'تصويب بالارتداد: اسحب للتصويب واجعل الأسهم ترتد عن الأشجار لتصيب الهدف.'),
            ],
        },
    },
    'games-like-cut-the-rope': {
        'games': ['rubber-grab', 'ink-road'],
        'en': {
            'word': 'games like Cut the Rope',
            'title': 'Games Like Cut the Rope — Free Physics Puzzle Games Online | MD Nexa',
            'desc': 'Free physics puzzles like Cut the Rope: a stretchy rubber arm across 100 rooms and a physics drawing puzzle with ink. No download, no account.',
            'intro': 'Want a physics puzzle like Cut the Rope? Rubber Grab gives you a stretchy rubber arm and 100 rooms: fling your hand, swing from hooks and reach the door. Ink Road lets you draw a road with your finger or mouse and watch physics carry the ball.',
            'faq': [
                ('Is there a free game like Cut the Rope in the browser?',
                 'Yes. Rubber Grab and Ink Road are free browser physics puzzles made by MD Nexa.'),
                ('Which one is closer to Cut the Rope?',
                 'Rubber Grab. You pull a stretchy arm, swing across each room and plan every move in 100 physics rooms.'),
                ('Do they work offline?',
                 'Yes. Both are MD Nexa games and work without internet after the first visit.'),
            ],
            'picks': [
                ('rubber-grab', 'A stretchy-arm puzzle platformer with 100 rooms: fling your rubber hand and swing across.'),
                ('ink-road', 'Draw an ink road with your finger and let physics carry the ball to the goal.'),
            ],
        },
        'ar': {
            'word': 'ألعاب مثل كت ذا روب',
            'title': 'ألعاب مثل كت ذا روب — ألغاز فيزياء مجانية في المتصفح | MD Nexa',
            'desc': 'ألغاز فيزياء مثل كت ذا روب مجانية في المتصفح: ذراع مطاطية عبر 100 غرفة، ولغز رسم بالحبر. بدون تحميل وبدون حساب.',
            'intro': 'تبحث عن لغز فيزياء مثل كت ذا روب؟ روبَر غراب يعطيك ذراعًا مطاطية و100 غرفة: ارمِ يدك وتعلق بالخطاطيف ووصل إلى الباب. وإنك رود يتركك ترسم طريقًا بإصبعك أو بالفأرة وتترك الفيزياء تنقل الكرة إلى الهدف.',
            'faq': [
                ('هل توجد لعبة مثل كت ذا روب مجانية في المتصفح؟',
                 'نعم. روبَر غراب وإنك رود لغزا فيزياء مجانيان في المتصفح من صنع MD Nexa.'),
                ('أيهما أقرب إلى كت ذا روب؟',
                 'روبَر غراب. تسحب ذراعًا مطاطية وتتأرجح في كل غرفة وتخطط لكل حركة عبر 100 غرفة فيزيائية.'),
                ('هل تعملان بدون إنترنت؟',
                 'نعم. كلتاهما من صنع MD Nexa وتعمل بدون إنترنت بعد أول زيارة.'),
            ],
            'picks': [
                ('rubber-grab', 'منصات ألغاز بذراع مطاطية و100 غرفة: ارمِ يدك المطاطية وتأرجح عبر الغرفة.'),
                ('ink-road', 'ارسم طريق حبر بإصبعك ودع الفيزياء تنقل الكرة إلى الهدف.'),
            ],
        },
    },
    'best-browser-games': {
        'games': ['neon-runner', 'echo-survivors', 'hole-city', 'echo-blocks', '2048', 'cinderwatch', 'turbo-drift', 'chess', 'solitaire', 'mahjong-solitaire', 'slice-rush', 'sky-isles'],
        'en': {
            'word': 'best free browser games',
            'title': 'Best Free Browser Games to Play Online in 2026 (No Download) | MD Nexa',
            'desc': 'The best free browser games you can play right now: a neon runner, a survival arena, a hole that swallows the city, block puzzles, tower defence, karts, chess and more. No download, no account.',
            'intro': 'Twelve free browser games from the MD Nexa arcade, picked by genre and rated by players: a one-tap runner, an auto-fire survival arena, a hole that swallows the city, an 8x8 block puzzle, tower defence, kart racing, chess, solitaire and more. Every one opens in a tab, works on a phone and saves your best score on your device.',
            'faq': [
                ('What is the best free browser game to start with?',
                 'Start with Neon Runner for an instant one-tap game, ECHO: Survivors for a longer run, or 2048 for a quiet two-minute puzzle.'),
                ('Are these browser games really free?',
                 'Yes. All twelve are free, need no account and have no ads inside the game.'),
                ('Can I play them on a phone?',
                 'Yes. Every game on this page uses touch controls and runs in a phone browser.'),
            ],
            'picks': [
                ('neon-runner', 'A rooftop run over a neon city: jump, double jump and dodge spikes and drones.'),
                ('echo-survivors', 'A fast neon survival arena: drag to move, auto-fire, grab crates and beat giant bosses.'),
                ('hole-city', 'Be the hole: swallow the street and grow wide before the three-minute clock runs out.'),
                ('echo-blocks', 'An 8x8 neon block puzzle with combos, an echo pulse and 80 levels.'),
                ('2048', 'The sliding tile classic, with your best score kept on your device.'),
                ('cinderwatch', 'A 3D tower defence: four towers, twenty monster types and five lands.'),
                ('turbo-drift', 'Weave through traffic on a neon highway and bank nitro for the boost.'),
                ('chess', 'Full chess against the computer: drag to move and pick from five levels.'),
                ('solitaire', 'Klondike with undo, hints, auto-play and a clock.'),
                ('mahjong-solitaire', 'The 144-tile turtle with hints, undo and a shuffle.'),
                ('slice-rush', 'Swipe through flying fruit, chain combos and keep the blade away from bombs.'),
                ('sky-isles', 'Explore nine floating 3D islands above the clouds.'),
            ],
        },
        'ar': {
            'word': 'أفضل الألعاب المجانية في المتصفح',
            'title': 'أفضل الألعاب المجانية في المتصفح 2026 — بدون تحميل | MD Nexa',
            'desc': 'أفضل ألعاب المتصفح المجانية التي تلعبها الآن: عدّاء نيون، ساحة نجاة، ثقب يبتلع المدينة، ألغاز مكعبات، دفاع عن أبراج، سباق، شطرنج وغيرها. بدون تحميل وبدون حساب.',
            'intro': 'اثنتا عشرة لعبة مجانية في المتصفح من أركيد MD Nexa، مختارة حسب التصنيف ومقيّمة من اللاعبين: عدّاء بنقرة، وساحة نجاة بإطلاق تلقائي، وثقب يبتلع المدينة، ولغز مكعبات 8×8، ودفاع عن أبراج، وسباق كارت، وشطرنج وسوليتير وغيرها. كلها تفتح في تبويب واحد، وتعمل على الجوال، وتحفظ أفضل نتيجة على جهازك.',
            'faq': [
                ('ما أفضل لعبة مجانية في المتصفح أبدأ بها؟',
                 'ابدأ بعدّاء النيون للعب فوري بنقرة، أو إيكو: الناجون لجولة أطول، أو 2048 للغز هادئ في دقيقتين.'),
                ('هل هذه الألعاب مجانية فعلًا؟',
                 'نعم. الاثنتا عشرة مجانية، ولا تحتاج حسابًا، ولا إعلانات داخل اللعبة.'),
                ('هل أستطيع لعبها على الجوال؟',
                 'نعم. كل لعبة في هذه الصفحة تعمل باللمس وتعمل في متصفح الجوال.'),
            ],
            'picks': [
                ('neon-runner', 'جري على أسطح مدينة نيون: اقفز قفزة مزدوجة وتفادَ الأشواك والدرونات.'),
                ('echo-survivors', 'ساحة نجاة نيون سريعة: اسحب للحركة، إطلاق تلقائي، والتقط الصناديق واهزم الرؤساء.'),
                ('hole-city', 'كن الثقب: ابتلع الشارع وكبّر الثقب قبل انتهاء ثلاث دقائق.'),
                ('echo-blocks', 'لغز مكعبات نيون 8×8 بكومبو ونبضة إيكو و80 مستوى.'),
                ('2048', 'لغز الأرقام المنزلق الكلاسيكي، مع حفظ أفضل نتيجة على جهازك.'),
                ('cinderwatch', 'دفاع عن أبراج ثلاثي الأبعاد: أربعة أبراج وعشرون وحشًا وخمس أراضٍ.'),
                ('turbo-drift', 'تسلل بين السيارات على طريق نيون سريع واجمع النيترو للانطلاق.'),
                ('chess', 'شطرنج كامل ضد الكمبيوتر: اسحب للتحريك واختر من خمسة مستويات.'),
                ('solitaire', 'سوليتير كلوندايك بتراجع وتلميحات ولعب تلقائي وساعة.'),
                ('mahjong-solitaire', 'سلحفاة الماهجونغ ذات 144 قطعة، مع تلميحات وتراجع وخلط.'),
                ('slice-rush', 'مرّر إصبعك لتقطيع الفاكهة واجمع الكومبو وتفادَ القنابل.'),
                ('sky-isles', 'استكشف تسع جزر طائرة ثلاثية الأبعاد فوق السحاب.'),
            ],
        },
    },
    'games-like-mario-kart': {
        'games': ['kart-royale', 'hexgl', 'turbo-drift'],
        'en': {
            'word': 'games like Mario Kart',
            'title': 'Games Like Mario Kart — Free Browser Kart Racing Games | MD Nexa',
            'desc': 'Free kart and racing games like Mario Kart in your browser: a 3D kart racer with drift mini-turbos and items, an anti-gravity sky racer, and a neon highway drift game. No download, no account.',
            'intro': 'Want a kart racer like Mario Kart that runs in the browser? Kart Royale is a 3D kart racer with drift mini-turbos, items and seven rivals on a procedural circuit. HexGL is an anti-gravity racer on a sky track with boost pads, and Turbo Drift weaves through traffic on a neon highway.',
            'faq': [
                ('Is there a free browser game like Mario Kart?',
                 'Yes. Kart Royale, HexGL and Turbo Drift are free browser racing games with no download and no account.'),
                ('Which one is closest to Mario Kart?',
                 'Kart Royale: a 3D kart racer with drifting, mini-turbos and items against seven rivals on a procedurally built circuit.'),
                ('Do they work on a phone?',
                 'Yes. All three open in the phone browser; play in landscape for the widest view of the track.'),
            ],
            'picks': [
                ('kart-royale', 'A 3D kart racer: drift, mini-turbos and items on a procedural circuit with seven rivals.'),
                ('hexgl', 'An anti-gravity racer on a sky track with boost pads and a lap time worth chasing.'),
                ('turbo-drift', 'Weave through traffic on a winding neon highway, bank nitro for the boost and survive the pace.'),
            ],
        },
        'ar': {
            'word': 'ألعاب مثل ماريو كارت',
            'title': 'ألعاب مثل ماريو كارت — ألعاب سباق وكارت مجانية في المتصفح | MD Nexa',
            'desc': 'ألعاب كارت وسباق مثل ماريو كارت مجانية في المتصفح: سباق كارت ثلاثي الأبعاد بانزلاق وتيربو وعناصر، وسباق مضاد للجاذبية في السماء، وسباق دريفت على طريق نيون. بدون تحميل وبدون حساب.',
            'intro': 'تبحث عن سباق كارت مثل ماريو كارت يعمل في المتصفح؟ كارت رويال سباق كارت ثلاثي الأبعاد فيه انزلاق وتيربو مصغّر وعناصر وسبعة منافسين على مسار متولّد. وهيكس جي إل سباق مضاد للجاذبية على مسار في السماء، ودريفت تيربو يشق طريقه بين السيارات على طريق نيون.',
            'faq': [
                ('هل توجد لعبة مثل ماريو كارت مجانية في المتصفح؟',
                 'نعم. كارت رويال وهيكس جي إل ودريفت تيربو ألعاب سباق مجانية في المتصفح بلا تحميل وبلا حساب.'),
                ('أي واحدة أقرب إلى ماريو كارت؟',
                 'كارت رويال: سباق كارت ثلاثي الأبعاد فيه انزلاق وتيربو مصغّر وعناصر ضد سبعة منافسين على مسار متولّد.'),
                ('هل تعمل على الجوال؟',
                 'نعم. الثلاث تفتح في متصفح الجوال؛ العب بالوضع الأفقي لرؤية أوضح للمسار.'),
            ],
            'picks': [
                ('kart-royale', 'سباق كارت ثلاثي الأبعاد: انزلق واستخدم التيربو والعناصر على مسار متولّد مع سبعة منافسين.'),
                ('hexgl', 'سباق مضاد للجاذبية على مسار في السماء، مع معزّزات سرعة ووقت لفّة يستحق المطاردة.'),
                ('turbo-drift', 'اشق بين السيارات على طريق نيون متعرّج، واشحن النيترو، واصمد أمام السرعة.'),
            ],
        },
    },
    'games-like-hades': {
        'games': ['sunforge', 'loststorm', 'shattered-pixel-dungeon', 'kilnheart'],
        'en': {
            'word': 'games like Hades',
            'title': 'Games Like Hades — Free Action Roguelike Games in Your Browser | MD Nexa',
            'desc': 'Free action roguelike games like Hades: an isometric action RPG with classes and procedural depths, a storm-swept 3D action RPG, a six-hero dungeon crawler and a clay action RPG. No download, no account.',
            'intro': 'Want an action roguelike like Hades? Sunforge is an isometric action RPG where you pick a class and descend through procedural depths and bosses. The Lost Storm is a 3D action RPG with skill points, Shattered Pixel Dungeon is a six-hero roguelike with 26 floors, and Kilnheart smashes through clay enemies with a mallet and an upgrade between zones.',
            'faq': [
                ('Is there a free action roguelike like Hades in the browser?',
                 'Yes. Sunforge, The Lost Storm, Shattered Pixel Dungeon and Kilnheart are free browser games with no download and no account.'),
                ('Which one is closest to Hades?',
                 'Sunforge: an isometric action RPG where you pick a class, descend through procedural depths and fight elite packs and bosses.'),
                ('Are they real-time or turn-based?',
                 'Sunforge, The Lost Storm and Kilnheart play in real time. Shattered Pixel Dungeon is played one step at a time.'),
            ],
            'picks': [
                ('sunforge', 'An isometric action RPG: pick a class, descend through procedural depths and fight elite packs and bosses.'),
                ('loststorm', 'A 3D isometric action RPG: click to move and fight, spend skill points and walk into a world with its own weather.'),
                ('shattered-pixel-dungeon', 'A turn-based roguelike: six heroes, 26 floors and hundreds of items, one step at a time.'),
                ('kilnheart', 'A clay action RPG: smash husks with a mallet and pick an upgrade between zones.'),
            ],
        },
        'ar': {
            'word': 'ألعاب مثل هاديس',
            'title': 'ألعاب مثل هاديس — ألعاب أكشن روجلايك مجانية في المتصفح | MD Nexa',
            'desc': 'ألعاب أكشن روجلايك مثل هاديس مجانية في المتصفح: لعبة أدوار أكشن بمنظور مائل وصنف وأعماق متجددة، ولعبة أدوار أكشن ثلاثية الأبعاد، ولعبة تقمص أدوار بستة أبطال، ولعبة أكشن من عالم الطين. بدون تحميل وبدون حساب.',
            'intro': 'تبحث عن لعبة أكشن روجلايك مثل هاديس؟ صن فورج لعبة أدوار أكشن بمنظور مائل: اختر صنفك وانزل في أعماق متجددة وواجه الزعماء. والعاصفة التائهة لعبة أدوار أكشن ثلاثية الأبعاد بنقاط مهارات، وشاترد بكسل دانجن روجلايك بستة أبطال و26 طابقًا، وقلب الطين يحطّم القشور بالمطرقة مع ترقية بين المناطق.',
            'faq': [
                ('هل توجد لعبة أكشن روجلايك مثل هاديس مجانية في المتصفح؟',
                 'نعم. صن فورج والعاصفة التائهة وشاترد بكسل دانجن وقلب الطين ألعاب مجانية في المتصفح بلا تحميل وبلا حساب.'),
                ('أي واحدة أقرب إلى هاديس؟',
                 'صن فورج: لعبة أدوار أكشن بمنظور مائل تختار فيها صنفك وتنزل في أعماق متجددة وتواجه جماعات النخبة والزعماء.'),
                ('هل هي بأسلوب الوقت الحقيقي أم بالدور؟',
                 'صن فورج والعاصفة التائهة وقلب الطين تُلعب في الوقت الحقيقي. شاترد بكسل دانجن تُلعب خطوة بخطوة.'),
            ],
            'picks': [
                ('sunforge', 'لعبة أدوار أكشن بمنظور مائل: اختر صنفك وانزل في أعماق متجددة وواجه النخبة والزعماء.'),
                ('loststorm', 'لعبة أدوار أكشن ثلاثية الأبعاد بمنظور مائل: انقر للحركة والقتال، ووزّع نقاط المهارات، وواجه عالمًا بطقسه الخاص.'),
                ('shattered-pixel-dungeon', 'روجلايك بالدور: ستة أبطال و26 طابقًا ومئات الأدوات، خطوة بخطوة.'),
                ('kilnheart', 'لعبة أكشن من عالم الطين: حطّم القشور بالمطرقة واختر ترقية بين المناطق.'),
            ],
        },
    },
    'games-like-jetpack-joyride': {
        'games': ['sky-hop', 'neon-runner', 'flip-rush', 'tiny-planet'],
        'en': {
            'word': 'games like Jetpack Joyride',
            'title': 'Games Like Jetpack Joyride — Free One-Tap Runner Games Online | MD Nexa',
            'desc': 'Free one-tap runner games like Jetpack Joyride: a paper glider threading towers, a rooftop neon runner, a gravity-flip runner and a 3D endless runner on a tiny planet. No download, no account.',
            'intro': 'Want a one-tap endless runner like Jetpack Joyride? Sky Hop flies a paper glider through towers with a tap to lift, Neon Runner jumps and double-jumps across neon rooftops, Flip Rush swaps floor and ceiling with every tap, and Tiny Planet runs around a small 3D world that spins under your feet.',
            'faq': [
                ('Is there a free game like Jetpack Joyride in the browser?',
                 'Yes. Sky Hop, Neon Runner, Flip Rush and Tiny Planet are free one-tap browser games with no download and no account.'),
                ('Which one is closest to Jetpack Joyride?',
                 'Sky Hop: tap to lift a paper glider, thread the towers and ride the thermals for as long as you can.'),
                ('Do they work on a phone?',
                 'Yes. All four are played with a tap or a press, so they work on phone and desktop.'),
            ],
            'picks': [
                ('sky-hop', 'A paper glider over a sunset city: tap to lift, thread the towers and ride the thermals.'),
                ('neon-runner', 'A rooftop run over a neon city: jump, double jump and keep off the spikes and drones.'),
                ('flip-rush', 'A one-tap endless gravity-flip runner: tap to swap floor and ceiling, dodge spikes and chase your best score.'),
                ('tiny-planet', 'A 3D endless runner on a tiny world: hop ridges, dodge spikes and collect crystals.'),
            ],
        },
        'ar': {
            'word': 'ألعاب مثل جيتباك جوي رايد',
            'title': 'ألعاب مثل جيتباك جوي رايد — ألعاب جري بضغطة واحدة مجانية في المتصفح | MD Nexa',
            'desc': 'ألعاب جري لا نهائية بضغطة واحدة مثل جيتباك جوي رايد: طائرة ورقية تعبر الأبراج، وعدّاء فوق أسطح نيون، وجري يقلب الجاذبية، وجري ثلاثي الأبعاد على كوكب صغير. بدون تحميل وبدون حساب.',
            'intro': 'تبحث عن لعبة جري لا نهائية بضغطة واحدة مثل جيتباك جوي رايد؟ قفزة السماء تطير بطائرة ورقية بين الأبراج بنقرة للارتفاع، وعدّاء النيون يقفز قفزة مزدوجة فوق أسطح نيون، وفلب رش يقلب الأرض والسقف بكل ضغطة، وكوكب صغير يجري حول عالم ثلاثي الأبعاد يدور تحت قدميك.',
            'faq': [
                ('هل توجد لعبة مثل جيتباك جوي رايد مجانية في المتصفح؟',
                 'نعم. قفزة السماء وعدّاء النيون وفلب رش وكوكب صغير ألعاب مجانية بضغطة واحدة في المتصفح بلا تحميل وبلا حساب.'),
                ('أي واحدة أقرب إلى جيتباك جوي رايد؟',
                 'قفزة السماء: انقر لترفع الطائرة الورقية، واعبر بين الأبراج، واركب التيارات الدافئة أطول وقت ممكن.'),
                ('هل تعمل على الجوال؟',
                 'نعم. الأربع تُلعب بنقرة أو ضغطة، فتعمل على الجوال والكمبيوتر.'),
            ],
            'picks': [
                ('sky-hop', 'طائرة ورقية فوق مدينة عند الغسق: انقر لترتفع، واعبر بين الأبراج، واركب التيارات الدافئة.'),
                ('neon-runner', 'جري فوق أسطح مدينة نيون: اقفز واقفز مرة أخرى وتفادَ الأشواك والدروع.'),
                ('flip-rush', 'جري لا نهائي بضغطة واحدة: كل ضغطة تقلب الأرض والسقف، وتفادَ الأشواك واطرد أفضل نتيجة.'),
                ('tiny-planet', 'جري ثلاثي الأبعاد على كوكب صغير: اقفز فوق التلال وتفادَ الأشواك واجمع البلورات.'),
            ],
        },
    },
    'games-like-woodoku': {
        'games': ['echo-blocks', 'neon-stack', '2048'],
        'en': {
            'word': 'games like Woodoku',
            'title': 'Games Like Woodoku — Free Block Puzzle Games Online | MD Nexa',
            'desc': 'Free block puzzle games like Woodoku: a neon 8x8 block puzzle with musical combos, a one-tap sliding block stacker and the sliding-tile classic 2048. No download, no account.',
            'intro': 'Want a block puzzle like Woodoku? ECHO: Blocks is an 8x8 block puzzle where you drag pieces, fill rows and columns, chain musical combos and unlock styles across 80 levels. Neon Stack drops one sliding block per tap, and 2048 merges sliding tiles up to 2048 and beyond.',
            'faq': [
                ('Is there a free block puzzle like Woodoku?',
                 'Yes. ECHO: Blocks, Neon Stack and 2048 are free browser puzzles with no download and no account.'),
                ('Which one is closest to Woodoku?',
                 'ECHO: Blocks: drag pieces onto an 8x8 board, fill rows and columns to clear them, and chain combos across 80 levels.'),
                ('Do they work offline?',
                 'Yes. Look for the Works offline mark on the game card: ECHO: Blocks and 2048 keep working without internet after the first visit.'),
            ],
            'picks': [
                ('echo-blocks', 'A neon 8x8 block puzzle: drag pieces, fill rows and columns, chain musical combos and unlock styles across 80 levels.'),
                ('neon-stack', 'One tap drops a sliding block: land it clean, keep the tower thin and chase perfect hits.'),
                ('2048', 'The sliding-tile classic: move tiles, merge equal numbers and reach 2048 and beyond.'),
            ],
        },
        'ar': {
            'word': 'ألعاب مثل وودوكو',
            'title': 'ألعاب مثل وودوكو — ألعاب ألغاز مكعبات مجانية في المتصفح | MD Nexa',
            'desc': 'ألعاب ألغاز مكعبات مثل وودوكو مجانية في المتصفح: لغز مكعبات نيون على لوح 8×8 بكومبو وموسيقى، ولعبة مكعب منزلق بضغطة، ولغز البلاطات الكلاسيكي 2048. بدون تحميل وبدون حساب.',
            'intro': 'تبحث عن لغز مكعبات مثل وودوكو؟ إيكو: المكعبات لغز على لوح 8×8 تسحب فيه القطع وتملأ الصفوف والأعمدة وتُسلسل الكومبو وتفتح الأنماط عبر 80 مستوى. والمكدّس النيون يُسقط مكعبًا منزلقًا بكل نقرة، و2048 يدمج البلاطات حتى 2048 وما بعدها.',
            'faq': [
                ('هل يوجد لغز مكعبات مثل وودوكو مجاني؟',
                 'نعم. إيكو: المكعبات والمكدّس النيون و2048 ألغاز مجانية في المتصفح بلا تحميل وبلا حساب.'),
                ('أي واحدة أقرب إلى وودوكو؟',
                 'إيكو: المكعبات: اسحب القطع على لوح 8×8، واملأ الصفوف والأعمدة لتمسحها، وسلسل الكومبو عبر 80 مستوى.'),
                ('هل تعمل دون إنترنت؟',
                 'نعم. ابحث عن علامة «تعمل دون إنترنت» على بطاقة اللعبة: إيكو: المكعبات و2048 تستمران بلا اتصال بعد أول زيارة.'),
            ],
            'picks': [
                ('echo-blocks', 'لغز مكعبات نيون على لوح 8×8: اسحب القطع واملأ الصفوف والأعمدة وسلسل الكومبو وافتح الأنماط عبر 80 مستوى.'),
                ('neon-stack', 'نقرة واحدة تُسقط مكعبًا منزلقًا: أنزله بدقة وحافظ على برج رفيع واطرد الضربات المثالية.'),
                ('2048', 'لغز البلاطات الكلاسيكي: حرّك البلاطات وادمج المتشابه حتى تصل إلى 2048 وما بعدها.'),
            ],
        },
    },
    'games-like-agar-io': {
        'games': ['hole-city', 'neon-snake', 'merge-lab'],
        'en': {
            'word': 'games like Agar.io',
            'title': 'Games Like Agar.io — Free Grow-and-Eat Browser Games | MD Nexa',
            'desc': 'Free browser games like Agar.io: swallow the city as a growing hole, eat orbs and grow a longer neon snake, and merge blobs into bigger ranks. No download, no account.',
            'intro': 'Want a grow-and-eat game like Agar.io? Hole City makes you the hole: swallow people, cars and buildings until the whole block fits. Neon Snake grows longer and faster with every orb, and Merge Lab merges matching blobs from Mote to Nova while you keep the pile under the line.',
            'faq': [
                ('Is there a free game like Agar.io in the browser?',
                 'Yes. Hole City, Neon Snake and Merge Lab are free browser games with no download and no account.'),
                ('Which one is closest to Agar.io?',
                 'Hole City: you start as a small hole in the street and swallow everything you can to grow before the clock runs out.'),
                ('Do they work on a phone?',
                 'Yes. All three use taps, drags or simple controls and work on phone and desktop.'),
            ],
            'picks': [
                ('hole-city', 'You are the hole: swallow the street until the buildings fit, before the clock runs out.'),
                ('neon-snake', 'Eat the orbs on a neon grid, grow longer and faster, and avoid the walls and your own tail.'),
                ('merge-lab', 'Drop blobs into a tilting bowl, merge identical ones from Mote to Nova and keep the pile under the line.'),
            ],
        },
        'ar': {
            'word': 'ألعاب مثل أجار يو',
            'title': 'ألعاب مثل أجار يو — ألعاب نمو وأكل مجانية في المتصفح | MD Nexa',
            'desc': 'ألعاب مثل أجار يو مجانية في المتصفح: ابتلع المدينة كثقب يكبر، وكُل الحبوب لتُطيل ثعبان نيون، وادمج الكريات إلى رتب أكبر. بدون تحميل وبدون حساب.',
            'intro': 'تبحث عن لعبة نمو وأكل مثل أجار يو؟ مدينة الثقب تجعلك أنت الثقب: ابتلع الناس والسيارات والمباني حتى يصغر الحيّ كله. والثعبان النيون يطول ويسرع مع كل حبة، ومختبر الدمج يدمج الكريات المتماثلة من «موت» إلى «نوفا» مع إبقاء الكومة تحت الخط.',
            'faq': [
                ('هل توجد لعبة مثل أجار يو مجانية في المتصفح؟',
                 'نعم. مدينة الثقب والثعبان النيون ومختبر الدمج ألعاب مجانية في المتصفح بلا تحميل وبلا حساب.'),
                ('أي واحدة أقرب إلى أجار يو؟',
                 'مدينة الثقب: تبدأ ثقبًا صغيرًا في الشارع وتبتلع كل ما تستطيع ليكبر قبل انتهاء الوقت.'),
                ('هل تعمل على الجوال؟',
                 'نعم. الثلاث تعمل باللمس أو السحب أو بتحكم بسيط على الجوال والكمبيوتر.'),
            ],
            'picks': [
                ('hole-city', 'أنت الثقب: ابتلع الشارع حتى تصبح المباني أصغر من فمك قبل انتهاء الوقت.'),
                ('neon-snake', 'كُل الحبوب على شبكة نيون واطُلْ وازدد سرعة، وتجنّب الجدران وذيلك.'),
                ('merge-lab', 'أسقط الكريات في وعاء مائل، وادمج المتماثل من «موت» إلى «نوفا»، وأبقِ الكومة تحت الخط.'),
            ],
        },
    },
    'games-like-flappy-bird': {
        'games': ['sky-hop', 'flip-rush', 'tiny-planet'],
        'en': {
            'word': 'games like Flappy Bird',
            'title': 'Games Like Flappy Bird — Free One-Tap Browser Games | MD Nexa',
            'desc': 'Free games like Flappy Bird: tap to lift a paper glider through towers, flip gravity in a neon world, or run across a tiny planet. No download, no account.',
            'intro': 'Flappy Bird made one rule famous: one tap, one gap, keep going. These free MD Nexa games keep the one-tap idea: tap to lift, time the gap and chase your best score. They open in the browser with no download and no account.',
            'faq': [('Is there a free game like Flappy Bird in the browser?',
                     'Yes. Sky Hop is the closest: tap to lift a paper glider and thread the gaps between towers. Flip Rush is a one-tap gravity flipper, and Tiny Planet is a 3D endless runner on a tiny planet.'),
                    ('Do these one-tap games need a download or an account?',
                     'No. Each game starts with one tap in the browser tab, with no install and no account.'),
                    ('Do they work on a phone?',
                     'Yes. Sky Hop and Flip Rush use one tap, so they play the same on a phone and on a computer. Tiny Planet runs in a phone browser too.')],
            'picks': [('sky-hop',
                       'The closest to Flappy Bird: tap to lift the glider, hold it steady and thread the gaps between towers.'),
                      ('flip-rush',
                       'One tap swaps floor and ceiling. Dodge the neon spikes, grab sparks and beat your best score.'),
                      ('tiny-planet',
                       'A 3D endless runner on a tiny world: hop ridges, dodge spikes and collect crystals to charge a shield.')]},
        'ar': {'word': 'ألعاب مثل Flappy Bird',
               'title': 'ألعاب مثل Flappy Bird — ألعاب مجانية بنقرة واحدة في المتصفح | MD Nexa',
               'desc': 'ألعاب مثل Flappy Bird مجانية في المتصفح: نقرة ترفع طائرة ورقية بين الأبراج، ونقرة تقلب الجاذبية، وعدو على كوكب صغير. بدون تحميل وبدون حساب.',
               'intro': 'لعبة Flappy Bird جعلت قاعدة واحدة مشهورة: نقرة واحدة، فتحة واحدة، وواصل. هذه ألعاب مجانية من أركيد MD Nexa تحافظ على فكرة النقرة الواحدة: انقر للارتفاع، واضبط التوقيت، واطارد أفضل نتيجة. تفتح في المتصفح بلا تحميل وبلا حساب.',
               'faq': [('هل توجد لعبة مثل Flappy Bird مجانية في المتصفح؟',
                        'نعم. Sky Hop الأقرب: انقر لترفع طائرة ورقية وتعبر الفتحات بين الأبراج. Flip Rush لعبة تقلب الجاذبية بنقرة، وTiny Planet عدّاء ثلاثي الأبعاد على كوكب صغير.'),
                       ('هل تحتاج ألعاب النقرة الواحدة إلى تحميل أو حساب؟',
                        'لا. كل لعبة تبدأ بنقرة واحدة في تبويب المتصفح، بلا تثبيت وبلا حساب.'),
                       ('هل تعمل على الهاتف؟',
                        'نعم. Sky Hop وFlip Rush تعملان بنقرة واحدة، لذلك تلعبان بنفس الطريقة على الهاتف وعلى الكمبيوتر، وTiny Planet يعمل في متصفح الهاتف أيضًا.')],
               'picks': [('sky-hop',
                          'الأقرب إلى Flappy Bird: انقر لترفع الطائرة الورقية، وثبّتها، واعبر الفتحات بين الأبراج.'),
                    ('flip-rush',
                     'نقرة تبدّل الأرض والسقف. تفادَ الأشواك النيون، والتقط الشرر، وتخطَّ أفضل نتيجة.'),
                    ('tiny-planet',
                     'عدّاء ثلاثي الأبعاد على كوكب صغير: اقفز فوق التلال، وتفادَ الأشواك، واجمع البلورات لشحن درع.')]}},
    'games-like-doodle-jump': {
        'games': ['md-corpses', 'riftjump', 'sky-hop', 'flip-rush'],
        'en': {
            'word': 'games like Doodle Jump',
            'title': 'Games Like Doodle Jump — Free Browser Jumping Games | MD Nexa',
            'desc': 'Free games like Doodle Jump: a one-finger vertical climber, a one-button jumper and a tap-to-lift glider. Climb, jump and chase a high score. No download, no account.',
            'intro': 'Doodle Jump is about one thing: keep going up. These free MD Nexa games are about jumping with one finger or one button: climb, time the next jump, and do not look down. No download and no account.',
            'faq': [('Is there a free game like Doodle Jump in the browser?',
                     'Yes. MD Corpses is the closest: a one-finger vertical climber where every fall leaves a corpse that becomes your next shelf. Riftjump is a one-button jumper and Sky Hop is a tap-to-lift glider.'),
                    ('Do I need a download or an account?',
                     'No. Each game starts in one tap or one key press, with no install and no account.'),
                    ('Do they work on a phone?',
                     'Yes. You climb with one finger on a phone and with one key on a computer.')],
            'picks': [('md-corpses',
                       'A one-finger vertical climber: jump upward, and every fall leaves a corpse that becomes your next shelf until it melts.'),
                      ('riftjump',
                       'One button: hold for a higher jump, tap again in the air, and clear broken islands as the speed climbs.'),
                      ('sky-hop',
                       'Tap to lift a paper glider over a sunset city and thread the gaps between the towers.')]},
        'ar': {'word': 'ألعاب مثل Doodle Jump',
               'title': 'ألعاب مثل Doodle Jump — ألعاب قفز مجانية في المتصفح | MD Nexa',
               'desc': 'ألعاب مثل Doodle Jump مجانية في المتصفح: تسلّق عمودي بإصبع واحد، وقفز بزر واحد، وطائرة ورقية ترتفع بالنقر. اصعد وتنقّل واطارد أعلى نتيجة. بدون تحميل.',
               'intro': 'لعبة Doodle Jump فكرتها واحدة: واصل الصعود. هذه ألعاب مجانية من أركيد MD Nexa عن القفز بإصبع واحد أو زر واحد: اصعد، واضبط القفزة التالية، ولا تنظر إلى الأسفل. بلا تحميل وبلا حساب.',
               'faq': [('هل توجد لعبة مثل Doodle Jump مجانية في المتصفح؟',
                        'نعم. MD Corpses الأقرب: تسلّق عمودي بإصبع واحد، وكل سقوط يترك جسدًا يصبح الرف التالي. Riftjump قفز بزر واحد، وSky Hop طائرة ورقية ترتفع بالنقر.'),
                       ('هل تحتاج إلى تحميل أو حساب؟',
                        'لا. كل لعبة تبدأ بنقرة واحدة أو زر واحد، بلا تثبيت وبلا حساب.'),
                       ('هل تعمل على الهاتف؟',
                        'نعم. تتسلق بإصبع واحد على الهاتف وبزر واحد على الكمبيوتر.')],
               'picks': [('md-corpses',
                          'تسلّق عمودي بإصبع واحد: اقفز إلى الأعلى، وكل سقوط يترك جسدًا يصبح الرف التالي حتى يذوب.'),
                    ('riftjump',
                     'زر واحد: اضغط مطولًا لقفزة أعلى، وانقر مرة أخرى في الهواء، واعبر الجزر المكسورة مع تسارع اللعبة.'),
                    ('sky-hop',
                     'انقر لترفع طائرة ورقية فوق مدينة عند الغروب واعبر الفتحات بين الأبراج.')]}},
    'games-like-space-invaders': {
        'games': ['void-patrol', 'echo-survivors', 'emberhold'],
        'en': {
            'word': 'games like Space Invaders',
            'title': 'Games Like Space Invaders — Free Wave Shooter Games Online | MD Nexa',
            'desc': 'Free wave shooters like Space Invaders: hold the line with an auto-firing ship, survive a neon swarm and defend the last reactor. No download, no account.',
            'intro': 'Space Invaders started the wave shooter: rows of enemies, one ship at the bottom, and one job — hold the line. These free MD Nexa games keep the waves: drag to fly, let the guns fire and survive as the waves get meaner. No download, no account.',
            'faq': [('Is there a free Space Invaders-style game in the browser?',
                     'Yes. Void Patrol is the closest: drag to fly your ship and it fires by itself while the waves get meaner. ECHO: Survivors and Emberhold are wave shooters too.'),
                    ('Do I need a download or an account?',
                     'No. Each game opens in the browser tab with no install and no account.'),
                    ('Do they work on a phone?',
                     'Yes. You fly with a finger on a phone and with the mouse on a computer.')],
            'picks': [('void-patrol',
                       'Drag to fly, let the ship fire by itself, and hold the line as the waves get meaner.'),
                      ('echo-survivors',
                       'A fast neon survival arena: drag to move, your ship auto-fires, grab crates and beat the giant bosses.'),
                      ('emberhold',
                       'Hold the last burning reactor through endless waves: three weapons, a dash and a Harrow every fifth wave.')]},
        'ar': {'word': 'ألعاب مثل Space Invaders',
               'title': 'ألعاب مثل Space Invaders — ألعاب تصويب موجات مجانية في المتصفح | MD Nexa',
               'desc': 'ألعاب تصويب موجات مثل Space Invaders: سفينة تطلق النار تلقائيًا، وسرب نيون، ودفاع عن آخر مفاعل. مجانية في المتصفح بلا تحميل وبلا حساب.',
               'intro': 'لعبة Space Invaders بدأت ألعاب موجات الأعداء: صفوف من الأعداء، وسفينة واحدة في الأسفل، ومهمة واحدة — اصمد. هذه ألعاب مجانية من أركيد MD Nexa تحافظ على الموجات: اسحب لتطير، ودع المدافع تطلق، واصمد كلما ازدادت الموجات شراسة. بلا تحميل وبلا حساب.',
               'faq': [('هل توجد لعبة مثل Space Invaders مجانية في المتصفح؟',
                        'نعم. Void Patrol الأقرب: اسحب لتطير سفينتك وتطلق النار تلقائيًا بينما تشتد الموجات. وECHO: Survivors وEmberhold ألعاب موجات أيضًا.'),
                       ('هل تحتاج إلى تحميل أو حساب؟',
                        'لا. كل لعبة تفتح في تبويب المتصفح بلا تثبيت وبلا حساب.'),
                       ('هل تعمل على الهاتف؟',
                        'نعم. تطير بإصبعك على الهاتف وبالماوس على الكمبيوتر.')],
               'picks': [('void-patrol',
                          'اسحب لتطير، ودع السفينة تطلق النار تلقائيًا، واصمد كلما ازدادت الموجات شراسة.'),
                    ('echo-survivors',
                     'ساحة نجاة نيون سريعة: اسحب للتحرك، والسفينة تطلق النار تلقائيًا، والتقط الصناديق واهزم الزعماء الكبار.'),
                    ('emberhold',
                     'احمِ آخر مفاعل مشتعل عبر موجات لا تنتهي: ثلاثة أسلحة، ونقطة اندفاع، وHarrow كل خمس موجات.')]}},
}

UI = {
    "en": dict(
        arcade="/play/", lang="en", dir="ltr",
        kicker="Free browser games", crumbs="Free games",
        home="MD Nexa", arcade_label="Arcade", cross_lang="ar", cross_label="العربية",
        offline="Works offline", offline_url="/play/offline-games/",
        stats=("games", "downloads", "tap to play", "AR", "also in Arabic"),
        h_how="Top picks", h_all="All {n} games on this page", h_faq="Questions",
        h_more="More", h_genres="By genre",
        keywords="{word}, free games, browser games, no download, MD Nexa",
        card_note=G.EN["note"],
    ),
    "ar": dict(
        arcade="/ar/play/", lang="ar", dir="rtl",
        kicker="ألعاب مجانية في المتصفح", crumbs="ألعاب مجانية",
        home="MD Nexa", arcade_label="الأركيد", cross_lang="en", cross_label="English",
        offline="تعمل بدون إنترنت", offline_url="/ar/play/offline-games/",
        stats=("لعبة", "تحميل", "نقرة للعب", "عربي", "واجهة كاملة"),
        h_how="أفضل الخيارات", h_all="كل الألعاب في الصفحة ({n})", h_faq="أسئلة",
        h_more="المزيد", h_genres="حسب التصنيف",
        keywords="{word}, ألعاب مجانية, ألعاب متصفح, بدون تحميل, MD Nexa",
        card_note=G.ARtext["note"],
    ),
}

PICKS_IMG = ('<img src="/play/covers/{slug}.webp" alt="{name}" loading="lazy" decoding="async" width="480" height="360" '
             'onerror="if(this.src.endsWith(&apos;.jpg&apos;))this.remove();else this.src=this.src.replace(&apos;.webp&apos;,&apos;.jpg&apos;)">')


def card(g, lang, arcade, ar_names):
    """One game card (same look as the genre hubs, valid markup: div inside a)."""
    name = ar_names.get(g["slug"], g["title"]) if lang == "ar" else g["title"]
    lic = ""
    if not g.get("own") and g.get("license"):
        lic = '<span class="lic">%s</span>' % esc(g["license"])
    return ('<a class="card" href="%s%s/">%s<div class="t"><b>%s<span class="badge">★ %.1f</span>%s</b>'
            '<p>%s</p></div></a>'
            % (arcade, g["slug"], PICKS_IMG.format(slug=g["slug"], name=esc(name)),
               esc(name), g["score"], lic, esc(g["blurb"])))


def pick_card(index, pslug, note, g, lang, arcade, ar_names):
    name = ar_names.get(pslug, g["title"]) if lang == "ar" else g["title"]
    return ('<a class="card" href="%s%s/">%s<div class="t"><b>%d. %s</b><p>%s</p></div></a>'
            % (arcade, pslug, PICKS_IMG.format(slug=pslug, name=esc(name)),
               index, esc(name), esc(note)))


def page(slug, topic, lang, rows_by_slug, ar_names):
    t = topic[lang]
    ui = UI[lang]
    arcade = ui["arcade"]
    games = [rows_by_slug[s] for s in topic["games"] if s in rows_by_slug]
    n = len(games)
    canonical = "%s%s%s/" % (BASE, arcade, slug)
    other = "%s%s%s/" % (BASE, "/play/" if lang == "ar" else "/ar/play/", slug)
    word, desc = t["word"], t["desc"]
    picks = [(p, note) for p, note in t["picks"] if p in rows_by_slug]

    ld = [
        {"@context": "https://schema.org", "@type": "CollectionPage",
         "name": word, "description": desc, "url": canonical, "inLanguage": lang,
         "isPartOf": {"@type": "WebSite", "name": "MD Nexa", "url": BASE + "/"},
         "mainEntity": {"@type": "ItemList", "numberOfItems": n,
                        "itemListElement": [
                            {"@type": "ListItem", "position": i + 1,
                             "name": ar_names.get(g["slug"], g["title"]) if lang == "ar" else g["title"],
                             "url": "%s%s%s/" % (BASE, arcade, g["slug"])}
                            for i, g in enumerate(games)]}},
        {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                        for q, a in t["faq"]]},
        {"@context": "https://schema.org", "@type": "BreadcrumbList",
         "itemListElement": [
             {"@type": "ListItem", "position": 1, "name": "MD Nexa", "item": BASE + "/"},
             {"@type": "ListItem", "position": 2, "name": ui["crumbs"], "item": BASE + arcade},
             {"@type": "ListItem", "position": 3, "name": word, "item": canonical}]},
    ]
    alts = [("ar", "%s/ar/play/%s/" % (BASE, slug)), ("en", "%s/play/%s/" % (BASE, slug)),
            ("x-default", "%s/play/%s/" % (BASE, slug))]
    out = [G.head(lang, title=t["title"], desc=desc,
                  keywords=ui["keywords"].format(word=word), canonical=canonical, alts=alts,
                  ld=ld, indexable=True)]

    picks_html = "".join(
        pick_card(i + 1, p, note, rows_by_slug[p], lang, arcade, ar_names)
        for i, (p, note) in enumerate(picks))
    cards = "".join(card(g, lang, arcade, ar_names) for g in games)
    faq_html = "".join("<p><b>%s</b>%s</p>" % (esc(q), esc(a)) for q, a in t["faq"])
    other_links = "".join(
        '<a href="%s%s/">%s</a>' % (arcade, s, v[lang]["word"])
        for s, v in TOPICS.items() if s != slug)
    genres = "".join(
        '<a href="%s%s/">%s</a>' % (arcade, s, a if lang == "ar" else e)
        for k, (s, e, a) in G.CATS.items()
        if any(g["category"] == k for g in games))
    cross = '<a href="%s" hreflang="%s" lang="%s">%s</a>' % (
        other, ui["cross_lang"], ui["cross_lang"], ui["cross_label"])
    sg, sdl, stap, sl, sln = ui["stats"]

    out.append("""<body class="arcade arcade-genre">
<main class="wrap">
<div class="top"><a class="brand" href="{arcade}" title="Back to the arcade"><img class="blogo" src="/assets/logo-badge.svg" alt="" width="26" height="26">MD Nexa</a>
<nav><a href="{arcade}">{arcade_label}</a>
<a href="{offline_url}">{offline}</a>
{cross}</nav></div>

<nav class="crumbs" aria-label="breadcrumb"><a href="/">MD Nexa</a><span>·</span>
<a href="{arcade}">{arcade_label}</a><span>·</span><span>{word}</span></nav>

<header class="hero">
<p class="eyebrow"><i></i>{kicker}</p>
<h1>{word}</h1>
<p class="lead">{intro}</p>
<div class="stats"><div class="stat"><b>{n}</b>{sg}</div>
<div class="stat"><b>0</b>{sdl}</div>
<div class="stat"><b>1</b>{stap}</div>
<div class="stat"><b>{sl}</b>{sln}</div></div>
</header>

<h2>{h_how}</h2>
<div class="picks">{picks_html}</div>

<h2>{h_all}</h2>
<div class="grid">{cards}</div>

<h2>{h_faq}</h2>
<div class="faq">{faq_html}
<p style="margin:0;font-size:13px;color:#7c87a4">{card_note}</p></div>

<h2>{h_more}</h2>
<div class="genres">{other_links}</div>

<h2>{h_genres}</h2>
<div class="genres">{genres}</div>

<footer><a href="/">{home}</a> · <a href="{arcade}">{arcade_label}</a> · {cross}</footer>
</main>
<script src="/play/points.js" defer></script>
</body>
</html>""".format(
        arcade=arcade, arcade_label=esc(ui["arcade_label"]), offline_url=ui["offline_url"],
        offline=esc(ui["offline"]), cross=cross, word=esc(word), kicker=esc(ui["kicker"]),
        intro=esc(t["intro"]), n=n, sg=esc(sg), sdl=esc(sdl), stap=esc(stap), sl=esc(sl), sln=esc(sln),
        h_how=esc(ui["h_how"]), picks_html=picks_html, h_all=esc(ui["h_all"].format(n=n)),
        cards=cards, h_faq=esc(ui["h_faq"]), faq_html=faq_html, card_note=esc(ui["card_note"]),
        h_more=esc(ui["h_more"]), other_links=other_links, h_genres=esc(ui["h_genres"]),
        genres=genres, home=esc(ui["home"])))
    return "".join(out)


def sync_home_links(rows_by_slug):
    """Keep a link to every like page in the genre row of both arcade homes."""
    for lang, f in (("en", PLAY / "index.html"), ("ar", AR / "index.html")):
        ui = UI[lang]
        text = f.read_text(encoding="utf-8")
        m = re.search(r'<div class="gl" id="like-topics"[^>]*>', text)
        if not m:
            continue
        add = ""
        for slug, topic in TOPICS.items():
            if not slug.startswith("games-like-"):
                continue
            href = "%s%s/" % (ui["arcade"], slug)
            if 'href="%s"' % href in text:
                continue
            n = sum(1 for s in topic["games"] if s in rows_by_slug)
            word = topic[lang]["word"]
            label = word[0].upper() + word[1:] if lang == "en" else word
            gap = " " if lang == "en" else ""
            add += '<a href="%s">%s%s<b>%d</b></a>' % (href, label, gap, n)
        if add:
            text = text[:m.end()] + add + text[m.end():]
            f.write_text(text, encoding="utf-8")
            print("home links added to", f.relative_to(ROOT))


def sync_sitemap():
    """Add the like pages that sitemap.xml and sitemap.md do not list yet."""
    import datetime
    sitemap = ROOT / "sitemap.xml"
    text = sitemap.read_text(encoding="utf-8")
    have = set(re.findall(r"<loc>([^<]+)</loc>", text))
    today = datetime.date.today().isoformat()
    blocks: list[str] = []
    for slug in TOPICS:
        if not slug.startswith("games-like-"):
            continue
        en = "%s/play/%s/" % (BASE, slug)
        ar = "%s/ar/play/%s/" % (BASE, slug)
        for loc in (en, ar):
            if loc in have:
                continue
            blocks.append(
                '<url>\n  <loc>%s</loc>\n  <lastmod>%s</lastmod>\n'
                '  <changefreq>monthly</changefreq>\n  <priority>0.8</priority>\n'
                '  <xhtml:link rel="alternate" hreflang="en" href="%s"/>\n'
                '  <xhtml:link rel="alternate" hreflang="ar" href="%s"/>\n'
                '  <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>\n'
                '</url>\n' % (loc, today, en, ar, en))
    if blocks:
        sitemap.write_text(text.replace("</urlset>", "".join(blocks) + "</urlset>"), encoding="utf-8")
    print("sitemap.xml: added", len(blocks), "like urls")

    md = ROOT / "sitemap.md"
    if not md.exists():
        return
    mtext = md.read_text(encoding="utf-8")
    added = 0
    for heading, prefix in (("## Arcade in English", "/play/"), ("## Arcade in Arabic", "/ar/play/")):
        start = mtext.find(heading)
        if start < 0:
            continue
        for slug in TOPICS:
            if not slug.startswith("games-like-"):
                continue
            path = "%s%s/" % (prefix, slug)
            url = BASE + path
            if ("(%s)" % url) in mtext:
                continue
            nxt = mtext.find("\n## ", start + len(heading))
            end = len(mtext) if nxt < 0 else nxt
            section = mtext[start:end].rstrip("\n")
            mtext = mtext[:start] + section + "\n- [%s](%s)\n" % (path, url) + (mtext[end:] if nxt >= 0 else "")
            added += 1
    urls: set[str] = set()
    for name in ("sitemap.xml", "sitemap-games.xml", "sitemap-editorial.xml"):
        f = ROOT / name
        if f.exists():
            urls.update(re.findall(r"<loc>([^<]+)</loc>", f.read_text(encoding="utf-8")))
    mtext = re.sub(r"(?m)^> \d+ URLs from", "> %d URLs from" % len(urls), mtext, count=1)
    if mtext != md.read_text(encoding="utf-8"):
        md.write_text(mtext, encoding="utf-8")
    print("sitemap.md: added", added, "like lines")


def main():
    rows = json.loads((PLAY / "games.json").read_text(encoding="utf-8"))
    rows_by_slug = {g["slug"]: g for g in rows}
    from i18n_ar import GAMES as ARG
    ar_names = {k: v[0] for k, v in ARG.items()}
    for slug, topic in TOPICS.items():
        missing = [s for s in topic["games"] if s not in rows_by_slug]
        if missing:
            raise SystemExit("%s: unknown game(s) %s" % (slug, ", ".join(missing)))
        for lang, folder in (("en", PLAY), ("ar", AR)):
            d = folder / slug
            d.mkdir(parents=True, exist_ok=True)
            (d / "index.html").write_text(page(slug, topic, lang, rows_by_slug, ar_names), encoding="utf-8")
        print("like page:", slug, "games:", len(topic["games"]))
    sync_home_links(rows_by_slug)
    sync_sitemap()


if __name__ == "__main__":
    main()
