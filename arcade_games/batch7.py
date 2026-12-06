#!/usr/bin/env python3
"""Batch 7: ten more open-source browser games, four of them 3D.

The games come from four authors: Jake Gordon (javascript-racer, -delta,
-gauntlet, -tower-platformer, -snakes, all MIT), Wayou Liu's extraction of the
Chromium t-rex runner (BSD-3-Clause), Aerolab's Blockrain (MIT), Jan Magura's
Block Out (MIT), bridge-mind's Voxelcraft (MIT) and wwwtyro's Astray (Unlicense,
which is a public-domain dedication - at least as permissive as the MIT rule).

Four are true 3D: Outrun Racer (a pseudo-3D road engine), Astray (a WebGL maze),
Block Out (a 3D well) and Voxelcraft (a voxel world). The rest are 2D.

Everything is served from mdnexa.online: the importer vendors the two libraries
the two voxel-era pages used to pull from a CDN, removes the Google Fonts links,
keeps only the MP3 copies of the music, and credits each author with a licence
file in the game folder.

Each import also retires one imported card from the arcade index: see REPLACED
in tools/build_catalog.py.
"""

from games import EN

CSS = """
.pstage.bx{background:#05040c;border-radius:22px;overflow:hidden}
.bx-frame{position:absolute;inset:0;width:100%;height:100%;border:0;display:block;background:#05040c}
.pstage.bx .ov{display:none!important}
.pstage.bx.sq{background:#faf8ef}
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
    'outrun-racer': ('https://github.com/jakesgordon/javascript-racer', 'Jake Gordon',
                     'https://jakesgordon.com', '3e8a060b5900755db27f899612a74a77427c853e',
                     'MIT'),
    'astray': ('https://github.com/wwwtyro/Astray', 'wwwtyro', 'https://github.com/wwwtyro',
               'd3c4f61f2cbbe35752fbfa205f85a41d7f9fe0f0', 'Unlicense'),
    'block-out': ('https://github.com/janmagura/AI_3D_BlocksGame', 'Jan Magura',
                  'https://github.com/janmagura', 'f32e423a724bc4deccc28057cbca1bc6e99814d7', 'MIT'),
    'voxelcraft': ('https://github.com/bridge-mind/voxelcraft', 'bridge-mind',
                   'https://github.com/bridge-mind', '30e8a2a2f7c8be9450983fa1d57aa197e875faf6', 'MIT'),
    'dino-run': ('https://github.com/wayou/t-rex-runner', 'the Chromium team, extracted by Wayou Liu',
                 'https://github.com/wayou', '5455bfa408ec6b707c7300ff194b7390733a766d',
                 'BSD-3-Clause'),
    'delta-strike': ('https://github.com/jakesgordon/javascript-delta', 'Jake Gordon',
                     'https://jakesgordon.com', 'ef19b22f9afe7f6054dae3fbf7dc8a4510725c88', 'MIT'),
    'gauntlet': ('https://github.com/jakesgordon/javascript-gauntlet', 'Jake Gordon',
                 'https://jakesgordon.com', '2f9020dc642ba3bf98fd20a5251bed5c9d84d924', 'MIT'),
    'tower-climb': ('https://github.com/jakesgordon/javascript-tower-platformer', 'Jake Gordon',
                    'https://jakesgordon.com', 'd242450d05af9e43c5901f8797935228d5f8ee6b', 'MIT'),
    'snakes': ('https://github.com/jakesgordon/javascript-snakes', 'Jake Gordon',
               'https://jakesgordon.com', '4ed98daa36d1c219576dabd3e67bc19236ab2b0b', 'MIT'),
    'blockrain': ('https://github.com/Aerolab/blockrain.js', 'Aerolab',
                  'https://aerolab.co', 'ba6d4192370d2ce4f75ce31796f345eb5711b489', 'MIT'),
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
        'ov_title': 'Session', 'ov_note': 'points', 'again': 'Play again',
        'howto_label': 'How to play',
        'tips_label': 'Tips that actually help',
        'faq_label': EN['faq_label'],
        'footer': ('%s is an open-source game by %s, %s licensed, served from this site. '
                   'Its licence text and a note on the changes we made are in play/%s/game/.'
                   % (kw['title'], author, lic, slug)),
        'scores_label': 'Shared leaderboard',
    })
    g.update(kw)
    return g


GAMES = [

    # ----------------------------------------------------------- Outrun Racer
    page(
        slug='outrun-racer', title='Outrun Racer', ratio='4/3',
        genre=['Racing', 'Action'], accent='#ff9a3c', accent2='#ff4f9a',
        kicker='3D road racer \u00b7 one lap, one hill',
        meta_title='Outrun Racer \u2014 a free 3D arcade racing game in the browser | MD Nexa',
        desc=('Outrun Racer is a free arcade road racer that runs in the browser: a pseudo-3D highway '
              'over hills and through curves, traffic to thread, and a lap timer that does not forgive. '
              'Open source under the MIT licence, hosted here. No install, no account, nothing loaded '
              'from another site.'),
        og_title='Outrun Racer \u2014 the road bends, the timer does not',
        og_desc='Curves, hills, traffic and a fastest-lap board. The classic outrun road engine, in a browser tab.',
        h1='Outrun Racer',
        tagline='A road that curves and climbs out from under you, traffic in the way, and a clock that only counts one thing.',
        meta=['1 player', 'Keyboard &amp; touch pad', '3D \u00b7 arcade racer'],
        hero=('Outrun Racer is the outrun-style road engine: the road is drawn as a hundred horizontal '
              'slices and the whole illusion comes from how those slices bend. Hills lift the horizon, '
              'curves pull it sideways, and the sprite car stays in the middle of the screen while the '
              'world moves under it. Traffic comes at you in the same three lanes, going the same way '
              'and slightly slower, so a lap is really a question of how long you are willing to stay '
              'off the brake. The game times every lap and keeps the fastest one on screen; that number '
              'is the whole score, and shaving a second off it is the whole point. It is a 3D game in a '
              '1990s sense and a browser game in a 2026 one \u2014 no download, no plugin, served '
              'entirely from mdnexa.online.'),
        hud=[('Fastest lap', 'score')],
        hint=('Left and right arrows steer, up accelerates and down brakes. On a phone, the four on-screen '
              'arrows do the same. The fastest lap is what counts \u2014 post it from the top bar.'),
        howto=[
            '<b>Steer:</b> the left and right arrow keys \u2014 or the arrows on the touch pad \u2014 move the car across the road. Steering is strongest on the straight and weakest on the outside of a curve.',
            '<b>Speed:</b> hold up to accelerate, down to brake. You accelerate out of a curve and brake into one; the game does not brake for you.',
            '<b>Traffic:</b> cars ahead travel in the same direction. Hitting one costs speed rather than the run, which is why the fastest laps are the ones that never touch anything.',
            '<b>Score:</b> only the fastest lap counts. Points are 600,000 divided by the lap in seconds, so 45 seconds is 13,333 and 40 is 15,000.',
        ],
        tips=[
            'Off-road is a speed multiplier, not a wall: it costs a little speed every frame, so a long cut across the grass is always slower than the corner.',
            'Accelerate through the second half of a curve rather than the first; the car is more stable once the road has already started to straighten.',
            'Brake before the hill, not on it \u2014 the crest hides the road and the traffic behind it.',
            'One clean lap beats five fast ones with a crash in them, because the timer only remembers the fastest.',
        ],
        faq=[
            ('Is Outrun Racer free?', 'Yes \u2014 free, no account, no install. Every image, sound and line of code is served from mdnexa.online.'),
            ('Who made it?', 'Outrun Racer is Jake Gordon\u2019s open-source javascript-racer, MIT licensed. We host it from its own repository, and the licence text plus a note on our changes sit in the game folder.'),
            ('How is the score calculated?', 'From the game\u2019s own fastest-lap timer: 600,000 divided by the lap in seconds. The play page reads the timer, it does not guess.'),
            ('Does it work on a phone?', 'Yes \u2014 the game is keyboard-only, so we added a small on-screen arrow pad that sends the same key presses. It appears on touch screens only.'),
        ],
        scores_note='Lap points: 600,000 divided by your fastest lap in seconds, read from the game\u2019s own timer after a lap.',
        links=[('/play/hexgl/', 'HexGL'), ('/play/night-circuit/', 'Night Circuit'),
               ('/play/turbo-drift/', 'Turbo Drift'), ('/play/tower-climb/', 'Tower Climb'),
               ('/play/delta-strike/', 'Delta Strike'), ('/play/gauntlet/', 'Gauntlet')],
    ),

    # ------------------------------------------------------------------ Astray
    page(
        slug='astray', title='Astray', ratio='16/9',
        genre=['Action', 'Puzzle'], accent='#7bd7a0', accent2='#5aa9ff',
        kicker='3D maze \u00b7 find the way out',
        meta_title='Astray \u2014 a free first-person 3D maze in the browser | MD Nexa',
        desc=('Astray is a free first-person 3D maze that runs in the browser: a hedge labyrinth with a '
              'ball you push to the exit, dead ends that all look the same, and no map. Open source '
              'under the Unlicense, hosted here. No install, no account, nothing loaded from another site.'),
        og_title='Astray \u2014 every corner looks like the last one',
        og_desc='A first-person hedge maze and a ball to roll to the exit. Bring your sense of direction.',
        h1='Astray',
        tagline='A hedge maze in first person, a ball to push to the exit, and nothing to tell the corners apart.',
        meta=['1 player', 'Keyboard &amp; mouse', '3D \u00b7 first-person maze'],
        hero=('Astray is a plain idea executed with real atmosphere: you are dropped into a maze built '
              'from clipped hedges and you have to roll a ball to the exit. The hedges are identical, '
              'the turns repeat, and the only way to know where you have been is to remember it. The '
              'physics do the rest \u2014 the ball is a body, not an animation, so it rolls, it can be '
              'pushed from any side, and getting it around a tight corner is a small piece of work '
              'every time. It is the shortest game here in rules and one of the longest in practice, '
              'because the maze does not show you its map. Built on Three.js and Box2D, open source '
              'under the Unlicense, and served entirely from this domain.'),
        hud=[('Time in the maze', 'score')],
        hint=('W A S D or the arrow keys walk, the mouse looks around, the left button pushes. There is no '
              'map and no timer you have to beat \u2014 only how long you have been in there.'),
        howto=[
            '<b>Walk and look:</b> W A S D (or the arrow keys) move, the mouse turns the view. The hedge height hides everything past the next corner, which is the game.',
            '<b>Push the ball:</b> walk into it with the left mouse button held and it rolls ahead of you. It keeps its momentum, so corners are easier taken slowly.',
            '<b>Find the exit:</b> one part of the maze opens out. There is no indicator and no arrow; the way out is a place you have to have walked past.',
            '<b>Score:</b> there is no scoreboard inside the game, so the board here counts minutes in the maze \u2014 a length of stay, not a high score, and it is labelled that way.',
        ],
        tips=[
            'Keep one wall on your left the whole way and you will cover every corridor of a simple maze rather than circling three of them.',
            'Look down occasionally: the grass is textured, and the ground under the ball shows which way it rolled rather than which way you came.',
            'Park the ball before a corner and walk around it rather than pushing through \u2014 the ball is faster than you and harder to stop.',
            'The maze is the same every time you load it, so a second attempt is a memory test, not a fresh run.',
        ],
        faq=[
            ('Is Astray free?', 'Yes \u2014 free, no account, no install, and every file is served from mdnexa.online.'),
            ('Who made it?', 'Astray is wwwtyro\u2019s open-source WebGL maze, released under the Unlicense (a public-domain dedication, more permissive than MIT). We host it from its own repository and keep its licence note in the game folder.'),
            ('Can I play with a mouse only?', 'No \u2014 you need keys to walk. It is a keyboard-and-mouse game; on a phone it will load but not play well, which the page says plainly rather than pretending otherwise.'),
            ('Is there a time limit?', 'No. You can stand in one corridor for ten minutes. The board counts minutes spent in the maze, so the number only means something to you.'),
        ],
        scores_note='Minutes in the maze on this visit. The game keeps no score of its own, so this is a length of stay and is labelled as one.',
        links=[('/play/voxelcraft/', 'Voxelcraft'), ('/play/block-out/', 'Block Out'),
               ('/play/gauntlet/', 'Gauntlet'), ('/play/outrun-racer/', 'Outrun Racer'),
               ('/play/snakes/', 'Snakes'), ('/play/delta-strike/', 'Delta Strike')],
    ),

    # --------------------------------------------------------------- Block Out
    page(
        slug='block-out', title='Block Out', ratio='16/9',
        genre=['Puzzle', 'Action'], accent='#8ad6ff', accent2='#b18cff',
        kicker='3D tetris \u00b7 build in a well',
        meta_title='Block Out \u2014 free 3D block-stacking puzzle in the browser | MD Nexa',
        desc=('Block Out is a free 3D block-stacking puzzle that runs in the browser: polycubes fall into '
              'a 7\u00d77\u00d712 well, you turn them in three axes, and complete layers clear. Open '
              'source under the MIT licence, hosted here with a shared leaderboard. No install, no '
              'account, nothing loaded from another site.'),
        og_title='Block Out \u2014 tetris, with a third dimension to worry about',
        og_desc='Polycubes, a 7x7x12 well and three axes of rotation. Clear the layers before the stack reaches the top.',
        h1='Block Out',
        tagline='Tetris was a plane. This is a well seven blocks wide, seven deep and twelve high \u2014 and the pieces turn in three directions.',
        meta=['1 player', 'Keyboard', '3D \u00b7 puzzle'],
        hero=('Block Out is what happens when you take the idea behind Tetris and refuse to flatten it. '
              'The well is 7 by 7 wide and 12 deep, and the pieces are polycubes \u2014 L, T, S, and '
              'worse \u2014 that you rotate around three separate axes before they land. Layers clear '
              'the way rows do, but you cannot see the whole well from one angle, so half the skill is '
              'reading a shape through the wireframe and knowing where its back face is going to sit. '
              'It gets fast quickly, the well fills from the bottom up, and the score rewards hard drops '
              'and multi-layer clears exactly like the game it is arguing with. MIT licensed, built on '
              'Three.js, and served from mdnexa.online with nothing fetched from a CDN.'),
        hud=[('Score', 'score')],
        hint=('Arrow keys move the piece on the floor, W and S move it up and down, A and D rotate one '
              'axis, Q and E rotate another, and Space hard-drops. Post your score from the top bar.'),
        howto=[
            '<b>Move:</b> the left and right arrows slide the piece across the well, up and down arrows push it away or pull it close, W and S lift and lower it.',
            '<b>Rotate:</b> A and D turn the piece around one axis, Q and E around another \u2014 that is how a flat piece becomes an upright one.',
            '<b>Clear layers:</b> a full 7\u00d77 layer disappears. Two at once is worth far more than two separate clears, so stacking for a double is the actual game.',
            '<b>Score:</b> points per layer, plus a bonus for hard drops. Level rises every 500 points and the fall speed with it.',
        ],
        tips=[
            'Keep the well floor flat while you build: a bump at the bottom is a layer you will never complete.',
            'A hard drop is worth points per row travelled, so a clean vertical drop is both faster and better paid than nudging down.',
            'Rotate last, not first: choose where the piece should land, then find the rotation that fits it there.',
            'Watch the back row: it is the one the camera hides, and it is where a run quietly dies.',
        ],
        faq=[
            ('Is Block Out free?', 'Yes \u2014 free, no account, no install. The page, the game and its Three.js build are all served from mdnexa.online.'),
            ('Who made it?', 'Block Out is Jan Magura\u2019s open-source Three.js project, MIT licensed. We host it from its own repository, with the licence text and a note on our changes in the game folder.'),
            ('What did you change?', 'It used to load Three.js from a public CDN and a font from Google Fonts. Both are now either vendored into the game folder or removed, so the page opens no connection to another server.'),
            ('Does it work on a phone?', 'It loads and it is playable, but the controls are keyboard controls and a seven-wide well is small on a phone. A computer is the better screen for this one.'),
        ],
        scores_note='The game\u2019s own score: points per cleared layer plus a hard-drop bonus, read from its HUD.',
        links=[('/play/2048/', '2048'), ('/play/tower-climb/', 'Tower Climb'),
               ('/play/voxelcraft/', 'Voxelcraft'), ('/play/astray/', 'Astray'),
               ('/play/hexapipes/', 'HexaPipes'), ('/play/memory-grid/', 'Memory Grid')],
    ),

    # -------------------------------------------------------------- Voxelcraft
    page(
        slug='voxelcraft', title='Voxelcraft', ratio='16/9',
        genre=['Simulation', 'Adventure'], accent='#7ee07e', accent2='#63b8ff',
        kicker='Voxel world \u00b7 mine, craft, survive',
        meta_title='Voxelcraft \u2014 free Minecraft-style voxel game in the browser | MD Nexa',
        desc=('Voxelcraft is a free Minecraft-style voxel game that runs in the browser: a procedurally '
              'generated world of blocks, mining, crafting, hostile mobs and a night that has to be '
              'survived. Open source under the MIT licence, hosted here. No install, no account, '
              'nothing loaded from another site.'),
        og_title='Voxelcraft \u2014 one page, one world, one night to survive',
        og_desc='Chunked voxel terrain, mining, crafting and mobs that come out at night, in a single browser tab.',
        h1='Voxelcraft',
        tagline='A world made of blocks that generates itself, a pickaxe you have to craft, and a night that comes for you.',
        meta=['1 player', 'Keyboard &amp; mouse', '3D \u00b7 voxel sandbox'],
        hero=('Voxelcraft is the whole loop of a block-building survival game, written into one page. '
              'The world is generated in 16\u00d7128\u00d716 chunks that stream in around you, so the '
              'horizon keeps growing as you walk. You punch trees for wood, craft a workbench, make a '
              'pickaxe, dig down, find stone and coal, and build something before the light goes. When '
              'it does go, mobs come out and the game stops being about building for a while. Terrain, '
              'textures, lighting and the mesh are all generated in code, so the whole world is that one '
              'HTML file and two libraries, both served from this domain. It is not a port of anything: '
              'it is an open-source game by bridge-mind, MIT licensed, and it runs in the tab you are '
              'reading.'),
        hud=[('Time in the world', 'score')],
        hint=('W A S D walks, the mouse looks, the left button mines or places, the right button interacts. '
              'Space jumps, and the number row picks a block. A mouse and a keyboard are needed here.'),
        howto=[
            '<b>Move:</b> W A S D walks, Space jumps, the mouse looks. There is a sprint and a crouch, and gravity is real, so do not walk off a cliff to save time.',
            '<b>Mine and build:</b> hold the left button on a block to break it, click a face to place the block you have selected. The number keys and the wheel choose what that is.',
            '<b>Craft:</b> wood into planks, planks into a workbench and sticks, sticks and stone into a pickaxe. Without a pickaxe you cannot get stone, and without stone the night is short.',
            '<b>Survive the night:</b> light and shelter keep mobs off. The day/night cycle is on screen, and it is the only countdown in the game.',
        ],
        tips=[
            'Cut four trees, not one: planks, a workbench, a wooden pickaxe and a door all come out of the same pile.',
            'Dig a lit room into a hillside on the first day rather than building a house. A door and a torch are enough to sleep through the night.',
            'Coal is visible as dark flecks in stone; it is the difference between a dark cave and a playable one.',
            'The world keeps generating as you walk, so a long walk in one direction is a free source of new terrain and new caves.',
        ],
        faq=[
            ('Is Voxelcraft free?', 'Yes \u2014 free, no account, no install, and it is a single page served from mdnexa.online.'),
            ('Who made it?', 'Voxelcraft is an open-source project by bridge-mind, MIT licensed. We host it from its own repository and keep the licence text plus a note on our changes in the game folder.'),
            ('What did you change?', 'The page used to load Three.js and JSZip from a public CDN. Both are now in the game folder, so nothing is fetched from another server, and the only external link left is a credit.'),
            ('Does it work on a phone?', 'It loads, but a voxel sandbox needs a keyboard and a mouse: this one is for a computer. We say so rather than pretend otherwise.'),
        ],
        scores_note='Minutes in the world on this visit. A sandbox has no score of its own, so this is a length of stay and is labelled as one.',
        links=[('/play/astray/', 'Astray'), ('/play/block-out/', 'Block Out'),
               ('/play/sunforge/', 'Sunforge'), ('/play/tropical-island/', 'Tropical Island'),
               ('/play/voidsea/', 'Voidsea Odyssey'), ('/play/gauntlet/', 'Gauntlet')],
    ),

    # ----------------------------------------------------------------- Dino Run
    page(
        slug='dino-run', title='Dino Run', ratio='16/9',
        genre=['Action', 'Arcade'], accent='#d8d8d8', accent2='#9be15d',
        kicker='2D runner \u00b7 the offline dinosaur',
        meta_title='Dino Run \u2014 the Chrome offline runner, free in the browser | MD Nexa',
        desc=('Dino Run is the dinosaur from Chrome\u2019s offline page, hosted as a full game: run, jump, '
              'duck under the pterodactyls, and see how far the desert goes. Open source under the '
              'BSD licence, served from here. No install, no account, nothing loaded from another site.'),
        og_title='Dino Run \u2014 the desert has no end, only a speed',
        og_desc='Jump the cacti, duck the pterodactyls, and hold on as the ground speed climbs. The classic offline runner, playable here.',
        h1='Dino Run',
        tagline='The dinosaur from the offline page, with the whole desert in front of it and nothing behind.',
        meta=['1 player', 'One key &amp; touch', '2D \u00b7 endless runner'],
        hero=('Dino Run is the little pixel dinosaur that appears when the internet is gone, and it is a '
              'better game than its origin suggests. One key does everything: jump. Cacti come at you in '
              'ones, twos and threes, pterodactyls come at head height, and the ground speed climbs the '
              'longer you last, so the same jump that cleared a cactus a minute ago now clears it by a '
              'pixel. The score is distance, plainly counted, and the high score is kept in the browser. '
              'This version is Wayou Liu\u2019s extraction of the Chromium source, BSD licensed, with the '
              'sprite sheets it needs and no dependency on Google. It runs from mdnexa.online, which '
              'means you can play the offline game while online.'),
        hud=[('Distance', 'score')],
        hint=('Space or the up arrow jumps, the down arrow ducks. On a phone, tap the screen to jump and '
              'hold to duck \u2014 the game handles touch itself. Post your distance from the top bar.'),
        howto=[
            '<b>Jump:</b> Space, the up arrow, or a tap. Hold it longer to jump higher \u2014 the jump is a variable-height jump, not a fixed hop.',
            '<b>Duck:</b> the down arrow, or hold a finger on the screen. Pterodactyls fly at two heights and only the low ones need ducking.',
            '<b>Speed:</b> the ground speed increases with distance and never resets inside a run, so the whole game is about staying calm as the timing windows shrink.',
            '<b>Score:</b> distance in metres, counted by the game. It is the only number there is.',
        ],
        tips=[
            'Do not jump the first cactus you see if a second one is behind it \u2014 a short jump clears one, a held jump clears two.',
            'Pterodactyls are easiest when they are high: ducking is a commitment and jumping into one is instant death.',
            'The score counter is distance, not time, so the fastest way to a high score is simply not dying \u2014 there is no bonus for speed.',
            'Keep your thumb off the screen between obstacles: an accidental tap mid-jump costs the run more often than a late one.',
        ],
        faq=[
            ('Is Dino Run free?', 'Yes \u2014 free, no account, no install, and every sprite is served from mdnexa.online.'),
            ('Who made it?', 'The game is the Chromium offline dinosaur; this repository is Wayou Liu\u2019s extraction of the original source, released under the BSD 3-Clause licence. We host it and keep the licence in the game folder.'),
            ('Is it the same as the offline page?', 'The same game, with a scoreboard, a rating and a page around it. The runner itself is unmodified.'),
            ('Does it work on a phone?', 'Yes \u2014 the game handles touch by itself: tap to jump, hold to duck.'),
        ],
        scores_note='Distance in metres, straight from the runner\u2019s own counter.',
        links=[('/play/neon-runner/', 'Neon Runner'), ('/play/sky-hop/', 'Sky Hop'),
               ('/play/neon-runner/', 'Neon Runner'), ('/play/tower-climb/', 'Tower Climb'),
               ('/play/delta-strike/', 'Delta Strike'), ('/play/snakes/', 'Snakes')],
    ),

    # ------------------------------------------------------------ Delta Strike
    page(
        slug='delta-strike', title='Delta Strike', ratio='4/3',
        genre=['Shooter', 'Arcade'], accent='#6fe3ff', accent2='#ff5fa8',
        kicker='2D shoot \u2019em up \u00b7 C64 bloodline',
        meta_title='Delta Strike \u2014 a free C64-style shoot \u2019em up in the browser | MD Nexa',
        desc=('Delta Strike is a free side-scrolling shoot \u2019em up that runs in the browser: alien '
              'formations in the style of the C64 classic Delta, three lives, power-ups and a wave '
              'pattern that keeps changing. Open source under the MIT licence, hosted here. No install, '
              'no account, nothing loaded from another site.'),
        og_title='Delta Strike \u2014 the formations are the puzzle',
        og_desc='A C64-style shooter with memorised alien patterns, three lives and a synth soundtrack.',
        h1='Delta Strike',
        tagline='Alien formations that move to their own rhythm, three lives, and the C64 habit of learning the pattern.',
        meta=['1 player', 'Keyboard', '2D \u00b7 shoot \u2019em up'],
        hero=('Delta Strike is an argument that shoot \u2019em ups were never really about shooting. The '
              'aliens arrive in formations that move as one body, and the whole game is reading where a '
              'formation is going to be rather than where it is. There are three lives, a score that '
              'counts in the tens of thousands, and a soundtrack that is doing more for the atmosphere '
              'than the graphics are \u2014 which is exactly the deal the C64 made. The game is Jake '
              'Gordon\u2019s javascript-delta, MIT licensed, built from the original source and served '
              'from this domain with its own music and sprites. It rewards a second run in a way most '
              'browser games do not: the formations are fixed, so losing to one is a lesson rather than '
              'bad luck.'),
        hud=[('Score', 'score')],
        hint=('The arrow keys move, Space fires. Press Space at the title screen to start. On a phone, the '
              'on-screen pad gives you the same arrows and a fire button.'),
        howto=[
            '<b>Start:</b> press Space at the title screen. The game runs in waves; there is no pause and no continuing \u2014 three lives is the run.',
            '<b>Move and fire:</b> the arrow keys move your ship, Space fires. Holding fire is fine: the limit is the ship, not the trigger.',
            '<b>Learn the formations:</b> the aliens move as a group and their paths repeat. Where a formation will be in two seconds is the only information that matters.',
            '<b>Score:</b> points per alien, and the wave pattern is the same each run, so a higher score means a cleaner run rather than a luckier one.',
        ],
        tips=[
            'Stay near the bottom third of the screen: everything above it is reaction time you have given away.',
            'Move in small steps, not long sweeps \u2014 the ship is faster than the aliens and overshooting is how you die.',
            'The formations telegraph their direction before they move. Watch the group, not the nearest alien.',
            'Three lives, no continues: a careful first wave is worth more than a fast one.',
        ],
        faq=[
            ('Is Delta Strike free?', 'Yes \u2014 free, no account, no install, and the music and sprites are served from mdnexa.online.'),
            ('Who made it?', 'Delta Strike is Jake Gordon\u2019s open-source javascript-delta, MIT licensed, a tribute to the C64 game Delta. We host it from its own repository and keep the licence in the game folder.'),
            ('What did you change?', 'Removed a Google Fonts link and kept only the MP3 copies of the music, so the page loads nothing from another server.'),
            ('Does it work on a phone?', 'Yes \u2014 we added an on-screen pad with the four arrows and a fire button, because the original is keyboard-only.'),
        ],
        scores_note='The game\u2019s own score, taken from its HUD.',
        links=[('/play/gauntlet/', 'Gauntlet'), ('/play/snakes/', 'Snakes'),
               ('/play/pulse-fighter/', 'Pulse Fighter'), ('/play/void-patrol/', 'Void Patrol'),
               ('/play/dino-run/', 'Dino Run'), ('/play/outrun-racer/', 'Outrun Racer')],
    ),

    # ----------------------------------------------------------------- Gauntlet
    page(
        slug='gauntlet', title='Gauntlet', ratio='4/3',
        genre=['RPG', 'Action'], accent='#ffcf5c', accent2='#ff6f61',
        kicker='2D dungeon crawl \u00b7 four classes',
        meta_title='Gauntlet \u2014 a free Gauntlet-style dungeon crawler in the browser | MD Nexa',
        desc=('Gauntlet is a free top-down dungeon crawler that runs in the browser: four classes, keys and '
              'potions to collect, generators that spawn monsters until you destroy them, and a level '
              'that has to be fought through rather than run through. Open source under the MIT licence, '
              'hosted here. No install, no account, nothing loaded from another site.'),
        og_title='Gauntlet \u2014 four classes, one dungeon, no shortcuts',
        og_desc='Warrior, Valkyrie, Wizard and Elf, generators to destroy, keys to find and food that runs out.',
        h1='Gauntlet',
        tagline='Pick a class, go in, and remember that the generators keep making monsters until you break them.',
        meta=['1\u20134 players', 'Keyboard', '2D \u00b7 dungeon crawler'],
        hero=('Gauntlet is the 1985 arcade idea rebuilt in canvas: a top-down dungeon, four character '
              'classes that play differently, and generators in every room that spawn monsters until you '
              'destroy them. Food is health and it runs out, so the game punishes standing still as '
              'surely as it punishes walking into a crowd. The Warrior hits hard and close, the Valkyrie '
              'has armour, the Wizard has range and no health, and the Elf is fast and shoots \u2014 '
              'four sets of hands on the same dungeon. It is Jake Gordon\u2019s javascript-gauntlet, MIT '
              'licensed, with its levels and music served from this domain. One player works fine; two '
              'to four on one keyboard is what the game was built for, and it is a better evening that '
              'way.'),
        hud=[('Score', 'score')],
        hint=('Press 1 to 4 at the title screen to pick a class. Arrow keys move, Space attacks, and the '
              'other keys use potions and keys. On a phone, the pad gives you the arrows, attack and the '
              'first class keys.'),
        howto=[
            '<b>Pick a class:</b> 1 Warrior, 2 Valkyrie, 3 Wizard, 4 Elf. They differ in speed, health and range, and the dungeon does not change to suit them.',
            '<b>Move and fight:</b> arrow keys walk, Space attacks. Monsters spawn from generators, so the room is not clear until the generator is gone.',
            '<b>Collect:</b> keys open doors, potions heal, treasure scores. Food is health: when it runs out, you are on a timer.',
            '<b>Score:</b> treasure and kills. The scoreboard shows the run\u2019s score, which is what this page posts.',
        ],
        tips=[
            'Kill the generator before the monsters: a room with a live generator is a room that refills while you fight.',
            'Doors are chokepoints. Fighting in a doorway turns five monsters into one at a time.',
            'Do not clear every room. The dungeon gives you nothing for a monster you did not need to fight, and food is the real currency.',
            'The Wizard and the Elf die to one mistake; the Warrior and the Valkyrie are how you learn the level.',
        ],
        faq=[
            ('Is Gauntlet free?', 'Yes \u2014 free, no account, no install, and its levels and music are served from mdnexa.online.'),
            ('Who made it?', 'Gauntlet is Jake Gordon\u2019s open-source javascript-gauntlet, MIT licensed \u2014 an HTML5 take on the 1985 arcade game. We host it and keep the licence text in the game folder.'),
            ('Can two people play?', 'Yes \u2014 up to four on one keyboard, which is how it was designed. On a phone it is a one-player game.'),
            ('Does it work on a phone?', 'Partly: we added an on-screen pad for movement and attack, but a dungeon crawler with four classes is a keyboard game at heart.'),
        ],
        scores_note='The scoreboard\u2019s own number for the run, read from the game\u2019s HUD.',
        links=[('/play/delta-strike/', 'Delta Strike'), ('/play/astray/', 'Astray'),
               ('/play/snakes/', 'Snakes'), ('/play/sunforge/', 'Sunforge'),
               ('/play/kilnheart/', 'Kilnheart'), ('/play/tower-climb/', 'Tower Climb')],
    ),

    # ------------------------------------------------------------- Tower Climb
    page(
        slug='tower-climb', title='Tower Climb', ratio='4/3',
        genre=['Platformer', 'Action'], accent='#ffa54c', accent2='#ffd166',
        kicker='2D platformer \u00b7 the tower turns',
        meta_title='Tower Climb \u2014 a free rotating-tower platformer in the browser | MD Nexa',
        desc=('Tower Climb is a free platformer that runs in the browser: the level is a tower that rotates '
              'under you, the camera turns with it, and the only way is up past monsters and gaps. Open '
              'source under the MIT licence, hosted here with a shared leaderboard. No install, no '
              'account, nothing loaded from another site.'),
        og_title='Tower Climb \u2014 the floor rotates under your feet',
        og_desc='A tower that turns, platforms that slide past the camera, and coins to collect on the way up.',
        h1='Tower Climb',
        tagline='A tower that turns as you climb it, so the floor is never quite where you left it.',
        meta=['1 player', 'Keyboard &amp; touch pad', '2D \u00b7 platformer'],
        hero=('Tower Climb takes the one thing every platformer keeps fixed \u2014 the direction of '
              'gravity \u2014 and rotates it. The level is built around the inside of a tower, and as '
              'you climb, the whole world turns: platforms that were walls become floors, the camera '
              'rolls around the tower, and jumping means re-reading which way is down. Coins sit on the '
              'route up, monsters patrol it, and falling is the failure state the game is designed '
              'around. It is a prototype \u2014 Jake Gordon\u2019s javascript-tower-platformer, MIT '
              'licensed \u2014 and the idea is strong enough that the prototype plays like a finished '
              'game. Served from mdnexa.online with its sprites and levels in the folder.'),
        hud=[('Score', 'score')],
        hint=('Left and right arrows move, Space jumps. On a phone, the on-screen pad gives you the same '
              'three inputs. Collect coins on the way up \u2014 post the score from the top bar.'),
        howto=[
            '<b>Move:</b> left and right arrows walk around the tower, Space jumps. The camera follows the rotation, so "up" changes as you climb.',
            '<b>Climb:</b> the tower is a single vertical level wrapped around itself. Platforms that were overhead become the floor once the tower has turned past them.',
            '<b>Coins:</b> collect what is on the route. They are the score, and they are also the reason to take a harder jump.',
            '<b>Monsters:</b> they patrol the platforms. Landing on one is a death, so the safe route is usually the one without a coin on it.',
        ],
        tips=[
            'Wait a beat after a rotation: the platform you were aiming at is not where it was, and the camera makes that hard to see mid-turn.',
            'Jump late rather than early \u2014 a missed jump costs nothing, a mistimed one costs the run.',
            'Take coins on the way up only where the route is already safe; the score per coin is small next to the whole climb.',
            'Watch the tower edge, not your character: the edge is what tells you how far the next platform has rotated.',
        ],
        faq=[
            ('Is Tower Climb free?', 'Yes \u2014 free, no account, no install, and every sprite is served from mdnexa.online.'),
            ('Who made it?', 'Tower Climb is Jake Gordon\u2019s open-source javascript-tower-platformer, MIT licensed. It is a prototype he published with the source, and we host it as a game.'),
            ('What did you change?', 'Removed a Google Fonts link, so the page loads nothing from another server. The level and its physics are unmodified.'),
            ('Does it work on a phone?', 'Yes \u2014 we added a small on-screen pad with left, right and jump. The stage shrinks to fit the screen.'),
        ],
        scores_note='Coins collected in the run, read from the game\u2019s own HUD.',
        links=[('/play/tower-game/', 'Tower Game'), ('/play/sky-hop/', 'Sky Hop'),
               ('/play/neon-runner/', 'Neon Runner'), ('/play/dino-run/', 'Dino Run'),
               ('/play/outrun-racer/', 'Outrun Racer'), ('/play/gauntlet/', 'Gauntlet')],
    ),

    # ------------------------------------------------------------------ Snakes
    page(
        slug='snakes', title='Snakes', ratio='4/3',
        genre=['Action', 'Arcade'], accent='#8ce99a', accent2='#ffe066',
        kicker='2D arcade \u00b7 eat, grow, turn',
        meta_title='Snakes \u2014 a free Snake game with a proper arcade cabinet | MD Nexa',
        desc=('Snakes is a free Snake game that runs in the browser: eat what the board gives you, grow, '
              'and do not cross yourself. Scoring, high scores and a cabinet look. Open source under the '
              'MIT licence, hosted here with a shared leaderboard. No install, no account, nothing '
              'loaded from another site.'),
        og_title='Snakes \u2014 the old rule, with a proper arcade face',
        og_desc='Eat, grow, turn. High scores, a menu and a soundtrack, in a browser tab.',
        h1='Snakes',
        tagline='Eat, grow, turn \u2014 and the board is only as big as your nerve allows it to be.',
        meta=['1 player', 'Arrow keys &amp; touch pad', '2D \u00b7 arcade'],
        hero=('Snakes is the oldest game here and the one with the least to apologise for: you are a '
              'line, the board has food on it, and every meal makes the line longer and the board '
              'smaller. What this version adds is presentation \u2014 a title screen, a menu, a high '
              'score table and a soundtrack \u2014 which is exactly what the game has always needed. '
              'Turns are instant, so the only input that matters is the turn you do not make: the walls '
              'are fatal, your own tail is fatal, and the timing gets tighter with every length. It is '
              'Jake Gordon\u2019s javascript-snakes, MIT licensed, served from mdnexa.online with its '
              'sprites and sounds in the folder.'),
        hud=[('Score', 'score')],
        hint=('Arrow keys turn, Enter confirms in the menu. On a phone, the on-screen pad gives you the '
              'four directions and Enter. Post your score from the top bar.'),
        howto=[
            '<b>Turn:</b> the arrow keys turn the snake instantly; it never stops and never slows. Press Enter on the menu to start a game.',
            '<b>Eat:</b> each piece of food makes the snake longer and the score bigger. The longer you are, the less room there is.',
            '<b>Do not:</b> the walls are fatal and so is your own tail. There is no pause and no undo.',
            '<b>Score:</b> points per piece of food, and the high score is kept on this device as well as on the shared board.',
        ],
        tips=[
            'Hug one wall until the snake is long: a spiral is easier to keep clear than a free roam.',
            'Turn early rather than late \u2014 the snake takes a full square before it changes direction, so a late turn is a wall.',
            'The tail is your only obstacle that moves predictably. Plan a route that never needs a turn inside it.',
            'Slow down when the board gets tight. The snake does not, but your decisions can.',
        ],
        faq=[
            ('Is Snakes free?', 'Yes \u2014 free, no account, no install, and its sprites and music are served from mdnexa.online.'),
            ('Who made it?', 'Snakes is Jake Gordon\u2019s open-source javascript-snakes, MIT licensed. We host it from its own repository and keep the licence in the game folder.'),
            ('Can more than one person play?', 'The version here is a one-player game with a high-score table. The original repository also explored local multiplayer, but the page hosts the single-player build.'),
            ('Does it work on a phone?', 'Yes \u2014 we added an on-screen pad with the four directions and Enter, because the original is keyboard-only.'),
        ],
        scores_note='The game\u2019s own score, read from its scoreboard.',
        links=[('/play/delta-strike/', 'Delta Strike'), ('/play/neon-snake/', 'Neon Snake'),
               ('/play/dino-run/', 'Dino Run'), ('/play/tower-climb/', 'Tower Climb'),
               ('/play/gauntlet/', 'Gauntlet'), ('/play/2048/', '2048')],
    ),

    # --------------------------------------------------------------- Blockrain
    page(
        slug='blockrain', title='Blockrain', ratio='2/3',
        genre=['Puzzle', 'Arcade'], accent='#7bc8ff', accent2='#ff8fb1',
        kicker='2D tetris \u00b7 twelve themes, one rule',
        meta_title='Blockrain \u2014 a free Tetris game with a proper look | MD Nexa',
        desc=('Blockrain is a free Tetris game that runs in the browser: falling pieces, seven shapes, '
              'and a board that punishes a flat stack. Open source under the MIT licence, hosted here '
              'with a shared leaderboard. No install, no account, nothing loaded from another site.'),
        og_title='Blockrain \u2014 the old rule, in a new coat',
        og_desc='Tetris with a clean look, a speed curve and a score worth chasing. Plays with the keyboard or by touch.',
        h1='Blockrain',
        tagline='Seven shapes, a 10\u00d720 board, and a speed curve that arrives sooner than you expect.',
        meta=['1 player', 'Touch &amp; keyboard', '2D \u00b7 puzzle'],
        hero=('Blockrain is Tetris, without apology and without a gimmick. The seven shapes fall, the '
              'board is ten wide, and clearing four rows at once is still worth more than four separate '
              'ones. What it brings is a clean presentation: a proper score panel, a next-piece window, '
              'a pause that actually pauses, and a speed curve that turns a cautious first minute into a '
              'very fast third one. It plays with the keyboard on a desktop and with taps and swipes on '
              'a phone, which is the right split for a game where the control scheme is half the '
              'difficulty. It is Aerolab\u2019s open-source Blockrain, MIT licensed, served from '
              'mdnexa.online with its own fonts, images and jQuery in the folder.'),
        hud=[('Score', 'score')],
        hint=('Arrow keys move and turn, the up arrow rotates, the down arrow drops, space hard-drops. On '
              'a phone, tap to rotate and swipe to move. Post your score from the top bar.'),
        howto=[
            '<b>Move:</b> the left and right arrows slide the piece, the up arrow rotates it, the down arrow drops it faster and Space drops it all the way.',
            '<b>Clear rows:</b> a full row disappears. Four at once is a Tetris and scores far more than the same four rows cleared one at a time.',
            '<b>Speed:</b> the fall speed rises with your score, so the board you can read at 500 points is a different game at 5000.',
            '<b>Score:</b> points per row, multiplied by the level, and a drop bonus. It is the game\u2019s own number.',
        ],
        tips=[
            'Keep the stack flat and leave one column open. A flat stack is a board you can still rescue at speed.',
            'Do not rotate a piece to make it fit if the fit leaves a hole \u2014 holes are permanent until the row above them clears.',
            'Save the long piece. A four-row clear is worth more than any three-row emergency.',
            'Hard-dropping is faster and scores better than nudging a piece down with the arrow key.',
        ],
        faq=[
            ('Is Blockrain free?', 'Yes \u2014 free, no account, no install, and its jQuery, fonts and images are all served from mdnexa.online.'),
            ('Who made it?', 'Blockrain is Aerolab\u2019s open-source Tetris, MIT licensed. We host the demo build from its own repository and keep the licence text in the game folder.'),
            ('Is it real Tetris?', 'It is the rule set, not the brand: seven shapes, a 10\u00d720 board, row clears and a speed curve. The name and the trademark belong to The Tetris Company, which is why this one is called Blockrain.'),
            ('Does it work on a phone?', 'Yes \u2014 the theme is touch-ready: tap to rotate, swipe to move, and the board is drawn at phone shape.'),
        ],
        scores_note='The game\u2019s own score, read from its score panel.',
        links=[('/play/block-out/', 'Block Out'), ('/play/neon-stack/', 'Neon Stack'),
               ('/play/tower-game/', 'Tower Game'), ('/play/hexapipes/', 'HexaPipes'),
               ('/play/memory-grid/', 'Memory Grid'), ('/play/2048/', '2048')],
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
