#!/usr/bin/env python3
"""Batch 30: bigger games, the kind people look for by name.

Served from play/<slug>/game/ with licence and upstream note, like every other
third-party game on the site.
"""

from games import EN

SOURCES = {
    'micropolis': ('https://github.com/graememcc/micropolisJS',
                   'Graeme McCutcheon, from Micropolis', 'GPL-3.0'),
}


def page(**kw):
    slug = kw['slug']
    repo, author, lic = SOURCES[slug]
    g = dict(EN)
    g.update({
        'own_tag': 'Open source \u00b7 %s \u00b7 hosted here' % lic,
        'ratio': kw.get('ratio', '4/3'),
        'stage_class': ' bx',
        'stage': ('    <style>' + CSS + (TALL if kw.get('tall') else '') + '</style>\n'
                  '    <iframe class="bx-frame" src="/play/%s/game/index.html" '
                  'title="%s" allow="fullscreen; autoplay" loading="eager"></iframe>'
                  % (slug, kw['title'])),
        'ov_title': 'Session over', 'ov_note': 'minutes',
        'again': 'Play again',
        'howto_label': 'How to play',
        'tips_label': 'Tips that actually help',
        'faq_label': EN['faq_label'],
        'footer': ('%s is %s\u2019s open-source game, %s licensed, served from this site. '
                   'Its licence text and the upstream repository are in play/%s/game/.'
                   % (kw['title'], author, lic, slug)),
        'scores_label': 'Time on the board',
        'scores_note': ('Minutes played on this visit. %s keeps its own budget and year inside '
                        'the game, so this board counts time and says so.' % kw['title']),
        'hud': [], 'hint': '',
        'links': [],
    })
    g.update(kw)
    return g


CSS = ('.bx-frame{display:block;width:100%;height:100%;border:0;background:#05060c}'
       '.bx .stage,.bx .frame{height:min(80vh,760px)}'
       '.pstage.bx{max-width:calc(100vw - 24px);margin-inline:auto}')

TALL = ('.pstage.bx{aspect-ratio:auto;height:min(88dvh,860px);max-height:none}'
        '.pstage.bx .bx-frame{height:100%}'
        '.pshell:fullscreen .pstage.bx{width:100vw;height:100dvh;max-width:none;'
        'max-height:none;aspect-ratio:auto;border-radius:0}')


GAMES = [

    # ----------------------------------------------------------------- MICROPOLIS
    page(
        slug='micropolis', title='MicropolisJS', tall=True, ratio='4/3',
        genre=['Strategy', 'Tycoon'], accent='#5fd0a8', accent2='#2b5876',
        kicker='City simulator \u00b7 SimCity, in the browser \u00b7 mouse',
        meta_title='MicropolisJS \u2014 SimCity in the browser, free | MD Nexa',
        desc=('MicropolisJS is the 1989 SimCity rebuilt in JavaScript: zone land, lay roads, '
              'set the tax rate and keep the budget alive while the city grows or catches fire. '
              'Free in the browser, no install, no account.'),
        og_title='MicropolisJS \u2014 the original city simulator, in a tab',
        og_desc='Zone, wire, tax and watch. A whole SimCity with a working simulation under it.',
        h1='MicropolisJS',
        tagline='The 1989 city simulator, rebuilt in JavaScript: zone land, lay roads, and find out what a tax rate does to a town.',
        meta=['1 player', 'Mouse + keyboard', 'Open-ended city sim'],
        hero=('This is the real thing, not a tribute: Micropolis is the open-source release of the '
              'original SimCity, and Graeme McCutcheon ported the simulation itself to JavaScript. '
              'Fire spreads, traffic builds up, pollution follows industry, and the budget only '
              'balances if the city is actually working.\n\n'
              'It is the deepest game on the arcade and one of the few with no ending at all. You '
              'start with an empty square of land and a loan, and the game keeps running for as long '
              'as you can pay for it.'),
        hint='Pick a tool from the toolbar and draw on the map. Roads first, then zones, then a power plant and wires. Watch the budget line at the top.',
        howto=[
            '<b>Start with power and roads.</b> Nothing grows without power. Place a coal plant, run wires to the area, then draw roads where you want the town.',
            '<b>Zone in small blocks.</b> Residential, commercial and industrial zones need road access and power. Three or four tiles at a time is easier to fix than a wide grid.',
            '<b>Watch the demand bars.</b> The three meters under the toolbar show what the city wants. If R is full and C is empty, zoning more industry will not help.',
            '<b>Read the budget every year.</b> Taxes pay for roads, police, fire and power. A city that grows faster than its income goes bankrupt, and the game does not stop for you.',
        ],
        tips=[
            'Keep the first city small. Ten thousand people with a balanced budget teach more than a hundred thousand with a deficit.',
            'Put industry downwind and away from homes. Pollution pushes land values down and the tax base with it.',
            'Build a fire station before the first fire, not after. The early game is where fires are cheapest to prevent.',
            'Use the speed controls. Pausing to plan is part of the game, and the simulation is patient.',
        ],
        faq=[
            ('Is this SimCity?', 'It is Micropolis, the open-source release of the original SimCity code, ported to JavaScript by Graeme McCutcheon. The simulation, the tile set and the budget model are the 1989 game.'),
            ('Is there a goal?', 'No. It is an open-ended simulator: build a city, keep it solvent, and see what breaks. The disaster menu is there if you want a harder test.'),
            ('Does it work on a phone?', 'Partly. The interface is built for a desktop screen; it loads and scrolls, but the toolbars are small on a phone. Play it on a computer.'),
            ('Who made it?', 'Graeme McCutcheon wrote the JavaScript port and released it under the GPL-3.0 with additional terms. We built it from his repository with its own build script and serve the result unchanged; the licences are in the game folder.'),
        ],
        links=[('/play/littlecity/', 'Little City'), ('/play/city-builder/', 'City Builder'),
               ('/play/tower-defense/', 'Tower Defense'), ('/play/tycoon-games/', 'Tycoon games'),
               ('/play/space-company/', 'Space Company'), ('/play/antimatter-dimensions/', 'Antimatter Dimensions')],
    ),
]


def apply(build):
    build.GAMES.extend(GAMES)
