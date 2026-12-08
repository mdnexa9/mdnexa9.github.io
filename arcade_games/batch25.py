#!/usr/bin/env python3
"""Batch 25: Cayley, a real flight simulator in a tab.

Cayley is not a game about flying, it is a simulation of it: lifting-line
wings, blade-element propellers, real airports from OurAirports, live METAR
weather from Open-Meteo and terrain streamed from open map tiles. It is served
here from Lionel Mora's MIT repository as a static folder, so adding it means
copying files and writing the page around it.
"""

from games import EN

SOURCES = {
    'cayley': ('https://github.com/lauramionel/cayley-flight-simulator',
               'Lionel Mora', 'https://lauramionel.github.io/cayley-flight-simulator/', 'MIT'),
}


def page(**kw):
    slug = kw['slug']
    repo, author, site, lic = SOURCES[slug]
    g = dict(EN)
    g.update({
        'own_tag': 'Open source \u00b7 %s \u00b7 hosted here' % lic,
        'ratio': kw.get('ratio', '16/9'),
        'stage_class': ' bx',
        'stage': ('    <style>' + CSS + '</style>\n'
                  '    <iframe class="bx-frame" src="/play/%s/game/index.html" '
                  'title="%s" allow="fullscreen; autoplay; gamepad" loading="eager"></iframe>'
                  % (slug, kw['title'])),
        'ov_title': 'Flight over', 'ov_note': 'minutes', 'again': 'Taxi again',
        'howto_label': 'How to fly it',
        'tips_label': 'Tips that actually help',
        'faq_label': EN['faq_label'],
        'footer': ('%s is an open-source flight simulator by %s, %s licensed, served from '
                   'this site. Its licence text and a note on the build we serve are in '
                   'play/%s/game/.' % (kw['title'], author, lic, slug)),
        'scores_label': 'No score',
        'hud': [],
        'hint': '',
    })
    g.update(kw)
    return g


CSS = ('.bx-frame{display:block;width:100%;height:100%;border:0;background:#05060c}'
       '.bx .stage,.bx .frame{height:min(78vh,760px)}')

GAMES = [

    # ----------------------------------------------------------------- CAYLEY
    page(
        slug='cayley', title='Cayley', ratio='16/9',
        genre=['Simulation', 'Flying'], accent='#7fd6ff', accent2='#f5d489',
        kicker='Flight simulator \u00b7 nine aircraft \u00b7 the whole planet',
        meta_title='Cayley \u2014 a free flight simulator in the browser | MD Nexa',
        desc=('Cayley is a free flight simulator that runs in the browser tab: nine light '
              'aircraft with lifting-line wings and blade-element propellers, real airports '
              'from the OurAirports database, live weather from Open-Meteo and terrain '
              'streamed from open map tiles. Take off, fly a circuit and land, or load a '
              'real aerodrome and fly its published approach. Open source, MIT licensed, '
              'hosted here. No install, no account.'),
        og_title='Cayley \u2014 a flight simulator, not a flying game',
        og_desc='Nine aircraft modelled against their handbooks, real airports, live weather and the whole planet as terrain, in one browser tab.',
        h1='Cayley',
        tagline='A Cessna that stalls where the handbook says it stalls, over the town you actually live in.',
        meta=['1 player', 'Keyboard, mouse &amp; gamepad', '3D \u00b7 flight simulation'],
        hero=('Most things called a flight game in a browser are arcade flying: a plane-shaped '
              'object that turns when you press left. Cayley is the other kind. Its wings are '
              'solved as a lifting line, so lift, drag and the moment that pitches the nose up '
              'at the stall all come out of the same maths rather than a table of numbers, and '
              'the propeller is blade-element, which is why full throttle on the ground tries '
              'to pull you off the centreline. Every aircraft in it \u2014 a Cessna 172S, a '
              '182T, a Piper PA-28, a Cirrus SR22, a Diamond DA40, an Extra 300, a J-3 Cub, a '
              'Robin DR400 and an ASK 21 glider \u2014 is flown against figures from its own '
              'pilot operating handbook: rotate at the right speed, climb at the right speed, '
              'and the numbers on the panel match the book.\n\n'
              'What makes it work in a tab is the world. The airports come from the OurAirports '
              'database, so the runway you load is a real runway with a real heading and a real '
              'elevation; the terrain and imagery are streamed from open map tiles, so the hill '
              'in front of you is the hill that is actually there; and the weather is live from '
              'Open-Meteo, which means the wind at your chosen aerodrome this afternoon is the '
              'wind that is blowing there now. It is Lionel Mora\u2019s open-source simulator, '
              'MIT licensed, and it runs entirely in the page \u2014 the only thing it fetches '
              'is map and weather data.'),
        hint=('Pick an airport and an aircraft, then fly with the arrow keys (or a gamepad): '
              'W and S for throttle, A and D for rudder, F and V for flaps, Space for brakes, '
              'B for the parking brake, Z to hand over to the autopilot, C to change the view '
              'and a drag of the mouse to look around.'),
        howto=[
            '<b>Start on the runway.</b> Choose an airport and one of the nine aircraft, then take off from the runway rather than the air: the first thing worth learning is how much right rudder a 180 hp engine needs on the roll.',
            '<b>Throttle is a slider, not a button.</b> Hold W to open it and S to close it. Full power on the ground, then ease back to a climb setting once you have 500 feet and the speed you want.',
            '<b>Trim does the holding.</b> I and K move the trim wheel. Trim for the speed you want to hold and the aircraft will fly itself; without it you are fighting the stick for the whole circuit.',
            '<b>Watch the airspeed, not the ground.</b> The panel is a real six-pack: airspeed, attitude, altimeter, turn coordinator, heading and vertical speed. The numbers matter \u2014 fly the speeds in the handbook and the aircraft behaves.',
            '<b>Weather is real.</b> The wind at the aerodrome is the live wind. Pick a calm day for your first landing, then come back on a windy one and find out what a crosswind really does.',
            '<b>Autopilot is one key.</b> Z hands the aircraft to the autopilot; it will hold a heading and an altitude while you look around, which is the easiest way to see the scenery without spiralling into it.',
        ],
        tips=[
            'Fly the circuit at the speeds in the handbook, not at what feels right: the difference between a good landing and a bounce is usually five knots on final.',
            'Use the rudder. A and D are not decoration \u2014 without them the aircraft yaws the wrong way on the take-off roll and drifts off the centreline.',
            'Trim early. Two seconds on I or K after you level off saves a minute of holding the nose up with the stick.',
            'Pick an airport you know, then fly over your own town: the terrain and the buildings come from real map data, so the landmarks are where they should be.',
            'The glider (ASK 21) has no engine. Load it for a thermals-and-glide session and you will learn more about energy in ten minutes than an hour of powered flight teaches.',
            'Faults are simulated on purpose. If the engine stutters, look at the mixture (M and N) before you assume the simulator is broken.',
        ],
        faq=[
            ('Is Cayley free?', 'Yes \u2014 free, no account, no install. Every file of the simulator is served from mdnexa.online; the map tiles and the live weather are fetched from open services while you fly.'),
            ('Who made it?', 'Cayley is Lionel Mora\u2019s open-source flight simulator, MIT licensed. We host it from his repository, with the licence text and a note on what we changed in the game folder.'),
            ('What did you change?', 'Nothing in the simulation. We copied the static site it publishes and added the page, the cover and the copy around it. The upstream README and licence sit next to the game.'),
            ('Does it work on a phone?', 'It loads, but it is a simulator with a keyboard layout: a desktop or a laptop with a mouse is the honest place to fly it. A gamepad works too, which is the best way to fly it on a big screen.'),
            ('Why is the first flight slow to start?', 'Because the world is real: terrain and imagery are streamed as you fly, so the first minute loads tiles over the network. After that the ground under you is cached and it is smooth.'),
            ('Is there a score?', 'No. A simulator is not a score chase: the board here counts minutes in the air and says so. The simulator keeps its own logbook of where you flew.'),
        ],
        scores_note='Minutes in the air on this visit. Cayley is a simulator, so the board counts time flown and is labelled as one.',
        links=[('/play/cinderwatch/', 'Cinderwatch'), ('/play/loststorm/', 'Lost Storm'),
               ('/play/hexgl/', 'HexGL'), ('/play/rainline/', 'Rainline'),
               ('/play/kart-royale/', 'Kart Royale'), ('/play/voxel-musou/', 'Voxel Musou'),
               ('/play/littlecity/', 'Little City')],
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
