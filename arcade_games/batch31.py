#!/usr/bin/env python3
"""Batch 31: bigger games, the kind people look for by name.

Served from play/<slug>/game/ with licence and upstream note, like every other
third-party game on the site.
"""

from games import EN

SOURCES = {
    'slay-the-web': ('https://github.com/oskarrough/slaytheweb',
                     'Oskar Rough and contributors', 'AGPL-3.0'),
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
        'scores_label': 'Your runs',
        'scores_note': ('%s keeps the run, the deck and the map inside the game, so this page '
                        'does not add a second scoreboard. Your progress stays in this browser.'
                        % kw['title']),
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

    # --------------------------------------------------------------- SLAY THE WEB
    page(
        slug='slay-the-web', title='Slay the Web', tall=True, ratio='1/1',
        genre=['Card', 'Roguelike'], accent='#f2c14e', accent2='#1d3b2f',
        kicker='Deck-building roguelike \u00b7 dungeon map \u00b7 mouse',
        meta_title='Slay the Web \u2014 free deck-building roguelike in the browser | MD Nexa',
        desc=('Slay the Web is a free deck-building roguelike in the browser: pick a path on the '
              'dungeon map, fight monsters with cards, take a new card after each win and try to '
              'reach the boss. No install, no account.'),
        og_title='Slay the Web \u2014 a deck-building roguelike in a tab',
        og_desc='Dungeon map, card fights, a deck that grows run by run. Free in the browser.',
        h1='Slay the Web',
        tagline='A deck-building roguelike in a browser tab: climb the map, fight with cards, and rebuild the deck each run.',
        meta=['1 player', 'Mouse or touch', 'Runs of 20\u201340 minutes'],
        hero=('You start with a small deck and a map with one open door. Each fight is a card '
              'battle: energy is limited, the enemy shows what it will do next, and a block that '
              'arrives one turn late is worth nothing. Win, and you pick one of three cards to '
              'keep.\\n\\n'
              'The map is the second game. Fights pay, camps heal, and the boss at the end of the '
              'path needs a deck with a plan in it. It is open source, it runs from this site, and '
              'a run is short enough to finish in one sitting.'),
        hint='Click Play, then open the map and choose a door. In a fight, drag a card onto a target or click it, then end the turn.',
        howto=[
            '<b>Read the enemy first.</b> The monster shows its next move above its head. Block when it attacks, attack when it charges, and do not spend energy on a fight you have already won.',
            '<b>Three energy, five cards.</b> Every turn you draw a fresh hand and get three energy. Cards that cost 0 or 1 keep the turn moving; a hand full of expensive cards wastes a turn.',
            '<b>Take cards that work together.</b> A deck of eighteen good cards beats a deck of thirty mixed ones. Skip the reward if nothing fits: a smaller deck draws its best card more often.',
            '<b>Rest before the boss.</b> Camps heal and camps upgrade. Arriving at the boss with half your health is how most runs end.',
        ],
        tips=[
            'Open the map with the Map button at the top right, and use Escape to look at the fight behind it.',
            'Block first, then attack. Damage you prevent costs nothing later.',
            'Remove a weak starting card at the first chance you get. The deck gets better by getting smaller.',
            'Save game is in the menu. A run you cannot finish now keeps its place in this browser.',
        ],
        faq=[
            ('Is this Slay the Spire?', 'No. Slay the Web is its own open-source game by Oskar Rough, built for the browser with its own cards, monsters and map. The genre is the same: a deck-building roguelike.'),
            ('How long is a run?', 'Between twenty minutes and an hour, depending on the path you take and how often you stop to look at the deck.'),
            ('Does it work on a phone?', 'Yes. The cards are draggable with a finger and the layout is built for small screens, though a mouse is easier for reading card text.'),
            ('Who made it?', 'Oskar Rough and contributors wrote it and released it under the AGPL-3.0. We build it from their repository and serve the result from this site; the licence and the source note are in the game folder.'),
        ],
        links=[('/play/card-games/', 'Card games'), ('/play/rpg-games/', 'RPG games'),
               ('/play/tower-defence-games/', 'Tower defence'), ('/play/dark-room/', 'A Dark Room'),
               ('/play/foundry/', 'Foundry'), ('/play/emberhold/', 'Emberhold')],
    ),
]


def apply(build):
    build.GAMES.extend(GAMES)
