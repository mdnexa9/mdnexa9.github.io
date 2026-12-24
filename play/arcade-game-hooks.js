/* MD Nexa arcade — per-game hooks: Arabic overlay + score channel.
 *
 * Two games (One Shot, Bolt Master) do not send their result to the shared
 * score channel, so their board entries used to fall back to "minutes played".
 * And three of the six featured games (One Shot, Loop, ECHO: Blocks) show an
 * English interface. Both problems are fixed from the play page, without
 * editing any game file:
 *
 *   score channel   One Shot: the canvas text "Score N — Best M" (and the win
 *                   screen "Score N | Kills K") is read when the game draws it;
 *                   Bolt Master: the saved star total is read from its own
 *                   progress record. The result goes to MDNBridge.score(), the
 *                   same channel every other game uses (points, board, share),
 *                   and arcade-plus.js stops the minutes fallback for that run.
 *   Arabic overlay  when the play page is Arabic (?lang=ar or lang="ar"):
 *                   canvas text is translated in the fillText call itself
 *                   (One Shot, ECHO: Blocks) and DOM text is translated in
 *                   place with a mutation observer (Loop, ECHO: Blocks).
 *                   Nothing is written to the games' files, and a page opened
 *                   in English is not changed.
 *
 * Loaded on play pages after arcade-plus.js (deferred). All access to the
 * game frame is guarded: a cross-origin or missing frame leaves the page as
 * it was.
 */
(function () {
  'use strict';
  var W = window, D = document;
  if (W.MDNGameHooks) return;
  var m = /^\/play\/([a-z0-9][a-z0-9-]*)\/play\/?$/.exec(location.pathname);
  if (!m) return;
  var SLUG = m[1];
  if (['one-shot', 'loop', 'echo-blocks', 'bolt-master'].indexOf(SLUG) < 0) return;

  var AR = /[?&]lang=ar\b/.test(location.search) ||
    (D.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0;

  /* ------------------------------------------------------------- One Shot */
  var ONE = {
    'PLAY': 'العب',
    'Shop': 'المتجر',
    'PAUSED': 'إيقاف مؤقت',
    'Tap ⏸ to resume': 'اضغط ⏸ للمتابعة',
    'VICTORY!': 'النصر!',
    'You saved the forest': 'أنقذت الغابة',
    'Play again': 'العب مجددًا',
    'CLEARED!': 'أُنجزت الغرفة!',
    'Choose an upgrade': 'اختر ترقية',
    'DAILY CHALLENGE': 'تحدي اليوم',
    'BOSS!': 'الزعيم!',
    'Heart lost': 'خسرت قلبًا',
    'Shield!': 'درع!',
    'Night Forest': 'غابة الليل',
    'Sunny Forest': 'غابة مشمسة',
    'Burning Desert': 'الصحراء الحارقة',
    'Frozen Valley': 'الوادي المتجمد',
    'Take down 2 with one shot': 'اقضِ على 2 بطلقة واحدة',
    'Take down 3 with one shot': 'اقضِ على 3 بطلقة واحدة',
    'Hit after two bounces': 'أصب بعد ارتدادتين',
    'Kill with your first shot': 'اقتل بأول طلقة',
    'Drag to aim, release to shoot': 'اسحب للتصويب وأفلت للرمي',
    'Drag toward monsters and release': 'اسحب نحو الوحوش وأفلت',
    'Arrows bounce: try the edges': 'السهام ترتد: جرّب الأطراف',
    'Monsters now advance after each shot!': 'الوحوش الآن تتقدم بعد كل طلقة!',
    'Extra bounce': 'ارتداد إضافي',
    '+2 bounces per arrow': '+2 ارتداد لكل سهم',
    'More ammo': 'ذخيرة أكثر',
    'One extra shot per room': 'طلقة إضافية في كل غرفة',
    'Scope': 'منظار',
    'Longer aim line': 'خط تصويب أطول',
    'Big arrow': 'سهم كبير',
    'Hits from farther away': 'يصيب من مسافة أبعد',
    'Explosive arrow': 'سهم متفجر',
    'First hit explodes': 'أول إصابة تنفجر',
    'Extra heart': 'قلب إضافي',
    'Another chance': 'فرصة أخرى',
    'Shot per room': 'طلقة لكل غرفة'
  };
  var ONE_RULES = [
    [/^Room (\d+) \| (\d+) \| Shots (\d+)$/, 'الغرفة $1 | $2 | طلقات $3'],
    [/^Score (\d+) — Best (\d+)$/, 'النتيجة $1 — الأفضل $2'],
    [/^Score (\d+) \| Kills (\d+)$/, 'النتيجة $1 | قتلات $2'],
    [/^Continue from room (\d+)$/, 'تابع من الغرفة $1'],
    [/^Goal: (.+)$/, function (mm) { return 'الهدف: ' + (ONE[mm[1]] || mm[1]); }],
    [/^✓ (.+)$/, function (mm) { return '✓ ' + (ONE[mm[1]] || mm[1]); }],
    [/^Goal complete \+(\d+) MD$/, 'اكتمل الهدف +$1 MD'],
    [/^Spare shots \+(\d+)$/, 'طلقات متبقية +$1'],
    [/^(\d+) MD — new arrow colors at 150 and 400$/, '$1 MD — ألوان أسهم جديدة عند 150 و400'],
    [/^Room (\d+)$/, 'الغرفة $1']
  ];

  /* ----------------------------------------------------------------- Loop */
  var LOOP = {
    'Echo': 'صدى',
    'space': 'مسافة',
    'Retry run (R)': 'أعد المحاولة (R)',
    'Undo echo (Z)': 'تراجع عن الصدى (Z)',
    'Restart level': 'أعد المستوى',
    'Levels': 'المستويات',
    'Auto-echo: on': 'الصدى التلقائي: مفعل',
    'Auto-echo: off': 'الصدى التلقائي: متوقف',
    'Sound on': 'الصوت مفعل',
    'Rotate your phone': 'أدر هاتفك',
    'to landscape ⟳': 'إلى الوضع الأفقي ⟳',
    'The temple remembers every step you take, and its halls wind far beyond sight. The exit is hidden, so explore. Record a run, commit it, and your echo repeats it, holding the rune plates so the stone doors sink away. Make as many echoes as you like. Fire wisps, lasers, spikes, fans and vanishing floors send you back to the start of the run. The temple changes as you go deeper. Drag anywhere to move, or use WASD or the arrows. Stand still on a glowing plate for a moment to leave an echo, or press the Echo button.':
      'المعبد يتذكّر كل خطوة تخطوها، وقاعاته تمتد أبعد من مدى البصر. المخرج مخفي، فاستكشف. سجّل مسارك وثبّته، وسيردّده صدًى لك فيثبّت ألواح الرون فتغوص أبواب الحجر. اصنع ما شئت من الأصداء. شرارات النار والليزر والأشواك والمراوح والأرضيات المتلاشية تعيدك إلى بداية المحاولة. يتغيّر المعبد كلما تعمّقت. اسحب في أي مكان للحركة، أو استخدم WASD أو الأسهم. قف ساكنًا لحظة على لوح متوهّج لتترك صدًى، أو اضغط زر الصدى.',
    'Daily': 'اليومي',
    'Cleared': 'أُنجز!',
    'Next level': 'المستوى التالي',
    'Share result': 'شارك النتيجة',
    'Copied ✓': 'نُسخ ✓',
    'Echo undone': 'أُلغي الصدى',
    'No echo to undo': 'لا يوجد صدى للتراجع عنه',
    'Performance mode on': 'تم تشغيل وضع الأداء',
    'The temple': 'المعبد',
    'Frozen caverns': 'الكهوف المتجمدة',
    'The forge': 'المسبك',
    'Overgrown ruins': 'الأطلال المتشابكة',
    'The void': 'الفراغ',
    'Hold still on a glowing plate to leave an echo': 'اثبت على لوح متوهّج لتترك صدًى',
    'Ice makes you slide. Fire wisps burn': 'الجليد يجعلك تنزلق، وشرارات النار تحرق',
    'Laser gates pulse on and off': 'بوابات الليزر تومض وتنطفئ',
    'Spinning blades and spike traps': 'شفرات دوارة وأفخاخ أشواك',
    'Everything at once': 'كل شيء في آن واحد',
    'Every step you take is remembered.': 'كل خطوة تخطوها تُتذكَّر.',
    'The stones listen. Walk, and be heard again.': 'الحجارة تسمع. امشِ، وستُسمع مرة أخرى.',
    'Time folds here. Trust your echo.': 'الزمن يلتوي هنا. ثق بصدىك.',
    'The cold keeps what warmth forgets.': 'البرد يحفظ ما تنساه الدفء.',
    'Slow your steps. The ice never forgives.': 'تمهّل في خطواتك. الجليد لا يسامح.',
    'Echoes last longer in frozen air.': 'الأصداء تدوم أطول في الهواء المتجمد.',
    'Here, time is hammered into light.': 'هنا، يُطرَق الزمن ليصير نورًا.',
    'The lasers breathe. Learn their rhythm.': 'الليزر يتنفس. تعلّم إيقاعه.',
    'Fire remembers every footprint.': 'النار تتذكر كل أثر قدم.',
    'The jungle grows over lost minutes.': 'الأدغال تنمو فوق الدقائق الضائعة.',
    'Blades turn like old clocks.': 'الشفرات تدور كساعات قديمة.',
    'Overgrown paths hide the way forward.': 'الدروب المتشابكة تخفي الطريق إلى الأمام.',
    'Beyond the last door, time has no shape.': 'خلف الباب الأخير، للزمن شكل.',
    'All your echoes. All at once.': 'كل أصدائك. في آن واحد.',
    'The void answers in your own footsteps.': 'الفراغ يجيب بخطواتك أنت.',
    'Door': 'الباب',
    'Go through the door': 'اعبر الباب',
    'Find the portal': 'ابحث عن البوابة',
    'LOOP Daily': 'LOOP اليومي',
    'LOOP level': 'LOOP المستوى'
  };
  var LOOP_RULES = [
    [/^Level (\d+) · (.+)$/, function (mm) { return 'المستوى ' + mm[1] + ' · ' + (LOOP[mm[2]] || mm[2]); }],
    [/^Daily (.+) · (.+)$/, function (mm) { return 'اليومي ' + mm[1] + ' · ' + (LOOP[mm[2]] || mm[2]); }],
    [/^Echoes (\d+)  ·  ◆ (\d+)\/(\d+)  ·  ([\d.]+)s$/, 'الأصداء $1  ·  ◆ $2/$3  ·  $4 ث'],
    [/^Echo (\d+) awakens…$/, 'الصدى $1 يستيقظ…'],
    [/^Plates (\d+)\/(\d+) · hold still on one$/, 'الألواح $1/$2 · اثبت على أحدها'],
    [/^(.+) · (\d+) m$/, function (mm) { return (tr('loop', mm[1]) || mm[1]) + ' · ' + mm[2] + ' م'; }],
    [/^([\d.]+)s · (\d+) echoes( ⚡ fewest possible)? · (all shards ◆|shards (\d+)\/(\d+))  \|  best ([\d.]+)s · (\d+) echoes$/, function (mm) {
      return mm[1] + ' ث · ' + mm[2] + ' أصداء' + (mm[3] ? ' ⚡ أقل عدد ممكن' : '') + ' · ' +
        (mm[4] === 'all shards ◆' ? 'كل الشظايا ◆' : 'الشظايا ' + mm[5] + '/' + mm[6]) +
        '  |  الأفضل ' + mm[7] + ' ث · ' + mm[8] + ' أصداء';
    }]
  ];

  /* ----------------------------------------------------------- ECHO: Blocks */
  var RK_AR = {
    'Rookie': 'مبتدئ', 'Pilot': 'طيّار', 'Navigator': 'ملّاح', 'Commander': 'قائد',
    'Captain': 'نقيب', 'Admiral': 'أميرال', 'Cosmonaut': 'رائد فضاء'
  };
  function echoGoal(w) {
    return w === 'SCORE' ? 'النقاط' : w === 'LINES' ? 'الأسطر' : w;
  }
  var ECHO = {
    'PLAY': 'العب',
    'START ADVENTURE': 'ابدأ المغامرة',
    'ADVENTURE': 'المغامرة',
    'STYLE': 'المظهر',
    'QUESTS': 'المهام',
    'DAILY CHALLENGE': 'تحدي اليوم',
    'SPRINT · 90 seconds': 'سرعة · 90 ثانية',
    'BACK': 'رجوع',
    'MENU': 'القائمة',
    'PAUSED': 'إيقاف مؤقت',
    'RESUME': 'متابعة',
    'RESTART': 'إعادة',
    'QUIT': 'خروج',
    'FINISH RUN': 'إنهاء الجولة',
    'LEVEL MAP': 'خريطة المستويات',
    'NEXT LEVEL': 'المستوى التالي',
    'TRY AGAIN': 'حاول مجددًا',
    'OUT OF MOVES': 'نفدت الحركات',
    'ALL 80 LEVELS CLEARED!': 'أُنجزت المستويات الـ80 كلها!',
    'REPLAY FOR MORE ★': 'أعد اللعب للمزيد من ★',
    'TIME!': 'انتهى الوقت!',
    'GAME OVER': 'انتهت اللعبة',
    'ONE MORE TRY': 'محاولة أخرى',
    'SHARE SCORE': 'شارك النتيجة',
    'DAILY QUESTS': 'مهام اليوم',
    'BACKGROUND': 'الخلفية',
    'BLOCKS': 'المكعبات',
    'claimed ✓': 'استُلمت ✓',
    'Score': 'النتيجة',
    'NEW BEST!': 'أفضل نتيجة جديدة!',
    'YOU BEAT YOUR FRIEND!': 'هزمت صديقك!',
    'Drag pieces onto the board. Fill a full row or column to clear it. Chain clears for combos. Collect 💎 gems.':
      'اسحب القطع إلى اللوحة. املأ صفًا أو عمودًا كاملًا لمسحه. سلسل المسحات لتحصل على تتابعات. اجمع 💎 الجواهر.',
    'Drag to place · park one piece in HOLD · ◎ echo pulse clears 3×3 · ↶ undo':
      'اسحب للوضع · احفظ قطعة في خانة الاحتفاظ · ◎ نبضة الصدى تمسح 3×3 · ↶ تراجع',
    'Instrument sounds: FluidR3 GM soundfont (CC BY 3.0) via gleitz/midi-js-soundfonts':
      'أصوات الآلات: FluidR3 GM soundfont (CC BY 3.0) عبر gleitz/midi-js-soundfonts',
    'TAP THE BOARD · CLEARS 3×3': 'اضغط على اللوحة · تمسح 3×3',
    'DRAG THE BAR TO THE GLOWING SPOT': 'اسحب القطعة إلى المكان المتوهّج',
    'DRAG A PIECE ONTO THE BOARD': 'اسحب قطعة إلى اللوحة',
    'FILL A FULL ROW OR COLUMN TO CLEAR IT': 'املأ صفًا أو عمودًا كاملًا لمسحه',
    'PARK ONE PIECE IN HOLD FOR LATER': 'احفظ قطعة في خانة الاحتفاظ لاحقًا',
    'UNDO': 'تراجع',
    'ECHO PULSE READY ◎': 'نبضة الصدى جاهزة ◎',
    'SECOND CHANCE!': 'فرصة ثانية!',
    'SCORE COPIED': 'نُسخت النتيجة',
    'QUEST COMPLETE ◎': 'اكتملت المهمة ◎',
    'NOT ENOUGH ✦': '✦ غير كافٍ',
    'SPRINT · 90 SECONDS': 'سرعة · 90 ثانية',
    'BEAT YOUR FRIEND': 'اهزم صديقك',
    'FILL ROWS AND COLUMNS': 'املأ الصفوف والأعمدة',
    'DOUBLE': 'ثنائي',
    'TRIPLE': 'ثلاثي',
    'QUAD': 'رباعي',
    'MEGA': 'ضخم',
    'ULTRA': 'خارق',
    'COMBO x3': 'تتابع x3',
    'AMAZING x5': 'مذهل x5',
    'UNREAL x8': 'لا يُصدق x8',
    'LEGENDARY x12': 'أسطوري x12',
    'Nebula': 'سديم',
    'Aurora': 'شفق',
    'Sunset': 'غروب',
    'Void': 'فراغ',
    'Glass': 'زجاج',
    'Crystal': 'كريستال',
    'Candy': 'حلوى',
    'Pixel': 'بكسل',
    'MY SCORE': 'نتيجتي',
    'HOLD': 'احتفاظ',
    'Can you beat me?  mdnexa.online': 'هل تتحداني؟  mdnexa.online'
  };
  var ECHO_RULES = [
    [/^LEVEL (\d+)$/, 'المستوى $1'],
    [/^ADVENTURE · LEVEL (\d+)$/, 'المغامرة · المستوى $1'],
    [/^DAILY CHALLENGE · ([\d,]+)$/, 'تحدي اليوم · $1'],
    [/^QUESTS( ●)?$/, function (mm) { return 'المهام' + (mm[1] || ''); }],
    [/^BEAT YOUR FRIEND · ([\d,]+)$/, 'اهزم صديقك · $1'],
    [/^Best ([\d,]+) · rank (\w+) · ✦ ([\d,]+)( · 🔥 (\d+)-day streak)?$/, function (mm) {
      return 'الأفضل ' + mm[1] + ' · الرتبة ' + (RK_AR[mm[2]] || mm[2]) + ' · ✦ ' + mm[3] +
        (mm[5] ? ' · 🔥 سلسلة ' + mm[5] + ' يوم' : '');
    }],
    [/^✦ ([\d,]+) stardust$/, '✦ $1 غبار النجوم'],
    [/^(.+) · (ACTIVE|owned)$/, function (mm) {
      var nm = ECHO[mm[1]];
      return nm ? nm + ' · ' + (mm[2] === 'ACTIVE' ? 'مفعّل' : 'مملوك') : null;
    }],
    [/^(.+) · ✦ (\d+)$/, function (mm) {
      var nm = ECHO[mm[1]];
      return nm ? nm + ' · ✦ ' + mm[2] : null;
    }],
    [/^Clear (\d+) lines$/, 'امسح $1 سطرًا'],
    [/^Collect (\d+) gems$/, 'اجمع $1 جوهرة'],
    [/^Reach combo x(\d+)$/, 'بلوغ تتابع x$1'],
    [/^Score ([\d,]+) in one game$/, 'أحرز $1 نقطة في جولة'],
    [/^Perfect clear (\d+)x$/, 'مسح مثالي $1×'],
    [/^([\d,]+\/[\d,]+) · reward ✦ (\d+)$/, '$1 · المكافأة ✦ $2'],
    [/^CLAIM ✦ (\d+)$/, 'استلم ✦ $1'],
    [/^★ (\d+) \/ 240 · level (\d+) unlocked$/, '★ $1 / 240 · المستوى $2 مفتوح'],
    [/^LEVEL (\d+)\s+·\s+(SCORE|LINES|💎)\s+([\d,]+) \/ ([\d,]+)$/, function (mm) {
      return 'المستوى ' + mm[1] + '  ·  ' + echoGoal(mm[2]) + ' ' + mm[3] + ' / ' + mm[4];
    }],
    [/^Level (\d+) · goal (SCORE|LINES|💎) ([\d,]+) \/ ([\d,]+)$/, function (mm) {
      return 'المستوى ' + mm[1] + ' · الهدف ' + echoGoal(mm[2]) + ' ' + mm[3] + ' / ' + mm[4];
    }],
    [/^BEST ([\d,]+)$/, 'الأفضل $1'],
    [/^FRIEND ([\d,]+)$/, 'الصديق $1'],
    [/^([\d,]+) points short of your friend$/, 'تنقصك $1 نقطة لتهزم صديقك'],
    [/^SO CLOSE! only ([\d,]+) points short of your best$/, 'قريب جدًا! تنقصك $1 نقطة لتبلغ أفضل نتيجة لك'],
    [/^([\d,]+) points to beat your best$/, '$1 نقطة لتحطّم أفضل نتيجة لك'],
    [/^([\d,]+) lines · best combo x(\d+)( · ([\d,]+) 💎)?( · (\d+) perfect)?$/, function (mm) {
      return mm[1] + ' سطر · أفضل تتابع x' + mm[2] + (mm[3] || '') + (mm[6] ? ' · ' + mm[6] + ' ممتاز' : '');
    }],
    [/^NEW RANK: (\w+)$/, function (mm) { return 'رتبة جديدة: ' + (RK_AR[mm[1]] || mm[1]); }],
    [/^([\d,]+) moves · score ([\d,]+)( · (\d+) 💎)?$/, 'الحركات: $1 · النتيجة $2$3'],
    [/^PERFECT CLEAR! \+(\d+)$/, 'مسح مثالي! +$1'],
    [/^DAILY BONUS ◎ ↶ · (\d+)-DAY STREAK$/, 'مكافأة اليوم ◎ ↶ · سلسلة $1 يوم'],
    [/^HAPTICS (ON|OFF)$/, function (mm) { return 'الاهتزاز: ' + (mm[1] === 'ON' ? 'مفعل' : 'متوقف'); }],
    [/^COMBO x(\d+)$/, 'تتابع x$1'],
    [/^Can you beat me\?\s+mdnexa\.online$/, 'هل تتحداني؟  mdnexa.online']
  ];

  var MAPS = { 'one-shot': ONE, 'loop': LOOP, 'echo-blocks': ECHO };
  var RULES = { 'one-shot': ONE_RULES, 'loop': LOOP_RULES, 'echo-blocks': ECHO_RULES };

  /* Translate one string. Returns the Arabic text, or null when nothing
     changed (the caller keeps the original in that case). */
  function tr(slug, text) {
    var map = MAPS[slug];
    if (!map || !text) return null;
    if (Object.prototype.hasOwnProperty.call(map, text)) {
      var v = map[text];
      return v !== text ? v : null;
    }
    var rules = RULES[slug] || [];
    for (var i = 0; i < rules.length; i++) {
      var mt = rules[i][0].exec(text);
      if (!mt) continue;
      var rep = rules[i][1];
      var out = typeof rep === 'function' ? rep(mt) : text.replace(rules[i][0], rep);
      if (out && out !== text) return out;
    }
    return null;
  }

  /* ------------------------------------------------------------ score channel */
  var oneArm = true, oneAt = 0;

  function report(score) {
    score = Math.round(Number(score) || 0);
    if (!(score > 0)) return;
    try {
      if (W.MDNBridge && typeof W.MDNBridge.score === 'function') W.MDNBridge.score(score, SLUG);
    } catch (e) {}
  }

  function patchCanvas(slug, win) {
    var P = win.CanvasRenderingContext2D && win.CanvasRenderingContext2D.prototype;
    if (!P || P.__mdnHooks) return;
    P.__mdnHooks = 1;
    var orig = P.fillText;
    if (typeof orig !== 'function') return;
    P.fillText = function (text, x, y, maxW) {
      var s = String(text == null ? '' : text);
      if (slug === 'one-shot') {
        /* "Room R | SCORE | Shots S" is drawn only while a run is active.
           It re-arms the report for the next run. The run ends on the lose
           screen ("Score N — Best M") or on the win screen ("Score N | Kills K"). */
        if (/^Room \d+ \| \d+ \| Shots \d+$/.test(s)) {
          oneArm = true;
        } else {
          var mo = /^Score (\d+) — Best (\d+)$/.exec(s);
          var mw = /^Score (\d+) \| Kills \d+$/.exec(s);
          if (mo || mw) {
            var sc = parseInt((mo || mw)[1], 10) || 0;
            if (sc > 0 && (oneArm || Date.now() - oneAt > 60000)) {
              oneArm = false;
              oneAt = Date.now();
              report(sc);
            }
          }
        }
      }
      if (AR) {
        var ar = tr(slug, s);
        if (ar != null) {
          var prev;
          try { prev = this.direction; this.direction = 'rtl'; } catch (e) {}
          var res = orig.call(this, ar, x, y, maxW);
          try { if (prev !== undefined) this.direction = prev; } catch (e) {}
          return res;
        }
      }
      return orig.call(this, s, x, y, maxW);
    };
  }

  /* ------------------------------------------------------------ DOM overlay */
  var SKIP = /^(SCRIPT|STYLE|TEXTAREA|CODE|PRE|NOSCRIPT)$/;

  function trNode(slug, node) {
    var v = node && node.nodeValue;
    if (!v) return;
    var el = node.parentElement;
    if (el && SKIP.test(el.tagName)) return;
    var core = v.replace(/^\s+|\s+$/g, '');
    if (!core) return;
    /* The ECHO BLOCKS menu title is the game's logo: keep it in Latin letters. */
    if (slug === 'echo-blocks' && core === 'BLOCKS' && el && el.tagName === 'H2') return;
    var out = tr(slug, core);
    if (out == null) return;
    var lead = v.match(/^\s*/)[0], trail = v.match(/\s*$/)[0];
    var nv = lead + out + trail;
    if (nv === v) return;
    try {
      node.nodeValue = nv;
      if (el && el.children && el.children.length === 0 && el.tagName !== 'BODY' && el.tagName !== 'HTML' && !el.hasAttribute('dir')) {
        el.setAttribute('dir', 'rtl');
      }
    } catch (e) {}
  }

  function walkText(slug, root, push) {
    if (!root) return;
    if (root.nodeType === 3) { push(root); return; }
    if (root.nodeType !== 1) return;
    if (SKIP.test(root.tagName)) return;
    var walker = null;
    try {
      walker = (root.ownerDocument || document).createTreeWalker(root, 4, null, false);
    } catch (e) {}
    if (!walker) return;
    var n;
    while ((n = walker.nextNode())) push(n);
  }

  /* Games that rewrite a label every frame (Loop's HUD and objective line)
     set textContent directly. Translating in the setter keeps those labels in
     Arabic from the first frame instead of waiting for the next observer pass. */
  function patchText(slug, win) {
    try {
      var proto = win.Node && win.Node.prototype;
      if (!proto) return;
      var desc = Object.getOwnPropertyDescriptor(proto, 'textContent');
      if (!desc || typeof desc.get !== 'function' || typeof desc.set !== 'function') return;
      if (desc.set.__mdnHooks) return;
      var set = function (v) {
        if (typeof v === 'string' && v) {
          var core = v.replace(/^\s+|\s+$/g, '');
          if (core) {
            var out = tr(slug, core);
            if (out != null) v = v.match(/^\s*/)[0] + out + v.match(/\s*$/)[0];
          }
        }
        return desc.set.call(this, v);
      };
      set.__mdnHooks = 1;
      Object.defineProperty(proto, 'textContent', {
        get: desc.get, set: set, enumerable: desc.enumerable, configurable: true
      });
    } catch (e) {}
  }

  function watchDom(slug, win, doc) {
    var queueNodes = [], scheduled = false;

    function flush() {
      scheduled = false;
      var list = queueNodes;
      queueNodes = [];
      for (var i = 0; i < list.length; i++) {
        try { trNode(slug, list[i]); } catch (e) {}
      }
    }
    function push(n) {
      if (!n || queueNodes.indexOf(n) > -1) return;
      queueNodes.push(n);
      if (!scheduled) {
        scheduled = true;
        try {
          if (win.requestAnimationFrame) win.requestAnimationFrame(flush);
          else win.setTimeout(flush, 16);
        } catch (e) { flush(); }
      }
    }
    function add(n) {
      if (!n) return;
      if (n.nodeType === 3) push(n);
      else if (n.nodeType === 1) walkText(slug, n, push);
    }

    try { if (doc.body) walkText(slug, doc.body, function (n) { try { trNode(slug, n); } catch (e) {} }); } catch (e) {}
    var MO = win.MutationObserver || win.WebKitMutationObserver;
    if (!MO || !doc.body) return;
    try {
      var mo = new MO(function (muts) {
        for (var i = 0; i < muts.length; i++) {
          var mu = muts[i];
          if (mu.type === 'characterData') push(mu.target);
          else {
            for (var j = 0; j < mu.addedNodes.length; j++) add(mu.addedNodes[j]);
          }
        }
      });
      mo.observe(doc.body, { childList: true, subtree: true, characterData: true });
    } catch (e) {}
  }

  /* --------------------------------------------------------- Bolt Master stars */
  function watchBolt(win) {
    var last = -1;
    function poll() {
      try {
        var raw = win.localStorage.getItem('md-bolt-master-progress-v1');
        var p = raw ? JSON.parse(raw) : null;
        var stars = p ? Math.max(0, Number(p.stars) || 0) : 0;
        if (last < 0) { last = stars; return; }
        if (stars > last) { last = stars; report(stars); }
        else if (stars < last) { last = stars; }
      } catch (e) {}
    }
    poll();
    setInterval(poll, 1200);
  }

  /* ------------------------------------------------------------------ attach */
  function attach(win, doc) {
    if (!win || !doc || doc.__mdnHooks) return;
    try {
      if (!/\/game\//.test((win.location && win.location.pathname) || '')) return;
    } catch (e) { return; }
    doc.__mdnHooks = 1;
    if (AR) {
      try { doc.documentElement.lang = 'ar'; } catch (e) {}
      if (SLUG === 'echo-blocks') {
        try { doc.title = 'ECHO: Blocks — لغز المكعبات النيوني'; } catch (e) {}
      }
      patchCanvas(SLUG, win);
      patchText(SLUG, win);
      watchDom(SLUG, win, doc);
    } else if (SLUG === 'one-shot') {
      patchCanvas(SLUG, win);
    }
    if (SLUG === 'bolt-master') watchBolt(win);
  }

  function start() {
    var f = D.getElementById('frame') || D.querySelector('.pstage iframe');
    if (!f) return;
    var tries = 0;
    function check() {
      try {
        var w = f.contentWindow, d = f.contentDocument;
        if (w && d && d.body && /\/game\//.test((w.location && w.location.pathname) || '')) {
          attach(w, d);
          return true;
        }
      } catch (e) {}
      return false;
    }
    /* Always listen for later navigations: arcade-plus.js may set the frame
       src once more (adding ?lang=ar), which replaces the game document. */
    f.addEventListener('load', function () { check(); });
    if (check()) return;
    /* The game page may already be parsing when this script runs. A short
       poll applies the overlay before the frame's own load event fires. */
    var iv = setInterval(function () {
      if (check() || ++tries > 400) clearInterval(iv);
    }, 50);
  }

  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', start);
  else start();

  W.MDNGameHooks = {
    slug: SLUG,
    isAr: function () { return AR; },
    translate: function (s) { return tr(SLUG, String(s == null ? '' : s)); }
  };
})();
