#!/usr/bin/env python3
"""Batch 19: Node Nine, our own neon tower defence game.

Node Nine is not an import: one canvas, one script, and nothing to download. A
serpentine circuit trace runs across the board from the edge to the last node,
and every free cell beside it is somewhere to build. Four sentries, three
levels each, waves that get denser instead of longer, and after wave twenty the
rounds keep coming.

Mouse and keyboard on a computer, taps on a phone, and every sound is
synthesised in the page by the shared arcade kit.
"""

from games import EN


def page(**kw):
    g = dict(EN)
    g.update({
        'own_tag': 'New \u00b7 made by MD Nexa',
        'stage_class': '',
        'stage': '    <canvas id="c" aria-label="Node Nine game board"></canvas>',
        'ov_title': 'The node went dark', 'ov_note': 'waves held', 'again': 'Boot it again',
        'howto_label': 'How to play',
        'tips_label': 'Tips that actually help',
        'scores_label': 'Top defences',
        'scores_note': 'Kills, waves held and the integrity you kept all count. Post the run from the play screen.',
        'footer': ('Node Nine is our own code: one canvas, a board drawn per frame and '
                   'sound synthesised in the page. No third-party assets.'),
        'links': [('/play/emberhold/', 'Emberhold'), ('/play/night-ward/', 'Night Ward'),
                  ('/play/kart-royale/', 'Kart Royale'), ('/play/almost-there/', 'Almost There'),
                  ('/play/cinderwatch/', 'Cinderwatch'), ('/play/hole-city/', 'Hole City')],
    })
    g.update(kw)
    return g


GAMES = [

    # ---------------------------------------------------------------- NODE NINE
    page(
        slug='node-nine', title='Node Nine',
        genre=['Strategy', 'Tower defense', 'Endless waves'],
        accent='#7ef0c0', accent2='#38e8ff',
        kicker='Strategy \u00b7 tower defence \u00b7 nine waves and then some',
        meta_title='Node Nine \u2014 a free tower defence game in the browser | MD Nexa',
        desc=('Node Nine is a free tower defence game that runs in the browser: a circuit '
              'trace runs across the board to the last node, four sentries with three levels '
              'each hold the line, and the waves get denser instead of longer. Mouse on a '
              'computer, taps on a phone, no install, no account, nothing to download.'),
        og_title='Node Nine \u2014 build the line, hold the last node',
        og_desc='A neon tower defence on a circuit board: four sentries, three levels each, and a swarm that does not stop.',
        h1='Node Nine',
        tagline='The last node is still answering. Everything crawling down the trace wants it to stop.',
        meta=['1 player', 'Mouse &amp; touch', 'Strategy \u00b7 20 waves + endless'],
        hero=('Node Nine is a tower defence game built for a phone screen and a laptop alike: '
              'a single trace runs across a circuit board, a serpentine line that walks in '
              'from the edge, turns four times and ends at the last surviving node. You do not '
              'move anything you built, and you do not steer the swarm \u2014 you decide which '
              'cells beside the trace are worth spending on, and then you decide it again '
              'every wave. Four sentries cover the four ways a defence can fail: PULSE is a '
              'fast single-target rifle for the front of the line, ARC chains lightning '
              'through three bodies at once, FROST pulses a ring that slows everything inside '
              'it, and RAIL fires a long beam that pierces a whole column of the queue. Every '
              'sentry upgrades twice, so the real question is not which one to buy, but where '
              'the same money does more work: a corner, a straight, or the last bend before '
              'the node. The waves carry crawlers, fast bits, armoured bulks and splitters '
              'that break into two when they die; every tenth wave sends a boss that walks '
              'slowly and costs five integrity if it reaches the core. Twenty waves is the '
              'designed run, and then the trace fills again with everything the board has '
              'left to throw at you.'),
        hud=[('Score', 'score'), ('Wave', 'time'), ('Best', 'best')],
        hint=('Tap a sentry card, then a free cell beside the trace. Tap a built sentry to '
              'upgrade or sell it. On a computer: 1-4 to pick, U to upgrade, X to sell, '
              'Space to send the next wave early.'),
        howto=[
            '<b>Build:</b> tap one of the four cards at the bottom (or press <b>1</b>-<b>4</b>) and then tap a free cell beside the bright trace. Cells the trace runs through cannot be built on.',
            '<b>Send a wave:</b> the bar above the cards sends the next wave early and pays you four credits for every second left on the timer. If you do nothing, the wave starts on its own.',
            '<b>Upgrade:</b> tap a sentry you have built to open its panel. <b>UPGRADE</b> raises its damage, fire rate and range, twice; <b>SELL</b> returns sixty per cent of everything you put into it.',
            '<b>PULSE</b> is the cheap rifle: fast, single target, best at the front of the trace. <b>ARC</b> chains to three enemies. <b>FROST</b> slows everything in its ring. <b>RAIL</b> has the longest range and pierces up to three bodies in a line.',
            '<b>Integrity:</b> the bar top-left is the node. Every process that reaches it takes one point, a boss takes five, and at zero the run is over.',
            '<b>Scoring:</b> every kill scores six times its bounty, every cleared wave banks sixty per wave, and the run ends with a bonus for the waves held and the integrity you kept.',
        ],
        tips=[
            'Put the first sentry at a corner. Every trace corner doubles the time the swarm spends inside one range circle, so a corner is worth two straights.',
            'RAIL wants the long straight: its beam crosses the queue and hits three bodies. FROST wants the tightest cluster, which is the bend before the node.',
            'A bulks armour eats flat damage, so many cheap shots are worse than one heavy one. Keep a RAIL or an upgraded PULSE for the armoured waves.',
            'Splitters become two bits when they die. Killing them early means the bits walk the whole trace; killing them late means they die at the door.',
            'Selling is a real move, not a failure: a sentry in the wrong cell late in a run is worth more as sixty per cent back and a better one two cells closer to the end.',
            'Send waves early when you are ahead. Four credits a second is a whole sentry over a run, and the timer is the only income you can actually choose.',
        ],
        faq=[
            ('Is Node Nine free?', 'Yes \u2014 free, no account, no install, and it runs in the browser on a phone or a computer. There is nothing to download: the board, the trace, the sentries and every sound are generated in the page.'),
            ('Does it work on a phone?', 'Yes. Tap a sentry card and then a cell; tap a built sentry to open upgrade and sell. The board is built for a phone held upright, and nothing on it needs a keyboard.'),
            ('How long is a run?', 'The designed run is twenty waves, about ten to eighteen minutes. After wave twenty the rounds keep coming with the same rules, so a good defence can go on much longer.'),
            ('Can I lose a tower?', 'No \u2014 sentries are never destroyed. The swarm only costs you integrity if it reaches the node, so a bad placement costs time and credits, not the tower.'),
            ('What happens at wave ten?', 'A boss walks the trace: slow, heavily armoured, and worth five integrity if it gets through. Every tenth wave after that sends at least one, and later ones send two.'),
            ('Is the score saved?', 'The best score stays on your device, and you can post a finished run to the board from the play screen.'),
        ],
        scores_note=('Kills, cleared waves and the integrity you kept all count. Post the run from the play screen; the best score also stays on your device.'),
        links=[('/play/emberhold/', 'Emberhold'), ('/play/night-ward/', 'Night Ward'),
               ('/play/kart-royale/', 'Kart Royale'), ('/play/almost-there/', 'Almost There'),
               ('/play/cinderwatch/', 'Cinderwatch'), ('/play/hole-city/', 'Hole City')],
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
