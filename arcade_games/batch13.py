#!/usr/bin/env python3
"""Batch 13: Rainline, an arcade drift racer in the rain.

Rainline is a TypeScript game on three.js: three tracks (a 6.4 km coast road, a
night circuit and a motorcycle run), light traffic that can be wrecked, and a
score for every slide. MIT licensed, by Marginsystems; every asset is CC0,
CC BY 4.0, SIL OFL or made for the game, and ASSETS.md travels with it.

It ships a portal build (relative paths, one page), and .github/import-rainline.py
builds exactly that, keeps the licence, the asset credits and a note on the
build beside the game, and crops the cover from the author's own screenshot.
"""

from games import EN

# The full-bleed stage the batch 6-13 imports use: the iframe owns the frame on
# a phone, and the overlay (which cannot read a canvas score) stays hidden.
CSS = """
.pstage.bx{background:#0a0d12;border-radius:22px;overflow:hidden}
.bx-frame{position:absolute;inset:0;width:100%;height:100%;border:0;display:block;background:#0a0d12}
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
    'rainline': ('https://github.com/marginsystems/rainline', 'Marginsystems',
                 'https://rainline.openwebarcade.com',
                 '164d57d590302eea469e9246fbc7eee54de42117', 'MIT'),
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
        'ov_title': 'Score', 'ov_note': 'points', 'again': 'Play again',
        'howto_label': 'How to play',
        'tips_label': 'Tips that actually help',
        'faq_label': EN['faq_label'],
        'footer': ('%s is an open-source game by %s, %s licensed, served from this site. '
                   'Its licence text, its asset credits and a note on the build we serve are in '
                   'play/%s/game/.' % (kw['title'], author, lic, slug)),
        'scores_label': 'Shared leaderboard',
    })
    g.update(kw)
    return g


GAMES = [

    # ---------------------------------------------------------------- Rainline
    page(
        slug='rainline', title='Rainline', ratio='16/9',
        genre=['Drift racing', 'Arcade'], accent='#5fb6d8', accent2='#e2664f',
        kicker='3D drift racing \u00b7 rain, traffic, one long coast road',
        meta_title='Rainline \u2014 a free 3D drift racer in the rain, in the browser | MD Nexa',
        desc=('Rainline is a free arcade drift racer that runs in the browser: a wet coast road, '
              'night traffic, a handbrake that actually slides, and points for every second you '
              'hold it sideways. Three tracks, touch controls on a phone, open source under the '
              'MIT licence, hosted here. No install, no account, nothing loaded from another site.'),
        og_title='Rainline \u2014 the road is wet and the handbrake works',
        og_desc='Slide the coast highway in the rain, wreck the traffic, and post the score you get for it.',
        h1='Rainline',
        tagline='A wet road, a rear-wheel car and a handbrake: the whole game is the second before the slide becomes a spin.',
        meta=['1 player', 'Keyboard or touch', '3D \u00b7 drift racing'],
        hero=('Rainline is a racing game built around the part of racing games people actually '
              'remember: the slide. There is a coast highway under grey daylight, a night circuit '
              'under a city skyline, and a motorcycle with a dog on it for when the car feels too '
              'safe. The car is rear-wheel drive and the handbrake is honest, so a corner is '
              'something you commit to rather than steer through, and the game pays you for the '
              'commitment: every metre held sideways is points, and a clean drift is worth more '
              'than a fast lap. The traffic is the other half of it. Cars can be shoved into a '
              'wreck, vans and buses bounce you off, and the wrecks stay on the road where the '
              'traffic behind them has to deal with them too. What makes it feel like a place '
              'rather than a track is the weather: rain that moves across the windscreen, spray '
              'off the tyres, wet asphalt that picks up the streetlights, and a road that runs '
              'through tunnels and over a suspension bridge instead of looping in a stadium. It '
              'is Marginsystems\u2019 open-source game, MIT licensed, built in TypeScript on '
              'three.js, and every model, texture and sound it loads is served from this folder.'),
        hud=[('Best score', 'score')],
        hint=('W or the up arrow is throttle, S or down brakes and then reverses, A and D steer, '
              'space is the handbrake and shift is nitro. R puts the car back on the road, T turns '
              'the rain off, M mutes, G cycles the graphics quality and Esc goes back to the lobby. '
              'On a phone the game draws its own touch buttons.'),
        howto=[
            '<b>Enter, then Drive:</b> the lobby is the first screen. Pick a track there (Coast Highway, Night Circuit or Beaver Run) and press Enter, then Drive. The first load compiles the shaders, so give it a moment before the countdown.',
            '<b>Brake before the corner, not in it:</b> the car is rear-wheel drive. Slow down while the wheel is straight, then turn in with the throttle held \u2014 that is a drift. Turning and braking at the same time is how the back end gets away from you.',
            '<b>Handbrake is for the tight ones:</b> space spins the rear wheels loose for a moment. Tap it on entry to a hairpin, not through the whole corner, and be ready to catch the slide with opposite steering.',
            '<b>Traffic is points:</b> hitting a car shoves it into a wreck and pays you for it; a bus or a van bounces you off and costs you the run. Overtake on the open side and use the wrecks to make the traffic behind you slow down.',
            '<b>Nitro is a corner-exit tool:</b> shift is worth more coming out of a corner than on a straight, because it pulls the car straight while the drift is still paying. Do not spend it all in the first minute.',
            '<b>Set the graphics once:</b> G cycles Ultra, High, Medium, Low, Minimum and Auto, and the game remembers the choice. On a laptop, High is the honest default; on a phone it picks Auto by itself.',
        ],
        tips=[
            'Look through the corner, not at the car. The camera swings back behind you after a moment, so the road ahead is where the next decision is.',
            'Short drifts beat long ones. A drift that ends with the car pointing where you want it is worth more than one that ends in the guardrail.',
            'The coast road is mostly straight with two tunnels and a bridge; the night circuit is the one for slides. Learn the handbrake there before you chase a score on the highway.',
            'A wrecked car stays on the road. If a lane is blocked, the traffic behind brakes \u2014 which is a free overtake if you are already past it.',
            'R is not cheating, it is the reset. A run that ends against a barrier is worth nothing; one reset keeps the score you already banked.',
            'Rain on (T) is the game as designed, but turning it off is the cheapest way to get a few frames back on an older laptop.',
        ],
        faq=[
            ('Is Rainline free?', 'Yes \u2014 free, no account, no install, and every file is served from mdnexa.online, including the car models, the textures and the music the game loads as you play.'),
            ('Who made it?', 'Rainline is Marginsystems\u2019 open-source drift racer, MIT licensed. We build it from their repository at a pinned commit with their own portal build, keep the licence, the asset credits and a note on the build in the game folder, and serve the result ourselves.'),
            ('What did you change?', 'Nothing in the game. We ran the author\u2019s own portal build, which already writes relative paths and leaves the site\u2019s landing page out. The credits, including the CC BY 4.0 attribution for the traffic models, travel with the game in ASSETS.md.'),
            ('Does it work on a phone?', 'Yes. Rainline draws its own touch controls on a touchscreen \u2014 throttle and brake on one side, steering on the other \u2014 and picks a graphics setting to suit the device. A wide screen is still the better way to play it, and turning the phone sideways gives you one.'),
            ('Does it need a fast computer?', 'It is a real 3D scene with rain, spray and traffic, so a machine with a graphics card is the comfortable place to play it. If it stutters, press G and drop a tier: the difference between Ultra and High is hard to see and easy to feel.'),
            ('How does the score work?', 'The game pays for slides, near misses and wrecks, and adds it up as you drive. The board on this page reads that number out of the game and posts your best run, so the score here is the game\u2019s own score rather than a stopwatch.'),
        ],
        scores_note='The best score from this browser, read out of the game\u2019s own scoreboard. Post it to the shared board with a name \u2014 no account needed.',
        links=[('/play/baron/', 'Baron'), ('/play/loststorm/', 'The Lost Storm'),
               ('/play/littlecity/', 'Little City'), ('/play/outrun-racer/', 'Outrun Racer'),
               ('/play/neon-vortex/', 'Neon Vortex'), ('/play/cinderwatch/', 'Cinderwatch')],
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
