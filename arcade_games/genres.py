#!/usr/bin/env python3
"""Genre hubs: the category map and the editorial copy behind each hub.

A catalogue page lists everything; a genre hub answers one search — "free
puzzle games", "ألعاب سباق" — with a real introduction, the best three to
start with and every game in the genre. tools/build_genres.py writes the
pages, this file holds the words.

A genre with fewer than three games is built but marked noindex: it exists so
navigation is complete, but a one-game list is thin content and should not be
offered to Google as a landing page.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

# category key -> (url slug, English label, Arabic label)
CATS = {
    "action": ("action-games", "Action games", "ألعاب أكشن"),
    "puzzle": ("puzzle-games", "Puzzle games", "ألعاب ألغاز"),
    "racing": ("racing-games", "Racing games", "ألعاب سباق"),
    "strategy": ("strategy-games", "Strategy games", "ألعاب استراتيجية"),
    "shooter": ("shooting-games", "Shooting games", "ألعاب تصويب"),
    "rpg": ("rpg-games", "RPG games", "ألعاب تقمّص أدوار"),
    "platformer": ("platform-games", "Platform games", "ألعاب منصات وقفز"),
    "sports": ("sports-games", "Sports games", "ألعاب رياضية"),
    "horror": ("horror-games", "Horror games", "ألعاب رعب"),
    "rhythm": ("music-games", "Music games", "ألعاب إيقاع وموسيقى"),
    "stealth": ("stealth-games", "Stealth games", "ألعاب تسلّل"),
    "cards": ("card-games", "Card games", "ألعاب بطاقات"),
    "match3": ("match-3-games", "Match-3 games", "ألعاب مطابقة الحجارة"),
    "trivia": ("trivia-games", "Trivia games", "ألعاب معلومات"),
    "idle": ("idle-games", "Idle games", "ألعاب خاملة"),
    "tower": ("tower-defence-games", "Tower defence games", "ألعاب دفاع الأبراج"),
    "territory": ("territory-games", "Territory games", "ألعاب سيطرة"),
    "merge": ("merge-games", "Merge games", "ألعاب دمج"),
    "runner": ("runner-games", "Runner games", "ألعاب جري"),
    "tycoon": ("tycoon-games", "Tycoon games", "ألعاب إدارة أعمال"),
}

# key -> (English intro, Arabic intro)
INTRO = {
    "action": (
        "Twenty-four games sit in this shelf, and they have one thing in common: they are decided in the "
        "first ten seconds. There are one-tap runners over neon roofs, arena fights with a rival who "
        "telegraphs every punch, a hole that swallows a whole city block, a snake on a glowing grid, and "
        "island worlds you can walk around in 3D. Most take a single key or a single finger; the hard part "
        "is the timing, not the controls. Every one of them runs from the page with no install, and your "
        "best run is kept on your device.",
        "أربع وعشرون لعبة في هذا الرف، وكلها تُحسم في الثواني العشر الأولى: عدّاء فوق أسطح نيون، وقتال "
        "حلبة أمام خصم يكشف ضربته قبل وقوعها، وثقب يبتلع حيًّا كاملًا، وثعبان على شبكة مضيئة، وجزر "
        "ثلاثية الأبعاد تتجول فيها. أكثرها يُلعب بمفتاح واحد أو بإصبع واحد، والصعوبة في التوقيت لا في "
        "التحكم. كلها تعمل من الصفحة دون تثبيت، وأفضل نتيجة لك تبقى على جهازك."),
    "puzzle": (
        "Fifteen games that ask you to think before you move: the sliding-tile classic 2048, a hex pipe network "
        "you rotate until every outlet is fed, a 3D vault of memory cards, a one-tap tower that must stay "
        "thin, a word game with Arabic letters, a gravity slingshot and a neon brick wall. There are no "
        "timers unless a game puts one there on purpose, so you can leave a board, think about it and come "
        "back. Start with the 2048 board if you have five minutes, and the pipe network if you have twenty.",
        "خمس عشرة لعبة تطلب منك التفكير قبل الحركة: لغز البلاطات 2048، وشبكة أنابيب سداسية تديرها حتى تصل كل "
        "مخرج بالمصدر، وخزانة بطاقات ذاكرة ثلاثية الأبعاد، وبرج بنقرة واحدة يجب أن يبقى رفيعًا، ولعبة "
        "كلمات عربية، ومقلاع جاذبية، وجدار طوب نيون. لا مؤقتات إلا حيث يضعها اللعب عمدًا، فتستطيع ترك "
        "اللوح والتفكير ثم العودة. ابدأ بـ2048 إن كان عندك خمس دقائق، وبالأنابيب إن كان عندك عشرون."),
    "racing": (
        "Ten racing games, and none of them needs a wheel. Outrun Racer is the plain one: one car, one road "
        "and the clock against you; Turbo Drift and Rainline are about the handbrake and a wet coast at night; HexGL is "
        "the anti-gravity track the web has measured itself against; Kart Royale adds mini-turbos and items; "
        "Baron and Skyline are flight, but the same instinct — read the line, hold your nerve. Every game "
        "works with arrow keys or a thumb, and the fastest lap goes on the shared board.",
        "عشر ألعاب سباق، ولا واحدة منها تحتاج مقودًا. «سباق الطريق» هي الأبسط: سيارة واحدة وطريق واحد، "
        "و«دريفت تيربو» و«خط المطر» عن الفرامل اليدوية والطريق الساحلي المبلل ليلًا، وHexGL هو "
        "مسار مضاد الجاذبية الذي قاس نفسه عليه كل سباق على الويب، و«كارت رويال» يضيف تيربو مصغّرًا "
        "وعناصر. و«بارون» و«سماء المدينة» طيران، لكن الغريزة نفسها: اقرأ الخط واثبت. كلها تعمل بالأسهم "
        "أو بالإبهام، وأسرع لفة تدخل لوحة الصدارة."),
    "strategy": (
        "Twelve games where the ten seconds after you press play matter more than your reflexes: a city "
        "builder drawn by hand, an open voxel world, a lake with nothing to win, tower defence on a fixed "
        "road, a circuit board full of sentries, and a territory map where you close a loop of ink to claim "
        "what is inside it. These are the games to open when you have half an hour rather than five minutes, "
        "and the ones where a bad first decision is worth restarting for.",
        "اثنتا عشرة لعبة تكون فيها الثواني العشر بعد الضغط على «العب» أهم من سرعة يدك: بناء مدينة مرسوم باليد، "
        "وعالم مكعبات مفتوح، وبحيرة لا هدف فيها، ودفاع عن الأبراج على طريق ثابت، ولوحة دوائر إلكترونية "
        "مليئة بالوحدات، وخريطة سيطرة تُغلق فيها حلقة حبر لتصبح الأرض داخلها لك. هذه ألعاب نصف ساعة لا "
        "خمس دقائق، وألعاب يستحق القرار الخاطئ فيها إعادة البدء."),
    "shooter": (
        "Sixteen shooters, and no two share an idea: Aircraft War is 5v5 air combat with both squadrons under "
        "your control, Ring Battle is a 10v10 arena with recharging shields and a jetpack, Delta Strike is a "
        "Commodore-style formation shooter, Asteroid Field is vector arcade, and Cube Range is a first-person "
        "range built for aim practice. Mouse, keyboard or thumb — all six are playable on a phone, and none "
        "of them needs a download or an account.",
        "ست عشرة لعبة تصويب، ولا اثنتان بأفكار متشابهة: «حرب الجو» معركة 5 ضد 5 تتحكم فيها بالسربين، و«معركة الحلبة» "
        "ساحة 10 ضد 10 بدروع تتجدد وحقيبة طيران، و«دلتا سترايك» تصويب تشكيلات بأسلوب الكومودور، و«حقل "
        "الكويكبات» أركيد متجهات، و«ميدان المكعبات» ميدان تدريب بمنظور الشخص الأول. بالفأرة أو باللوحة أو "
        "بالإبهام — الستة تعمل على الهاتف، وبدون تحميل أو حساب."),
    "rpg": (
        "Five role-playing games, each a run you can start and finish in a sitting or two. Sunforge is an "
        "isometric action RPG with classes and procedural depths; Gauntlet is a dungeon crawler where the "
        "generators keep spawning until you break them; The Lost Storm is a bigger isometric adventure with "
        "skill points and a story told on the road. All three save your progress on the device, and all "
        "three reward reading the room before you swing.",
        "خمس ألعاب تقمّص أدوار، كلها جولات تنجزها في جلسة أو جلستين: «صن فورج» لعبة أكشن بمنظور مائل "
        "بأصناف وأعماق متجددة، و«الغانتليت» زحف دهاليز تنتج فيه المولّدات حتى تسدّها، و«العاصفة التائهة» "
        "مغامرة أكبر بنقاط مهارات وقصة تُروى في الطريق. الثلاث تحفظ تقدّمك على الجهاز، وتكافئ من يقرأ "
        "الغرفة قبل أن يضرب."),
    "platformer": (
        "Six platform games and no shared trick: Neon Runner is a rooftop run in perspective where "
        "the second jump saves the first one; Crate Climber gives you a generated level of crates and dirt "
        "you smash your way up; Tower Climb turns the tower as you rise, so the ceiling becomes the floor. "
        "All three are one-button or arrow-key games that fit a phone screen in portrait, and all three are "
        "harder than they look in the first ten seconds.",
        "ست ألعاب منصات ولا حيلة مشتركة بينها: «عدّاء النيون» جري فوق الأسطح بمنظور عمقي والقفزة الثانية "
        "تنقذ الأولى، و«متسلّق الصناديق» مستوى متولّد من صناديق وتراب تشق طريقك فيه بالتحطيم، و«تسلّق "
        "البرج» يدير البرج كلما صعدت فيصبح السقف أرضًا. الثلاث تُلعب بزر واحد أو بالأسهم، وتتسع لشاشة "
        "هاتف عمودية، وكلها أصعب مما تبدو في الثواني الأولى."),
    "sports": (
        "Three sports games that are really three physics toys: an eight-ball table with real cue spin, a "
        "bowling lane where you drag the angle and the power, and a two-paddle duel against a computer that "
        "returns almost everything. None of them needs a second player in the room — the computer is good "
        "enough to lose to — and each one is a five-minute break rather than an evening.",
        "ثلاث ألعاب رياضية هي في الحقيقة ثلاث ألعاب فيزياء: طاولة بلياردو بثماني كرات ودوران حقيقي للعصا، "
        "وممر بولينج تحدد فيه الزاوية والقوة بالسحب، ومبارزة مضارب أمام حاسوب يعيد كل شيء تقريبًا. لا "
        "تحتاج لاعبًا ثانيًا في الغرفة — الحاسوب خصم يستحق الخسارة أمامه — وكل واحدة استراحة خمس دقائق "
        "لا أمسية كاملة."),
    "horror": (
        "Three horror games, and each answers fear a different way: Night Ward puts you in a dark hospital "
        "wing with four fuses, a lift that needs all of them and something walking the corridors; Almost "
        "There keeps the pressure on; and ECHO takes your eyes away completely, so one sonar ping is all "
        "you get before the creatures hear you. Headphones, lights off, and no expectation of finishing "
        "on the first try.",
        "ثلاث ألعاب رعب، ولكل واحدة جوابها على الخوف: «جناح الليل» يضعك في جناح مستشفى مظلم مع أربعة "
        "مصاهر، ومصعد لا يعمل إلا بها جميعًا، وشيء يمشي في الممرات، و«على وشك» تُبقي الضغط مرتفعًا، "
        "و«إيكو» يسلبك عينيك تمامًا فلا ترى إلا بنبضة صوتية واحدة قبل أن تسمعك المخلوقات. سماعات، "
        "وإطفاء الأنوار، وبلا توقع أن تنجو من أول محاولة."),
    "rhythm": (
        "One rhythm game: Beatline puts four lanes on the screen and makes the chart the melody itself, so "
        "you are playing the song rather than reacting to arrows. Three tracks, two difficulties, and an "
        "offset setting for players whose phone audio lags.",
        "لعبة إيقاع واحدة: «خط الإيقاع» يضع أربعة مسارات على الشاشة ويجعل الخريطة هي اللحن نفسه، فتعزف "
        "الأغنية بدل أن تتفاعل مع أسهم. ثلاث مقطوعات ومستويان، وإعداد إزاحة لمن يتأخر صوت هاتفه."),
    "stealth": (
        "One stealth game: Gloam is top-down, and its whole idea is that lantern light stops at walls and "
        "shrinks in shadow. You are not faster than the guards, so you move when the light is somewhere "
        "else — which makes it a puzzle wearing a stealth coat.",
        "لعبة تسلّل واحدة: «غلووم» من الأعلى، وفكرتها كلها أن ضوء الفانوس يتوقف عند الجدران ويضيق في "
        "الظل. أنت لست أسرع من الحرّاس، فتتحرك حين يكون الضوء في مكان آخر — أي أنها لغز بمعطف تسلّل."),
    "cards": (
        "Three card games: Klondike Solitaire and Mahjong Solitaire for a quiet break, and Slay the Web, a "
        "deck-building roguelike where every win adds a card to your deck. One is a table classic, one is a "
        "tile-matching puzzle, and the deckbuilder is the closest thing here to a run you finish in a lunch break.",
        "ثلاث ألعاب بطاقات: سوليتير كلوندايك وماهجونج سوليتير لاستراحة هادئة، واسلاي ذا ويب، لعبة بناء مجموعة "
        "حيث يضيف كل فوز بطاقة إلى مجموعتك. الأولى لعبة طاولة كلاسيكية، والثانية لغز مطابقة بلاطات، وبناء "
        "المجموعة أقرب ما هنا إلى جولة تنتهي في استراحة غداء."),
    "match3": (
        "Two match-3 games, and Prismfall does real cascades — six levels, burst gems, and prisms that clear a "
        "whole colour. If you have played a thousand of these, the cascades are the reason to try this one.",
        "لعبتا مطابقة، و«بريزمفول» بسقوط حقيقي — ستة مستويات، وجواهر متفجرة، ومناشير تمسح لونًا "
        "كاملًا. إن كنت لعبت ألف لعبة من هذا النوع، فالسقوط المتسلسل هو سبب تجربة هذه."),
    "trivia": (
        "Two quiz games, and Trivault gives everyone the same five questions a day, twenty seconds each, and a "
        "shareable emoji result. Come back tomorrow to keep the streak — that is the whole loop, and it is "
        "the only game here that is different for every player every day.",
        "لعبتا أسئلة، و«تريفولت» تعطي الجميع نفس الأسئلة الخمسة يوميًا، عشرون ثانية لكل سؤال، ونتيجة "
        "قابلة للمشاركة بالإيموجي. عد غدًا لحفظ السلسلة — هذه هي الحلقة كلها، وهي اللعبة الوحيدة هنا "
        "التي تختلف لكل لاعب كل يوم."),
    "idle": (
        "Five idle games, and Foundry is the place to start: eight machines, a tap upgrade and ore that keeps arriving while "
        "the tab is closed. Open it for two minutes, buy the next machine, leave it — the number keeps "
        "climbing, which is either the point or the trap, depending on your temperament.",
        "خمس ألعاب خاملة، والبداية من «المسبك»: يمنحك ثماني آلات، وترقية نقر، وخامًا يصل حتى وأنت بعيد. افتحها "
        "دقيقتين، اشترِ الآلة التالية، واتركها — الرقم يواصل الصعود، وهذا إما هو الهدف أو الفخ، حسب "
        "مزاجك."),
    "tower": (
        "Four tower defence games, and Rampart is the strict one: one fixed road, twelve waves, three towers with two upgrades "
        "each, and a boss. No maze building, no ten-minute walkthrough — just the right tower in the right "
        "place, and the discipline to upgrade before the wave arrives.",
        "أربع ألعاب دفاع أبراج، و«السور» أشدّها: طريق واحد ثابت، واثنتا عشرة موجة، وثلاثة أبراج بترقيتين لكل برج، "
        "وزعيم. لا بناء متاهات ولا شرح عشر دقائق — فقط البرج الصحيح في المكان الصحيح، والانضباط في "
        "الترقية قبل وصول الموجة."),
    "territory": (
        "One territory game: Inklands puts you against three bots and gives you one rule — close a loop of "
        "ink and the ground inside becomes yours. Small loops are safe, big loops win, and the bots know it.",
        "لعبة سيطرة واحدة: «أرض الحبر» تضعك أمام ثلاثة خصوم بقاعدة واحدة — أغلق حلقة حبر فتصبح الأرض "
        "داخلها لك. الحلقات الصغيرة آمنة، والكبيرة تفوز، والخصوم يعرفون ذلك."),
    "merge": (
        "One merge game: Doubloon stacks twelve ranks of coin on a board that fills faster as you climb, "
        "with a multiplier for keeping the chain alive. It is the most quietly addictive thing in the "
        "arcade — and the only one where losing is your own board filling up.",
        "لعبة دمج واحدة: «دبلون» يرصّ اثنتي عشرة رتبة من العملات على لوح يمتلئ أسرع كلما صعدت، مع مضاعف "
        "يبقى السلسلة حيّة. هي أكثر ما في الأركيد إدمانًا بهدوء — والوحيدة التي تكون فيها الخسارة "
        "امتلاء لوحك أنت."),
    "runner": (
        "Two runners, and Riftjump is one button — hold for a higher jump, tap again in the air, clear broken "
        "islands. There is nothing to collect and nothing to unlock; the score is how far the chain of jumps "
        "carries you.",
        "لعبتا جري، و«قفزة الصدع» بزر واحد — استمر بالضغط لقفزة أعلى، وانقر ثانية في الهواء، واعبر "
        "الجزر المكسورة. لا شيء تجمعه ولا شيء تفتحه؛ النتيجة هي مدى ما تحمله سلسلة القفزات."),
    "tycoon": (
        "Three tycoon games, and Kiosk is the small one: a three-minute day, a queue that loses patience, and tips to "
        "spend on a till, a menu, a barista and a sign. It is small on purpose — a whole business loop you "
        "can finish before the kettle boils.",
        "ثلاث ألعاب إدارة، و«الكشك» أصغرها: يوم من ثلاث دقائق، وطابورًا ينفد صبره، وبقشيشًا تنفقه على صندوق "
        "ومينيو وماكينة قهوة ولافتة. صغيرة عمدًا — حلقة عمل كاملة تنجزها قبل أن يغلي الماء."),
}

FAQ = {
    "action": ("Which action game should I start with?",
               "Start with Neon Runner if you have two minutes, or Sky Isles if you want to walk around a 3D world instead of reacting."),
    "puzzle": ("Which puzzle game is best for a short break?",
               "2048 and Neon Stack are the two-minute ones; Hexapipes and ECHO: Blocks are the ones to sit with."),
    "racing": ("Which racing game is the easiest to pick up?",
               "Outrun Racer: pick a car, arrow keys, no tuning. Rainline and Turbo Drift are the next step up."),
    "strategy": ("Do the strategy games need a long session?",
               "No. Cinderwatch and Node Nine are wave-based and save between waves; Little City and Voxelcraft are the open-ended ones."),
    "shooter": ("Can I play the shooters on a phone?",
               "Yes — all of them have touch controls. Aircraft War and Ring Battle are the two built around a thumb."),
    "rpg": ("How long is an RPG run here?",
               "Sunforge and Gauntlet are built for one sitting, roughly twenty to forty minutes; The Lost Storm is the longest."),
    "platformer": ("Which platform game is the hardest?",
               "Tower Climb, because the tower turns as you climb. Neon Runner is the friendliest of the three."),
    "sports": ("Is there a two-player mode?",
               "Paddle Duel and Classic Pool are against the computer; nothing here needs a second person in the room."),
    "horror": ("Which horror game should I start with?",
               "Almost There is the gentlest of the three. Night Ward is a slow crawl through a hospital wing, and ECHO takes the light away completely, so try it after the other two."),
    "rhythm": ("Does Beatline need a keyboard?",
               "No. Four lanes work with keys D F J K or with four taps on a phone, and there is an audio offset setting."),
    "stealth": ("Is Gloam turn-based?",
               "No, it is real-time, but the guards follow light and sound, so it plays like a slow puzzle."),
    "cards": ("Which card game should I start with?",
               "Solitaire is the quiet classic; Slay the Web is the deckbuilder, with a new card after every win and a run that fits in a lunch break."),
    "match3": ("What makes Prismfall different from other match-3 games?",
               "Real cascades and prisms that clear an entire colour, across six hand-built levels rather than endless levels."),
    "trivia": ("When do the Trivault questions change?",
               "Once a day, at local midnight. Everyone gets the same five questions, and your streak is kept on the device."),
    "idle": ("Does Foundry keep running when I close the tab?",
               "Yes, it credits the ore you would have earned and shows it when you come back."),
    "tower": ("How many waves does Rampart have?",
               "Twelve, with a boss at the end, and three towers with two upgrades each."),
    "territory": ("How do I win at Inklands?",
               "Close loops of ink around empty ground. The bigger the loop, the more territory — but the longer you are exposed."),
    "merge": ("What happens when the Doubloon board fills up?",
               "The run ends. Keep one column clear and merge from the bottom up."),
    "runner": ("Is Riftjump really one button?",
               "Yes: hold to jump higher, release early for a short hop, tap again in the air for the second jump."),
    "tycoon": ("How long is one day in Kiosk?",
               "Three minutes, ending at six o'clock. Tips carry into upgrades between customers."),
}

FAQ_AR = {
    "action": ("بأي لعبة أكشن أبدأ؟",
               "ابدأ بعدّاء النيون إن كان عندك دقيقتان، أو جزر السماء إن أردت التجول في عالم ثلاثي الأبعاد بدل ردة الفعل."),
    "puzzle": ("أي لعبة ألغاز مناسبة لاستراحة قصيرة؟",
               "2048 والمكدّس النيون هما لعبتا الدقيقتين، أما الأنابيب السداسية وإيكو: المكعبات فتحتاجان جلسة أطول."),
    "racing": ("أي لعبة سباق أسهل للبداية؟",
               "«سباق الطريق»: اختر سيارة وأسهم فقط، وبعدها «دريفت تيربو» و«خط المطر»."),
    "strategy": ("هل تحتاج الألعاب الاستراتيجية جلسة طويلة؟",
               "لا. حراسة الجمر والعقدة التاسعة موجات وتحفظ بينها، أما المدينة الصغيرة وفوكسل كرافت فمفتوحتان."),
    "shooter": ("هل تعمل ألعاب التصويب على الهاتف؟",
               "نعم، كلها فيها تحكم لمسي. حرب الجو ومعركة الحلبة هما المصممتان للإبهام."),
    "rpg": ("كم تستغرق جولة تقمّص الأدوار؟",
               "صن فورج والغانتليت لجلسة واحدة، من عشرين إلى أربعين دقيقة، والعاصفة التائهة أطولها."),
    "platformer": ("أي لعبة منصات هي الأصعب؟",
               "تسلّق البرج، لأن البرج يدور كلما صعدت. عدّاء النيون ألطف الثلاث."),
    "sports": ("هل توجد لعبة للاعبين اثنين؟",
               "مبارزة المضارب والبلياردو أمام الحاسوب، ولا شيء هنا يحتاج شخصًا ثانيًا في الغرفة."),
    "horror": ("بأي لعبة رعب أبدأ؟",
               "«على وشك» الألطف بين الثلاث. «جناح الليل» زحف بطيء في جناح مستشفى، و«إيكو» ينزع الضوء كله، فابدأه بعدهما."),
    "rhythm": ("هل يحتاج خط الإيقاع إلى لوحة مفاتيح؟",
               "لا. المسارات الأربعة تعمل بالحروف D F J K أو بأربع نقرات على الهاتف، وفيه إعداد إزاحة للصوت."),
    "stealth": ("هل غلووم لعبة أدوار؟",
               "لا، هي لحظية، لكن الحرّاس يتبعون الضوء والصوت، فتُلعب كلغز بطيء."),
    "cards": ("بأي لعبة بطاقات أبدأ؟",
               "سوليتير هي الكلاسيكية الهادئة، واسلاي ذا ويب هي بناء المجموعة: بطاقة جديدة بعد كل فوز وجولة تنتهي في استراحة غداء."),
    "match3": ("ما الذي يميّز بريزمفول عن بقية ألعاب المطابقة؟",
               "سقوط حقيقي ومناشير تمسح لونًا كاملًا، في ستة مستويات مصممة يدويًا لا مستويات لا نهائية."),
    "trivia": ("متى تتغير أسئلة تريفولت؟",
               "مرة كل يوم عند منتصف الليل المحلي. الجميع يأخذ الأسئلة الخمسة نفسها، وسلسلتك محفوظة على جهازك."),
    "idle": ("هل يستمر المسبك في العمل وأنا بعيد؟",
               "نعم، يحتسب الخام الذي كان سيتجمع ويعرضه عند عودتك."),
    "tower": ("كم موجة في السور؟",
               "اثنتا عشرة موجة وزعيم في النهاية، وثلاثة أبراج بترقيتين لكل برج."),
    "territory": ("كيف أفوز في أرض الحبر؟",
               "أغلق حلقات حبر حول الأرض الفارغة. كلما كبرت الحلقة كبرت الأرض، لكنك تبقى مكشوفًا أطول."),
    "merge": ("ماذا يحدث عندما يمتلئ لوح دبلون؟",
               "تنتهي الجولة. أبقِ عمودًا فارغًا وادمج من الأسفل إلى الأعلى."),
    "runner": ("هل قفزة الصدع بزر واحد فعلًا؟",
               "نعم: استمر بالضغط لقفزة أعلى، وأفلت مبكرًا لقفزة قصيرة، وانقر ثانية في الهواء للقفزة الثانية."),
    "tycoon": ("كم يستغرق اليوم في الكشك؟",
               "ثلاث دقائق تنتهي في السادسة، والبقشيش يتحول إلى ترقيات بين الزبائن."),
}

# --- Horror shelf extras --------------------------------------------------
# Three games is a thin shelf, so the horror hub also points at the dark games
# on other shelves and answers what a first-time player asks before pressing
# play: headphones, warnings, how long a run takes, which one to start with.

DARK_PICKS = {
    "slug": "horror-games",
    "en": (
        "More dark games",
        "These are filed under other shelves, but they play in the same dark: one "
        "room with no exit, a village with a single fire, a floor of a machine that "
        "is dying, and a highway that deletes itself behind you.",
    ),
    "ar": (
        "ألعاب مظلمة أخرى",
        "مصنّفة على أرفف أخرى، لكنها تُلعب في الظلام نفسه: غرفة بلا مخرج، وقرية بنار واحدة، "
        "وطابق في آلة تحتضر، وطريق سريع يمحو نفسه خلفك.",
    ),
    # Held back on purpose: a cover with a printed title breaks the tile rule, so
    # a game joins this row only after its cover is a clean picture of the game.
    # Dead Again, A Dark Room, Cinderwatch, Highway 404 and Prism Reaper all
    # still carry their name in the image.
    "slugs": [],
}

GUIDE = {
    "en": (
        "How to survive the first ten minutes",
        [
            ("Headphones on, volume low",
             "Two of the three tell you where danger is by sound. A phone speaker hides half of it."),
            ("Start with Almost There",
             "It is the story-first one. Nothing chases you in the first minutes, so you learn the house at your own speed."),
            ("Walk, do not run",
             "In Night Ward the Matron follows noise. Find a fuse, carry it to the lift, and only run when you must."),
            ("Ping before you move",
             "In ECHO one pulse draws the walls, and the same pulse tells the creatures where you are. Ping, look, move, wait."),
            ("Turn the phone sideways",
             "ECHO and Night Ward are first-person. The page shows a button when your phone is upright."),
        ],
    ),
    "ar": (
        "كيف تنجو من الدقائق العشر الأولى",
        [
            ("السماعات على أذنيك، والصوت منخفض",
             "اثنتان من الثلاث تخبرانك بمكان الخطر بالصوت، ومكبّر صوت الهاتف يخفي نصفه."),
            ("ابدأ بـ«على وشك»",
             "هي القصة أولًا. لا شيء يطاردك في الدقائق الأولى، فتتعلم البيت على راحتك."),
            ("امشِ ولا تجرِ",
             "في «جناح الليل» تتبع الممرضة الصوت. اعثر على مصهر، واحمله إلى المصعد، واجرِ فقط عند الضرورة."),
            ("انبض قبل أن تتحرك",
             "في «إيكو» النبضة الواحدة ترسم الجدران، والنبضة نفسها تخبر المخلوقات بمكانك. انبض، انظر، تحرك، انتظر."),
            ("أدر الهاتف أفقيًا",
             "«إيكو» و«جناح الليل» بمنظور الشخص الأول، وتظهر لك الصفحة زرًا إن كان الهاتف عموديًا."),
        ],
    ),
}

NOTES = {
    "en": (
        "Before you start",
        [
            "Dark rooms for long stretches. Play with a lamp on if that is easier on your eyes.",
            "ECHO pulses the screen white with every sonar ping. Take a break if flashing light bothers you.",
            "Night Ward puts sudden noise and a chase in front of you. There is no timer, so you can stop.",
            "Almost There is quiet and slow rather than loud: read the notes, and the house does the rest.",
        ],
    ),
    "ar": (
        "قبل أن تبدأ",
        [
            "غرف مظلمة لفترات طويلة. العب ومصباح الغرفة مضاء إن كان ذلك أريح لعينيك.",
            "«إيكو» ينبض الشاشة بالأبيض مع كل نبضة صوتية. خذ استراحة إن كان الضوء المتقطع يضايقك.",
            "«جناح الليل» يضع أمامك صوتًا مفاجئًا ومطاردة. لا مؤقت فيه، فتستطيع التوقف متى شئت.",
            "«على وشك» هادئة وبطيئة لا صاخبة: اقرأ الملاحظات، والبيت يفعل الباقي.",
        ],
    ),
}

COMPARE = {
    "en": (
        ["Game", "The fear", "A run (about)", "Controls", "Sound"],
        [
            ["ECHO", "You cannot see. One pulse at a time.", "10–20 minutes", "WASD + mouse, or two thumbs",
             "Sonar pulse, creature calls"],
            ["Night Ward", "A dark wing, four fuses, something that hears you run.", "15–30 minutes",
             "WASD + mouse, or two thumbs", "Footsteps, the lift, breathing"],
            ["Almost There", "A house that rearranges itself, told in notes and voicemail.", "30–40 minutes",
             "Arrow keys or taps", "Voice, room tone"],
        ],
    ),
    "ar": (
        ["اللعبة", "مصدر الخوف", "الجولة (تقريبًا)", "التحكم", "الصوت"],
        [
            ["إيكو", "لا ترى. نبضة واحدة في كل مرة.", "من 10 إلى 20 دقيقة", "الأسهم والفأرة، أو إبهامان",
             "نبضة صوتية ونداءات المخلوقات"],
            ["جناح الليل", "جناح مظلم وأربعة مصاهر وشيء يسمع جريك.", "من 15 إلى 30 دقيقة",
             "الأسهم والفأرة، أو إبهامان", "خطوات ومصعد وأنفاس"],
            ["على وشك", "بيت يعيد ترتيب نفسه، تُروى قصته بملاحظات وبريد صوتي.", "من 30 إلى 40 دقيقة",
             "الأسهم أو اللمس", "صوت وهدوء الغرفة"],
        ],
    ),
}

EXTRA_FAQ = {
    "horror": {
        "en": [
            ("Can I play these horror games on a phone?",
             "Yes. All three run in a phone browser. ECHO and Night Ward are first-person, so turn the phone "
             "sideways; the page shows a button when it is upright."),
            ("Do I need headphones?",
             "They help but they are not required. ECHO and Night Ward use sound to tell you where danger is, "
             "and a phone speaker hides most of it."),
            ("How long does one run take?",
             "About ten to twenty minutes for ECHO, fifteen to thirty for Night Ward, and half an hour or "
             "more for Almost There, which is the story one."),
            ("Is there flashing light or gore?",
             "ECHO pulses the screen white with every ping, so take a break if that bothers you. The fear here "
             "comes from dark rooms, sound and things you cannot see, not from blood."),
        ],
        "ar": [
            ("هل تعمل ألعاب الرعب هذه على الهاتف؟",
             "نعم، الثلاث تعمل في متصفح الهاتف. «إيكو» و«جناح الليل» بمنظور الشخص الأول، فأدر الهاتف "
             "أفقيًا؛ وتظهر لك الصفحة زرًا إن كان عموديًا."),
            ("هل أحتاج سماعات؟",
             "تساعد، لكنها ليست شرطًا. «إيكو» و«جناح الليل» تخبرانك بمكان الخطر بالصوت، ومكبّر صوت "
             "الهاتف يخفي معظمه."),
            ("كم تستغرق الجولة الواحدة؟",
             "من عشر إلى عشرين دقيقة في «إيكو»، ومن خمس عشرة إلى ثلاثين في «جناح الليل»، ونصف ساعة أو "
             "أكثر في «على وشك» لأنها القصة."),
            ("هل فيه ضوء متقطع أو دم؟",
             "«إيكو» ينبض الشاشة بالأبيض مع كل نبضة، فخذ استراحة إن كان ذلك يضايقك. الخوف هنا يأتي "
             "من الغرف المظلمة والصوت وأشياء لا تراها، لا من الدم."),
        ],
    },
}

MIN_INDEXABLE = 3


def games():
    """Every game the arcade hosts. Not only our own code: five open-source
    games (MIT and GPL-3.0) are served from this site too, and a shelf that
    hides them is a shelf with a hole in it."""
    return json.loads((ROOT / "play" / "games.json").read_text(encoding="utf-8"))


def href(cat, lang="en"):
    slug = CATS[cat][0]
    return ("/ar/play/" if lang == "ar" else "/play/") + slug + "/"


def relative(slug, lang="en"):
    return ("/ar/play/" if lang == "ar" else "/play/") + slug + "/"
