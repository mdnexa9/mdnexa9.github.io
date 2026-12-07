#!/usr/bin/env python3
"""Batch 16: Kart Royale, a kart racer with no art assets at all.

Kart Royale is Ryan Campbell's racer: a spline circuit through a harbour
village, a cliff tunnel and a beach, a kart with raycast suspension and a
slip-angle tyre model, mini-turbo drifting, items, and seven AI drivers on a
racing line. Every mesh, texture, livery, particle and sound is generated in
code at load time - there is not a single art file in the project.

It is TypeScript on three.js, postprocessing, n8ao and simplex-noise, so unlike
the plain-module games we host it needs a build; .github/import-kart-royale.py
runs the author's own build at a pinned commit and copies the output, with the
full source kept beside it in the served folder. MIT licensed. Keyboard and
gamepad on a computer, and touch controls that appear by themselves on a phone.

It has no score to post - races end with a classification, and there is nowhere
to submit anything - so the play page carries no leaderboard and hides the
overlay, as it does for the other story-style games.
"""

from games import EN

# The full-bleed stage the batch 6-16 imports use: the iframe owns the frame on
# a phone, and the overlay (which this game has no score for) stays hidden.
CSS = """
.pstage.bx{background:#05070d;border-radius:22px;overflow:hidden}
.bx-frame{position:absolute;inset:0;width:100%;height:100%;border:0;display:block;background:#05070d}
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
    'kart-royale': ('https://github.com/ryancampbell/kart-royale', 'Ryan Campbell',
                    'https://racing.ryancampbell.com',
                    '036c0efb025f5ecf8fc31c405e9d818c61e03e21', 'MIT'),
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
        'ov_title': 'The flag', 'ov_note': 'races', 'again': 'Race again',
        'howto_label': 'How to play',
        'tips_label': 'Tips that actually help',
        'faq_label': EN['faq_label'],
        'footer': ('%s is an open-source game by %s, %s licensed, served from this site. '
                   'Its licence text, the build we serve and the whole source tree are in '
                   'play/%s/game/.' % (kw['title'], author, lic, slug)),
        'scores_label': 'No score',
        'no_scores': True,
    })
    g.update(kw)
    return g


GAMES = [

    # -------------------------------------------------------------- KART ROYALE
    page(
        slug='kart-royale', title='Kart Royale', ratio='16/9',
        genre=['Racing', 'Kart', 'Arcade'], accent='#ffcf3f', accent2='#4fd6ff',
        kicker='A kart racer with zero art files \u00b7 drift, items, seven rivals',
        meta_title='Kart Royale \u2014 a free 3D kart racer in the browser | MD Nexa',
        desc=('Kart Royale is a free 3D kart racing game that runs in the browser: drift through '
              'harbour corners, the cliff tunnel and the beach straight, grab items and beat seven '
              'rivals, on a circuit where every mesh, texture and sound is generated in code. '
              'Keyboard, gamepad or touch, no install, open source under the MIT licence and '
              'hosted here.'),
        og_title='Kart Royale \u2014 a kart racer built out of code, not art files',
        og_desc='Drift, mini-turbos, items and seven rivals on a procedural circuit. Free, in the browser, no install.',
        h1='Kart Royale',
        tagline='No textures, no models, no sound files \u2014 a racer where every pixel and every note is computed at load.',
        meta=['1 player \u00b7 8 karts', 'Keyboard, gamepad &amp; touch', '3D \u00b7 kart racer'],
        hero=('Kart Royale is a kart racer with a strange constraint behind it: the project has no '
              'art assets. There is no texture folder, no model files, no font and no audio '
              'files \u2014 the kerb stripes, the crowd, the tyre tread, the sparks, the sky and '
              'the engine note are all generated in code when the page loads. What that buys you '
              'is a circuit that holds up when you look closely: a spline course that runs from '
              'the harbour start, through a village, along a cliff and into a tunnel, out onto a '
              'beach and over a banked approach, with banking and surface zones that the kart '
              'actually reacts to. The driving is the part that matters and it is not an '
              'afterthought: raycast suspension, a slip-angle tyre model and mini-turbo drifting, '
              'so a corner taken sideways is faster than one taken clean if you time the release. '
              'Seven AI drivers race a real racing line rather than a script, items turn the order '
              'over, and the whole thing streams about 615 KB compressed and asks for nothing '
              'outside its own folder. Ryan Campbell\u2019s game, MIT licensed, built from source '
              'at a pinned commit and served from this site.'),
        hud=[],
        hint=('Arrow keys or W A S D to drive, Shift or Space to drift, E or Ctrl to use an item, '
              'Esc to pause. On a phone the touch controls appear by themselves: steer with the '
              'left thumb, accelerate and brake with the right, tap to drift and fire items.'),
        howto=[
            '<b>Start a race:</b> pick a kart and a circuit from the menu, then choose your engine class. The first lap is a rolling start from the grid \u2014 hold the accelerator through the countdown and you get a small boost off the line.',
            '<b>Drive:</b> W or the up arrow accelerates, S or down brakes and reverses, A and D steer. On a phone the left stick steers and the right thumb accelerates and brakes.',
            '<b>Drift:</b> hold Shift (or Space, or the drift button on a phone) as you turn into a corner. The kart steps out and sparks build in three stages \u2014 let go at the third and you get a mini-turbo out of the corner. A drifted corner is genuinely faster than a clean one here; that is the whole game.',
            '<b>Items:</b> drive through an item box and press E (or Ctrl, or the item button) to use what you get. Items are aimed at the kart in front of you, so timing matters more than the item itself.',
            '<b>Race the field:</b> seven rivals, a lap counter and a live timing tower. The standings on the right are real positions, not a rubber band \u2014 a bad first lap is recoverable, a bad last lap is not.',
            '<b>On a phone:</b> the touch layout is detected automatically from the screen, with a steering stick on the left and throttle, brake, drift and item buttons on the right. Landscape is the way to play; the layout is built for a phone held sideways.',
        ],
        tips=[
            'Learn one corner before you learn the circuit. The harbour hairpin and the banked approach are where most of the time is won, and both reward a late, long drift over a tidy line.',
            'Watch the spark colour, not the speedometer: the third stage of a drift is the one that pays, and releasing early is how you lose the corner you just set up.',
            'The beach is slower than it looks. Sand costs grip, so take the racing line along the hard edge rather than the wide open space.',
            'If the frame rate dips on an older phone, close other tabs before blaming the game: it is a WebGL scene with post-processing, and it auto-detects a quality tier from the GPU it finds.',
            'Play with sound on. The engine pitch and the tyre squeal are the clearest read you get on how much grip is left before a drift lets go.',
            'Use the pause menu to restart a race rather than driving a bad one out. The classification only matters at the flag.',
        ],
        faq=[
            ('Is Kart Royale free?', 'Yes \u2014 free, no account, no install, and every file is served from mdnexa.online. It is MIT licensed open source, and the licence text and the full source tree travel with the game in play/kart-royale/game/.'),
            ('Who made it?', 'Kart Royale is Ryan Campbell\u2019s game: the circuit, the kart physics, the procedural material library, the AI and the audio synthesis. It is TypeScript on three.js, postprocessing, n8ao and simplex-noise, and we build and serve their release at a pinned commit.'),
            ('What did you change?', 'Nothing in the game. We run the author\u2019s own build at the pinned commit and serve its output, with one build flag (--base=./) so it loads from this folder. The complete source tree sits beside it in play/kart-royale/game/source/.'),
            ('Does it work on a phone?', 'Yes \u2014 the game detects a touch screen and puts a steering stick on the left with throttle, brake, drift and item buttons on the right. It is built to be played in landscape, and on an older phone it lowers its own quality tier.'),
            ('Do I need a good computer?', 'No. It streams about 615 KB compressed and generates its art as it loads, so a laptop with integrated graphics runs it well; a newer phone runs it in landscape with the quality turned down a notch.'),
            ('Are there really no art files?', 'None. Every texture, mesh, livery, particle and sound in the game is computed in code, including the fonts-free interface and the noise that makes the asphalt look like asphalt. The repository contains no images, models or audio at all.'),
        ],
        scores_note=('Kart Royale has no score to post: a race ends with a classification and a lap '
                     'time, and the game keeps nothing outside the tab. That is why this page has '
                     'no leaderboard.'),
        links=[('/play/rainline/', 'Rainline'), ('/play/regolith/', 'REGOLITH'),
               ('/play/almost-there/', 'Almost There'), ('/play/loststorm/', 'The Lost Storm'),
               ('/play/cinderwatch/', 'Cinderwatch'), ('/play/littlecity/', 'Little City')],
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
