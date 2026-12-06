#!/usr/bin/env python3
"""Batch 6: ten open-source browser games, imported and hosted here.

Every game in this file is somebody else's work, taken from its own repository
at a pinned commit and served from mdnexa.online. Seven come from Bles Software
(stas4000 on GitHub, all MIT), one from Thibaut Despoulain (HexGL, MIT) and one
from iamkun (Tower Game, MIT). None of them needs a plugin, an account or a
byte from another server: the build copies the game into play/<slug>/game/ and
this site opens it in a frame.

The page copy here describes each game as it actually plays; the numbers on the
shared boards come from the game's own state (see arcade_games/js/<slug>.js),
never from a guess.

Each import also retires one imported card from the arcade index: see REPLACED
in tools/build_catalog.py.
"""

from games import EN

# One frame style for all ten. Embedded games draw their own title screen, HUD
# and touch controls, so the page only has to give them room: a 16:9 stage on a
# laptop, the whole screen on a phone held upright.
CSS = """
.pstage.bx{background:#05040c;border-radius:22px;overflow:hidden}
.bx-frame{position:absolute;inset:0;width:100%;height:100%;border:0;display:block;background:#05040c}
.pstage.bx .ov{display:none!important}
.pstage.bx.tg{background:#f95240}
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

# The source of every entry, in one place, so the credits note in the game
# folder and this page can never disagree.
SOURCES = {
    'sunforge': ('https://github.com/stas4000/sunforge', 'Stas Sorokin (Bles Software)',
                 'https://bles-software.com', '40eb71dcd3e904233a3e489cf7c96990bbb585e2'),
    'ring-battle': ('https://github.com/stas4000/ring-battle', 'Stas Sorokin (Bles Software)',
                    'https://bles-software.com', '84a2c98b07a5ad1d69fb83cfd0f2300f9bdb3f00'),
    'voidsea': ('https://github.com/stas4000/voidsea-odyssey', 'Stas Sorokin (Bles Software)',
                'https://bles-software.com', '1aa4634e643f4bd32be5f16b215e16f16f2cfdd8'),
    'tropical-island': ('https://github.com/stas4000/tropical-island', 'Stas Sorokin (Bles Software)',
                        'https://bles-software.com', '44a04b6f1e681d503a543acec03fd56fb03b5917'),
    'skyline': ('https://github.com/stas4000/skyline-flight-simulator', 'Stas Sorokin (Bles Software)',
                'https://bles-software.com', '76b6df6a0dc9f019ecd5c0fcc0c8fb73f2ae0837'),
    'air-war': ('https://github.com/stas4000/aircraft-war-simulation', 'Stas Sorokin (Bles Software)',
                'https://bles-software.com', '141dd0296fac10c91b1eae5c81954c1e1205ee2e'),
    'lumen-isles': ('https://github.com/stas4000/lumen-isles', 'Stas Sorokin (Bles Software)',
                    'https://bles-software.com', 'fa667b0c40d6952e2350c92a1577a2538f9656a9'),
    'luminous-lake': ('https://github.com/stas4000/luminous-lake', 'Stas Sorokin (Bles Software)',
                      'https://bles-software.com', '77cfe63aa78e7aa4e9b5937f8ac64066f8fb1304'),
    'hexgl': ('https://github.com/BKcore/HexGL', 'Thibaut Despoulain',
              'https://bkcore.com', '6addc95a2fce3bf05f4d751823cc054c61a16d68'),
    'tower-game': ('https://github.com/iamkun/tower_game', 'iamkun and contributors',
                   'https://github.com/iamkun/tower_game', 'c6fa84afe179b661fa71cf7cc8788d0c47ca2875'),
}


def page(**kw):
    """Build one game dict: EN defaults, then this game, then the shared frame."""
    slug = kw['slug']
    repo, author, site, sha = SOURCES[slug]
    g = dict(EN)
    g.update({
        'own_tag': 'Open source \u00b7 MIT \u00b7 hosted here',
        'ratio': kw.get('ratio', '16/9'),
        'stage_class': ' bx' + (' tg' if slug == 'tower-game' else ''),
        'stage': ('    <style>' + CSS + '</style>\n'
                  '    <iframe class="bx-frame" src="/play/%s/game/index.html" '
                  'title="%s" allow="fullscreen; autoplay; gamepad" loading="eager"></iframe>'
                  % (slug, kw['title'])),
        # the end card is hidden for these games (they draw their own), but the
        # renderer still needs the fields.
        'ov_title': 'Session', 'ov_note': 'points', 'again': 'Play again',
        'howto_label': 'How to play',
        'tips_label': 'Tips that actually help',
        'footer': ('%s is an open-source game by %s, MIT licensed, built from its source at '
                   '%s and hosted here. Its licence text and a note on the changes we made are '
                   'in play/%s/game/.' % (kw['title'], author, repo, slug)),
        'scores_label': 'Shared leaderboard',
    })
    g.update(kw)
    return g


GAMES = [

    # ---------------------------------------------------------------- Sunforge
    page(
        slug='sunforge', title='Sunforge',
        genre=['RPG', 'Action'], accent='#ffb347', accent2='#8f6bff',
        kicker='Action RPG \u00b7 stained-glass dungeon',
        meta_title='Sunforge \u2014 a free isometric action RPG in the browser | MD Nexa',
        desc=('Sunforge is a free isometric action RPG that runs in the browser: pick Emberblade, '
              'Prism Warden or Dawncaller, then descend through procedural depths, elite packs and '
              'bosses in a world lit from the inside. Open source under the MIT licence, hosted here '
              'with a shared leaderboard. No install, no account, nothing loaded from another site.'),
        og_title='Sunforge \u2014 every window in the world has gone dark',
        og_desc='Three classes, procedural depths, elite packs and bosses. A stained-glass action RPG you can play right now.',
        h1='Sunforge',
        tagline='Every window in the world has gone dark \u2014 so you go down and relight it, one depth at a time.',
        meta=['1 player', 'Touch &amp; keyboard', '3D \u00b7 action RPG'],
        hero=('Sunforge is a diablo-shaped action RPG cut down to what makes that shape work: a class to '
              'pick, a dungeon that is different every run, packs of enemies that punish standing still, '
              'loot that changes how you fight, and a boss at the bottom of each depth. You choose '
              'Emberblade (sword and burn), Prism Warden (shields and light) or Dawncaller (healing and '
              'holy damage), then fight down through floors of a stained-glass world: the glass is the '
              'level, the light is the weapon, and the dark is what is chasing you. Skills sit on a bar, '
              'cooldowns are short, and a death costs you the run rather than a save file. It is the '
              'closest thing here to a proper ARPG, and it plays with a keyboard and mouse or with the '
              'on-screen controls on a phone. We build it from its MIT source and serve every byte from '
              'mdnexa.online.'),
        hud=[('Light points', 'score')],
        hint=('Move with W A S D or the arrow keys, aim with the mouse, and fire with the left button; '
              'skills are on 1\u20134 and the bar is clickable. On a phone the joystick and the skill '
              'buttons appear by themselves. Press \u201cPost progress\u201d in the top bar to put your '
              'light points on the shared board.'),
        howto=[
            '<b>Pick a class:</b> Emberblade is the straightforward damage dealer, Prism Warden survives what the depths throw at you, Dawncaller keeps a run alive. All three clear the first depth easily; they diverge deeper down.',
            '<b>Move and aim:</b> W A S D or the arrow keys walk, the mouse points, the left button attacks. Number keys 1\u20134 fire the skills on the bar, and so does clicking them.',
            '<b>Descend:</b> clear the floor, take the loot, find the way down. Each depth is generated fresh, so the layout you learned last run is gone.',
            '<b>Phones:</b> a joystick appears bottom left and the skill bar bottom right; everything in the game is reachable without a keyboard.',
        ],
        tips=[
            'Do not stand in the middle of a pack: the damage in this game comes from being surrounded, not from one big hit.',
            'Elite packs drop the loot that carries a run. Fighting them is optional, and skipping them is why runs stall two depths later.',
            'Keep one defensive skill for the boss room rather than spending it on the way down.',
            'Light points reward depth more than kills, so a careful descent beats farming the first floor.',
        ],
        faq=[
            ('Is Sunforge free?', 'Yes \u2014 free to play, no account, no install. The game and its Three.js build are served from mdnexa.online; nothing is loaded from another site.'),
            ('Who made it?', 'Sunforge is an open-source project by Stas Sorokin (Bles Software), released under the MIT licence. We build it from source, host it here, and keep the author\u2019s licence text and a note on our changes in the game folder.'),
            ('Is it really allowed to host it?', 'Yes. The MIT licence lets anyone use, change and redistribute the code, including commercially, as long as the copyright and licence text travel with it. The game ships its own Three.js and generates its models and textures in code, so there is no separately licensed asset to clear.'),
            ('Does it work on a phone?', 'Yes. The game brings its own touch controls: a joystick at the bottom left and the skill bar at the bottom right. Held upright, the stage takes the whole screen.'),
        ],
        scores_note='Light points: 10 a kill, 100 a depth, 50 a level. The play page reads the run from the game itself and only posts when you press the button.',
        links=[('/play/kilnheart/', 'Kilnheart'), ('/play/ring-battle/', 'Ring Battle'),
               ('/play/tropical-island/', 'Tropical Island'), ('/play/voidsea/', 'Voidsea Odyssey'),
               ('/play/hexgl/', 'HexGL'), ('/play/tower-game/', 'Tower Game')],
    ),

    # ------------------------------------------------------------- Ring Battle
    page(
        slug='ring-battle', title='Ring Battle',
        genre=['Shooter', 'Action'], accent='#62d2ff', accent2='#ff7a7a',
        kicker='Team shooter \u00b7 10 against 10',
        meta_title='Ring Battle \u2014 a free 10v10 browser shooter on Three.js | MD Nexa',
        desc=('Ring Battle is a free sci-fi team shooter that runs in the browser: you plus nine bot '
              'teammates against ten enemies on a ring-shaped map, first to 50 kills, with recharging '
              'shields, a jetpack, a machinegun and a scoped sniper. Open source under the MIT licence, '
              'hosted here. No install, no account, nothing loaded from another site.'),
        og_title='Ring Battle \u2014 ten against ten, first to fifty',
        og_desc='Recharging shields, a jetpack and two weapons. A full bot-driven team shooter in a browser tab.',
        h1='Ring Battle',
        tagline='Ten against ten on a ring-shaped map: you, nine bot teammates, and fifty kills to win it.',
        meta=['1 player', 'Touch &amp; keyboard', '3D \u00b7 team shooter'],
        hero=('Ring Battle is a complete team shooter in a browser tab. You drop into a 10v10 match where '
              'every other player is a bot with its own aim and its own ideas, and the scoreboard '
              'genuinely moves without you: teammates take positions, enemies push the ring, and the '
              'kill feed fills up whether you are shooting or not. Two weapons do the work \u2014 a coil '
              'machinegun for the ring itself and a sniper with a 4x scope for the long sight lines \u2014 '
              'and a jetpack plus recharging energy shields give you a way out of a losing fight. First '
              'team to fifty kills wins, and the match is short enough that losing one is an invitation '
              'to play another. It is open source under the MIT licence, built from its own source and '
              'served entirely from mdnexa.online.'),
        hud=[('Team kills', 'score')],
        hint=('W A S D to move, mouse to look and fire, Space to jump and hold it to jetpack, R to reload, '
              'Q to swap weapons, right button to scope. On a phone: left stick, right drag to aim, and '
              'the FIRE / JUMP / RELOAD buttons. Post your team\u2019s kills from the top bar.'),
        howto=[
            '<b>Move and shoot:</b> W A S D walks, the mouse looks and the left button fires. Space jumps and holding it fires the jetpack; R reloads; Q swaps between the coil gun and the sniper.',
            '<b>Use cover:</b> your shield recharges when you are not being hit, so a fight you break off is a fight you can win later. The ring has towers and terrain for exactly that.',
            '<b>Play the objective:</b> kills decide the match, not time. Pushing with two or three bots beats running in alone, and the bots do push.',
            '<b>Phones:</b> the touch layout is built in \u2014 a stick on the left, drag on the right to aim, and fire, jump, reload and swap buttons on the right.',
        ],
        tips=[
            'The sniper is for the long straight of the ring; inside the towers the coil gun wins every time.',
            'Reload behind cover, never mid-ring: the reload is the moment the bots punish.',
            'Watch the kill feed \u2014 it tells you which side is currently holding the middle, which is where the match is decided.',
            'A jetpack hop over a wall is faster than going around, and it gives you the high ground for the scope.',
        ],
        faq=[
            ('Is Ring Battle free?', 'Yes \u2014 free, no account, no install. The game and its Three.js build are served from mdnexa.online.'),
            ('Do I play against real people?', 'No: the other nineteen players are bots. They move, take cover, jetpack and shoot on their own, so a match plays out even if you stand still.'),
            ('Who made it?', 'Ring Battle is an open-source project by Stas Sorokin (Bles Software), MIT licensed. We build it from source and host it here, keeping the licence text and a note on our changes in the game folder.'),
            ('Does it work on a phone?', 'Yes \u2014 it ships a touch layout: a movement stick, drag-to-aim and fire, jump, reload and swap buttons. Held upright the stage takes the whole screen.'),
        ],
        scores_note='Team kills at the end of a match (the blue score on the scoreboard), posted from the play page.',
        links=[('/play/sunforge/', 'Sunforge'), ('/play/air-war/', 'Aircraft War'),
               ('/play/voidsea/', 'Voidsea Odyssey'), ('/play/hexgl/', 'HexGL'),
               ('/play/kilnheart/', 'Kilnheart'), ('/play/skyline/', 'Skyline Flight')],
    ),

    # ----------------------------------------------------------------- Voidsea
    page(
        slug='voidsea', title='Voidsea Odyssey',
        genre=['Simulation', 'Adventure'], accent='#7fd7ff', accent2='#c58bff',
        kicker='Space exploration \u00b7 fly, land, dive',
        meta_title='Voidsea Odyssey \u2014 a free space exploration game in the browser | MD Nexa',
        desc=('Voidsea Odyssey is a free space-exploration game that runs in the browser: choose a ship, '
              'cross deep-space sectors, thread asteroid fields, land on alien worlds and dive into the '
              'oceans under them. Open source under the MIT licence, hosted here. No install, no account, '
              'nothing loaded from another site.'),
        og_title='Voidsea Odyssey \u2014 the ship that carries your story',
        og_desc='Fly between planets, mine asteroids, land on alien shores and dive beneath them.',
        h1='Voidsea Odyssey',
        tagline='Fly the ship, cross the sector, land on the world, then dive into the ocean underneath it.',
        meta=['1 player', 'Touch &amp; keyboard', '3D \u00b7 space'],
        hero=('Voidsea Odyssey is the rare browser game that keeps changing what you are doing. One moment '
              'you are flying a ship between planets, the next you are threading an asteroid field with '
              'the boost held down, then you are walking an alien shore, and then you are diving under its '
              'ocean in a submersible to see what is down there. Mining, cargo, missions and defences sit '
              'around that loop: the ship earns credits, the credits buy the equipment that gets you '
              'deeper, and the deeper sectors are what the game is really about. Progress is saved in this '
              'browser, so a session can be put down and picked up. It is open source under the MIT '
              'licence, built from its source at /play/voidsea/game/ and served entirely from this domain.'),
        hud=[('Credits', 'score')],
        hint=('Desktop: move the mouse to steer, W and S to fly and brake, A and D to strafe, Shift to '
              'boost. C camera, T target, M mine, L land, X leave the ship, V dive. Phone: drag on the '
              'right half to steer, the floating stick on the left to fly, and the action rail for '
              'everything else.'),
        howto=[
            '<b>Fly:</b> on a keyboard the ship, the explorer and the diver all turn toward the cursor; W and S move you forward and back, A and D strafe, Shift boosts. On a phone, drag on the right half to steer and use the stick on the left to fly.',
            '<b>Do things:</b> C changes camera, T targets what is in front of you, M mines, L lands, X leaves the ship, V dives, B boards again. The action rail on a phone has the same list.',
            '<b>Earn and upgrade:</b> mining and missions pay credits, and credits buy the equipment that reaches further sectors. The cargo hold is limited, so decide what is worth carrying.',
            '<b>Progress is saved:</b> the game writes its state to this browser, so closing the tab does not cost you the sector you reached.',
        ],
        tips=[
            'Mine before you fight: credits buy the defences that make the hostile sectors survivable.',
            'Asteroid fields are a shortcut, not an obstacle course \u2014 hold the boost and steer early rather than late.',
            'Landing and diving pay discoveries, and discoveries are worth more than a full cargo hold.',
            'If a sector keeps killing you, it is usually a missing upgrade rather than a missing skill.',
        ],
        faq=[
            ('Is Voidsea Odyssey free?', 'Yes \u2014 free, no account, no install. The game, its Three.js build and its generated worlds are served from mdnexa.online.'),
            ('How long is it?', 'There is no ending: you fly sectors, mine, land, dive and upgrade for as long as you want. A first upgrade usually takes a few minutes of mining.'),
            ('Who made it?', 'Voidsea Odyssey is an open-source project by Stas Sorokin (Bles Software), MIT licensed. We build it from source, host it here and keep the licence text and a note on our changes in the game folder.'),
            ('Does it work on a phone?', 'Yes. The game has its own touch scheme: a stick on the left to fly, a drag on the right to steer, and buttons for boost and the actions.'),
        ],
        scores_note='Credits in the account, read from the game\u2019s own save state. Post them with the button on the play page.',
        links=[('/play/ring-battle/', 'Ring Battle'), ('/play/air-war/', 'Aircraft War'),
               ('/play/skyline/', 'Skyline Flight'), ('/play/sunforge/', 'Sunforge'),
               ('/play/luminous-lake/', 'Luminous Lake'), ('/play/hexgl/', 'HexGL')],
    ),

    # -------------------------------------------------------- Tropical Island
    page(
        slug='tropical-island', title='Tropical Island',
        genre=['Adventure', 'Exploration'], accent='#ffc95e', accent2='#37d3c8',
        kicker='Exploration \u00b7 palms, lagoons, treasure',
        meta_title='Tropical Island \u2014 a free 3D island exploration game | MD Nexa',
        desc=('Tropical Island is a free third-person exploration game that runs in the browser: palm '
              'groves, lagoons, a volcano and seven hidden shells that open a cave and a treasure. Open '
              'source under the MIT licence, built phones first, hosted here. No install, no account, '
              'nothing loaded from another site.'),
        og_title='Tropical Island \u2014 seven shells, one cave, one treasure',
        og_desc='Walk a sun-soaked island in third person, find the shells, open the cave, take the treasure.',
        h1='Tropical Island',
        tagline='A sun-soaked island you can walk around: palms, lagoons, a volcano and seven shells hiding a cave.',
        meta=['1 player', 'Touch &amp; keyboard', '3D \u00b7 exploration'],
        hero=('Tropical Island is what a browser game looks like when it is built for phones first. You '
              'walk the island in third person, and the whole thing is readable at arm\u2019s length: the '
              'palms cast shadows you can navigate by, the water is shallow enough to wade, the volcano '
              'is a landmark from anywhere, and the sun moves through the day so the same beach looks '
              'different at dusk. The goal is small and clear \u2014 seven shells are hidden around the '
              'island, and finding all of them opens a cave and the treasure inside it. Between shells '
              'there are gulls, crabs and shoals of fish doing their own thing, and a taste of swimming, '
              'climbing and exploring without a timer. Open source under the MIT licence and served '
              'entirely from mdnexa.online.'),
        hud=[('Shells', 'score')],
        hint=('Walk with W A S D or the arrow keys, drag to look around, Space to jump. On a phone, the '
              'joystick is bottom left and the jump button bottom right. Seven shells open the cave; '
              'post your count from the top bar.'),
        howto=[
            '<b>Walk and look:</b> W A S D or the arrow keys, drag the mouse to turn the camera, Space to jump. On a phone the joystick and jump button are already on screen.',
            '<b>Search the island:</b> seven shells are spread across the beaches, the palms, the lagoon and the higher ground. The objective line at the top tells you what you have left.',
            '<b>Swim and climb:</b> the lagoon is swimmable and the slopes are walkable \u2014 the island rarely stops you, it just makes the route longer.',
            '<b>Open the cave:</b> collect all seven shells and the cave unlocks, with the treasure inside it.',
        ],
        tips=[
            'Follow the coastline first: it is the fastest lap of the island and most shells sit near the water.',
            'The volcano is visible from everywhere \u2014 use it as a compass when the palms block the view.',
            'Time of day changes the light, not the island: a shell you missed at noon is easier to spot at dusk.',
            'The objective line names what is left, so check it before you cross the island twice.',
        ],
        faq=[
            ('Is Tropical Island free?', 'Yes \u2014 free, no account, no install, and it runs on a phone as well as a desktop.'),
            ('How long does it take?', 'Seven shells, one cave and a treasure: a first run is around ten minutes, and the island is worth walking afterwards.'),
            ('Who made it?', 'Tropical Island is an open-source project by Stas Sorokin (Bles Software), MIT licensed and built phones first. We build it from source and host it here, with the licence text in the game folder.'),
            ('Does it work on a phone?', 'Yes \u2014 it was built for phones first. Joystick, jump button and camera all have touch controls, and the game takes the whole screen when the phone is held upright.'),
        ],
        scores_note='Shells found out of seven, read from the game itself. The button on the play page posts it.',
        links=[('/play/sunforge/', 'Sunforge'), ('/play/lumen-isles/', 'Lumen Isles'),
               ('/play/voidsea/', 'Voidsea Odyssey'), ('/play/kilnheart/', 'Kilnheart'),
               ('/play/ring-battle/', 'Ring Battle'), ('/play/luminous-lake/', 'Luminous Lake')],
    ),

    # ----------------------------------------------------------------- Skyline
    page(
        slug='skyline', title='Skyline Flight',
        genre=['Simulation', 'Racing'], accent='#9ec4ff', accent2='#ffd28a',
        kicker='Flight simulator \u00b7 ten gates, one runway',
        meta_title='Skyline \u2014 a free browser flight simulator on Three.js | MD Nexa',
        desc=('Skyline is a free flight simulator that runs in the browser: one aircraft, ten gates through '
              'a mountain pass and runway 27 at the end, with pitch, roll and throttle really under your '
              'hands. Open source under the MIT licence, hosted here. No install, no account, nothing '
              'loaded from another site.'),
        og_title='Skyline \u2014 ten gates and a mountain pass',
        og_desc='A cinematic flight simulator in a browser tab: fly the gates, clear the pass, land on 27.',
        h1='Skyline Flight',
        tagline='One aircraft, ten gates, a mountain pass and runway 27 \u2014 and the controls really are controls.',
        meta=['1 player', 'Touch &amp; keyboard', '3D \u00b7 flight'],
        hero=('Skyline is a flight simulator rather than a flying game: the aircraft has a real flight '
              'model, the throttle matters, and the difference between a good pass and a bad one is '
              'airspeed and altitude management rather than reflexes. The mission is short and readable '
              '\u2014 ten gates strung through a mountain pass, then a landing on runway 27 \u2014 and the '
              'camera work is cinematic, with the mountains, the haze and the aircraft itself all built to '
              'be looked at while you fly. It is calm, it is quiet, it is the kind of thing you put on for '
              'ten minutes and end up flying for thirty. Open source under the MIT licence, built from its '
              'source at /play/skyline/game/ and served entirely from mdnexa.online.'),
        hud=[('Minutes in the air', 'score')],
        hint=('W and S change the throttle, the arrow keys pitch and roll, A and D yaw. On a phone, drag '
              'to steer and use the throttle buttons. Fly the ten gates and land on 27; post your time '
              'in the air from the top bar.'),
        howto=[
            '<b>Throttle:</b> W adds power and S takes it away. Without enough airspeed the aircraft stalls; with too much you will overshoot every gate.',
            '<b>Attitude:</b> the arrow keys pitch and roll the aircraft, A and D yaw it. Gentle inputs keep the turns coordinated \u2014 this is a simulator, not an arcade racer.',
            '<b>The mission:</b> ten gates through the pass, then runway 27. The gate ahead is always the one to aim at; the pass decides your altitude for you.',
            '<b>Phones:</b> drag to steer, with the throttle on the on-screen controls. Held upright the stage fills the screen.',
        ],
        tips=[
            'Set the throttle once and trim your altitude with pitch rather than chasing the gates with power.',
            'The pass is wider than it looks from a distance \u2014 aim for the middle of the gap, not the near edge.',
            'On final, airspeed first, runway second: a fast approach floats past 27 every time.',
            'Flying the gates slowly is faster than missing one and turning back.',
        ],
        faq=[
            ('Is Skyline free?', 'Yes \u2014 free, no account, no install. The simulator and its Three.js build are served from mdnexa.online.'),
            ('Is it a real simulator?', 'It has a genuine flight model \u2014 lift, drag, stall, throttle \u2014 but it is tuned to be flown in ten minutes, not studied for ten hours.'),
            ('Who made it?', 'Skyline is an open-source project by Stas Sorokin (Bles Software), MIT licensed. We build it from source, host it here and keep the licence text and a note on our changes in the game folder.'),
            ('Does it work on a phone?', 'Yes: drag to steer and the on-screen throttle work on a touch screen, and the stage fills a phone held upright.'),
        ],
        scores_note='Minutes in the air since you started the flight, posted from the play page \u2014 a flight log rather than a high score.',
        links=[('/play/air-war/', 'Aircraft War'), ('/play/voidsea/', 'Voidsea Odyssey'),
               ('/play/hexgl/', 'HexGL'), ('/play/ring-battle/', 'Ring Battle'),
               ('/play/luminous-lake/', 'Luminous Lake'), ('/play/tropical-island/', 'Tropical Island')],
    ),

    # ----------------------------------------------------------------- Air war
    page(
        slug='air-war', title='Aircraft War',
        genre=['Simulation', 'Action'], accent='#8fd3ff', accent2='#ffa46b',
        kicker='Air combat \u00b7 five against five',
        meta_title='Aircraft War \u2014 a free 5v5 browser air-combat game | MD Nexa',
        desc=('Aircraft War is a free air-combat game that runs in the browser: pick the aircraft class '
              'for both squadrons, launch into a fully autonomous five-versus-five battle and take your '
              'own plane into the middle of it. Open source under the MIT licence, hosted here. No '
              'install, no account, nothing loaded from another site.'),
        og_title='Aircraft War \u2014 five against five, and you fly one of them',
        og_desc='Choose both squadrons, launch, and fight inside a battle that is already happening.',
        h1='Aircraft War',
        tagline='Choose both squadrons, launch, and fly one aircraft inside a five-versus-five battle that runs itself.',
        meta=['1 player', 'Touch &amp; keyboard', '3D \u00b7 air combat'],
        hero=('Aircraft War does something no other game here does: before the fight starts you choose the '
              'aircraft class for both squadrons, so the battle you are about to enter is one you set up. '
              'Then it launches, and the other nine aircraft fly, chase and shoot on their own \u2014 you '
              'are one plane in a formation rather than the whole air force. That changes how it plays: '
              'staying with your wingmen matters, a lone charge into five enemies ends the way you expect, '
              'and the fight moves whether you are in it or not. The flight model is shared with Skyline, '
              'so it feels like flying rather than driving. Open source under the MIT licence, built from '
              'its source and served entirely from mdnexa.online.'),
        hud=[('Minutes in the air', 'score')],
        hint=('W and S set the throttle, the arrow keys pitch and roll, A and D yaw, and the trigger fires. '
              'On a phone drag to steer. Post your time in the air from the top bar.'),
        howto=[
            '<b>Set the battle up:</b> choose the aircraft class for your squadron and for the enemy one before launch \u2014 the matchup you pick is the battle you get.',
            '<b>Fly:</b> W and S for throttle, the arrow keys for pitch and roll, A and D to yaw. Fire with the trigger key; the guns are aimed along the nose, so point first.',
            '<b>Stay with the pack:</b> the other four aircraft in your squadron fight on their own. A two-against-one is winnable, a one-against-three is not.',
            '<b>Phones:</b> drag anywhere to steer, throttle and fire on the on-screen controls. Held upright the stage fills the screen.',
        ],
        tips=[
            'Altitude is a weapon: diving on an enemy from above gives you the shot before they can turn.',
            'A hard turn bleeds speed. Trade altitude for speed rather than pulling the stick until you stall.',
            'Watch your squadron \u2014 the fight moves toward whoever is winning, and following them is usually the right move.',
            'If you are alone with two enemies on your tail, dive out and come back rather than turning into them.',
        ],
        faq=[
            ('Is Aircraft War free?', 'Yes \u2014 free, no account, no install. The game and its Three.js build are served from mdnexa.online.'),
            ('Is the battle scripted?', 'No. All ten aircraft are simulated: they choose targets, manoeuvre and shoot. What you choose before launch is the setup, not the outcome.'),
            ('Who made it?', 'Aircraft War is an open-source project by Stas Sorokin (Bles Software), MIT licensed. We build it from source, host it here and keep the licence text in the game folder.'),
            ('Does it work on a phone?', 'Yes: drag to steer, with throttle and fire on the on-screen controls. Held upright the stage takes the whole screen.'),
        ],
        scores_note='Minutes in the air, posted from the play page \u2014 a flight log rather than a high score.',
        links=[('/play/skyline/', 'Skyline Flight'), ('/play/ring-battle/', 'Ring Battle'),
               ('/play/voidsea/', 'Voidsea Odyssey'), ('/play/hexgl/', 'HexGL'),
               ('/play/sunforge/', 'Sunforge'), ('/play/tower-game/', 'Tower Game')],
    ),

    # ------------------------------------------------------------ Lumen Isles
    page(
        slug='lumen-isles', title='Lumen Isles',
        genre=['Adventure', 'Puzzle'], accent='#c9a7ff', accent2='#6ee7d7',
        kicker='Floating islands \u00b7 twenty wisps',
        meta_title='Lumen Isles \u2014 a free 3D floating-island game in the browser | MD Nexa',
        desc=('Lumen Isles is a free 3D exploration game in a single page: drift between floating islands '
              'at dusk, gather the twenty lost wisps and wake the sky. Open source under the MIT licence, '
              'hosted here with nothing loaded from another site.'),
        og_title='Lumen Isles \u2014 gather the wisps, wake the sky',
        og_desc='Twenty wisps, scattered across floating islands at dusk. A calm, beautiful browser world.',
        h1='Lumen Isles',
        tagline='The wisps have scattered across the floating islands at dusk. Gather all twenty and wake the sky.',
        meta=['1 player', 'Touch &amp; keyboard', '3D \u00b7 exploration'],
        hero=('Lumen Isles is the prettiest thing on this site. It is one HTML file and Three.js, and it '
              'uses them for a single idea: floating islands at dusk, lit from inside, with twenty lost '
              'wisps scattered across them. You drift between the islands, find a wisp, and the sky '
              'answers \u2014 that is the whole loop, and it is enough, because the world is worth looking '
              'at and the islands are arranged so that finding the next wisp is a small act of '
              'navigation rather than a hunt. There is no timer, no death and no fail state: you float, '
              'you collect, and the sky slowly wakes up. It runs on a phone as well as a desktop and it '
              'loads in a second because there is nothing to load but the page and the library. Open '
              'source under the MIT licence, served entirely from mdnexa.online.'),
        hud=[('Wisps', 'score')],
        hint=('Drag to look and steer toward an island, and use the stick or the arrow keys to move. On a '
              'phone both controls are on screen. Post your wisp count from the top bar.'),
        howto=[
            '<b>Drift:</b> drag to look and steer, and move with the stick or the arrow keys. The islands are close enough to hop between without a map.',
            '<b>Collect:</b> the wisps glow against the dusk \u2014 fly into one and it follows you. The counter at the top of the game keeps score out of twenty.',
            '<b>No death, no timer:</b> nothing in this game can end a run, so there is no wrong way to explore it.',
            '<b>Phones:</b> the touch stick and drag-to-look are built in, and the stage fills a phone held upright.',
        ],
        tips=[
            'Look for the glow rather than the island: a wisp is visible from the next island over at dusk.',
            'The islands rise as you go, so the last wisps are usually higher than the first.',
            'There is no hurry \u2014 the sky only changes when you find one, and it is worth watching when it does.',
        ],
        faq=[
            ('Is Lumen Isles free?', 'Yes \u2014 free, no account, no install, and it is served entirely from mdnexa.online.'),
            ('Is there a fail state?', 'No. There is no timer, no health and nothing that can end a run: twenty wisps and a sky that wakes up.'),
            ('Who made it?', 'Lumen Isles is an open-source project by Stas Sorokin (Bles Software), MIT licensed, written as one HTML file plus Three.js. We host it here and keep the licence text in the game folder.'),
            ('Does it work on a phone?', 'Yes \u2014 touch controls are built in and the game takes the whole screen when the phone is held upright.'),
        ],
        scores_note='Wisps gathered out of twenty, read from the game\u2019s own counter. Post it with the button on the play page.',
        links=[('/play/luminous-lake/', 'Luminous Lake'), ('/play/tropical-island/', 'Tropical Island'),
               ('/play/sky-isles/', 'Sky Isles'), ('/play/kilnheart/', 'Kilnheart'),
               ('/play/tiny-world/', 'TinyWorld'), ('/play/sunforge/', 'Sunforge')],
    ),

    # --------------------------------------------------------- Luminous Lake
    page(
        slug='luminous-lake', title='Luminous Lake',
        genre=['Simulation', 'Exploration'], accent='#8fe0ff', accent2='#ffce8a',
        kicker='A lake you can cross \u00b7 weather, light, wildlife',
        meta_title='Luminous Lake \u2014 a free cinematic 3D lake in the browser | MD Nexa',
        desc=('Luminous Lake is a free 3D world that runs in the browser: a mountain lake with physical '
              'water, a boat, weather you can change, a day cycle and wildlife under the surface. Open '
              'source under the MIT licence, hosted here. No install, no account, nothing loaded from '
              'another site.'),
        og_title='Luminous Lake \u2014 a mountain lake, and the weather is yours',
        og_desc='Physical water, a boat, fish below and a day you can move through. Built with WebGL and WebGPU.',
        h1='Luminous Lake',
        tagline='A mountain lake with real water, a boat, fish underneath, and the weather under your hand.',
        meta=['1 player', 'Touch &amp; keyboard', '3D \u00b7 lake'],
        hero=('Luminous Lake is not a game you win; it is a place you visit. There is a mountain lake with '
              'physical water \u2014 refraction, depth, foam, the works \u2014 a boat you can take across it, '
              'forest around the shore, fish that move under the surface, and a time of day and weather '
              'you can set yourself. The light is the point: golden hour on that water is the reason the '
              'thing exists, and the day cycle moves through it while you sit in the boat. It is built '
              'with WebGPU and falls back to WebGL on any machine that does not have it, which is most of '
              'them, so it runs on a mid-range laptop and on a phone. Open source under the MIT licence, '
              'served entirely from mdnexa.online.'),
        hud=[('Minutes at the lake', 'score')],
        hint=('Drag to look, and use the on-screen panel to move the time of day, the weather and the wind. '
              'On a phone the panel is a bottom sheet and the stage fills the screen.'),
        howto=[
            '<b>Look around:</b> drag to turn the camera; the lake and the forest are meant to be looked at, and the camera is the main control.',
            '<b>Change the world:</b> the panel moves the time of day, the weather, the wind and how calm the water is. Golden hour is the one to see first.',
            '<b>Take the boat:</b> the boat crosses the lake, and under it the fish and the weed are modelled rather than painted on.',
            '<b>Phones:</b> the panel becomes a bottom sheet and the world fills the screen \u2014 on a phone it will pick WebGL automatically.',
        ],
        tips=[
            'Set the time to golden hour and the weather to clear before you decide what the lake looks like \u2014 it is a different world at dusk.',
            'Rain changes the surface more than the sky: watch the water rather than the clouds.',
            'Low wind gives you reflections; high wind gives you a surface worth watching in motion.',
        ],
        faq=[
            ('Is Luminous Lake a game?', 'It is a world rather than a challenge: a lake to cross, weather to set and light to watch. Nothing here can be lost.'),
            ('Is Luminous Lake free?', 'Yes \u2014 free, no account, no install, served entirely from mdnexa.online.'),
            ('Does it need a fast computer?', 'No. It tries WebGPU first and falls back to WebGL2 automatically, and it lowers its own quality if frames start to slip, so mid-range laptops and phones are fine.'),
            ('Who made it?', 'Luminous Lake is an open-source project by Stas Sorokin (Bles Software), MIT licensed. We build it from source, host it here and keep the licence text in the game folder.'),
        ],
        scores_note='Minutes you spent at the lake in this session, posted from the play page. It is a place, not a contest \u2014 the number is just how long you stayed.',
        links=[('/play/lumen-isles/', 'Lumen Isles'), ('/play/tropical-island/', 'Tropical Island'),
               ('/play/tiny-world/', 'TinyWorld'), ('/play/sky-isles/', 'Sky Isles'),
               ('/play/skyline/', 'Skyline Flight'), ('/play/voidsea/', 'Voidsea Odyssey')],
    ),

    # ------------------------------------------------------------------ HexGL
    page(
        slug='hexgl', title='HexGL',
        genre=['Racing', 'Action'], accent='#4ee2ff', accent2='#ff6ec7',
        kicker='Anti-gravity racing \u00b7 beat the lap',
        meta_title='HexGL \u2014 a free futuristic racing game in the browser | MD Nexa',
        desc=('HexGL is a free futuristic racing game that runs in the browser: an anti-gravity ship, a '
              'city track in the sky, boost pads and a lap time worth chasing. Open source under the MIT '
              'licence, hosted here with a shared leaderboard. No install, no account, nothing loaded from '
              'another site.'),
        og_title='HexGL \u2014 an anti-gravity racer in a browser tab',
        og_desc='Thread the skyline at speed, bank the corners, and chase the lap time.',
        h1='HexGL',
        tagline='An anti-gravity ship, a city track in the sky, and a lap time that is the whole point.',
        meta=['1 player', 'Touch &amp; keyboard', '3D \u00b7 racing'],
        hero=('HexGL is the browser racing game other browser racing games are measured against. It is a '
              'WipEout-shaped anti-gravity racer: a low ship, a track suspended over a city, boost pads '
              'that reward a clean line, and a lap timer that does not care how good it looked. The '
              'handling is the interesting part \u2014 the ship banks and slides, and the difference '
              'between a fast lap and a slow one is how little you brake. It has been around long enough '
              'to feel like a small piece of web history, and it still runs better than most of what '
              'replaced it. Open source under the MIT licence by Thibaut Despoulain, served entirely from '
              'mdnexa.online.'),
        hud=[('Lap points', 'score'), ('Fastest lap', 'kills')],
        hint=('Arrow keys or W A S D to steer and accelerate, Shift to boost, Space to brake. On a phone '
              'drag to steer and tap to accelerate. Post your lap from the top bar.'),
        howto=[
            '<b>Fly the ship:</b> the arrow keys or W A S D steer and accelerate, Shift uses the boost and Space is the air brake. The ship slides, so steer a little earlier than you think.',
            '<b>Boost pads:</b> the glowing strips on the track give you speed for free. Taking them costs a tighter line, which is the trade the game is built on.',
            '<b>Laps:</b> the timer resets every lap. A clean lap is worth more than a fast sector, and the board is scored on your best one.',
            '<b>Phones:</b> the game has a touch controller built in \u2014 drag to steer and tap to accelerate.',
        ],
        tips=[
            'Brake before the corner, not in it: the ship loses far more speed sliding than it does slowing.',
            'Boost pads are on the racing line for a reason \u2014 aim for them and the corner usually follows.',
            'The first lap is for learning where the track goes; the second is where a time happens.',
            'On a phone, small drags are faster than big ones: the ship keeps turning after you stop.',
        ],
        faq=[
            ('Is HexGL free?', 'Yes \u2014 free, no account, no install, and every file is served from mdnexa.online.'),
            ('Why does it look older than the other games?', 'It is older: HexGL was written in 2013 and it is still one of the best browser racers made. We host it as it is, with its own licence text.'),
            ('Who made it?', 'HexGL is an open-source project by Thibaut Despoulain, MIT licensed. We host the public release at /play/hexgl/game/ and keep its licence in the same folder.'),
            ('Does it work on a phone?', 'Yes \u2014 it ships a touch controller and an orientation controller, and the stage fills a phone held upright.'),
        ],
        scores_note='Lap points: 600000 divided by your best lap in seconds, so a 40-second lap is 15000. Read from the game\u2019s own timer when the lap completes.',
        links=[('/play/night-circuit/', 'Night Circuit'), ('/play/turbo-drift/', 'Turbo Drift'),
               ('/play/air-war/', 'Aircraft War'), ('/play/skyline/', 'Skyline Flight'),
               ('/play/ring-battle/', 'Ring Battle'), ('/play/sunforge/', 'Sunforge')],
    ),

    # ------------------------------------------------------------- Tower Game
    page(
        slug='tower-game', title='Tower Game', ratio='2/3',
        genre=['Puzzle', 'Action'], accent='#ff735c', accent2='#ffd166',
        kicker='One tap \u00b7 stack the tower',
        meta_title='Tower Game \u2014 a free one-tap tower builder | MD Nexa',
        desc=('Tower Game is a free one-tap tower builder that runs in the browser: drop each floor at the '
              'right moment, land it perfectly for double points, and keep the tower standing. Open source '
              'under the MIT licence, hosted here with a shared leaderboard. No install, no account, '
              'nothing loaded from another site.'),
        og_title='Tower Game \u2014 one tap, one tower, three hearts',
        og_desc='Time the drop, land it perfect, and see how high you can build before the tower falls.',
        h1='Tower Game',
        tagline='One tap drops a floor. Land it perfect for double points \u2014 and keep the tower standing.',
        meta=['1 player', 'One tap', '2D \u00b7 stacking'],
        hero=('Tower Game is the simplest idea here and one of the hardest to put down. A floor swings '
              'back and forth above the tower; you tap, it drops, and what matters is how close to the '
              'edge it lands. A clean stack is 25 points, a perfect one is 50, consecutive perfects add '
              'another 25 each time \u2014 and you only have three hearts, one for every floor that '
              'misses. That is the entire game, and the reason it works is that the tower gets harder to '
              'look at as it gets taller: the floors narrow, the swing gets faster, and a perfect stack '
              'becomes a thing you feel rather than see. It is two-dimensional, it is touch-first, and it '
              'loads instantly. Open source under the MIT licence by iamkun, served entirely from '
              'mdnexa.online.'),
        hud=[('Score', 'score')],
        hint=('Tap the screen, click, or press Space to drop the floor. Perfect stacks are worth double and '
              'chain. Three misses and the tower comes down \u2014 post your score from the top bar.'),
        howto=[
            '<b>Drop a floor:</b> tap anywhere, click, or press Space. The floor falls from wherever it is swinging, so the timing is the whole skill.',
            '<b>Score:</b> 25 points for a clean stack, 50 for a perfect one, and each consecutive perfect adds another 25. Floors count as points and as height.',
            '<b>Three hearts:</b> a floor that misses the tower costs one, and the run ends when they are gone. The tower does not fall over, it just gets narrower.',
            '<b>Phones:</b> one tap is the entire control scheme, and the game is drawn at phone shape rather than letterboxed into it.',
        ],
        tips=[
            'Watch the gap between the floor and the tower edge, not the floor itself \u2014 the swing is easier to judge relative to what is already standing.',
            'Slow, small corrections beat one big lunge: the floor only has to touch.',
            'Perfects chain, so a run of them is worth far more than the same number of clean stacks.',
            'As the tower narrows, a safe clean stack keeps the run alive; chasing perfects is what ends good runs.',
        ],
        faq=[
            ('Is Tower Game free?', 'Yes \u2014 free, no account, no install, and it loads in a second because it is a canvas game with its own assets.'),
            ('Is it the same as the imported Tower Game?', 'It is the same game, now built and served from this site rather than linked to somebody else\u2019s page, with our shared board and rating on top.'),
            ('Who made it?', 'Tower Game is an open-source project by iamkun and contributors, MIT licensed. We host it at /play/tower-game/game/ and keep the licence text in the same folder.'),
            ('Does it work on a phone?', 'Yes \u2014 it is a one-tap game built for touch screens, and the stage is drawn at phone shape.'),
        ],
        scores_note='The game\u2019s own score: 25 a floor, 50 a perfect, plus 25 for each consecutive perfect. Posted from the play page.',
        links=[('/play/neon-stack/', 'Neon Stack'), ('/play/sky-hop/', 'Sky Hop'),
               ('/play/2048/', '2048'), ('/play/brick-breaker/', 'Brick Breaker'),
               ('/play/gravity-well/', 'Gravity Well'), ('/play/kilnheart/', 'Kilnheart')],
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
