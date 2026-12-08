#!/usr/bin/env python3
"""One-off: wire batch 27 into the site checkout (run from the repo root)."""
import json
import pathlib
import re

P = pathlib.Path('.')

GAMES = [
    ('chess', 'Chess', 'Apache-2.0', 'lhartikka/simple-chess-ai', 'Lauri Hartikka', 'strategy',
     4.7, 'Full chess against the computer: you play White, drag to move, and five search depths take it from friendly to punishing.'),
    ('flappy', 'Flappy Bird', 'Apache-2.0', 'nebez/floppybird', 'Nebez Briefkani', 'action',
     4.6, 'The tap-to-flap classic with the original art and sounds, four medal tiers, and a best score that stays on your device.'),
    ('skifree', 'SkiFree', 'MIT', 'basicallydan/skifree.js', 'Dan Hough', 'sports',
     4.4, 'The 1991 Windows classic: an endless slope, five skiers, jumps, trees, and a yeti who catches anyone who slows down.'),
    ('tower-defense', 'Tower Defense', 'MIT', 'oldj/html5-tower-defense', 'oldj', 'tower',
     4.6, 'The 2011 canvas classic: spend gold, build beside the road, upgrade the towers that work and sell the ones that do not.'),
    ('doodle-jump', 'Doodle Jump', 'MIT', 'omackenzie/Doodle-Jump-in-JS', 'Oliver MacKenzie', 'runner',
     4.2, 'Steer the doodler left and right, bounce up an endless stack of platforms, dodge the monsters and never fall off the bottom.'),
    ('solitaire', 'Solitaire', 'MIT', 'jonv11/jonv11-solitaire-onepager', 'jonv11', 'cards',
     4.8, 'Klondike with undo, hints, auto-play and a clock: draw one card at a time and build all four suits from ace to king.'),
    ('dark-room', 'A Dark Room', 'MPL-2.0', 'doublespeakgames/adarkroom', 'Michael Townsend', 'rpg',
     4.9, 'The minimalist text adventure that becomes a village builder and then something else entirely. Starts with one fire.'),
    ('hextris', 'Hextris', 'GPL-3.0', 'Hextris/hextris', 'Hextris contributors', 'puzzle',
     4.7, 'Blocks fall from six directions onto a hexagon you rotate; match three of a colour and keep the six piles from reaching the centre.'),
    ('city-builder', 'City Builder', 'MIT', 'victorqribeiro/isocity', 'Victor Ribeiro', 'tycoon',
     4.3, 'A calm isometric sandbox: pick a building, place it on the grid, and watch a town appear tile by tile. No fail state.'),
    ('space-company', 'Space Company', 'MIT', 'sparticle999/SpaceCompany', 'sparticle999', 'idle',
     4.5, 'A deep idle game: mine metal, build machines that mine for you, research the next tier, then take the operation to another planet.'),
]

GLUE = '''/* {title} - play page glue.
 *
 * The game runs from /play/{slug}/game/ in the stage frame and brings its
 * own menus, controls and scoreboard, so this page carries only the shared
 * rating, the shared board and a focus hand-off so the keyboard lands in the
 * game instead of scrolling this page.
 *
 * {title} keeps its score inside its own window, so this page cannot read a
 * number back out. The board counts minutes played on this visit and says so.
 */
(function () {{
  'use strict';
  var SLUG = '{slug}';
  var KEY = 'mdn:' + SLUG + ':best';
  var frame = document.querySelector('.pstage iframe');
  if (!frame) return;

  frame.addEventListener('load', function () {{
    try {{ frame.contentWindow.focus(); }} catch (e) {{}}
  }});

  var scoreEl = document.getElementById('score');
  var best = 0;
  var started = Date.now();

  try {{ best = parseInt(localStorage.getItem(KEY), 10) || 0; }} catch (e) {{ best = 0; }}

  function read() {{ return Math.floor((Date.now() - started) / 60000); }}
  function name() {{
    try {{ return localStorage.getItem('mdn:name') || ''; }} catch (e) {{ return ''; }}
  }}

  var bar = document.querySelector('.pbar .pactions');
  var btn = null;
  if (bar) {{
    btn = document.createElement('button');
    btn.type = 'button';
    btn.style.cssText = 'font:inherit;font-size:12.5px;font-weight:650;border:1px solid rgba(255,255,255,.22);' +
      'background:rgba(255,255,255,.08);color:#eef1f9;border-radius:999px;padding:7px 13px;cursor:pointer;' +
      'margin-inline-end:8px;white-space:nowrap';
    bar.insertBefore(btn, bar.firstChild);
  }}
  var posted = false;
  var narrow = window.matchMedia('(max-width:560px)').matches;
  var label = narrow ? 'Post \\u00b7 ' : 'Post minutes \\u00b7 ';

  function paint() {{
    var n = Math.max(0, Math.round(read()));
    if (n > best) {{
      best = n;
      try {{ localStorage.setItem(KEY, String(best)); }} catch (e) {{}}
    }}
    if (scoreEl) scoreEl.textContent = String(best);
    if (!btn || posted) return;
    btn.disabled = best === 0;
    btn.style.opacity = best === 0 ? '.55' : '1';
    btn.textContent = best === 0 ? (narrow ? 'Play' : 'Play to earn points') : label + best + 'm';
  }}
  paint();
  setInterval(paint, 1500);

  if (btn) {{
    btn.addEventListener('click', function () {{
      if (!best || btn.disabled) return;
      var who = name() || 'Player';
      btn.disabled = true;
      btn.textContent = 'Posting\\u2026';
      var mdn = window.MDN;
      if (!mdn || typeof mdn.postScore !== 'function') {{
        btn.textContent = 'Saved on this device';
        posted = true;
        return;
      }}
      mdn.postScore(SLUG, best, who).then(function (r) {{
        btn.textContent = r && r.shared ? 'Posted \\u00b7 #' + r.rank : 'Saved on this device';
        posted = true;
        var board = document.querySelector('[data-scores="' + SLUG + '"]');
        if (board && board._mdnReload && r && r.scores) board._mdnReload(r.scores);
      }}).catch(function () {{
        btn.textContent = 'Saved on this device';
        posted = true;
      }});
    }});
  }}
}})();
'''

NOTES = {
    'chess': ('Added a local viewport meta, a page title and a dark layout; hid the engine\u2019s '
              'positions/time counters from the page. Game code untouched.'),
    'flappy': ('Removed the publisher\u2019s analytics script (yummy.nebez.dev) and set a page title. '
               'Game code untouched.'),
    'skifree': ('Replaced the original blog wrapper page (banners, GitHub ribbon, Google Analytics) '
                'with a bare canvas page; added responsive sizing. Game bundle untouched.'),
    'tower-defense': ('Rebuilt the host page in English around the English build (the upstream page '
                      'loaded the Chinese bundle), removed the publisher header/footer links, and '
                      'made the canvas fit the screen. Game code untouched.'),
    'doodle-jump': ('Added a responsive full-screen canvas and a page title. Game code untouched.'),
    'solitaire': ('Replaced the jQuery CDN link with a local copy of jQuery 3.7.1 so the game runs '
                  'offline. Game code untouched.'),
    'dark-room': ('Removed Google Analytics and the remote jQuery CDN request (the local copy is '
                  'still used), removed the store and hyper-mode links, kept only the English '
                  'language files, and fitted the layout to a narrow screen. Game code untouched.'),
    'hextris': ('Removed the AdSense script, the Google Fonts request, the web manifest link and the '
                'store/social badges on the start screen. Game code untouched.'),
    'city-builder': ('Removed external page metadata and the remote Open Graph image, fitted the '
                     'layout to a phone and hid the scrollbars. Game code untouched.'),
    'space-company': ('Removed development files (Gruntfile, package.json, README) and kept the '
                      'static build. Game code untouched.'),
}

# 1. glue JS
for slug, title, *_ in GAMES:
    (P / 'arcade_games' / 'js' / (slug + '.js')).write_text(GOOD := GLUE.format(slug=slug, title=title))
    print('glue', slug)

# 2. SOURCE.md
for slug, title, lic, repo, author, *_ in GAMES:
    (P / 'play' / slug / 'game' / 'SOURCE.md').write_text(
        '# %s\n\n'
        '- Upstream: %s\n'
        '- Author: %s\n'
        '- Licence: %s (full text in LICENSE in this folder)\n'
        '- Hosted as published, as a static folder; the page around it is ours.\n\n'
        '## What we changed\n\n%s\n\n'
        'Everything else in this folder is the upstream project as published.\n'
        % (title, repo, author, lic, NOTES[slug]))

# 3. games.json
gp = P / 'play' / 'games.json'
rows = json.loads(gp.read_text(encoding='utf-8'))
have = {r['slug'] for r in rows}
for slug, title, lic, repo, author, cat, score, blurb in GAMES:
    if slug in have:
        continue
    rows.append({
        'title': title, 'slug': slug, 'url': '/play/%s/' % slug,
        'license': lic, 'license_full': '%s \u2014 %s' % (lic, repo.split('/')[1]),
        'repo': 'https://github.com/' + repo, 'author': author,
        'category': cat, 'score': score, 'blurb': blurb, 'own': True,
    })
gp.write_text(json.dumps(rows, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print('games.json', len(rows))

# 4. Arabic entries
ar = (P / 'arcade_games' / 'i18n_ar.py').read_text(encoding='utf-8')
AR = {
 'chess': ('شطرنج', 'مباراة شطرنج كاملة أمام الحاسوب: تلعب بالأبيض، تسحب القطعة لتحريكها، وخمسة مستويات بحث تجعل الخصم من ودود إلى قاسٍ. القواعد كاملة بما فيها التبييت والترقية وكش ملك.', 'اسحب القطعة البيضاء إلى المربع الذي تريده، وغيّر عمق البحث من القائمة لقوة أكبر.'),
 'flappy': ('فلابي بيرد', 'اللعبة التي جعلت النقرة الواحدة مشهورة: انقر لترتفع الطيور، اعبر الفتحات بين الأنابيب، واجمع ميداليات البرونز والفضة والذهب والبلاتين. أفضل نتيجة تُحفظ على جهازك.', 'انقر أو المس الشاشة أو اضغط Space لكل رفرفة، ولا تضغط باستمرار.'),
 'skifree': ('سكي فري', 'لعبة الويندوز الكلاسيكية من 1991: منحدر لا ينتهي، خمسة متزلجين، قفزات وأشجار، ووحش الثلج الذي يلحق بمن يبطئ. المسافة هي النتيجة.', 'حرّك المؤشر أو استخدم أسهم لوحة المفاتيح للتوجيه، وحافظ على سرعتك.'),
 'tower-defense': ('دفاع الأبراج', 'لعبة دفاع أبراج كلاسيكية: الوحوش تسير على الطريق، وأنت تنفق الذهب على الأبراج، تطوّر ما ينفع وتبيع ما لا ينفع، موجة بعد موجة.', 'انقر مكانًا بجانب الطريق، اختر برجًا، ثم طوّره أو بعه بين الموجات.'),
 'doodle-jump': ('دودل جمب', 'اقفز للأعلى بلا توقف: وجّه الشخصية يمينًا ويسارًا، ارتدّ على المنصات المتتالية، وتفادَ الوحوش ولا تسقط من أسفل الشاشة. الارتفاع هو النتيجة.', 'استخدم الأسهم أو A و D للتوجيه؛ القفز تلقائي عند الهبوط.'),
 'solitaire': ('سوليتير', 'كلوندايك بالبطاقات: سبعة أعمدة وأربعة أساسات، اسحب ورقة واحدة في المرة، وابنِ الألوان من الآس إلى الملك. مع تراجع وتلميح ولعب تلقائي ومؤقّت.', 'انقر الرزمة لسحب ورقة، واسحب البطاقات للبناء باللون المتناوب، وانقر نقرًا مزدوجًا لإرسالها للأساس.'),
 'dark-room': ('غرفة مظلمة', 'مغامرة نصية قصيرة تبدأ بموقد وواحد فقط: أشعل النار، اجمع الحطب، ابنِ قرية، ثم اخرج إلى عالم أكبر وأبرد بكثير. تقدّمك يُحفظ على جهازك.', 'انقر الأزرار التي تظهر: أشعل النار، اجمع الحطب، ثم ابنِ. اللعبة تنفتح على مراحل.'),
 'hextris': ('هيكستريس', 'كتل تسقط من ستة اتجاهات على سداسي تدوّره: طابق ثلاثة من نفس اللون، ولا تدع أي كومة تصل إلى المركز. السرعة ترتفع مع نتيجتك.', 'استخدم السهمين الأيمن والأيسر أو A و D لتدوير السداسي، أو اسحب على الشاشة.'),
 'city-builder': ('بناء مدينة', 'مربّع بناء مدينة بمنظور متساوي القياس: اختر مبنى، ضعه على الشبكة، وشاهد بلدة تظهر مربعًا بعد مربع. لا خسارة ولا وقت.', 'اختر مبنى من اللوحة الجانبية وانقر مربعًا لوضعه، واسحب الخريطة للتنقل.'),
 'space-company': ('شركة الفضاء', 'لعبة خاملة عميقة: استخرج المعدن، ابنِ آلات تستخرج نيابة عنك، ابحث في المستوى التالي، ثم انقل عمليتك إلى كوكب آخر. تُحفظ في متصفحك.', 'ابدأ بالنقر اليدوي على الموارد، ثم اشترِ آلة بأسرع ما يمكن وارفع المخزون.'),
}
block = '\n'.join(
    "    '%s': (\n        '%s',\n        '%s',\n        '%s')," % (s, *AR[s]) for s, *_ in GAMES)
marker = '\n}\n'
idx = ar.rstrip().rfind(marker)
assert idx > 0
ar = ar[:idx] + '\n' + block + ar[idx:]
(P / 'arcade_games' / 'i18n_ar.py').write_text(ar, encoding='utf-8')

# 5. build_all.py
bp = P / 'arcade_games' / 'build_all.py'
s = bp.read_text(encoding='utf-8')
if 'import batch27' not in s:
    s = s.replace('import batch26  # noqa: E402\n', 'import batch26  # noqa: E402\nimport batch27  # noqa: E402\n')
    s = s.replace('batch26.apply(build)\n', 'batch26.apply(build)\nbatch27.apply(build)\n')
    bp.write_text(s, encoding='utf-8')
print('done')
