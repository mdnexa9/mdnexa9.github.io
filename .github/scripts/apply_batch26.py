#!/usr/bin/env python3
"""Wire the ten open-source games of batch 26 into the arcade.

Run from the repository root after the bundle has been unpacked:

    python3 .github/scripts/apply_batch26.py

It is idempotent: the import in build_all.py, the ten rows in play/games.json
and the ten Arabic entries in arcade_games/i18n_ar.py are only added when they
are missing, so a re-run cannot duplicate anything.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
GAMES = [
    ('pacman', 'Pac-Man', 'action', 'Haole Zheng (mumuy)', 'https://github.com/mumuy/pacman', 4.8,
     'The 1980 arcade classic in HTML5: the original maze, four ghosts with their own hunting '
     'rules, power pellets, fruit and levels that never stop.'),
    ('invaders', 'Invaders', 'shooter', 'Susam Pal', 'https://github.com/susam/invaders', 4.5,
     'A single-file space shooter: waves of aliens that speed up as you thin them out, an '
     'eroding shield and a high score kept on your device.'),
    ('star-battle', 'Star Battle', 'shooter', '4Ark', 'https://github.com/gd4Ark/star-battle', 4.4,
     'A side-scrolling shooter where fuel is the clock: catch the canisters enemies drop, dodge '
     'planets and never hit a friendly ship.'),
    ('wordpluck', 'Word Pluck', 'trivia', 'Kailash Nadh', 'https://github.com/knadh/wordpluck', 4.3,
     'A typing game that measures the real thing: words fall, you type them, and words per '
     'minute and accuracy are counted from your keystrokes.'),
    ('brickfall', 'Brickfall', 'puzzle', 'Jake Gordon',
     'https://github.com/jakesgordon/javascript-tetris', 4.6,
     'The falling-block puzzle done properly: seven shapes, hard drop, preview, and a speed '
     'curve that climbs with every level cleared.'),
    ('mahjong-solitaire', 'Mahjong Solitaire', 'cards', 'ScriptRaccoon',
     'https://github.com/ScriptRaccoon/mahjong-solitaire', 4.7,
     'Classic mahjong solitaire with the 144-tile turtle, hints, undo, shuffles and several '
     'layouts, drawn sharp on any screen.'),
    ('kaboom', 'Kaboom', 'puzzle', 'Pawe\u0142 Marczewski', 'https://github.com/pwmarcz/kaboom', 4.6,
     'Minesweeper whose boards are proved solvable by a SAT solver, so every loss is a mistake '
     'rather than a 50/50 guess.'),
    ('draughts', 'Draughts', 'cards', 'Gabriel Reitz Giannattasio',
     'https://github.com/gartz/draughtsjs', 4.2,
     'Draughts for two players on one screen: forced capture, flying kings, three board sizes '
     'and house rules you can switch.'),
    ('sokoban', 'Sokoban', 'puzzle', 'shunyue1320', 'https://github.com/shunyue1320/sokoban', 4.4,
     'One hundred levels of the original box-pushing puzzle: push every crate onto a target, '
     'and remember you can never pull one back.'),
    ('bubble-shooter', 'Bubble Shooter', 'match3', 'Rembound',
     'https://github.com/rembound/Bubble-Shooter-HTML5', 4.5,
     'Aim, bank off the walls and match three or more bubbles before the board reaches your '
     'launcher. Touch and mouse.'),
]

AR = {
    'pacman': ('باك-مان',
               'الباك-مان الأصلي بمنظور HTML5: المتاهة نفسها، وأربعة أشباح لكل واحد منها طريقة مطاردة '
               'مختلفة، وحبوب طاقة تقلب الطاولة عليهم لثوانٍ. مستويات لا تنتهي وفواكه إضافية، وتعمل على الهاتف.',
               'الأسهم أو WASD للحركة، وSpace للإيقاف المؤقت؛ على الهاتف اسحب بإصبعك.'),
    'invaders': ('إنفيدرز',
                 'مطلق نار فضائي في ملف واحد: صفوف من الفضائيين تنزل صفًا عند الحافة وتسرع كلما قلّ '
                 'عددها، ودرع يتآكل أمامك. أفضل نتيجة تُحفظ على جهازك وحده.',
                 'السهمان الأيمن والأيسر للحركة، وSpace للإطلاق؛ على الهاتف تظهر أزرار على الشاشة.'),
    'star-battle': ('ستار باتل',
                    'مطلق نار جانبي والوقود فيه هو الساعة: كل ثانية تستهلك نقطة، وكل عدو تسقطه يترك '
                    'عبوة وقود تلتقطها. احترس من السفن الصديقة، فضربها يخصم من نقاطك.',
                    'W A S D للطيران وSpace للإطلاق، وP للإيقاف المؤقت، وM لكتم الصوت.'),
    'wordpluck': ('وورد بلَك',
                  'لعبة كتابة تقيس السرعة الحقيقية: كلمات تنزل من أعلى الشاشة وتكتبها قبل أن تصل، مع '
                  'عدّاد للكلمات في الدقيقة ودقة محسوبة من ضغطاتك. تمرين سريع في دقيقتين.',
                  'اكتب الكلمة ثم اضغط Space أو Enter لتأكيدها، الدقة أهم من السرعة.'),
    'brickfall': ('بريكفول',
                  'لغز القطع المتساقطة بقواعده الكلاسيكية: أدر كل شكل وأنزله، وأكمل الصفوف لتختفي، '
                  'والسرعة ترتفع مع كل مستوى. سبع قطع ومعاينة للقطعة التالية.',
                  'الأسهم للتحرك والتدوير، والسهم النازل للإنزال اللين، وSpace للإنزال السريع.'),
    'mahjong-solitaire': ('ماهجونغ سوليتير',
                          'لعبة مطابقة البلاطات الكلاسيكية: أزل زوجين متطابقين من البلاطات الحرة حتى '
                          'تفرغ السلحفاة، مع تلميح وتراجع وخلط وإعادة. خرائط متعددة وتعمل باللمس.',
                          'انقر بلاطتين متطابقتين حرّتين لإزالتهما؛ البلاطة حرة إذا لم يكن فوقها شيء '
                          'وأحد جانبيها مفتوح.'),
    'kaboom': ('كابوم',
               'كانسة الألغام لكن كل لوح مضمون الحل: تُولَّد الألواح بمحلّل منطقي فلا توجد تخمينات '
               'خمسين-خمسين. أربع درجات صعوبة ولوح يومي للجميع.',
               'انقر لفتح بلاطة، وانقر بالزر الأيمن أو اضغط مطولًا لوضع علم؛ الرقم يعدّ الألغام حول البلاطة.'),
    'draughts': ('الضامة',
                 'لعبة الضامة لشخصين على شاشة واحدة: لوح 8×8 افتراضيًا و6×6 و10×10، بأكل إجباري '
                 'وملوك طائرة وأكل للخلف. القواعد تُعدَّل من لوحة الخيارات.',
                 'انقر القطعة ثم المربع المضاء للتحرك، والأكل إجباري افتراضيًا.'),
    'sokoban': ('سوكوبان',
                'حجر الأساس في ألغاز دفع الصناديق: مئة مستوى وقاعدة واحدة لا تتغير، تدفع الصندوق ولا '
                'تسحبه أبدًا. صندوق في زاوية خاطئة يعني إعادة المستوى.',
                'الأسهم أو WASD للحركة، وأزرار السابق والتالي والإعادة أسفل اللوحة.'),
    'bubble-shooter': ('بابل شوتر',
                       'لعبة مطابقة الفقاعات: صوّب وأطلق واجمع ثلاث فقاعات أو أكثر من اللون نفسه قبل '
                       'أن ينزل الجدار إلى الأسفل. تعمل باللمس والفأرة.',
                       'حرّك المؤشر أو إصبعك للتصويب، وانقر أو المس للإطلاق؛ الجدار ينزل كل بضع طلقات.'),
}


def wire_build_all():
    p = ROOT / 'arcade_games' / 'build_all.py'
    t = p.read_text(encoding='utf-8')
    if 'import batch26' not in t:
        t = t.replace('import batch25  # noqa: E402',
                      'import batch25  # noqa: E402\nimport batch26  # noqa: E402')
    if 'batch26.apply(build)' not in t:
        t = t.replace('batch25.apply(build)', 'batch25.apply(build)\nbatch26.apply(build)')
    p.write_text(t, encoding='utf-8')
    print('build_all.py: wired')


def wire_catalog():
    p = ROOT / 'play' / 'games.json'
    rows = json.loads(p.read_text(encoding='utf-8'))
    have = {g['slug'] for g in rows}
    added = 0
    for slug, title, cat, author, repo, score, blurb in GAMES:
        if slug in have:
            continue
        rows.append({
            'title': title, 'slug': slug, 'url': '/play/%s/' % slug,
            'license': 'MIT', 'license_full': 'MIT \u2014 ' + repo.split('github.com/')[1],
            'repo': repo, 'author': author, 'category': cat, 'score': score,
            'blurb': blurb, 'own': True,
        })
        added += 1
    p.write_text(json.dumps(rows, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print('play/games.json: +%d rows (now %d)' % (added, len(rows)))


def wire_arabic():
    p = ROOT / 'arcade_games' / 'i18n_ar.py'
    t = p.read_text(encoding='utf-8')
    add = 'GAMES = {\n'
    block = ''
    for slug, (name, desc, controls) in AR.items():
        if "'%s': (" % slug in t:
            continue
        block += "    '%s': (\n        '%s',\n        '%s',\n        '%s'),\n" % (
            slug, name, desc, controls)
    if block:
        t = t.replace(add, add + block, 1)
        p.write_text(t, encoding='utf-8')
    print('i18n_ar.py: +%d entries' % block.count("': ("))


if __name__ == '__main__':
    wire_build_all()
    wire_catalog()
    wire_arabic()
