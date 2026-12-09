#!/usr/bin/env python3
"""Batch 29: five more strong open-source games, all served from this site.

Three of them are js13kGames entries with a name behind them, one is a tower
defence by the author of Radius Raid, and one is a full first-person shooter
built in 13 kB. Every one is somebody else's work, served from
play/<slug>/game/ with its licence and upstream note.
"""

from games import EN

SOURCES = {
    'doom-clone': ('https://github.com/carlini/js13k2019-yet-another-doom-clone',
                   'Nicholas Carlini', 'GPL-3.0'),
    'xx142-b2': ('https://github.com/bencoder/js13k-2019',
                 'Ben Clark and Salvatore Previti', 'MIT'),
    'radius-raid': ('https://github.com/jackrugile/radius-raid-js13k',
                    'Jack Rugile', 'MIT'),
    'elematter': ('https://github.com/jackrugile/elematter-js13k',
                  'Jack Rugile', 'MIT'),
    'stolen-sword': ('https://github.com/chiaogu/stolen-sword', 'Ian Chiao', 'MIT'),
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
                  'title="%s" allow="fullscreen; autoplay; pointer-lock" scrolling="no" loading="eager"></iframe>'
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

# Responsive games: fill the window, and the whole screen in fullscreen.
TALL = ('.pstage.bx{aspect-ratio:auto;height:min(84dvh,820px);max-height:none}'
        '.pstage.bx .bx-frame{height:100%}'
        '.pshell:fullscreen .pstage.bx{width:100vw;height:100dvh;max-width:none;'
        'max-height:none;aspect-ratio:auto;border-radius:0}')


GAMES = [

    # -------------------------------------------------------- DOOM CLONE (13 kB)
    page(
        slug='doom-clone', title='Yet Another Doom Clone', tall=True, ratio='16/9',
        genre=['Shooter', 'Action'], accent='#e8442c', accent2='#f3d9a4',
        kicker='First-person shooter \u00b7 13 kB \u00b7 mouse + keyboard',
        meta_title='Yet Another Doom Clone \u2014 a Doom-style FPS in 13 kB | MD Nexa',
        desc=('Yet Another Doom Clone is a real first-person shooter in thirteen kilobytes: '
              'corridors, doors, imps and a shotgun, rendered with its own software-style renderer '
              'in WebGL. Free in the browser, no install, no account.'),
        og_title='Yet Another Doom Clone \u2014 thirteen kilobytes of FPS',
        og_desc='A Doom-style shooter that fits in less space than one screenshot. Doors, imps, shotgun.',
        h1='Yet Another Doom Clone',
        tagline='A first-person shooter with doors, imps and a shotgun, in thirteen kilobytes of JavaScript.',
        meta=['1 player', 'Mouse + keyboard', 'Classic FPS'],
        hero=('Nicholas Carlini wrote this for js13kGames 2019 and then wrote a long article about how '
              'it was done, which is the reason people still play it. There is no engine underneath: '
              'the renderer, the collision, the map format and the sound are all in the entry, and the '
              'whole thing compresses to thirteen kilobytes.\n\n'
              'What makes it worth playing rather than just reading about is that it plays like the game '
              'it copies. You walk corridors, open doors, hear an imp before you see it, and back up '
              'while firing. The maps are small but they are proper maps, with rooms that connect and '
              'enemies that come from behind you.'),
        hint='Click the game to capture the mouse. WASD to move, mouse to aim and fire, Space to open doors.',
        howto=[
            '<b>Click to start.</b> The page asks the browser for the mouse; once it has it, moving the mouse turns you and clicking fires.',
            '<b>Move with WASD.</b> A and D strafe, W and S walk forward and back. Strafing while you shoot is the whole skill of the game.',
            '<b>Open the doors.</b> Walk up to a door and press Space. Some rooms only open from the inside, so remember the way back.',
            '<b>Watch the health bar at the top.</b> Pickups are scattered through the map; a room you cleared badly is a room you die in later.',
        ],
        tips=[
            'Strafe, do not walk backwards. Backing up is slower than moving sideways and the imps aim at where you were.',
            'Fire in short bursts at range: the hit spread is wide and long shots waste ammo.',
            'Listen for the sound cue before a room. The audio tells you which door an enemy is behind.',
            'Save the big rooms for when your health is full. There is no way to heal mid-fight except the pickups on the floor.',
        ],
        faq=[
            ('Is this a whole game or a demo?', 'It is a complete short game: a set of maps, an ending, enemies with different behaviour and a weapon that runs out of ammo. It is a jam entry, so it is short by design.'),
            ('Why is the file so small?', 'The author wrote the renderer and the map format himself and compressed the whole entry. The visible source here is the readable development build, not the 13 kB package.'),
            ('Does it work on a phone?', 'No. It needs a mouse to aim and lock the pointer, and a keyboard to move.'),
            ('Who made it?', 'Nicholas Carlini made it for js13kGames 2019 and published the source under the GPL-3.0 licence. We serve his own build; the licence text and the source are in the game folder.'),
        ],
        links=[('/play/xx142-b2/', 'xx142-b2.exe'), ('/play/underrun/', 'Underrun'),
               ('/play/space-huggers/', 'Space Huggers'), ('/play/radius-raid/', 'Radius Raid'),
               ('/play/minipunk/', 'MINIPUNK'), ('/play/delta-strike/', 'Delta Strike')],
    ),

    # ------------------------------------------------------------- XX142-B2.EXE
    page(
        slug='xx142-b2', title='xx142-b2.exe', tall=True, ratio='3/2',
        genre=['Action', 'Puzzle'], accent='#3df43d', accent2='#0f7a3a',
        kicker='3D infiltration \u00b7 13 seconds per attempt \u00b7 keyboard',
        meta_title='xx142-b2.exe \u2014 infiltrate an alien network in 13 seconds | MD Nexa',
        desc=('xx142-b2.exe is a first-person infiltration game inside an alien computer: you have '
              'thirteen seconds before the antivirus deletes you, so you use the backtrace of each '
              'failed attempt to get further. Free in the browser, no install.'),
        og_title='xx142-b2.exe \u2014 a file is never really deleted',
        og_desc='Thirteen seconds per run, and the map remembers where you died. A 3D puzzle about memory.',
        h1='xx142-b2.exe',
        tagline='You are a virus with thirteen seconds to live, and every failed attempt leaves a trail you can walk again.',
        meta=['1 player', 'Keyboard + mouse', '3D puzzle'],
        hero=('The premise is a sentence and it is the whole design: the alien antivirus deletes you '
              'after thirteen seconds, but a file is never really deleted, so the execution backtrace of '
              'your last attempt stays on the map. Dying is not a reset \\u2014 it is how you learn the '
              'layout of the network you are breaking into.\\n\\n'
              'It won js13kGames 2019 and it still feels unlike anything else in this collection: a '
              'first-person game with no shooting, where the object is to get further than last time '
              'before the clock takes you.'),
        hint='Read the intro, then press Enter. WASD moves, the mouse looks, and the timer at the top is your thirteen seconds.',
        howto=[
            '<b>Press Enter to start.</b> The intro sets up the story; after it, the game captures the mouse and the countdown starts.',
            '<b>Move fast, look faster.</b> WASD walks and the mouse looks around. You have thirteen seconds, and the first seconds are the only ones you can plan.',
            '<b>Use the backtrace.</b> Your previous attempts are drawn on the map. Follow the trail of a run that got far, not the one that died at the door.',
            '<b>Find the core.</b> The goal is the main memory core. Every attempt that reaches a new room teaches you the next turn.',
        ],
        tips=[
            'Do not explore. Run at the first opening you have not tried; the timer punishes curiosity more than mistakes.',
            'Turn the view before you move. Walking into a wall costs a second you cannot get back.',
            'If you die in the same place three times, the room needs a different entrance, not a faster run.',
            'Watch the trail ghosts: the longest one is the route you should copy first.',
        ],
        faq=[
            ('What kind of game is this?', 'A short first-person infiltration puzzle: no weapons, a hard time limit, and a map that keeps the paths of your failed runs.'),
            ('Is thirteen seconds real?', 'Yes. Each attempt lasts thirteen seconds of game time; progress comes from what the failed runs reveal and from the upgrades you find.'),
            ('Does it work on a phone?', 'No. It needs a keyboard and a mouse to look around.'),
            ('Who made it?', 'Ben Clark (bencoder) and Salvatore Previti made it for js13kGames 2019 and published the source under the MIT licence. We serve the src/ folder from their repository unchanged.'),
        ],
        links=[('/play/doom-clone/', 'Yet Another Doom Clone'), ('/play/underrun/', 'Underrun'),
               ('/play/space-huggers/', 'Space Huggers'), ('/play/minipunk/', 'MINIPUNK'),
               ('/play/six-and-seven/', 'Six and Seven'), ('/play/submersible/', 'Submersible Warship')],
    ),

    # ------------------------------------------------------------- RADIUS RAID
    page(
        slug='radius-raid', title='Radius Raid', tall=True, ratio='4/3',
        genre=['Shooter', 'Action'], accent='#c8f56a', accent2='#38b6ff',
        kicker='Space shooter \u00b7 waves, upgrades, bosses \u00b7 mouse + keyboard',
        meta_title='Radius Raid \u2014 a space shooter with waves and upgrades | MD Nexa',
        desc=('Radius Raid is a top-down space shooter: hold the line against waves of ships, collect '
              'the drops they leave, and spend them on better weapons before the next wave lands. '
              'Free in the browser, no install, no account.'),
        og_title='Radius Raid \u2014 hold the line in space',
        og_desc='Waves of ships, upgrades between them, and a boss at the end of the run.',
        h1='Radius Raid',
        tagline='A twin-stick space shooter where the upgrade you buy between waves decides how the next one goes.',
        meta=['1 player', 'Mouse + keyboard', 'Endless waves'],
        hero=('Radius Raid is a wave shooter in the tradition of Geometry Wars: you fly a ship in a dark '
              'arena, everything shoots at you, and the space between waves is where the game is really '
              'played. Drops from dead ships become upgrades, and the choice between more damage, faster '
              'fire and more shield is the difference between wave nine and wave nineteen.\n\n'
              'Jack Rugile made it for js13kGames 2013 and it has aged better than most of the entries '
              'from that year: the particle effects, the sound design and the pacing all still hold up.'),
        hint='Move with WASD or the arrow keys, aim with the mouse and hold the button to fire. Shop between waves.',
        howto=[
            '<b>Move and aim separately.</b> WASD or arrows fly the ship, the mouse aims the gun. Keep circling so the swarm cannot corner you.',
            '<b>Collect the drops.</b> Destroyed ships leave pickups; flying over them is how you get money for the shop between waves.',
            '<b>Spend between waves.</b> Health, fire rate, damage and shield each change how the next wave plays. Buying nothing is a losing strategy.',
            '<b>Use the whole arena.</b> The edge is not a wall. Fly through it and you come out the other side, which is the fastest way to lose a swarm.',
        ],
        tips=[
            'Upgrade damage before fire rate. Early waves die to one or two hits either way, and damage keeps working later.',
            'Fly in wide circles rather than straight lines: the enemies lead their shots.',
            'Grab every drop before the wave ends. Uncollected money is lost when the shop opens.',
            'When a boss appears, stop trying to clear the small ships and put everything into the boss.',
        ],
        faq=[
            ('Is there an end?', 'It is an endless wave game with boss waves. A good run lasts fifteen to twenty minutes; the score is how far you got.'),
            ('Does it save my progress?', 'It saves your best run on this device, and the game keeps its own high score inside the frame.'),
            ('Does it work on a phone?', 'It is made for a mouse and a keyboard. The stage scales down to fit, but the controls are desktop controls.'),
            ('Who made it?', 'Jack Rugile made it for js13kGames 2013 and published the source under the MIT licence. We serve his repository unchanged, with one small wrapper added so the fixed-size stage scales to fit the frame.'),
        ],
        links=[('/play/doom-clone/', 'Yet Another Doom Clone'), ('/play/elematter/', 'Elematter'),
               ('/play/underrun/', 'Underrun'), ('/play/star-battle/', 'Star Battle'),
               ('/play/asteroid-field/', 'Asteroid Field'), ('/play/delta-strike/', 'Delta Strike')],
    ),

    # ----------------------------------------------------------------- ELEMATTER
    page(
        slug='elematter', title='Elematter', tall=True, ratio='4/3',
        genre=['Strategy', 'Tower Defense'], accent='#f4f43d', accent2='#f43d3d',
        kicker='Tower defence \u00b7 four elements, twenty waves \u00b7 mouse',
        meta_title='Elematter \u2014 a tower defence with four elements | MD Nexa',
        desc=('Elematter is a tower defence game with four elemental towers: each enemy has a weakness, '
              'each tower has an upgrade path, and twenty waves come at you on a board you build '
              'yourself. Free in the browser, no install.'),
        og_title='Elematter \u2014 the right element for the right enemy',
        og_desc='Four towers, four elements, twenty waves, and one board you build tile by tile.',
        h1='Elematter',
        tagline='A tower defence where every enemy has a weakness and every tower has a price.',
        meta=['1 player', 'Mouse', 'Twenty waves'],
        hero=('Elematter keeps the tower defence rules you know \\u2014 build beside the path, upgrade '
              'what works, sell what does not \\u2014 and adds one clean idea: the towers are the four '
              'elements, and the enemies are built to resist three of them. Water towers melt the fire '
              'creatures, earth towers stop the fast ones, and the last waves need a mix rather than one '
              'strong line.\\n\\n'
              'It is the most tactical game in this batch and the one that rewards a second attempt: '
              'the first run teaches you the map, the second is the one you win.'),
        hint='Click a build button, then a tile, to place a tower. Press Play to send the next wave and the arrow buttons to change speed.',
        howto=[
            '<b>Build first, then press Play.</b> Place towers on the grey tiles, then start the wave. You can build during a wave, but it costs you time.',
            '<b>Match the element to the enemy.</b> Each creature has a colour. A tower of the matching element does far more damage than a stronger tower of the wrong one.',
            '<b>Upgrade the towers on the corners.</b> A corner tower covers two stretches of path, so every level you put into it counts twice.',
            '<b>Use the speed buttons.</b> Once a wave is under control, ×2 and ×3 save minutes without changing the fight.',
        ],
        tips=[
            'Do not build along the straight sections. The last corner before the exit is worth two towers anywhere else.',
            'Sell a tower instead of upgrading it when it is in the wrong place; you get most of the gold back.',
            'Keep thirty gold in reserve for the first wave you cannot handle. An empty wallet loses games.',
            'The last five waves mix elements. By then you need one tower of each, not one tower at maximum level.',
        ],
        faq=[
            ('How long is a run?', 'Twenty waves, which is roughly fifteen minutes at normal speed and five at ×3 once you know the map.'),
            ('Is there more than one map?', 'One board, twenty waves, and a score that rewards finishing with gold left. It is a jam game that was finished, not expanded.'),
            ('Does it work on a phone?', 'It needs a mouse for the build menus. The board scales down to fit the frame, but this is a desktop game.'),
            ('Who made it?', 'Jack Rugile (the author of Radius Raid) made it for js13kGames 2014 and published the source under the MIT licence. We serve his own build, with one small wrapper added so the fixed 800x600 board scales to fit the frame.'),
        ],
        links=[('/play/radius-raid/', 'Radius Raid'), ('/play/tower-defense/', 'Tower Defense'),
               ('/play/underrun/', 'Underrun'), ('/play/complicit/', 'Complicit'),
               ('/play/star-battle/', 'Star Battle'), ('/play/hexapipes/', 'Hexa Pipes')],
    ),

    # ------------------------------------------------------------- STOLEN SWORD
    page(
        slug='stolen-sword', title='Stolen Sword', ratio='519/756',
        genre=['Platformer', 'Action'], accent='#ffd166', accent2='#a06bff',
        kicker='One-button platformer \u00b7 sword, jump, climb \u00b7 mouse or keyboard',
        meta_title='Stolen Sword \u2014 a one-button action platformer | MD Nexa',
        desc=('Stolen Sword is a one-button action platformer: jump, swing and cling with a single input, '
              'climb a tower of hand-made rooms, and take the sword back. Free in the browser, no '
              'install, no account.'),
        og_title='Stolen Sword \u2014 one button, one tower, one sword',
        og_desc='A tight action platformer where the same button jumps, swings and clings.',
        h1='Stolen Sword',
        tagline='One button for jumping, swinging and climbing, and a tower of rooms that wants you to fall.',
        meta=['1 player', 'One button', 'Action platformer'],
        hero=('Stolen Sword is built on the oldest idea in platform games: make one input do everything. '
              'The same button jumps, swings the sword and grabs a wall, so the skill is not in knowing '
              'the controls \\u2014 it is in the split second where you decide which one you meant.\n\n'
              'Ian Chiao made it for js13kGames 2020 and it was one of the best-looking entries of that '
              'year: hand-drawn rooms, a sword with real weight, and a difficulty curve that starts '
              'gentle and then stops being gentle. The whole game is thirteen kilobytes.'),
        hint='Space, click or tap to jump and swing. Hold toward a wall to cling; press again to jump off it.',
        howto=[
            '<b>One button.</b> Space, a click or a tap jumps. Press it again in the air and the sword swings, or you grab a wall you are touching.',
            '<b>Direction matters.</b> Push the arrow keys or A and D while you press: the same button climbs, swings and jumps away from a wall depending on where you are facing.',
            '<b>Climb the tower.</b> Rooms are hand-built and you can see the next one from the last. Falling takes you back one room, not to the start.',
            '<b>Fight to move.</b> Enemies block the exits. The swing is short, so wait for the wind-up before you commit.',
        ],
        tips=[
            'Tap the button, do not hold it. The jump height is fixed, and a held button delays the second press.',
            'Cling before you jump. Wall-clinging resets your air jump, which is how the long gaps are crossed.',
            'Swing early against the big enemies: their attack lands where you were standing a moment ago.',
            'If a room feels impossible, look up. Most of them have a route that skips the fight entirely.',
        ],
        faq=[
            ('How do I play with one button?', 'The button jumps, swings the sword and grabs walls depending on where you are. The direction keys choose which one happens.'),
            ('How long is it?', 'One tower of rooms, roughly ten to fifteen minutes for a first climb, less once you know the shortcuts.'),
            ('Does it work on a phone?', 'Yes \\u2014 it is a tap game and the canvas fills the screen. The desktop build is the one we serve, and a tap counts as the button.'),
            ('Who made it?', 'Ian Chiao made it for js13kGames 2020 and published the source under the MIT licence. We built it from his repository with its own build script; the game code was not changed.'),
        ],
        links=[('/play/xx142-b2/', 'xx142-b2.exe'), ('/play/radius-raid/', 'Radius Raid'),
               ('/play/space-huggers/', 'Space Huggers'), ('/play/riftjump/', 'Rift Jump'),
               ('/play/crate-climber/', 'Crate Climber'), ('/play/doom-clone/', 'Yet Another Doom Clone')],
    ),
]


def apply(build):
    build.GAMES.extend(GAMES)
