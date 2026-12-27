/* MD Nexa — game of the day card.
 * Fills every [data-daily-pick] with the game chosen for today's date.
 * Same rule as /play/daily-games/: a game from games.json picked by the date.
 * Without JavaScript the box keeps its plain link to the daily page.
 */
(function () {
  'use strict';
  var boxes = document.querySelectorAll('[data-daily-pick]');
  if (!boxes.length || !window.fetch) return;
  var AR = (document.documentElement.getAttribute('lang') || '').toLowerCase().indexOf('ar') === 0;
  var NAMES_AR = {"echo-blocks": "إيكو: المكعبات", "echo-cosmos": "إيكو: الكون", "md-darkflow": "مد دارك فلو — الأسهم", "bolt-master": "مد بولت ماستر — ترتيب المسامير", "one-shot": "ون شوت", "loop": "لوب", "trivault": "تريفولت", "dark-room": "غرفة مظلمة", "antimatter-dimensions": "أبعاد المادة المضادة", "shapez": "شايبز", "neon-vortex": "الدوّامة النيون", "cinderwatch": "حراسة الجمر", "baron": "بارون", "loststorm": "العاصفة التائهة", "kart-royale": "كارت رويال", "prismfall": "بريزمفول", "solitaire": "سوليتير", "shattered-pixel-dungeon": "شاترد بكسل دانجن", "echo": "إيكو", "md-corpses": "مد كوربسس — الجثث", "sunforge": "صن فورج", "kilnheart": "قلب الطين", "neon-runner": "عدّاء النيون", "hole-city": "مدينة الثقب", "regolith": "ريجوليث", "night-ward": "جناح الليل", "emberhold": "إمبرهولد", "node-nine": "العقدة التاسعة", "foundry": "المسبك", "doubloon": "دبلون", "riftjump": "قفزة الصدع", "kiosk": "الكشك", "mahjong-solitaire": "ماهجونغ سوليتير", "chess": "شطرنج", "hextris": "هيكستريس", "micropolis": "ميكروبوليس", "doom": "فريدم", "echo-survivors": "إيكو: الناجون", "rubber-grab": "روبَر غراب", "ink-road": "إنك رود", "flip-rush": "فلب رش", "cayley": "كايلي — محاكي طيران", "ring-battle": "معركة الحلبة", "voidsea": "بحر الفراغ", "hexgl": "هيكس جي إل", "sky-isles": "جزر السماء", "hexapipes": "أنابيب سداسية", "neon-snake": "الثعبان النيون", "voxel-musou": "فوكسل موسو", "pelican-ride": "رحلة البجع", "minipunk": "ميني بانك", "tiny-planet": "كوكب صغير", "level-liar": "المستوى الكاذب", "merge-lab": "مختبر الدمج", "2048": "2048", "sky-hop": "قفزة السماء", "slice-rush": "تقطيع سريع", "turbo-drift": "دريفت تيربو", "gravity-well": "بئر الجاذبية", "classic-pool": "بلياردو كلاسيكي", "space-company": "شركة الفضاء", "skyline": "سماء المدينة", "brick-breaker": "كاسر الطوب", "neon-stack": "المكدّس النيون", "kalima": "كلمة", "void-patrol": "دورية الفراغ", "tic-tac-tactics": "تكتيك إكس أو", "pulse-fighter": "مقاتل النبض", "neon-bowling": "بولينج النيون", "dodge": "نين دودج"};
  var TXT = AR
    ? { lead: 'لعبة اليوم: ', sep: ' · ', all: 'كل الألعاب اليومية' }
    : { lead: "Today's pick: ", sep: ' · ', all: 'All daily games' };
  fetch('/play/games.json').then(function (r) { return r.json(); }).then(function (gs) {
    if (!gs || !gs.length) return;
    var d = new Date();
    var seed = Math.floor(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 86400000);
    var g = gs[seed % gs.length];
    var name = AR ? (NAMES_AR[g.slug] || g.title) : g.title;
    var root = AR ? '/ar/play/' : '/play/';
    Array.prototype.forEach.call(boxes, function (box) {
      var plain = box.tagName === 'P';
      while (box.firstChild) box.removeChild(box.firstChild);
      if (plain) box.appendChild(document.createTextNode(TXT.lead));
      var a = document.createElement('a');
      a.href = root + g.slug + '/';
      a.textContent = plain ? name : (TXT.lead + name);
      if (plain) a.className = 'link';
      box.appendChild(a);
      box.appendChild(document.createTextNode(TXT.sep));
      var b = document.createElement('a');
      b.href = root + 'daily-games/';
      b.textContent = TXT.all;
      if (plain) b.className = 'link';
      box.appendChild(b);
    });
  }).catch(function () {});
})();
