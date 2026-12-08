#!/usr/bin/env python3
"""Batch 28: ten more open-source games, all served from this site.

Chosen for the same reason as batch 27: real games with a name, a licence that
allows hosting, and enough depth to keep playing. Every one is somebody else's
work, served from play/<slug>/game/ with its licence and upstream note.
"""

from games import EN

SOURCES = {
    'q1k3': ('https://github.com/phoboslab/q1k3', 'Dominic Szablewski', 'MIT'),
    'underrun': ('https://github.com/phoboslab/underrun', 'Dominic Szablewski', 'MIT'),
    'minipunk': ('https://github.com/codyebberson/js13k-minipunk', 'Cody Ebberson', 'MIT'),
    'six-and-seven': ('https://github.com/Rybar/JS13K2024', 'Jerome Lecomte', 'MIT'),
    'highway-404': ('https://github.com/herebefrogs/highway-404', 'Jerome Lecomte', 'MIT'),
    'complicit': ('https://github.com/ElementalSystems/complicit', 'Elemental Systems', 'MIT'),
    'dead-again': ('https://github.com/sanojian/js13k_2022', 'Jonas Olmstead and Jesper Rasmussen', 'MIT'),
    'space-huggers': ('https://github.com/KilledByAPixel/SpaceHuggers', 'Frank Force', 'GPL-3.0'),
    'submersible': ('https://github.com/herebefrogs/submersible-warship-2063', 'Jerome Lecomte', 'MIT'),
    'antimatter-dimensions': ('https://github.com/IvarK/AntimatterDimensionsSourceCode',
                              'Ivar K and contributors', 'MIT'),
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
        'scores_label': 'Time on the board',
        'scores_note': ('Minutes played on this visit. %s keeps its own score inside the game, '
                        'so this board counts time and says so.' % kw['title']),
        'hud': [], 'hint': '',
        'links': [],
    })
    g.update(kw)
    return g


CSS = ('.bx-frame{display:block;width:100%;height:100%;border:0;background:#05060c}'
       '.bx .stage,.bx .frame{height:min(80vh,760px)}'
       '.pstage.bx{max-width:calc(100vw - 24px);margin-inline:auto}')

# These are responsive JS13k apps: give them the window height, and let them
# fill the whole screen in fullscreen instead of a letterboxed 4:3 pane.
TALL = ('.pstage.bx{aspect-ratio:auto;height:min(84dvh,820px);max-height:none}'
        '.pstage.bx .bx-frame{height:100%}'
        '.pshell:fullscreen .pstage.bx{width:100vw;height:100dvh;max-width:none;'
        'max-height:none;aspect-ratio:auto;border-radius:0}')


GAMES = [

    # --------------------------------------------------------------------- Q1K3
    page(
        slug='q1k3', title='Q1K3', tall=True, ratio='16/9',
        genre=['Shooter', 'Action'], accent='#e8442c', accent2='#f3d9a4',
        kicker='Shooter \u00b7 a real FPS in 13 kB \u00b7 mouse + keyboard',
        meta_title='Q1K3 \u2014 a full first-person shooter in the browser | MD Nexa',
        desc=('Q1K3 is a complete arena shooter squeezed into 13 kilobytes: two levels, three '
              'weapons, enemies that hunt you through the dark, and dynamic lighting from the '
              'torch in your hand. Runs in the browser with no install and no account.'),
        og_title='Q1K3 \u2014 the 13 kB first-person shooter',
        og_desc='Two levels, three weapons, and a torch. An entire FPS in less time than a page load.',
        h1='Q1K3',
        tagline='A whole first-person shooter in thirteen kilobytes: two maps, three guns, and enemies that hear you.',
        meta=['1 player', 'Mouse + keyboard', 'FPS \u00b7 two levels'],
        hero=('Every year the js13kGames contest asks for a game in 13 kilobytes, and every year '
              'somebody answers with something that should not fit. Q1K3 is that answer for 2021: '
              'a proper first-person shooter with two hand-built levels, a nail gun, a grenade '
              'launcher and a plasma rifle, and enemies that come at you in the dark because your '
              'only light is a torch that swings as you walk.\n\n'
              'It is short by design \u2014 this is a demo of what fits in the space, not a campaign '
              '\u2014 but it plays like a Quake map: strafe, circle the ogre, watch the door behind '
              'you. The whole game is smaller than the picture on this page.'),
        hint='Click the game to lock the mouse and start shooting. WASD to move, mouse to look, click to fire, 1\u20133 for weapons, Shift to run.',
        howto=[
            '<b>Click to start, then move.</b> WASD or the arrow keys, mouse to look around; the page captures your pointer, so Esc lets you out again.',
            '<b>Fire and switch.</b> Left click shoots, 1, 2 and 3 pick a weapon, and each one has its own ammo you have to find on the map.',
            '<b>Light is a weapon and a risk.</b> Your torch is how you see the corridors and also how the enemies see you \u2014 the same trick the old shooters used.',
            '<b>Pick up everything.</b> Health, nails, grenades and keys are scattered through both levels; the second level does not open until you have cleared the first.',
        ],
        tips=[
            'Keep moving sideways. Standing still to aim is the fastest way to lose half your health in this game.',
            'The nail gun is accurate and cheap \u2014 use it for the small enemies and save grenades for groups.',
            'Listen before you turn a corner: the audio tells you which side an enemy is coming from.',
            'If a room goes quiet, look up. Several fights start with something dropping in from above.',
        ],
        faq=[
            ('Is this really a whole game in 13 kB?', 'It is the compressed size of the entry: the whole build, the maps, the models and the sound fit inside 13,312 bytes. The unpacked page is a little larger because the code unpacks itself when it loads.'),
            ('How many levels are there?', 'Two, both complete, with an ending. It is a demo of the format rather than a long campaign.'),
            ('Does it work on a phone?', 'No. It needs a mouse and keyboard \u2014 the game captures the pointer and uses keys 1, 2 and 3. Play it on a computer.'),
            ('Who made it?', 'Dominic Szablewski (phoboslab), a well-known game developer, wrote it for js13kGames 2021 and published the source under the MIT licence. We host his own build unchanged.'),
        ],
        links=[('/play/underrun/', 'Underrun'), ('/play/space-huggers/', 'Space Huggers'),
               ('/play/delta-strike/', 'Delta Strike'), ('/play/void-patrol/', 'Void Patrol'),
               ('/play/minipunk/', 'MINIPUNK'), ('/play/complicit/', 'Complicit')],
    ),

    # ------------------------------------------------------------------ UNDERRUN
    page(
        slug='underrun', title='Underrun', tall=True,
        genre=['Shooter', 'Action'], accent='#ffb000', accent2='#4de1c1',
        kicker='Twin-stick shooter \u00b7 60 seconds a floor \u00b7 mouse + keyboard',
        meta_title='Underrun \u2014 a twin-stick shooter in a dying machine | MD Nexa',
        desc=('Underrun is a twin-stick shooter set inside a failing computer: clear a floor of '
              'spiders, sentries and CPUs before the clock runs out, grab what the room drops, '
              'and go deeper. Mouse aims, WASD moves, no install.'),
        og_title='Underrun \u2014 shoot your way down the machine',
        og_desc='A timer, a floor full of enemies, and a way down. Twin-stick shooting at its tightest.',
        h1='Underrun',
        tagline='A floor, a timer, and something with too many legs. Clear the room and take the lift down.',
        meta=['1 player', 'Mouse + keyboard', 'Twin-stick shooter'],
        hero=('You are a program with a gun inside a machine that is falling apart, and every floor '
              'gives you a minute or so before the lights go out. Spiders crawl at you, sentries '
              'fire in patterns you have to read, and the CPU at the end of each floor takes real '
              'work to bring down.\n\n'
              'What makes it stick is the rhythm: shoot, dodge, collect, decide whether to spend '
              'the last ten seconds on health or on the exit. It was written by the same developer '
              'as Q1K3 for a game jam, and it plays like a much bigger game than its size suggests.'),
        hint='WASD to move, mouse to aim and shoot, Space for a boost. Read the floor number at the top.',
        howto=[
            '<b>Move and shoot separately.</b> WASD moves, the mouse aims and fires; keep circling so nothing can line up on you.',
            '<b>Watch the timer, not the enemies.</b> Each floor ends when the clock does. If you are still alive but not at the exit, you lose the run.',
            '<b>Collect drops.</b> Enemies leave health and upgrades; pick them up before you take the lift, they do not follow you down.',
            '<b>Learn the sentry patterns.</b> Every enemy type fires in a fixed shape. Once you can see the shape, walking between the shots is easy.',
        ],
        tips=[
            'Kill the small enemies first \u2014 they are what actually drains your health while you fight the big one.',
            'Do not hoard health packs. A full bar at the exit is wasted; a full bar on the next floor is a run.',
            'The boost is a dodge, not a sprint. Use it through a wall of bullets and then keep moving.',
            'When the timer gets under ten seconds, stop fighting and go to the exit. The score does not care how many enemies are left.',
        ],
        faq=[
            ('How long is a run?', 'A few minutes for a good player, and most runs end early. Floors get harder and the clock does not get longer.'),
            ('Is there an end?', 'It is an endless descent: the floors keep coming until you die. The game keeps your own score inside the frame.'),
            ('Does it work on a phone?', 'Not this one. It needs a mouse to aim and a keyboard to move.'),
            ('Who made it?', 'Dominic Szablewski (phoboslab) released it under the MIT licence. We serve the version from his repository, using the development page that loads the game\u2019s own source files.'),
        ],
        links=[('/play/q1k3/', 'Q1K3'), ('/play/space-huggers/', 'Space Huggers'),
               ('/play/dead-again/', 'Dead Again'), ('/play/delta-strike/', 'Delta Strike'),
               ('/play/void-patrol/', 'Void Patrol'), ('/play/minipunk/', 'MINIPUNK')],
    ),

    # ------------------------------------------------------------------ MINIPUNK
    page(
        slug='minipunk', title='MINIPUNK', tall=True,
        genre=['Action', 'Shooter'], accent='#ff3d81', accent2='#39d5ff',
        kicker='Action \u00b7 clear the megacorp \u00b7 mouse + keyboard',
        meta_title='MINIPUNK \u2014 a neon 3D action game in the browser | MD Nexa',
        desc=('MINIPUNK is a short 3D action game about shutting down an evil megacorp: neon '
              'corridors, robots that shoot back, and a shotgun. Runs in the browser, no install, '
              'no account.'),
        og_title='MINIPUNK \u2014 a small game about a big corporation',
        og_desc='Neon corridors, angry robots, one shotgun. A complete 3D action game in a few hundred kilobytes.',
        h1='MINIPUNK',
        tagline='A tiny 3D shooter with a big corporation to shut down, built in a weekend and polished like a product.',
        meta=['1 player', 'Mouse + keyboard', 'Short 3D campaign'],
        hero=('MINIPUNK came out of a game jam and looks like it did not: hard neon edges, bloom, a '
              'shotgun that feels heavy, and a megacorp logo on every wall you get to break. You '
              'move through a small complex, clear rooms of robots and turrets, and reach the thing '
              'at the top that runs it all.\n\n'
              'It is short \u2014 one sitting \u2014 but every room is designed rather than generated, '
              'and the shooting is better than most full-size indie shooters. It is the best answer '
              'to "can a browser game feel like a real game?" in this batch.'),
        hint='Click to start. WASD to move, mouse to look and fire, Space to jump, Shift to run.',
        howto=[
            '<b>Click to lock the mouse.</b> WASD moves, mouse looks, click fires; Esc releases the pointer.',
            '<b>Keep the shotgun fed.</b> Reload between rooms, not during one \u2014 the robots close distance fast.',
            '<b>Jump to dodge.</b> The turrets aim at where you are, not where you will be; a jump sideways breaks the line.',
            '<b>Look for the way up.</b> The complex is a small maze. If a room is cleared and a door is still shut, the switch is nearby.',
        ],
        tips=[
            'Shoot the flying ones first. They are the only enemies that can hit you from above cover.',
            'Doors open on proximity, so clear a room before you walk into the next one.',
            'The health pickups glow. If you are at full health, leave them and come back after the next fight.',
            'Play it in one sitting: there is no save, and the last room is the one that needs practice.',
        ],
        faq=[
            ('How long is MINIPUNK?', 'One short campaign, roughly twenty to thirty minutes for a first run. It is a jam game that was finished rather than expanded.'),
            ('Is there a story?', 'Enough of one: a megacorp, a facility, and a reason to shoot everything in it. The game tells it with signs and logos rather than cutscenes.'),
            ('Does it work on a phone?', 'No \u2014 it needs a mouse and keyboard.'),
            ('Who made it?', 'Cody Ebberson wrote it for js13kGames and published the source under the MIT licence. It is served from his repository unchanged.'),
        ],
        links=[('/play/q1k3/', 'Q1K3'), ('/play/underrun/', 'Underrun'),
               ('/play/space-huggers/', 'Space Huggers'), ('/play/hexgl/', 'HexGL'),
               ('/play/city-builder/', 'City Builder'), ('/play/complicit/', 'Complicit')],
    ),

    # ------------------------------------------------------------- SIX AND SEVEN
    page(
        slug='six-and-seven', title='Six and Seven', tall=True,
        genre=['Action', 'Shooter'], accent='#8bd450', accent2='#f2c14e',
        kicker='Dungeon shooter \u00b7 light the torches \u00b7 keyboard',
        meta_title='Six and Seven \u2014 a dungeon shooter about light | MD Nexa',
        desc=('Six and Seven is a twin-stick dungeon shooter with a twist: you are not there to kill '
              'everything, you are there to light the torches \u2014 and the gremlins keep putting '
              'them out. Free in the browser, no install.'),
        og_title='Six and Seven \u2014 keep the torches lit',
        og_desc='A dungeon shooter where the objective is light, and the enemies are the ones blowing it out.',
        h1='Six and Seven',
        tagline='Six torches, seven floors of gremlins, and every one of them would rather put the lights out than fight you.',
        meta=['1 player', 'Keyboard', 'Dungeon shooter'],
        hero=('Most dungeon shooters ask you to clear a room. This one asks you to light it. Each floor '
              'has torches that have gone out, gremlins that run for them the moment your back is '
              'turned, and a dark that gets more dangerous the longer you leave it.\n\n'
              'It was made for js13kGames 2024 and it is the most original idea in this batch: a '
              'shooter where the score is light rather than kills, and where chasing the last gremlin '
              'across a dark room is a genuinely bad idea.'),
        hint='Press M or Space to start. Move with WASD or the arrows, aim and fire with the mouse or the keys shown on screen.',
        howto=[
            '<b>Start the game, then read the floor.</b> M or Space begins; the first room shows you which torches are out.',
            '<b>Light the torches.</b> Walk to a dark torch and it relights. That is the objective \u2014 killing is only how you buy time.',
            '<b>Watch the gremlins.</b> They target torches, not you. A gremlin that reaches a lit torch puts it out and you have to go back.',
            '<b>Finish the floor.</b> When every torch on the floor is lit, the way down opens and the next one starts harder.',
        ],
        tips=[
            'Light the torches farthest from the door first: that is where the gremlins spawn.',
            'Do not chase a gremlin into an unlit room. Fight it at the edge of the light instead.',
            'Leave one enemy alive and light the rest \u2014 the floor ends when the torches are lit, not when the room is empty.',
            'Learn the reload rhythm. Running out mid-room is what gets you killed, not the enemies themselves.',
        ],
        faq=[
            ('What kind of game is this?', 'A top-down dungeon shooter with an objective other than killing: relight every torch on the floor before the gremlins put them out again.'),
            ('Is there an end?', 'It is a run-based game \u2014 keep going down until you lose. The game keeps its own score inside the frame.'),
            ('Does it work on a phone?', 'Partly: it draws at a fixed retro resolution and the controls are keyboard-first. It is best on a computer.'),
            ('Who made it?', 'Jerome Lecomte built it for js13kGames 2024 and published the source under the MIT licence. We built it from his code with the project\u2019s own build script.'),
        ],
        links=[('/play/q1k3/', 'Q1K3'), ('/play/space-huggers/', 'Space Huggers'),
               ('/play/underrun/', 'Underrun'), ('/play/highway-404/', 'Highway 404'),
               ('/play/dead-again/', 'Dead Again'), ('/play/complicit/', 'Complicit')],
    ),

    # --------------------------------------------------------------- HIGHWAY 404
    page(
        slug='highway-404', title='Highway 404', tall=True,
        genre=['Racing', 'Arcade'], accent='#ff7a1a', accent2='#6fd3ff',
        kicker='Arcade racer \u00b7 the road is disappearing \u00b7 keyboard',
        meta_title='Highway 404 \u2014 survive a road that deletes itself | MD Nexa',
        desc=('Highway 404 is a one-button-free arcade racer where the road breaks apart behind you: '
              'steer between lanes, dodge the holes, and keep going while the highway deletes '
              'itself. Free in the browser, no install.'),
        og_title='Highway 404 \u2014 the road runs out behind you',
        og_desc='A highway that falls apart as you drive it. Keep the car on the tarmac.',
        h1='Highway 404',
        tagline='A highway that deletes itself behind you, and a car that has to stay on what is left.',
        meta=['1 player', 'Arrow keys', 'Endless arcade racer'],
        hero=('The premise is one line long and it works: the road you are driving on is being erased '
              'from behind, section by section, and the only way to stay on it is to keep moving '
              'forward into parts that have not broken yet.\n\n'
              'Highway 404 was made for js13kGames and plays like the arcade racers of the eighties '
              '\u2014 fixed lanes, pixel art, a score that climbs faster than your reactions. The '
              'deleting road turns a simple lane-change game into a countdown you can see in the '
              'mirror.'),
        hint='Arrow keys or A and D to change lane, up and down to speed up and slow down. Do not stop.',
        howto=[
            '<b>Keep the car on the road.</b> Left and right change lane; up and down change speed. The road behind you is being removed.',
            '<b>Dodge the holes.</b> Gaps in the tarmac are the main danger. At speed you will meet them in a second or less.',
            '<b>Collect what is on the road.</b> Question-mark boxes and pickups are worth points; missing them is not fatal, hitting a hole is.',
            '<b>Watch the timer.</b> The run ends when the road under you is gone, not when you crash \u2014 so speed is a trade: more points, less time to react.',
        ],
        tips=[
            'Drive one lane ahead of the gap, not into it. Look at the top of the screen, not at the car.',
            'Speeding up is how you score; slowing down is how you survive. Alternate rather than holding either.',
            'On a straight with no holes, take the middle lane \u2014 it gives you two escape routes.',
            'The game is generous on the first minute and ruthless after that. Bank a good score early.',
        ],
        faq=[
            ('How do I play?', 'Arrow keys or A/D to steer, up and down for speed. The road behind you disappears, so the only real rule is keep going.'),
            ('Is it endless?', 'Yes \u2014 one run, no levels, until the road runs out. The score is kept inside the game.'),
            ('Does it work on a phone?', 'It is built for a keyboard. It will load on a phone, but the controls are made for arrow keys.'),
            ('Who made it?', 'Jerome Lecomte made it for js13kGames and published it under the MIT licence. We serve his own submission build unchanged.'),
        ],
        links=[('/play/outrun-racer/', 'OutRun Racer'), ('/play/turbo-drift/', 'Turbo Drift'),
               ('/play/night-circuit/', 'Night Circuit'), ('/play/neon-runner/', 'Neon Runner'),
               ('/play/six-and-seven/', 'Six and Seven'), ('/play/submersible/', 'Submersible Warship')],
    ),

    # ----------------------------------------------------------------- COMPLICIT
    page(
        slug='complicit', title='Complicit', tall=True,
        genre=['Shooter', 'Action'], accent='#b6e34b', accent2='#ff4d6d',
        kicker='Arena shooter \u00b7 three zones \u00b7 keyboard + mouse',
        meta_title='Complicit \u2014 an arena shooter with three difficulty zones | MD Nexa',
        desc=('Complicit is a top-down arena shooter with three hand-made zones: a tutorial, a wall of '
              'bullets, and a short brutal one for people who have already finished the first two. '
              'Free in the browser, no install.'),
        og_title='Complicit \u2014 three zones, one glitch',
        og_desc='Fight through three arenas, then find the glitch that turns it into bullet hell.',
        h1='Complicit',
        tagline='Three arenas, one glitch in the system, and a difficulty curve that starts friendly and stops being friendly.',
        meta=['1 player', 'Mouse + keyboard', 'Three zones'],
        hero=('Complicit gives you three zones and tells you exactly what each one is: the first teaches '
              'you the glitch, the second fills the screen with bullets, the third is the short nasty '
              'one for people who thought the second was fine.\n\n'
              'It is an arena shooter in the old sense \u2014 you move, you dash, you shoot, and the '
              'arena itself is the puzzle. The "glitch" is the hook: a mechanic that starts as a '
              'curiosity and ends up being the only way through the last zone.'),
        hint='Use the mouse to aim and fire, WASD to move. Pick a zone with the three buttons on the title screen.',
        howto=[
            '<b>Pick a zone.</b> Alpha teaches the glitch, Beta adds the bullet patterns, Omega is the short hard one.',
            '<b>Aim with the mouse, move with WASD.</b> Standing still is death in every zone after the first.',
            '<b>Use the glitch.</b> It is the mechanic the whole game is built around; the tutorial zone exists to make you try it.',
            '<b>Clear the arena.</b> Each zone ends when the arena is empty. There is no timer, only your health.',
        ],
        tips=[
            'Circle the arena rather than crossing it: enemies cluster where you were, not where you are.',
            'In Beta, watch the gaps between bullet patterns rather than the bullets themselves.',
            'Do not enter Omega until you can finish Beta without losing half your health.',
            'The glitch is stronger when you are moving. Learn to trigger it mid-dash.',
        ],
        faq=[
            ('What is the glitch?', 'It is the game\u2019s central mechanic, introduced in the first zone. Finding out what it does is the tutorial.'),
            ('How long is it?', 'Three short zones \u2014 ten minutes for the first two, and as long as it takes to survive the third.'),
            ('Does it work on a phone?', 'No. It is mouse and keyboard.'),
            ('Who made it?', 'Elemental Systems made it for js13kGames and published the source under the MIT licence. We serve their release build unchanged.'),
        ],
        links=[('/play/q1k3/', 'Q1K3'), ('/play/underrun/', 'Underrun'),
               ('/play/minipunk/', 'MINIPUNK'), ('/play/dead-again/', 'Dead Again'),
               ('/play/space-huggers/', 'Space Huggers'), ('/play/six-and-seven/', 'Six and Seven')],
    ),

    # ---------------------------------------------------------------- DEAD AGAIN
    page(
        slug='dead-again', title='Dead Again', tall=True,
        genre=['Shooter', 'Action'], accent='#c1121f', accent2='#f0e6d2',
        kicker='Top-down survival \u00b7 zombies, vampires, ghosts \u00b7 keyboard',
        meta_title='Dead Again \u2014 hold out against the dead | MD Nexa',
        desc=('Dead Again is a top-down survival shooter: hold a room against zombies, vampires and '
              'ghosts that each move differently, and see how long you last. Free in the browser, '
              'no install, no account.'),
        og_title='Dead Again \u2014 survive what is already dead',
        og_desc='Zombies charge, vampires close in, ghosts ignore walls. One room, no way out.',
        h1='Dead Again',
        tagline='One room, three kinds of dead, and a score that only goes up while you are still breathing.',
        meta=['1 player', 'Keyboard', 'Endless survival'],
        hero=('A top-down survival shooter in a red-black palette where the enemies are the whole '
              'design: zombies walk straight at you, vampires move in bursts, and ghosts pass '
              'through the walls you were using as cover.\n\n'
              'It is the kind of game you lose in ninety seconds and immediately restart, because '
              'the reason you died is always obvious and always fixable. Made for js13kGames 2022 '
              'and still one of the tightest survival loops in the collection.'),
        hint='Arrow keys or WASD to move, mouse or the fire key to shoot. Keep moving and watch which enemy is where.',
        howto=[
            '<b>Move first, shoot second.</b> The room fills from every side; standing still to aim is how a run ends.',
            '<b>Learn the three enemies.</b> Zombies come straight at you, vampires dash, ghosts go through walls \u2014 each needs a different distance.',
            '<b>Use the walls.</b> They stop zombies and vampires. They do nothing to ghosts, so keep a lane open behind you.',
            '<b>Survive.</b> There is no exit and no final boss: the score is time survived, and it keeps coming faster.',
        ],
        tips=[
            'Kill the ghosts first. They are the only ones that can reach you in a corner.',
            'Move in a circle around the room instead of back and forth: you keep more space behind you.',
            'Fire while retreating. Every shot you skip is a zombie that arrives at full speed.',
            'Learn how long a vampire dash is. That one number decides most runs.',
        ],
        faq=[
            ('How do I play?', 'Move with the arrows or WASD, aim and fire with the mouse or the fire key. Stay alive as long as you can.'),
            ('Is there an ending?', 'No \u2014 it is survival. The score is how long you last, and the game keeps it inside the frame.'),
            ('Does it work on a phone?', 'It is designed for keyboard. It will load, but a keyboard is the intended way to play.'),
            ('Who made it?', 'Jonas Olmstead and Jesper Rasmussen made it for js13kGames 2022 and published the source under the MIT licence. We serve their own entry build.'),
        ],
        links=[('/play/dark-room/', 'A Dark Room'), ('/play/underrun/', 'Underrun'),
               ('/play/q1k3/', 'Q1K3'), ('/play/complicit/', 'Complicit'),
               ('/play/space-huggers/', 'Space Huggers'), ('/play/delta-strike/', 'Delta Strike')],
    ),

    # -------------------------------------------------------------- SPACE HUGGERS
    page(
        slug='space-huggers', title='Space Huggers', tall=True,
        genre=['Platformer', 'Action'], accent='#7b5cff', accent2='#43e0b5',
        kicker='Roguelike platformer \u00b7 everything breaks \u00b7 keyboard',
        meta_title='Space Huggers \u2014 a destructible roguelike platformer | MD Nexa',
        desc=('Space Huggers is a run-and-gun platformer where every wall, floor and enemy is '
              'destructible: blow a hole through the level, clear outposts on strange planets, and '
              'see how far you get. Free in the browser, no install.'),
        og_title='Space Huggers \u2014 every wall is a door',
        og_desc='A 13 kB roguelike platformer with fully destructible levels. Bring a gun.',
        h1='Space Huggers',
        tagline='A run-and-gun platformer where the level is made of things you can shoot through.',
        meta=['1 player', 'Keyboard', 'Roguelike platformer'],
        hero=('Space Huggers packs a roguelike platformer into thirteen kilobytes and the trick is '
              'destruction: every tile of the level can be shot away, so a wall is only a wall until '
              'you decide it is a door. Outposts of enemies sit on small planets, and the fastest way '
              'through is usually straight down through the floor.\n\n'
              'It won its category at js13kGames 2021 and it is still the best demonstration of the '
              'format: procedural levels, a proper run structure, and shooting that feels good on a '
              'keyboard.'),
        hint='A and D or the arrows to move, W or Up to jump, and the mouse or X to shoot. Aim where you want the hole.',
        howto=[
            '<b>Move and shoot.</b> A/D or arrows to run, W or Up to jump, mouse or X to fire. Aim at what you want gone.',
            '<b>Shoot the level.</b> Every wall and floor tile can be destroyed. If a path is blocked, make one.',
            '<b>Clear the outposts.</b> Each planet has enemy nests; clearing them is the run. The map tells you what is left.',
            '<b>Keep the run going.</b> Death ends the run and starts a new procedurally built world \u2014 each one is different.',
        ],
        tips=[
            'Shoot the floor under a group instead of the group: one hole drops all of them.',
            'Do not dig straight down without looking. Falling into a nest is the most common death.',
            'Keep a wall between you and the turrets and cut through it when they reload.',
            'Collect everything glowing \u2014 health and upgrades are the only way a run gets easier.',
        ],
        faq=[
            ('Is the whole level destructible?', 'Yes. Walls, floors and the enemies themselves are made of the same blocks and can be shot away.'),
            ('Is it different every run?', 'The levels are procedurally generated, so each run is a new set of planets and outposts.'),
            ('Does it work on a phone?', 'It is built for a keyboard; on a phone it loads but the controls are made for keys.'),
            ('Who made it?', 'Frank Force (KilledByAPixel) made it for js13kGames 2021 and published it under the GPL-3.0 licence. We serve his own entry build, and the complete source is linked from the game folder.'),
        ],
        links=[('/play/q1k3/', 'Q1K3'), ('/play/minipunk/', 'MINIPUNK'),
               ('/play/underrun/', 'Underrun'), ('/play/six-and-seven/', 'Six and Seven'),
               ('/play/riftjump/', 'Rift Jump'), ('/play/crate-climber/', 'Crate Climber')],
    ),

    # --------------------------------------------------------------- SUBMERSIBLE
    page(
        slug='submersible', title='Submersible Warship 2063', tall=True,
        genre=['Shooter', 'Strategy'], accent='#22c1c3', accent2='#f7d154',
        kicker='Submarine hunter \u00b7 sonar, not sight \u00b7 keyboard',
        meta_title='Submersible Warship 2063 \u2014 hunt submarines on sonar | MD Nexa',
        desc=('Submersible Warship 2063 is a naval hunter game played on sonar: find enemy submarines '
              'before they find you, fire torpedoes at a bearing, and stay quiet. Free in the '
              'browser, no install.'),
        og_title='Submersible Warship 2063 \u2014 war under the water',
        og_desc='You cannot see the enemy. You can hear it. Hunt submarines on a sonar screen.',
        h1='Submersible Warship 2063',
        tagline='A submarine hunt where the screen is a sonar and the enemy is a sound you have to interpret.',
        meta=['1 player', 'Keyboard', 'Naval strategy'],
        hero=('There is no third-person camera and no periscope view: the game is a sonar screen, a '
              'bearing, and the decision to fire. Enemy submarines appear as contacts that fade, move '
              'and sometimes turn out to be nothing, and every torpedo you launch tells them roughly '
              'where you are.\n\n'
              'It is the quietest game in this batch and the one that rewards patience: read the '
              'contacts, work out the heading, and fire once. Made for js13kGames by the same '
              'developer as Highway 404 and Six and Seven.'),
        hint='Read the sonar contacts, turn to a bearing with the arrow keys, and fire with Space when the contact is in the arc.',
        howto=[
            '<b>Watch the sonar.</b> Contacts ping in and fade. A contact that stays in the same place is a wreck; one that moves is a submarine.',
            '<b>Turn to the bearing.</b> Arrow keys turn your boat. The firing arc is drawn on screen \u2014 the target has to be inside it.',
            '<b>Fire and hide.</b> Every shot gives your position away. Fire once, then change depth or heading before the answer comes back.',
            '<b>Stay alive.</b> Enemy torpedoes arrive as a warning and a direction; turning hard is the only defence.',
        ],
        tips=[
            'Fire at the contact, not at the middle of the screen. The arc is narrow at range.',
            'Two contacts close together are usually a decoy and a real boat. Wait for one to move.',
            'Change heading after every shot \u2014 the reply is aimed where you were.',
            'Depth matters: shallow water is faster, deep water is quieter.',
        ],
        faq=[
            ('How does it play?', 'On a sonar display: you read contacts, turn to a bearing and fire torpedoes. It is about reading the screen, not reflexes.'),
            ('Is there a campaign?', 'It is a single run-based hunt: keep going until you are sunk. The score is kills.'),
            ('Does it work on a phone?', 'It is keyboard-first, made for a computer.'),
            ('Who made it?', 'Jerome Lecomte made it for js13kGames and published the source under the MIT licence. We built it from his code with the project\u2019s own build script.'),
        ],
        links=[('/play/highway-404/', 'Highway 404'), ('/play/six-and-seven/', 'Six and Seven'),
               ('/play/q1k3/', 'Q1K3'), ('/play/underrun/', 'Underrun'),
               ('/play/star-battle/', 'Star Battle'), ('/play/asteroid-field/', 'Asteroid Field')],
    ),

    # ------------------------------------------------------- ANTIMATTER DIMENSIONS
    page(
        slug='antimatter-dimensions', title='Antimatter Dimensions', tall=True,
        genre=['Idle', 'Strategy'], accent='#9d4edd', accent2='#e0aaff',
        kicker='Idle \u00b7 eight dimensions \u00b7 saves in your browser',
        meta_title='Antimatter Dimensions \u2014 the deep idle game, playable here | MD Nexa',
        desc=('Antimatter Dimensions is one of the deepest idle games ever made: buy dimensions, boost '
              'them, break reality, and start again with more power. Hundreds of hours of progression, '
              'free in the browser, saving in your own browser.'),
        og_title='Antimatter Dimensions \u2014 the idle game that keeps going',
        og_desc='Eight dimensions, boosts, galaxies and reality resets. The deep end of the idle genre.',
        h1='Antimatter Dimensions',
        tagline='Eight dimensions buying each other, then a reset that makes all of it faster. The deep end of idle games.',
        meta=['1 player', 'Clicking &amp; waiting', 'Hundreds of hours'],
        hero=('Antimatter Dimensions is the idle game that other idle games are measured against. You '
              'buy a first dimension that produces antimatter, then a second that produces the first, '
              'and so on to eight \u2014 and the whole game is the mathematics of that chain, pushed '
              'further than it looks like it can go.\n\n'
              'Then it opens up: dimension boosts, galaxies, infinity, eternity, reality. Each one '
              'resets part of what you built and makes the next run dramatically faster, which is the '
              'loop that has kept people playing for hundreds of hours. It saves in your own browser '
              'automatically, so you can close the tab and come back.'),
        hint='Click the big button to make antimatter, then buy dimensions 1 to 8. Everything else unlocks from there.',
        howto=[
            '<b>Make antimatter.</b> Click the main button at first, then buy Dimension 1; each dimension produces the one before it.',
            '<b>Buy in tens.</b> The purchase buttons switch between 1 and 10 \u2014 buying ten at once is almost always the better deal.',
            '<b>Boost, then reset.</b> Dimension Boosts multiply everything; a Galaxy reset gives up progress for a permanent speed-up. Both are meant to be used.',
            '<b>Do not be afraid of Infinity.</b> The first big reset looks like losing. It is the game opening up, and it makes the next run minutes instead of hours.',
        ],
        tips=[
            'Keep the game open in a tab while you do something else: antimatter accrues while it runs.',
            'Buy the highest dimension you can afford, not the cheapest \u2014 production compounds upward.',
            'Save before a reset the first time, just to see what you keep and what you lose.',
            'Turn on the notation you like in Options. The numbers get very large and the display style matters for readability.',
        ],
        faq=[
            ('How long is it?', 'Hundreds of hours for the full progression, and that is the point. The early game is minutes; the late game is a long-term project.'),
            ('Does it save?', 'Yes, in this browser\u2019s local storage. Clearing site data or playing in private mode will lose the save, so use the in-game export if a run matters.'),
            ('Is it pay to win?', 'No. It is free, open source and has no purchases. Everything is unlocked by playing.'),
            ('Who made it?', 'Ivar K and a group of contributors built it and published the source under the MIT licence. We serve a production build of their code.'),
        ],
        links=[('/play/space-company/', 'Space Company'), ('/play/city-builder/', 'City Builder'),
               ('/play/sunforge/', 'Sunforge'), ('/play/tower-defense/', 'Tower Defense'),
               ('/play/hexapipes/', 'Hexa Pipes'), ('/play/q1k3/', 'Q1K3')],
    ),
]


def apply(build):
    build.GAMES.extend(GAMES)
