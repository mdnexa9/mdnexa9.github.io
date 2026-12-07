#!/usr/bin/env python3
"""Batch 17: Night Ward, our own first-person horror game.

Night Ward is not an import. It is one canvas and one script we wrote here: a
raycast first-person walk through an abandoned hospital ward at three in the
morning, generated fresh every run. Four fuses are hidden in the maze, the lift
needs all four, and the Matron walks the same corridors - she hears you sprint,
she sees you in the light, and she hunts until you break her line of sight.

No textures, no models, no audio files: the walls are shaded per ray, the grain
and the vignette are drawn every frame, and every sound (footsteps, heartbeat,
whisper, the lift) is synthesised through the shared arcade kit. Keyboard and
mouse on a computer, a thumb stick and two buttons on a phone.
"""

from games import EN


def page(**kw):
    g = dict(EN)
    g.update({
        'own_tag': 'New \u00b7 made by MD Nexa',
        'ratio': '16/9',
        'stage_class': '',
        'stage': '    <canvas id="c" aria-label="Night Ward game screen"></canvas>',
        'ov_title': 'She found you', 'ov_note': 'fuses found', 'again': 'Go back in',
        'howto_label': 'How to play',
        'tips_label': 'Tips that actually help',
        'scores_label': 'Top runs',
        'scores_note': 'Escape or die, then post the run to the board.',
        'footer': ('Night Ward is our own code: one canvas, a raycast ward generated '
                   'per run and sound synthesised in the page. No third-party assets.'),
        'links': [('/play/almost-there/', 'Almost There'), ('/play/cinderwatch/', 'Cinderwatch'),
                  ('/play/loststorm/', 'The Lost Storm'), ('/play/regolith/', 'REGOLITH'),
                  ('/play/hole-city/', 'Hole City'), ('/play/kart-royale/', 'Kart Royale')],
    })
    g.update(kw)
    return g


GAMES = [

    # -------------------------------------------------------------- NIGHT WARD
    page(
        slug='night-ward', title='Night Ward',
        genre=['Horror', 'Survival', 'First person'],
        accent='#ff4d6d', accent2='#6b7bff',
        kicker='Horror \u00b7 first person \u00b7 generated every run',
        meta_title='Night Ward \u2014 a free first-person horror game in the browser | MD Nexa',
        desc=('Night Ward is a free first-person horror game that runs in the browser: a dark '
              'hospital ward generated fresh every run, four fuses to find, one lift to power '
              'and a Matron who hears you sprint. Keyboard and mouse on a computer, thumb '
              'stick on a phone, no install, no account, no assets to download.'),
        og_title='Night Ward \u2014 four fuses, one lift, and the Matron in the dark',
        og_desc='A first-person horror ward generated per run. Find the fuses, keep quiet, get back to the lift.',
        h1='Night Ward',
        tagline='3:04 AM. The lift is dead, the fuses are somewhere in the dark, and something else is doing rounds.',
        meta=['1 player', 'Keyboard, mouse &amp; touch', 'Horror \u00b7 raycast 3D'],
        hero=('Night Ward is a first-person horror game with nothing behind it but a canvas and '
              'a raycasting loop. You are the porter on the graveyard shift, the power went out '
              'an hour ago, and the lift back up needs four fuses that were never put back in '
              'the cupboard. Every run builds a new ward: a maze of corridors and side rooms '
              'with a green wainscot line, door frames that go nowhere and a flashlight cone '
              'that only reaches so far. The fuses glow faintly and hum, the lift sits at the '
              'far end of the floor with a red light over the door, and between you and both of '
              'them walks the Matron. She is not a scripted jump: she patrols on the same grid '
              'you do, she hears a sprint from ten metres away, she sees your light, and when '
              'she loses you she goes back to walking the corridors until she finds you again. '
              'Walk, listen, take the fuses one at a time, and do not run unless you have to.'),
        hud=[('Fuses', 'score'), ('Time', 'time'), ('Best', 'best')],
        hint=('WASD or arrows to move, mouse or drag to look, Shift to run, E to pick up. '
              'On a phone: left thumb to move, drag the right side to look, RUN and USE.'),
        howto=[
            '<b>Move:</b> W A S D or the arrow keys. Click the screen once to capture the mouse for looking, or drag with the mouse held down. On a phone the left half of the screen is a thumb stick.',
            '<b>Find the fuses:</b> four of them, spread across the floor, each one a small amber glow with a hum you can hear before you see it. Walk up to one and press <b>E</b> (or <b>Space</b>, or the USE button).',
            '<b>Power the lift:</b> with all four fuses the lift at the far end of the ward opens. Get to it and press <b>E</b> to ride up and out.',
            '<b>The Matron:</b> she walks the same corridors. Sprinting is loud, your flashlight gives you away, and a chase only ends when you break her line of sight and stay quiet for a few seconds.',
            '<b>Stamina:</b> the bar bottom-left is your sprint. It empties fast and refills slowly, so a sprint is a decision, not a default.',
            '<b>Scoring:</b> every fuse is worth 500, escaping adds a 2000 bonus plus whatever is left of the clock, and dying still banks the fuses you found. Best score is kept on your device.',
        ],
        tips=[
            'Walk. The Matron hears a sprint from ten metres and a walk from four, so the quiet route is almost always the fast route.',
            'Look at the floor as much as the walls: the ward is a grid, and a corridor that dead-ends is a corridor you have already cleared.',
            'When she starts hunting, break the line of sight first and run second. A corner plus three quiet seconds is worth more than a long sprint down a straight corridor.',
            'The red light over the lift is visible from further than the lift itself. Find it early, so the last fuse is a walk back and not a search.',
            'Save the sprint for the last fuse. The way back is the part where a chase actually costs you the run.',
        ],
        faq=[
            ('Is Night Ward free?', 'Yes \u2014 free, no account, no install, and it runs in the browser on a phone or a computer. There is nothing to download: the ward, the light and every sound are generated in the page.'),
            ('Is it the same ward every run?', 'No. The corridors, the four fuse positions, the lift and where the Matron starts are generated fresh for every run, so there is no map to memorise.'),
            ('Does it work on a phone?', 'Yes. The left half of the screen is a thumb stick, the right half is for looking around, and there are RUN and USE buttons in the corners. Landscape is the better way to hold it.'),
            ('Is it scary?', 'It is a horror game: dark corridors, a figure that hunts you, a scream when she catches you and a low drone throughout. There are no gore images and no cheap full-screen jump scares \u2014 the fear is the walking and the listening.'),
            ('How long is a run?', 'Most runs are between two and six minutes: long enough to feel the floor, short enough that losing one is not a wasted evening.'),
            ('Can I turn the sound off?', 'Yes \u2014 the speaker button in the top bar mutes everything, and the game remembers it. Sound is how you hear her coming, though, so it is a real trade.'),
        ],
        scores_note=('Fuses bank 500 each, escaping adds 2000 and the clock bonus. Post the run from the play screen; the best score also stays on your device.'),
        links=[('/play/almost-there/', 'Almost There'), ('/play/cinderwatch/', 'Cinderwatch'),
               ('/play/loststorm/', 'The Lost Storm'), ('/play/regolith/', 'REGOLITH'),
               ('/play/hole-city/', 'Hole City'), ('/play/kart-royale/', 'Kart Royale')],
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
