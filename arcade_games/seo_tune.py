#!/usr/bin/env python3
"""Search-result copy tuned from real Search Console data (20 Dec 2026).

Google shows the arcade pages on the first two pages for many game names
(hole city, neon runner, hexapipes, vellum, slay the web, kiosk ...) but the
click rate is close to zero. The title and description below lead with the
words people actually search for, add "play free online" and a clear benefit,
and stay short enough that Google does not cut them.

The generators import this module:
  * arcade_games/build.py        -> apply_game(g) for our own games
  * arcade_games/build_hosted.py -> apply_game(g) for hosted and extra games
  * tools/build_arabic.py        -> AR[slug] = (title, description)
  * tools/build_genres.py        -> genre(lang, hub_slug) = (title, description)

This file is the single place to change search copy; rebuilding the pages
applies it again, so nothing is lost on the next build.
"""

# slug -> (title, description) for English landing pages.
EN = {
    "hole-city": (
        "Hole City — Play Free Online, Swallow the Whole City | MD Nexa",
        "Play Hole City free in your browser: you are a hole in the street with three minutes to swallow people, cars and buildings. Grow wide, clear the block, no download."),
    "neon-runner": (
        "Neon Runner — Play Free Endless Runner Game Online | MD Nexa",
        "Play Neon Runner free: a one-tap rooftop run over a neon city. Double jump, dodge spikes and drones, and beat your distance record. No download."),
    "vellum": (
        "Vellum — Play a Free Deck-Building Card Game | MD Nexa",
        "Play Vellum free in your browser: nine card duels against ink creatures, three energy a turn and a new card after every win. No download."),
    "hexapipes": (
        "Hexapipes — Play Free 3D Pipe Puzzle Online | MD Nexa",
        "Play Hexapipes (Pipeworks 3D) free: rotate hex pipes on a 3D board until every outlet is powered by the core. A calm puzzle for phone and desktop."),
    "sky-isles": (
        "Sky Isles — Play Free 3D Floating Islands Game Online | MD Nexa",
        "Explore nine pastel 3D islands above the clouds in Sky Isles, a free open-source browser game. Cross rope bridges, find hidden jumps, no download."),
    "kiosk": (
        "Kiosk — Play a Free Shop Tycoon Game Online | MD Nexa",
        "Run your own kiosk free in the browser: serve coffee, sandwiches and cake, keep the queue happy and spend tips on upgrades. No install, no account."),
    "night-ward": (
        "Night Ward — Play a Free Browser Horror Game | MD Nexa",
        "Play Night Ward free: search a dark ward for four fuses, restore the lift and keep moving. A first-person browser horror game with no install."),
    "skyline": (
        "Skyline Flight — Play a Free Flight Simulator | MD Nexa",
        "Fly a light plane through ten mountain gates, correct for crosswinds and land safely in Skyline Flight, a free open-source browser flight sim. No download."),
    "classic-pool": (
        "Classic Pool — Free 8-Ball Pool in Your Browser | MD Nexa",
        "Play Classic Pool free: an 8-ball table with real cue physics, spin and a computer opponent. Runs in your browser on phone and desktop, no download."),
    "solitaire": (
        "Solitaire — Play Free Klondike Card Game Online (No Download) | MD Nexa",
        "Play free Klondike solitaire with undo, hints, auto-play and a timer. Draw one card at a time in your browser on phone or desktop, no install, no account."),
    "baron": (
        "Baron — Free 3D Plane, Jet and Glider Flying Game | MD Nexa",
        "Build a cartoon biplane, jet or glider, take off, draw a message in the sky and land in Baron, a free 3D browser flying game. No download."),
    "sunforge": (
        "Sunforge (Sun Forge) — Play Free Action RPG Game | MD Nexa",
        "Play Sunforge (Sun Forge) free: pick a class, explore a new dungeon each run and fight elite packs and bosses. Open-source action RPG, no download."),
    "loststorm": (
        "The Lost Storm — Free 3D Action RPG, Play in Browser | MD Nexa",
        "Play The Lost Storm free in your browser: a 3D isometric action RPG. Click to move and fight, spend skill points and follow the story. No download, no account."),
    "shapez": (
        "shapez — Play the Free Open-Source Factory Automation Game Online | MD Nexa",
        "Play shapez free: mine shapes, cut, rotate, colour and merge them on conveyor belts until the hub gets what it asks for. No timer, no download."),
    "doom": (
        "Freedoom — Free Doom FPS Game in Your Browser | MD Nexa",
        "Play Freedoom free: a free Doom-style FPS with weapons, demons and full levels in your browser. Keyboard on desktop, touch controls on phone. No install."),
    "kalima": (
        "Kalima — Free Arabic Word Game (لعبة كلمة) | MD Nexa",
        "Play Kalima free: an Arabic word guessing game. Read the clue, pick letters one at a time and find the word before six wrong guesses. No download."),
    "flip-rush": (
        "Flip Rush — Play a Free Gravity-Flip Runner Game Online | MD Nexa",
        "Play Flip Rush free: tap to flip gravity, run on the ceiling and the floor and zip past obstacles. A fast one-tap endless runner, no download."),
    "ink-road": (
        "Ink Road — Play a Free Draw-the-Line Physics Puzzle Online | MD Nexa",
        "Play Ink Road free: draw a line, solve physics puzzles and lead the ball home through 100 rooms. Works on phone and desktop, no install."),
    "md-corpses": (
        "MD Corpses — Play a Free One-Finger Climbing Game Online | MD Nexa",
        "Play MD Corpses free: climb out of a bone well with one finger, jump between walls and dodge what waits below. A tense vertical climber, no download."),
    "md-darkflow": (
        "MD Darkflow — Play a Free Arrow Puzzle Game Online | MD Nexa",
        "Play MD Darkflow free: tap the arrows in the right order to escape 100 neon levels. A clever, relaxing arrow puzzle in your browser, no install."),
    "rubber-grab": (
        "Rubber Grab — Play a Free Stretchy-Arm Puzzle Game Online | MD Nexa",
        "Play Rubber Grab free: stretch a rubber arm across 100 rooms, grab the key and reach the door. A physics puzzle that runs in your browser, no download."),
    "echo-survivors": (
        "ECHO: Survivors — Play a Free Neon Arena Survival Game Online | MD Nexa",
        "Play ECHO: Survivors free: dodge swarms, auto-fire and level up in a neon arena. A fast survival roguelite in your browser, no install, no account."),
    "level-liar": (
        "Level Liar — Play a Free Trap Platformer Online (100 Rooms) | MD Nexa",
        "Play Level Liar free: 100 rooms of disappearing floors, fake walls and cruel traps. A single-player troll platformer in your browser, no download."),
    "echo-blocks": (
        "ECHO: Blocks — Play a Free Neon Block Puzzle Game Online | MD Nexa",
        "Play ECHO: Blocks free: 80 neon block puzzles on an 8x8 board. Clear lines, use the power-ups and beat every level in this relaxing browser puzzle."),
    "merge-lab": (
        "Merge Lab — Play a Free Drop-and-Merge Physics Puzzle Online | MD Nexa",
        "Play Merge Lab free: drop blobs into a bowl, merge matching ones and discover new shapes. A satisfying physics merge game for phone and desktop."),
    "mahjong-solitaire": (
        "Mahjong Solitaire — Play Free Online Tile Matching (No Download) | MD Nexa",
        "Play Mahjong Solitaire free: match pairs of open tiles to clear the turtle board. Hints, undo, shuffle and many layouts in your browser, no account."),
    "hextris": (
        "Hextris — Play a Free Hexagon Block Puzzle Game Online | MD Nexa",
        "Play Hextris free: rotate the hexagon, match three blocks of one colour and keep the pile away from the centre. A fast twist on falling blocks."),
    "chess": (
        "Chess — Play Free Chess Online Against the Computer | MD Nexa",
        "Play chess free in your browser against the computer or a friend. No account, no download, and it works on phone and desktop."),
    "dark-room": (
        "A Dark Room — Play the Free Text Adventure Game Online | MD Nexa",
        "Play A Dark Room free: start with one fire, gather wood, build a village and step out into a much colder world. Saves in your browser, no download."),
    "sokoban": (
        "Sokoban — Play the Free Box-Pushing Puzzle Online (100 Levels) | MD Nexa",
        "Play Sokoban free: push every crate onto its spot in 100 levels of the classic puzzle. One rule, no download, works on phone and desktop."),
}

# slug -> (title, description) for Arabic landing pages.
AR = {
    "hole-city": (
        "مدينة الثقب — العب لعبة ابتلاع المدينة مجانًا أونلاين بدون تحميل | MD Nexa",
        "العب مدينة الثقب مجانًا: أنت ثقب في الشارع وثلاث دقائق لابتلاع الناس والسيارات والمباني. كبّر الثقب وأكمل الحيّ، بدون تحميل."),
    "neon-runner": (
        "عدّاء النيون — العب لعبة جري مجانًا أونلاين بدون تحميل | MD Nexa",
        "العب عدّاء النيون مجانًا: انقر للقفز فوق أسطح مدينة نيون، اقفز مرة ثانية في الهواء، وتفادَ الأشواك. لعبة جري سريعة على الجوال والكمبيوتر."),
    "vellum": (
        "فيلوم — العب لعبة بطاقات مجانًا أونلاين بدون تحميل | MD Nexa",
        "العب فيلوم مجانًا: تسع مبارزات بطاقات ضد الحبر، ثلاث طاقات في الدور، وبطاقة جديدة بعد كل فوز. لعبة بطاقات في المتصفح بدون تحميل."),
    "hexapipes": (
        "أنابيب سداسية (Pipeworks 3D) — لعبة ألغاز أنابيب مجانية أونلاين | MD Nexa",
        "العب أنابيب سداسية مجانًا: أدر الأنابيب على لوح ثلاثي الأبعاد حتى تصل كل المخارج إلى المصدر. لغز هادئ للجوال والكمبيوتر بدون تحميل."),
    "sky-isles": (
        "جزر السماء — العب لعبة استكشاف ثلاثية الأبعاد مجانًا أونلاين | MD Nexa",
        "العب جزر السماء مجانًا: تسع جزر معلّقة فوق السحاب وجسور حبال وأسرار صغيرة. لعبة استكشاف ثلاثية الأبعاد مفتوحة المصدر بدون تحميل."),
    "kiosk": (
        "الكشك — العب لعبة كشك وإدارة متجر مجانًا أونلاين بدون تحميل | MD Nexa",
        "العب لعبة كشك مجانًا: خدّم القهوة والسندويتشات والكيك قبل أن ينفد صبر الطابور، ثم اشترِ ترقيات بالبقشيش. لعبة إدارة متجر سريعة في المتصفح."),
    "night-ward": (
        "جناح الليل — العب لعبة رعب مجانًا أونلاين بدون تحميل | MD Nexa",
        "العب جناح الليل مجانًا: ابحث عن أربعة مصاهر في جناح مظلم، شغّل المصعد وواصل التقدّم. لعبة رعب بمنظور الشخص الأول في المتصفح بدون تحميل."),
    "skyline": (
        "سماء المدينة — العب محاكاة طيران مجانًا أونلاين بدون تحميل | MD Nexa",
        "العب سماء المدينة مجانًا: قد طائرة خفيفة عبر عشرة بوابات جبلية وواجه الرياح الجانبية. محاكاة طيران مفتوحة المصدر في المتصفح بدون تثبيت."),
    "classic-pool": (
        "بلياردو كلاسيكي — العب بلياردو 8 كرات مجانًا أونلاين بدون تحميل | MD Nexa",
        "العب بلياردو كلاسيكي مجانًا: فيزياء حقيقية للعصا والدوران وخصم كمبيوتر على طاولة ثمانية كرات كاملة. يعمل على الجوال والكمبيوتر بدون حساب."),
    "solitaire": (
        "سوليتير — العب سوليتير كلوندايك مجانًا بدون تحميل | MD Nexa",
        "العب سوليتير كلوندايك مجانًا مع تراجع وتلميح ولعب تلقائي ومؤقّت. اسحب ورقة واحدة في المرة على الجوال أو الكمبيوتر، بدون تحميل أو حساب."),
    "baron": (
        "بارون — العب لعبة طيران ثلاثية الأبعاد مجانًا أونلاين | MD Nexa",
        "العب بارون مجانًا: ابنِ طائرة شراعية أو نفّاثة أو طائرة نفاثة في الحظيرة، أقلع، اكتب رسالة في السماء واهبط بسلام. بدون تحميل."),
    "sunforge": (
        "صن فورج (Sun Forge) — العب لعبة أدوار أكشن مجانًا أونلاين | MD Nexa",
        "العب صن فورج مجانًا: اختر صنفك، انزل في أعماق جديدة كل محاولة، وواجه جماعات النخبة والزعماء. لعبة أدوار أكشن مفتوحة المصدر في المتصفح."),
    "loststorm": (
        "العاصفة التائهة — لعبة أدوار أكشن ثلاثية الأبعاد مجانًا في المتصفح | MD Nexa",
        "العب العاصفة التائهة مجانًا في المتصفح: لعبة أدوار أكشن ثلاثية الأبعاد بمنظور مائل. انقر للحركة والقتال، ووزّع نقاط المهارات، واتبع القصة. بدون تحميل أو حساب."),
    "shapez": (
        "شايبز shapez — العب لعبة المصانع مجانًا أونلاين بدون تحميل | MD Nexa",
        "العب شايبز مجانًا: استخرج الأشكال واقطعها وأدرها ولوّنها ودمجها على السيور حتى يصل الشكل المطلوب. لعبة مصانع مفتوحة المصدر بدون تحميل."),
    "doom": (
        "فريدم Doom — العب لعبة تصويب FPS مجانًا في المتصفح | MD Nexa",
        "العب فريدم مجانًا: لعبة تصويب من منظور الشخص الأول بأسلحة وشياطين ومستويات كاملة داخل المتصفح. لوحة مفاتيح على الكمبيوتر وأزرار لمس على الجوال."),
    "kalima": (
        "كلمة — لعبة تخمين الكلمات العربية مجانًا أونلاين بدون تحميل | MD Nexa",
        "العب كلمة مجانًا: اقرأ التلميح واختر الحروف العربية حرفًا حرفًا لتكشف الكلمة المخفية قبل نفاد ست محاولات خاطئة. لعبة كلمات عربية في المتصفح بدون تحميل."),
    "flip-rush": (
        "فلب رش Flip Rush — العب لعبة جري مجانًا أونلاين بدون تحميل | MD Nexa",
        "العب فلب رش مجانًا: انقر لقلب الجاذبية واجرِ على السقف والأرض وتفادَ العوائق. لعبة جري لا نهائية سريعة بنقرة واحدة وبدون تحميل."),
    "ink-road": (
        "إنك رود — العب لعبة رسم وفيزياء مجانًا أونلاين بدون تحميل | MD Nexa",
        "العب إنك رود مجانًا: ارسم خطًا وحل ألغاز الفيزياء وقُد الكرة إلى المنزل عبر 100 غرفة. تعمل على الجوال والكمبيوتر بدون تثبيت."),
    "md-corpses": (
        "MD Corpses — العب لعبة تسلق مجانًا أونلاين بدون تحميل | MD Nexa",
        "العب MD Corpses مجانًا: تسلّق بئر العظام بإصبع واحد، اقفز بين الجدران وتفادَ المخاطر. لعبة تسلق عمودية مشوّقة في المتصفح بدون تحميل."),
    "md-darkflow": (
        "MD Darkflow — العب لعبة أسهم وألغاز مجانًا أونلاين بدون تحميل | MD Nexa",
        "العب MD Darkflow مجانًا: انقر الأسهم بالترتيب الصحيح للخروج من 100 مستوى نيون. لعبة أسهم ذكية ومريحة في المتصفح بدون تثبيت."),
    "one-shot": (
        "ون شوت One Shot — العب لعبة تصويب وألغاز مجانًا أونلاين بدون تحميل | MD Nexa",
        "العب One Shot مجانًا: اسحب للتصويب وأطلق سهمًا يرتد من الجدران ليقضي على وحوش الغابة. عشرون غرفة وترقيات وتحدٍّ يومي بدون تثبيت."),
    "loop": (
        "لوب Loop — العب لعبة ألغاز المعبد ثلاثية الأبعاد مجانًا أونلاين | MD Nexa",
        "العب Loop مجانًا: سجّل حركتك واترك صدًى يكررها ليحمل ألواح الرُّون ويفتح الأبواب الحجرية. ألغاز ثلاثية الأبعاد في المعبد بدون تحميل."),
    "bolt-master": (
        "MD بولت ماستر — العب لعبة ترتيب الصواميل والألوان مجانًا أونلاين | MD Nexa",
        "العب MD Bolt Master مجانًا: انقل الصواميل بين البراغي حتى تجتمع كل قطعة لون في عمودها. أكثر من 100 مستوى وتحدٍّ يومي بدون تثبيت."),
    "rubber-grab": (
        "Rubber Grab — العب لعبة ألغاز الذراع المطاطية مجانًا أونلاين | MD Nexa",
        "العب Rubber Grab مجانًا: مدّ ذراعًا مطاطية عبر 100 غرفة، التقط المفتاح ووصل إلى الباب. لعبة ألغاز فيزيائية في المتصفح بدون تحميل."),
    "echo-survivors": (
        "ECHO: Survivors — العب لعبة نجاة مجانًا أونلاين بدون تحميل | MD Nexa",
        "العب ECHO: Survivors مجانًا: تفادَ الأسراب، أطلق النار تلقائيًا وارفع مستواك في ساحة نيون. لعبة نجاة سريعة في المتصفح بدون تثبيت أو حساب."),
    "level-liar": (
        "Level Liar — العب لعبة منصات وفخاخ مجانًا (100 غرفة) | MD Nexa",
        "العب Level Liar مجانًا: 100 غرفة من الأرضيات المختفية والجدران المزيفة والفخاخ. لعبة منصات مخادعة للاعب واحد في المتصفح بدون تحميل."),
    "echo-blocks": (
        "ECHO: Blocks — العب لعبة مكعبات مجانًا أونلاين بدون تحميل | MD Nexa",
        "العب ECHO: Blocks مجانًا: 80 لغز مكعبات نيون على لوح 8×8. امسح الصفوف واستخدم التعزيزات وأكمل كل المستويات في المتصفح."),
    "merge-lab": (
        "Merge Lab — العب لعبة دمج مجانًا أونلاين بدون تحميل | MD Nexa",
        "العب Merge Lab مجانًا: أسقط الكريات في الوعاء وادمج المتشابه منها واكتشف أشكالًا جديدة. لعبة دمج فيزيائية ممتعة للجوال والكمبيوتر."),
    "mahjong-solitaire": (
        "ماهجونغ سوليتير — العب مجانًا أونلاين بدون تحميل | MD Nexa",
        "العب ماهجونغ سوليتير مجانًا: طابق أزواج البلاطات الحرة لتفريغ اللوح. تلميحات وتراجع وخلط وتخطيطات متعددة في المتصفح بدون حساب."),
    "hextris": (
        "هيكستريس — العب لعبة مكعبات سداسية مجانًا أونلاين بدون تحميل | MD Nexa",
        "العب هيكستريس مجانًا: أدر السداسي وطابق ثلاثة مكعبات من لون واحد وأبعد الكومة عن المركز. لعبة سريعة على طريقة المكعبات المتساقطة."),
    "chess": (
        "شطرنج — العب شطرنج مجانًا ضد الكمبيوتر أونلاين | MD Nexa",
        "العب شطرنج مجانًا في المتصفح ضد الكمبيوتر أو صديق. بدون حساب وبدون تحميل، ويعمل على الجوال والكمبيوتر."),
    "dark-room": (
        "غرفة مظلمة — العب مغامرة نصية قصيرة مجانًا أونلاين | MD Nexa",
        "العب غرفة مظلمة مجانًا: ابدأ بموقد واحد، اجمع الحطب، ابنِ قرية ثم اخرج إلى عالم أبرد بكثير. تُحفظ على جهازك، بدون تحميل."),
    "sokoban": (
        "سوكوبان — العب لعبة دفع الصناديق مجانًا (100 مستوى) | MD Nexa",
        "العب سوكوبان مجانًا: ادفع كل صندوق إلى مكانه في 100 مستوى من اللغز الكلاسيكي. قاعدة واحدة، بدون تحميل، على الجوال والكمبيوتر."),
}

# hub slug -> {lang: (title, description)}
GENRES = {
    "puzzle-games": {
        "en": ("Free Puzzle Games Online — Play in Your Browser, No Download | MD Nexa",
               "Play free puzzle games in your browser: pipe networks, match, merge, memory and word puzzles. No install, no account, works on phone and desktop."),
        "ar": ("ألعاب ألغاز مجانية أونلاين — العب في المتصفح بدون تحميل | MD Nexa",
               "العب ألعاب ألغاز مجانية في المتصفح: أنابيب ودمج ومطابقة وذاكرة وكلمات. بدون تثبيت أو حساب، تعمل على الجوال والكمبيوتر."),
    },
    "action-games": {
        "en": ("Free Action Games Online — Play Fast Browser Games, No Download | MD Nexa",
               "Play free action games in your browser: reflex arcade games, shooters and runners made by MD Nexa. No install, no account, phone and desktop."),
        "ar": ("ألعاب أكشن مجانية أونلاين — العب في المتصفح بدون تحميل | MD Nexa",
               "العب ألعاب أكشن مجانية في المتصفح: ألعاب سرعة وردّ فعل وتصويب وجري من تطوير MD Nexa. بدون تثبيت أو حساب، على الجوال والكمبيوتر."),
    },
    "racing-games": {
        "en": ("Free Racing Games Online — Play Browser Racing & Flying Games | MD Nexa",
               "Play free racing games in your browser: drift in Turbo Drift, fly a biplane in Baron or run a flight sim in Skyline. No download, no account."),
        "ar": ("ألعاب سباق مجانية أونلاين — العب في المتصفح بدون تحميل | MD Nexa",
               "العب ألعاب سباق مجانية في المتصفح: انزلق في Turbo Drift، قد طائرة شراعية في Baron أو جرّب محاكاة الطيران في Skyline. بدون تحميل."),
    },
    "shooting-games": {
        "en": ("Free Shooting Games Online — Play Browser FPS & Shooters | MD Nexa",
               "Play free shooting games in your browser: arcade shooters, space defence and classic FPS action. No download, no account, phone and desktop."),
        "ar": ("ألعاب تصويب مجانية أونلاين — العب في المتصفح بدون تحميل | MD Nexa",
               "العب ألعاب تصويب مجانية في المتصفح: تصويب أركيد ودفاع عن الفضاء وقتال FPS كلاسيكي. بدون تحميل أو حساب، على الجوال والكمبيوتر."),
    },
    "tower-defence-games": {
        "en": ("Free Tower Defence Games Online — Play in Your Browser, No Download | MD Nexa",
               "Play free tower defence games in your browser: build towers, place traps and stop every wave. No download, no account, works on phone and desktop."),
        "ar": ("ألعاب دفاع الأبراج: 4 ألعاب مجانية بدون تحميل | MD Nexa",
               "العب 4 ألعاب دفاع أبراج مجانية في المتصفح: ابنِ الأبراج وطوّرها وأوقف كل موجة. "
               "بدون تثبيت أو حساب، على الجوال والكمبيوتر."),
    },
    "runner-games": {
        "en": ("Free Runner Games Online — Play Endless Runners in Your Browser | MD Nexa",
               "Play free runner games in your browser: one-tap endless runners and gravity flips made by MD Nexa. No download, no account, phone and desktop."),
        "ar": ("ألعاب جري مجانية أونلاين — العب في المتصفح بدون تحميل | MD Nexa",
               "العب ألعاب جري مجانية في المتصفح: جري لا نهائي بنقرة واحدة وقلب للجاذبية من تطوير MD Nexa. بدون تحميل أو حساب، على الجوال والكمبيوتر."),
    },
    "card-games": {
        "en": ("Free Card Games Online — Solitaire & Mahjong | MD Nexa",
               "Play free card games in your browser: Klondike solitaire and Mahjong solitaire. No download, no account, phone and desktop."),
        "ar": ("ألعاب بطاقات مجانية أونلاين — سوليتير وماهجونج | MD Nexa",
               "العب ألعاب بطاقات مجانية في المتصفح: سوليتير كلوندايك وماهجونج سوليتير. بدون تحميل أو حساب، على الجوال والكمبيوتر."),
    },
    "horror-games": {
        "en": ("Free Horror Games Online — Play Scary Browser Games, No Download | MD Nexa",
               "Play free horror games in your browser: Night Ward, ECHO and A Dark Room. Jump scares, dark corridors and quiet tension, no install, no account."),
        "ar": ("ألعاب رعب مجانية أونلاين — العب في المتصفح بدون تحميل | MD Nexa",
               "العب ألعاب رعب مجانية في المتصفح: جناح الليل، ECHO وغرفة مظلمة. أجواء مظلمة ومفاجآت، بدون تثبيت أو حساب."),
    },
    "strategy-games": {
        "en": ("Free Strategy Games Online — Tower Defence, City Building and Chess | MD Nexa",
               "Play free strategy games in your browser: shapez, Cinderwatch, Node Nine, chess and more. 8 games, no install, no account, phone and desktop."),
    },
    "rpg-games": {
        "en": ("Free RPG Games Online — Play Browser Action RPGs, No Download | MD Nexa",
               "Play free RPG games in your browser: Sunforge, The Lost Storm, A Dark Room and Shattered Pixel Dungeon. 4 games, no install, no account."),
    },
    "idle-games": {
        "en": ("Free Idle Games Online — Play Browser Clicker and Idle Games | MD Nexa",
               "Play free idle games in your browser: Antimatter Dimensions, Foundry and Space Company. 3 games, no install, no account, phone and desktop."),
    },
    "platform-games": {
        "en": ("Free Platform Games Online — Play in Your Browser, No Download | MD Nexa",
               "Play free platform games in your browser: MD Corpses, Neon Runner, Flip Rush and more. 3 games, no install, no account, phone and desktop."),
    },
}


def apply_game(g):
    """Overwrite the search copy of one game dict, in place."""
    slug = g.get("slug") if isinstance(g, dict) else None
    if not slug:
        return
    ov = EN.get(slug)
    if not ov:
        return
    title, desc = ov
    g["meta_title"] = title
    g["desc"] = desc
    g["og_title"] = title.split(" | MD Nexa")[0]
    g["og_desc"] = desc


def game_ar(slug):
    return AR.get(slug)


def genre(lang, hub_slug):
    box = GENRES.get(hub_slug) or {}
    return box.get(lang)
