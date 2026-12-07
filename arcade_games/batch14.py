#!/usr/bin/env python3
"""Batch 14: Almost There, a PS1-style psychological horror story.

Almost There is a single HTML file by Mehmet Baysal: three.js r128 behind a
hand-written PS1 shader, textures drawn in code, procedural audio and a short
story told over five days in a house that keeps rearranging itself. MIT
licensed. It supports a keyboard and a mouse and, on a touch screen, walking on
the left side, looking on the right and a USE button.

It has no score to post, so the play page carries no leaderboard and hides the
overlay; the frame owns the stage exactly as it does for the other hosted games.
"""

from games import EN

# The full-bleed stage the batch 6-14 imports use: the iframe owns the frame on
# a phone, and the overlay (which this game has no score for) stays hidden.
CSS = """
.pstage.bx{background:#060605;border-radius:22px;overflow:hidden}
.bx-frame{position:absolute;inset:0;width:100%;height:100%;border:0;display:block;background:#060605}
.pstage.bx .ov{display:none!important}
@media (orientation:portrait) and (max-width:860px){
 .pshell{--h:calc(100dvh - 58px);gap:0;padding:0}
 .pstage.bx{width:100vw;height:var(--h);aspect-ratio:auto;max-height:none;max-width:none;border-radius:0;box-shadow:none}
 .bx-frame{inset:0;width:100%;height:100%}
 .phint{display:none}
}
@media (orientation:landscape) and (max-height:560px){
 .pshell{--chrome:66px;--sw:min(calc(100vw - 12px),calc((100dvh - var(--chrome)) * 1.7778))}
}
"""

SOURCES = {
    'almost-there': ('https://github.com/baysaI/almost-there', 'Mehmet Baysal',
                     'https://baysaI.github.io/almost-there/',
                     'd5c675e9c4a8e9f85345603f5248620559551c27', 'MIT'),
}


def page(**kw):
    slug = kw['slug']
    repo, author, site, sha, lic = SOURCES[slug]
    g = dict(EN)
    g.update({
        'own_tag': 'Open source \u00b7 %s \u00b7 hosted here' % lic,
        'ratio': kw.get('ratio', '16/9'),
        'stage_class': ' bx',
        'stage': ('    <style>' + CSS + '</style>\n'
                  '    <iframe class="bx-frame" src="/play/%s/game/index.html" '
                  'title="%s" allow="fullscreen; autoplay; gamepad" loading="eager"></iframe>'
                  % (slug, kw['title'])),
        'ov_title': 'The end', 'ov_note': 'days', 'again': 'Begin again',
        'howto_label': 'How to play',
        'tips_label': 'Tips that actually help',
        'faq_label': EN['faq_label'],
        'footer': ('%s is an open-source game by %s, %s licensed, served from this site. '
                   'Its licence text and a note on the build we serve are in '
                   'play/%s/game/.' % (kw['title'], author, lic, slug)),
        'scores_label': 'No score',
    })
    g.update(kw)
    return g


GAMES = [

    # ------------------------------------------------------------- Almost There
    page(
        slug='almost-there', title='Almost There', ratio='16/9',
        genre=['Horror', 'Story'], accent='#c2503c', accent2='#d9c7a3',
        kicker='3D psychological horror \u00b7 five days, one house, no straight answer',
        meta_title='Almost There \u2014 a free PS1-style horror game in the browser | MD Nexa',
        desc=('Almost There is a free PS1-style psychological horror game: five days in a house '
              'that keeps rearranging itself, told through notes and voicemails that contradict '
              'each other. Runs in the browser on a computer or a phone, saves your place, open '
              'source under the MIT licence and hosted here. No install, no account.'),
        og_title='Almost There \u2014 the alarm rings at seven, every morning',
        og_desc='Five days in a house that is never quite the same twice. A PS1-style horror story you can finish in one sitting.',
        h1='Almost There',
        tagline='A man, a house that rearranges itself, and five mornings that keep starting at seven.',
        meta=['1 player', 'Keyboard, mouse &amp; touch', '3D \u00b7 horror story'],
        hero=('Almost There is a short horror story you walk through rather than read. You are a '
              'man alone in a house after something has happened to his family, and every morning '
              'the alarm rings at seven and the day starts again \u2014 but the house has moved its '
              'rooms, the mugs on the table are the wrong number, and the notes on the walls say '
              'something different from the ones you read yesterday. The game never explains. It '
              'hands you letters, police reports, photographs and answering-machine messages that '
              'quietly disagree with each other, and lets you build your own theory of what '
              'happened. What makes it feel like a PS1 game rather than a tribute to one is how '
              'honest the imitation is: a 360p render target, vertices snapped to a grid, per-vertex '
              'lighting, ordered dithering, VHS noise, and a mirror whose reflection is a full '
              'second behind you. There is no combat and no way to lose. The scares are timing, '
              'sound and the shape of a room you thought you knew, and there is one thing in the '
              'house that only ever waits behind you. It is Mehmet Baysal\u2019s game, MIT licensed, '
              'built as a single HTML file on three.js, in English and Turkish, and every file it '
              'loads is served from this folder.'),
        hud=[],
        hint=('W A S D to walk, the mouse to look, E to interact and Esc for the settings. On a '
              'phone, the left side of the screen walks, the right side looks, and USE interacts.'),
        howto=[
            '<b>Begin and set the brightness:</b> the first screen asks you to raise the brightness until you can barely see the third mug. Do it honestly \u2014 the game is dark on purpose, and a screen that is too bright gives away half of its scares.',
            '<b>Walk and look:</b> W A S D to move, the mouse to look around, E to touch, read or open whatever the crosshair is on. Click the page once so the game captures the mouse; Esc releases it and opens the menu.',
            '<b>On a phone:</b> the left half of the screen is a walking stick and the right half is the look control, with a USE button for doors, notes and anything else the crosshair finds. Turning the phone sideways gives you a wider view of every room.',
            '<b>Follow the objective, not the house:</b> the line in the corner tells you what the game wants next. When it goes quiet, the next thing to do is in a room you have already been in.',
            '<b>Read everything:</b> notes, letters, the police report and the voicemails are the story. They are supposed to contradict each other \u2014 that is the argument the game is having with you, not a bug.',
            '<b>It saves as you go:</b> progress and settings live in this browser, so Continue on the title screen picks up the morning you left. Chapters unlock as you finish them, if you want to go back to one.',
        ],
        tips=[
            'Headphones, lights off. The audio is half of the game: footsteps in other rooms, a music box, rain on the roof, and a voice that is not always where the sound comes from.',
            'Look at the mirror twice. The reflection is a separate camera with a one-second delay, so it shows you where you were, not where you are.',
            'Count things \u2014 mugs, chairs, doors. The house is consistent enough that the one thing that has changed is the thing worth looking at.',
            'Do not run everywhere. Walking is quiet, and a few moments in this game are triggered by what you do slowly.',
            'If you are stuck, check the rooms you have already solved. Almost every dead end in this game is an old room with something new in it.',
            'There is a content warning for a reason: grief, a car crash, blood writing, sudden loud scares and flashing lights. If any of that is not what you want tonight, the rest of the arcade is one tap away.',
        ],
        faq=[
            ('Is Almost There free?', 'Yes \u2014 free, no account, no install, and every file is served from mdnexa.online. It is MIT licensed open source, and the licence text travels with the game.'),
            ('Who made it?', 'Almost There is Mehmet Baysal\u2019s game: story, design and direction, built as one HTML file with three.js and a hand-written PS1 shader. We serve their release at a pinned commit with their own offline build.'),
            ('What did you change?', 'Nothing in the game. We run the author\u2019s own scripts/make-offline.mjs, which copies three.js and the four fonts into the folder and rewrites the page to use them, so the game makes no request to another site.'),
            ('Does it work on a phone?', 'Yes \u2014 the left side of the screen walks, the right side looks, and a USE button interacts. It is a dark game with small details, so a computer is still the better screen for it, and a phone is better held sideways.'),
            ('Is it gory?', 'It is psychological horror rather than a gore game: the blood is writing on a wall, and most of the fear is sound and timing. It does have sudden loud jumpscares and flashing lights, so play it with that in mind.'),
            ('How long is it?', 'A prologue and five days, about an hour if you read everything and rather less if you run through it. It is meant to be finished in one sitting, in the dark.'),
        ],
        scores_note=('Almost There is a story game, so there is no score to post: the only thing it keeps is '
                     'your place in the story, saved in this browser by the game itself.'),
        links=[('/play/loststorm/', 'The Lost Storm'), ('/play/cinderwatch/', 'Cinderwatch'),
               ('/play/baron/', 'Baron'), ('/play/littlecity/', 'Little City'),
               ('/play/rainline/', 'Rainline'), ('/play/orb-island/', 'Orb Island')],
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
