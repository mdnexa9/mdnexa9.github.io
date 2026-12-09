#!/usr/bin/env python3
"""Batch 32: bigger games, the kind people look for by name.

Served from play/<slug>/game/ with licence and upstream note, like every other
third-party game on the site.
"""

from games import EN

SOURCES = {
    'shapez': ('https://github.com/tobspr-games/shapez.io',
               'tobspr Games and contributors', 'GPL-3.0'),
}


def page(**kw):
    slug = kw['slug']
    repo, author, lic = SOURCES[slug]
    g = dict(EN)
    g.update({
        'own_tag': 'Open source \u00b7 %s \u00b7 hosted here' % lic,
        'ratio': kw.get('ratio', '16/9'),
        'stage_class': ' bx',
        'stage': ('    <style>' + CSS + (TALL if kw.get('tall') else '') + '</style>\n'
                  '    <iframe class="bx-frame" src="/play/%s/game/index.html" '
                  'title="%s" allow="fullscreen; autoplay; clipboard-write" loading="eager"></iframe>'
                  % (slug, kw['title'])),
        'ov_title': 'Session over', 'ov_note': 'minutes',
        'again': 'Play again',
        'howto_label': 'How to play',
        'tips_label': 'Tips that actually help',
        'faq_label': EN['faq_label'],
        'footer': ('%s is %s\u2019s open-source game, %s licensed, served from this site. '
                   'Its licence text and the upstream source are in play/%s/game/.'
                   % (kw['title'], author, lic, slug)),
        'scores_label': 'Your factory',
        'scores_note': ('%s keeps the save, the level and the blueprint inside the game and in '
                        'this browser, so this page does not add a second scoreboard. Your factory '
                        'is still there when you come back on the same device.' % kw['title']),
        'hud': [], 'hint': '',
        'links': [],
    })
    g.update(kw)
    return g


CSS = ('.bx-frame{display:block;width:100%;height:100%;border:0;background:#05060c}'
       '.bx .stage,.bx .frame{height:min(80vh,760px)}'
       '.pstage.bx{max-width:calc(100vw - 24px);margin-inline:auto}')

# shapez lays its menus out for a wide window, so the stage is wide and short
# instead of square: at 1440x900 it gets about 1410x610 and nothing is cropped.
TALL = ('.pshell{--sw:min(calc(100vw - 24px),calc((100dvh - var(--chrome)) * 2.2222))}'
        '.pstage.bx{aspect-ratio:auto;height:min(68dvh,660px);max-height:none}'
        '.pstage.bx .bx-frame{height:100%}'
        '.pshell:fullscreen .pstage.bx{width:100vw;height:100dvh;max-width:none;'
        'max-height:none;aspect-ratio:auto;border-radius:0}')


GAMES = [

    # ------------------------------------------------------------------ SHAPEZ
    page(
        slug='shapez', title='shapez', tall=True, ratio='16/9',
        genre=['Strategy', 'Puzzle'], accent='#4ecdc4', accent2='#2b4a5e',
        kicker='Factory building \u00b7 open world \u00b7 mouse + keyboard',
        meta_title='shapez \u2014 free factory building game in the browser | MD Nexa',
        desc=('shapez is the open-source factory game: extract shapes, cut them, rotate them, '
              'paint them and merge them on belts until the delivery hub gets what it asks for. '
              'Free in the browser, no install, no account.'),
        og_title='shapez \u2014 build a factory that makes shapes',
        og_desc='Belts, cutters, painters and a hub that wants more. The full open-source factory game.',
        h1='shapez',
        tagline='A factory game about shapes: extract them, cut them, paint them and merge them until the hub is happy.',
        meta=['1 player', 'Mouse + keyboard', 'Open-ended factory'],
        hero=('You start on an empty grid with one extractor and one shape. The hub asks for a '
              'circle, then for a cut circle, then for a painted one, and each order needs a '
              'longer line of machines. Belts carry the parts, cutters and rotators reshape them, '
              'painters colour them, and mergers stack them.\\n\\n'
              'This is the full open-source game by tobspr Games, built from their repository and '
              'served from this site. There is no timer and no way to lose: the only limit is how '
              'well your belts are planned.'),
        hint='Press PLAY, then place an extractor on a shape and a belt to the hub. The tutorial box on the left shows the next step.',
        howto=[
            '<b>Place the extractor first.</b> Open the building bar at the bottom, pick the extractor and drop it on a shape patch. It only works on a shape it can reach.',
            '<b>Connect with belts.</b> Drag belts from the extractor to the hub. A belt that stops short moves nothing, so follow the arrows.',
            '<b>Read the order.</b> The hub shows the shape it wants and how many. Cut, rotate, paint and merge until your line makes exactly that shape.',
            '<b>Build small, then copy.</b> Make one working line, then copy it with the blueprint tool instead of rebuilding it by hand.',
        ],
        tips=[
            'Rotate a building with R before you place it, and use Q to copy the building under the cursor.',
            'Hold the mouse and drag to lay a whole belt at once; single clicks make slow lines.',
            'Space pauses the view and lets you plan. Camera zoom is the mouse wheel.',
            'The tutorial box in the corner tells you the next step. It is worth reading for the first ten minutes.',
        ],
        faq=[
            ('Is this the full game?', 'Yes for the open-source version. This build has the levels, the buildings, the wires and the blueprint system; the Steam-only demo content and the paid extras are not part of the open-source build.'),
            ('Do I need an account?', 'No. The game saves in this browser. Signing in is only used on the official site for cloud saves, and it is not needed here.'),
            ('Does it work on a phone?', 'Not well. The interface needs a mouse and a keyboard, and the game asks for the screen in landscape. Play it on a computer.'),
            ('Who made it?', 'tobspr Games wrote shapez and released the source under the GPL-3.0. We build it from their repository with its own build script and serve the result from this site; the licence and the source tree are in the game folder.'),
        ],
        links=[('/play/micropolis/', 'MicropolisJS'), ('/play/foundry/', 'Foundry'),
               ('/play/puzzle-games/', 'Puzzle games'), ('/play/strategy-games/', 'Strategy games'),
               ('/play/tycoon-games/', 'Tycoon games'), ('/play/space-company/', 'Space Company')],
    ),
]


def apply(build):
    build.GAMES.extend(GAMES)
