#!/usr/bin/env python3
"""Batch 18: Emberhold, our own top-down wave action game.

Emberhold is not an import: one canvas, one script, and nothing to download. You
stand in a ring of floor around the last burning reactor while husks, runners,
spitters, brutes and weavers come at it in waves, and every fifth wave puts a
Harrow on the field. The crates rotate the gun, the dash buys a way out, and the
run ends when either you or the Ember stops burning.

Twin-stick on a computer (WASD plus the mouse), two thumbs on a phone (move left,
aim and fire right) with a dash button, and every sound is synthesised in the
page by the shared arcade kit.
"""

from games import EN


def page(**kw):
    g = dict(EN)
    g.update({
        'own_tag': 'New \u00b7 made by MD Nexa',
        'ratio': '16/9',
        'stage_class': '',
        'stage': '    <canvas id="c" aria-label="Emberhold game screen"></canvas>',
        'ov_title': 'The Ember went out', 'ov_note': 'held to wave', 'again': 'Hold again',
        'howto_label': 'How to play',
        'tips_label': 'Tips that actually help',
        'scores_label': 'Top holds',
        'scores_note': 'Die, then post the run to the board.',
        'footer': ('Emberhold is our own code: one canvas, a wave director written by hand and '
                   'sound synthesised in the page. No third-party assets.'),
        'links': [('/play/night-ward/', 'Night Ward'), ('/play/kart-royale/', 'Kart Royale'),
                  ('/play/almost-there/', 'Almost There'), ('/play/cinderwatch/', 'Cinderwatch'),
                  ('/play/loststorm/', 'The Lost Storm'), ('/play/regolith/', 'REGOLITH')],
    })
    g.update(kw)
    return g


GAMES = [

    # --------------------------------------------------------------- EMBERHOLD
    page(
        slug='emberhold', title='Emberhold',
        genre=['Action', 'Twin stick', 'Waves'],
        accent='#ffb347', accent2='#38e8ff',
        kicker='Action \u00b7 twin stick \u00b7 wave after wave',
        meta_title='Emberhold \u2014 a free twin-stick wave action game in the browser | MD Nexa',
        desc=('Emberhold is a free twin-stick action game that runs in the browser: hold the last '
              'burning reactor through waves of husks, runners, spitters and brutes, swap four '
              'weapons from crates, dash out of a corner and take down the Harrow every fifth '
              'wave. WASD and mouse on a computer, two thumbs on a phone, no install, no account.'),
        og_title='Emberhold \u2014 hold the last light, wave after wave',
        og_desc='A twin-stick wave action game around a burning reactor. Four weapons, a dash, and something big every fifth wave.',
        h1='Emberhold',
        tagline='The reactor is the last warm thing left. Everything in the dark has decided it should stop burning.',
        meta=['1 player', 'WASD &amp; mouse or two thumbs', 'Action \u00b7 endless waves'],
        hero=('Emberhold is a twin-stick action game built around one idea: the thing you are '
              'protecting does not move. The Ember sits in the middle of a ring of floor and '
              'burns, and the waves come from every edge of the arena to put it out. You are the '
              'only thing between them. Husks walk straight in and take bites out of it; runners '
              'ignore the Ember entirely and come for you; spitters stop at range and lob slow '
              'orbs at the reactor; brutes soak damage and hit hard; weavers strafe in a sine '
              'wave so a straight line of fire misses them. Every fifth wave adds a Harrow: a '
              'heavy that charges, fires a ring of orbs every few seconds and drops two crates '
              'when it finally goes down. The crates are the whole progression \u2014 pulse, '
              'scatter, rail and arc \u2014 and each one changes how you have to stand, so the '
              'run is a constant re-read of the room rather than one good position held forever.'),
        hud=[('Score', 'score'), ('Wave', 'time'), ('Best', 'best')],
        hint=('WASD or arrows to move, mouse to aim, hold the left button to fire, Space to dash. '
              'On a phone: left thumb moves, right thumb aims and fires, DASH bottom-right.'),
        howto=[
            '<b>Move:</b> W A S D or the arrow keys. On a phone the left half of the board is a thumb stick that appears wherever you press.',
            '<b>Shoot:</b> hold the left mouse button and the gun fires wherever the cursor is. On a phone, press the right half and drag: the gun aims where your thumb points and fires by itself.',
            '<b>Dash:</b> <b>Space</b> (or the DASH button) throws you a short distance with a moment of invulnerability. It has a 1.25 second cooldown, and it is the only way out of a corner.',
            '<b>Crates:</b> every cleared wave and most brutes drop one. Walk over it to swap weapons: <b>PULSE</b> is a fast rifle, <b>SCATTER</b> is six pellets at close range, <b>RAIL</b> punches through a line of enemies, <b>ARC</b> chains lightning to four targets in front of you.',
            '<b>The Ember:</b> the bar at the top is its health, and it heals slowly \u2014 eight points per cleared wave. Anything that reaches the ring starts eating it, and when it hits zero the run is over.',
            '<b>Scoring:</b> every kill scores, every cleared wave banks a bonus, and the end of the run adds six points for each per cent of Ember you kept alive plus sixty per wave reached.',
        ],
        tips=[
            'Stand between the Ember and the spawn you are not shooting. The waves come from every side, so the useful position is the one that covers two lanes at once.',
            'Runners ignore the reactor and come straight for you. When they are on the field, keep moving: standing still is what lets them close.',
            'Spitters stop at range and throw at the Ember, not at you. They are the cheapest thing on the field to kill and the most expensive to ignore.',
            'A dash has invulnerability on it, so it is a defensive button as much as a movement one. Dashing through a ring of orbs is free.',
            'SCATTER wants you inside the wave, RAIL wants you at the end of a corridor of enemies, ARC wants a cluster. Swap on the crate, then change where you stand to match.',
            'Save a crate for the Harrow wave if you can: a fresh weapon and a full dash are worth more there than anywhere else.',
        ],
        faq=[
            ('Is Emberhold free?', 'Yes \u2014 free, no account, no install, and it runs in the browser on a phone or a computer. There is nothing to download: the arena, the enemies and every sound are generated in the page.'),
            ('How long is a run?', 'A good run is five to fifteen minutes: waves get heavier every time, and there is no last wave \u2014 the score is how far you held.'),
            ('Does it work on a phone?', 'Yes. The left half of the board is a movement stick, the right half aims and fires, and the DASH button sits bottom-right. Landscape is the better way to hold it.'),
            ('What happens every fifth wave?', 'A Harrow arrives: a heavy that charges the Ember, fires a ring of orbs every few seconds and drops two crates when it dies. Clearing it ends the wave like any other.'),
            ('Can I pause it?', 'The game pauses itself when the tab is hidden. The \u21ba button in the top bar restarts a run immediately.'),
            ('Which weapon is best?', 'There is no best one: PULSE is the safest, SCATTER clears a swarm that is already on top of you, RAIL kills a line of husks before they arrive and ARC punishes anything that clusters. The crates decide, so the skill is standing where the weapon you were given works.'),
        ],
        scores_note=('Kills, wave bonuses and the Ember you kept alive all count. Post the run from the play screen; the best score also stays on your device.'),
        links=[('/play/night-ward/', 'Night Ward'), ('/play/kart-royale/', 'Kart Royale'),
               ('/play/almost-there/', 'Almost There'), ('/play/cinderwatch/', 'Cinderwatch'),
               ('/play/loststorm/', 'The Lost Storm'), ('/play/regolith/', 'REGOLITH')],
    ),

]


def apply(build):
    """Append the batch after the other game files have filled build.GAMES."""
    have = {g['slug'] for g in build.GAMES}
    for game in GAMES:
        if game['slug'] in have:
            for g in build.GAMES:
                if g['slug'] == game['slug']:
                    g.update(game)
                    break
        else:
            build.GAMES.append(dict(game))
