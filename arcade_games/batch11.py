#!/usr/bin/env python3
"""Batch 11: Baron, a cartoon biplane over a generated world.

Baron is a TypeScript game built with Vite and three.js: pick a plane in the
hangar, take off from a 900 m runway, fly a cross-country route to another
airfield or write a message in the sky with smoke, and land it in one piece.
The world is generated from a seed, so there is nothing to download but the
game itself.

BSD 2-Clause, by DAI Studio. .github/import-baron.py builds it at a pinned
commit, keeps the licence text and the copyright notice, leaves out the service
worker (which expects to own a whole domain) and crops the cover from the
author's own screenshot.
"""

from games import EN

# The full-bleed stage the batch 6-11 imports use: the iframe owns the frame on
# a phone, and the overlay (which cannot read a canvas score) stays hidden.
CSS = """
.pstage.bx{background:#9fd3ef;border-radius:22px;overflow:hidden}
.bx-frame{position:absolute;inset:0;width:100%;height:100%;border:0;display:block;background:#9fd3ef}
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
    'baron': ('https://github.com/dai-studio/ex-baron', 'DAI Studio',
              'https://dai.studio',
              '6446159fea6cce3a685321d9499040d4e6f0e8ff', 'BSD 2-Clause'),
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
        'ov_title': 'Session', 'ov_note': 'minutes', 'again': 'Play again',
        'howto_label': 'How to play',
        'tips_label': 'Tips that actually help',
        'faq_label': EN['faq_label'],
        'footer': ('%s is an open-source game by %s, %s licensed, served from this site. '
                   'Its licence text and a note on the build we serve are in play/%s/game/.'
                   % (kw['title'], author, lic, slug)),
        'scores_label': 'Shared leaderboard',
    })
    g.update(kw)
    return g


GAMES = [

    # ------------------------------------------------------------------- Baron
    page(
        slug='baron', title='Baron', ratio='16/9',
        genre=['Flying', 'Arcade'], accent='#57b6dd', accent2='#f2b544',
        kicker='3D flying \u00b7 a cartoon biplane, a runway and a whole country',
        meta_title='Baron \u2014 a free cartoon 3D flying game in the browser | MD Nexa',
        desc=('Baron is a free cartoon flying game that runs in the browser: build a biplane, a '
              'turboprop or a jet in the hangar, take off from a 900 m runway, fly a cross-country '
              'route to another airfield or write a message in the sky with smoke, and land it in '
              'one piece. Open source under the BSD 2-Clause licence, hosted here. No install, no '
              'account, nothing loaded from another site.'),
        og_title='Baron \u2014 take off, look around, land it in one piece',
        og_desc='A cartoon 3D flying game: a hangar, a runway, three kinds of plane and a country generated from a seed.',
        h1='Baron',
        tagline='A biplane, a grass runway, and a country that was generated the moment you pressed fly.',
        meta=['1 player', 'Keyboard, touch &amp; gamepad', '3D \u00b7 flying'],
        hero=('Baron is a flying game that fits in a browser tab and takes itself exactly as '
              'seriously as a cartoon should. The menu is a flyover of the world you are about to '
              'fly in: green hills, a coast, a runway with a windsock and a hangar. In the hangar '
              'you build your plane \u2014 a biplane with a wooden propeller, a turboprop or a jet, '
              'in eight paints and three sets of wheels \u2014 and every choice changes how it '
              'flies: the stat bars are honest, and the wheels decide how much of a landing you can '
              'get away with. Then there are three ways to spend an evening. Free flight is what it '
              'says: take off, fly under the clouds, land somewhere else. Cross-country gives you a '
              'destination and a flight plan drawn for your plane\u2019s turning circle, with arrows '
              'in the air to follow and a medal at the other end for the landing and the line you '
              'flew. Skywriting is the one people remember: type two words, and the game lays them '
              'out in the sky and tells you when to hold the smoke. The world itself is generated '
              'from a seed you can read on the menu, so every seed is a different coast, a different '
              'range of hills and a different set of airfields, and every one of them can be flown '
              'again tomorrow. The flight model is real enough to reward flaps, trim and a proper '
              'approach, and forgiving enough that arcade mode forgives what normal mode will not. '
              'It is DAI Studio\u2019s open-source game, BSD 2-Clause licensed, built in TypeScript '
              'and three.js, with a touch stick for a phone and gamepad support, and it plays in '
              'the tab you are reading.'),
        hud=[('Time in the air', 'score')],
        hint=('W and S pitch, A and D roll, Q and E rudder, the number keys set the throttle and B '
              'is the brake. F and V move the flaps, T trims for the speed you are flying, C swaps '
              'between the chase and the cockpit view, and X bails out. On a phone, the stick in '
              'the corner flies and the buttons work the throttle.'),
        howto=[
            '<b>Start with the hangar:</b> press Hangar (or H) and pick a plane, a paint and a set of wheels. Hard wheels are fast and unforgiving, soft wheels soak up a bad landing, and the stat bars show what each one costs you.',
            '<b>Take off properly:</b> full throttle, hold the centre line with the rudder, and let the nose come up on its own around 70 on the airspeed gauge. Pulling back too early just drags the tail.',
            '<b>Fly the route, not the map:</b> on a cross-country flight the transparent arrows in the air are the plan, drawn to clear the hills for your plane. If you lose them, the PATH marker on the edge of the screen points back.',
            '<b>Write in the sky:</b> in Skywriting, type two words and follow the orange arrows. Hold Space (or the SMOKE button) only on the orange strokes; between letters the plane loops round with the smoke off, the way a real skywriter does.',
            '<b>Land it:</b> full flaps, trim for the speed, aim for the numbers on the runway and flare just above the ground. The debrief scores the touchdown and the line you flew, and keeps your best per world.',
        ],
        tips=[
            'One notch of flaps on take-off shortens the run by a third. You will use it every time once you have tried it.',
            'Trim is not a luxury: hold T for a second at cruise and the plane will fly hands-off, which is what you want while you are looking at the view.',
            'In a cross-country, fly the arrows at the altitude they are drawn at. Cutting under them puts the hill between you and the destination.',
            'For skywriting, slow down before the first arrow. The letters are sized to your turning circle, and going fast makes them enormous.',
            'Soft wheels and a slow approach will forgive a landing that hard wheels will not. The score is the touchdown point, not the speed.',
            'Write the world seed down. It is the whole country, and it is the one thing in the menu you cannot get back by guessing.',
        ],
        faq=[
            ('Is Baron free?', 'Yes \u2014 free, no account, no install, and every file is served from mdnexa.online. The whole world is generated in code, so there is nothing to download but the game itself.'),
            ('Who made it?', 'Baron is DAI Studio\u2019s open-source flying game, BSD 2-Clause licensed. We build it from their repository at a pinned commit, keep the licence text and the copyright notice in the game folder, and serve the result ourselves.'),
            ('What did you change?', 'We built it with the arcade\u2019s base path and left out its service worker, which expects to own the whole domain and would have tried to cache this site\u2019s front page. The game, the flight model and the world generator are unmodified.'),
            ('Does it work on a phone?', 'Yes. There is a touch stick in the corner and buttons for the throttle, flaps and smoke, and the menu fits a phone screen. It plays in portrait and keeps clear of notches.'),
            ('Does it need a fast computer?', 'It runs on WebGL 2 and has its own graphics setting. Auto picks a level for the device; Low is there for an old laptop, and High is for a desktop with a real graphics card.'),
            ('Is there a score to beat?', 'The game grades every landing and every skywritten message, and keeps your best per world and per message on the device. The board on this site counts minutes in the air instead, because the game draws its scores into its own canvas.'),
        ],
        scores_note='Minutes in the air on this visit. Baron keeps its landing grades and skywriting scores inside its own screens, so this board counts length of stay and is labelled as one.',
        links=[('/play/littlecity/', 'Little City'), ('/play/cinderwatch/', 'Cinderwatch'),
               ('/play/sky-isles/', 'Sky Isles'), ('/play/neon-vortex/', 'Neon Vortex'),
               ('/play/hexgl/', 'HexGL'), ('/play/voidsea/', 'Voidsea Odyssey')],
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
