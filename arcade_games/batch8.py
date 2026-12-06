#!/usr/bin/env python3
"""Batch 8: ten more open-source games, three of them 3D.

Three are true 3D: Voxel Musou (a Three.js crowd battle), Cube Range (the
three.js first-person physics range) and Orb Island (the LittleJS 3D terrain
demo). The other seven are 2D: Gem Shift, Paddle Duel, Classic Pool, Asteroid
Field, Crate Climber, Brick Storm and Tap Tap Tap.

Every one is MIT licensed, served from mdnexa.online with its engine and art in
its own folder, and credited inside the game folder. Each import retires one
imported card from the arcade index: see REPLACED in tools/build_catalog.py.

The ten pages are split across this file and batch8b.py.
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
    'voxel-musou': ('https://github.com/mike007jd/voxel-musou', 'mike007jd',
                    'https://github.com/mike007jd',
                    'aba5fb8f43b713e88e8ac3a3105e48f01941dc7f', 'MIT'),
    'cube-range': ('https://github.com/mrdoob/three.js', 'the three.js authors',
                   'https://threejs.org',
                   'beab9e845f9e5ae11d648f55b24a0e910b56a85a', 'MIT'),
    'orb-island': ('https://github.com/KilledByAPixel/LittleJS', 'KilledByAPixel',
                   'https://github.com/KilledByAPixel',
                   '39251f4219746fe1cd46bb34768a82a433bdc9f1', 'MIT'),
    'gem-shift': ('https://github.com/KilledByAPixel/LittleJS', 'KilledByAPixel',
                  'https://github.com/KilledByAPixel',
                  '39251f4219746fe1cd46bb34768a82a433bdc9f1', 'MIT'),
    'paddle-duel': ('https://github.com/jakesgordon/javascript-pong', 'Jake Gordon',
                    'https://jakesgordon.com',
                    'ca3240536e4f79ab7144388e56ed19de715b6662', 'MIT'),
    'classic-pool': ('https://github.com/henshmi/Classic-Pool-Game', 'henshmi',
                     'https://github.com/henshmi',
                     'f60e9b824648faabe1d931e9116b20333559da2a', 'MIT'),
    'asteroid-field': ('https://github.com/dmcinnes/HTML5-Asteroids', 'Doug McInnes',
                       'https://github.com/dmcinnes',
                       '930301cbda83ed3b120f64b801d937d077ee2da0', 'MIT'),
    'crate-climber': ('https://github.com/KilledByAPixel/LittleJS', 'KilledByAPixel',
                      'https://github.com/KilledByAPixel',
                      '39251f4219746fe1cd46bb34768a82a433bdc9f1', 'MIT'),
    'brick-storm': ('https://github.com/KilledByAPixel/LittleJS', 'KilledByAPixel',
                    'https://github.com/KilledByAPixel',
                    '39251f4219746fe1cd46bb34768a82a433bdc9f1', 'MIT'),
    'tap-tap-tap': ('https://github.com/MahdiF/taptaptap', 'Mahdi F.',
                    'https://github.com/MahdiF',
                    'da4b06a051c8ad1ddeb429232e56478f02811fb7', 'MIT'),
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
                   'Its licence text and a note on the changes we made are in play/%s/game/.'
                   % (kw['title'], author, lic, slug)),
        'scores_label': 'Shared leaderboard',
    })
    g.update(kw)
    return g


GAMES = [

    # ------------------------------------------------------------- Voxel Musou
    page(
        slug='voxel-musou', title='Voxel Musou', ratio='16/9',
        genre=['Action', 'Fighting'], accent='#f2c14e', accent2='#b3261e',
        kicker='3D voxel battle \u00b7 one hero, three hundred soldiers',
        meta_title='Voxel Musou \u2014 a free 3D voxel crowd battle in the browser | MD Nexa',
        desc=('Voxel Musou is a free 3D action game that runs in the browser: one hero with a spear '
              'against three hundred voxel soldiers, combo attacks, a morale bar and a battlefield that '
              'keeps feeding you enemies. Open source under the MIT licence, hosted here. No install, no '
              'account, nothing loaded from another site.'),
        og_title='Voxel Musou \u2014 one spear against a field of voxels',
        og_desc='A Three.js crowd battle: combos, a morale bar and three hundred soldiers made of cubes.',
        h1='Voxel Musou',
        tagline='One hero, one spear, and a field that keeps sending more soldiers at you.',
        meta=['1 player', 'Keyboard &amp; mouse', '3D \u00b7 action'],
        hero=('Voxel Musou is what a musou game looks like when every soldier is a cube. You are a '
              'spear hero dropped into a battlefield that renders a crowd of three hundred voxel '
              'soldiers around you, and the game is built around that number: swings carve through '
              'several enemies at once, the combo counter climbs as long as you keep hitting '
              'something, and the crowd closes back in whenever you stop. There is a morale bar, '
              'officers to cut down, and a camera that pulls back so you can see the shape of the '
              'fight rather than the face of one soldier. Everything is drawn by Three.js from the '
              'game\u2019s own folder \u2014 no models are downloaded, the voxel figures are built in '
              'code. It is mike007jd\u2019s open-source project, MIT licensed, and it plays in the tab '
              'you are reading.'),
        hud=[('Time on the field', 'score')],
        hint=('W A S D moves, the mouse looks, the left button attacks and the right button guards. '
              'Space jumps and Shift dashes. A keyboard and a mouse are needed for this one.'),
        howto=[
            '<b>Move and fight:</b> W A S D walks, the mouse turns the camera, the left button swings the spear. A swing hits everything in front of it, which is the whole point of a crowd.',
            '<b>Combo:</b> keep hitting and the counter keeps climbing. It resets when you are hit or when you stop connecting, so pressure is the mechanic.',
            '<b>Guard and dash:</b> the right button blocks, Shift dashes out of a crowd. Blocking costs stamina, and a broken guard leaves you in the middle of three hundred soldiers.',
            '<b>Score:</b> this page cannot read the game\u2019s inside-the-canvas score, so the board counts minutes on the field and says so. The game keeps its own kill and combo numbers on the HUD.',
        ],
        tips=[
            'Fight at the edge of the crowd, not the middle: the spear reaches further than it looks and the soldiers do not surround you as fast.',
            'Officers are worth more than soldiers and hit harder. Clear the rank and file around one before you commit to it.',
            'Dash is defence as much as movement: a dash through a group is a swing you do not have to block.',
            'The camera is your worst enemy in a tight group. Pull the mouse back before you start swinging and keep the horizon in view.',
        ],
        faq=[
            ('Is Voxel Musou free?', 'Yes \u2014 free, no account, no install, and every file is served from mdnexa.online.'),
            ('Who made it?', 'Voxel Musou is mike007jd\u2019s open-source voxel action game, MIT licensed. We host it from its own repository, with the licence text and a note on our changes in the game folder.'),
            ('What did you change?', 'Nothing in the game: the page, its sources and the Three.js build it ships with were already self-contained. We left out the promotional video, which the game never loads.'),
            ('Does it work on a phone?', 'It loads, but it is a keyboard-and-mouse game: three hundred voxel soldiers need a mouse to look around and WASD to move. A computer is the screen for this one.'),
        ],
        scores_note='Minutes on the field on this visit. The game draws its score into its own canvas, so this board counts length of stay and is labelled as one.',
        links=[('/play/cube-range/', 'Cube Range'), ('/play/kilnheart/', 'Kilnheart'),
               ('/play/ring-battle/', 'Ring Battle'), ('/play/sunforge/', 'Sunforge'),
               ('/play/crate-climber/', 'Crate Climber'), ('/play/voxelcraft/', 'Voxelcraft')],
    ),

    # ---------------------------------------------------------------- Cube Range
    page(
        slug='cube-range', title='Cube Range', ratio='16/9',
        genre=['Shooter', 'Sandbox'], accent='#9be15d', accent2='#4ed5ff',
        kicker='3D first person \u00b7 physics you can throw',
        meta_title='Cube Range \u2014 a free 3D physics playground in the browser | MD Nexa',
        desc=('Cube Range is a free 3D first-person playground that runs in the browser: a test range '
              'of platforms and corridors, a player with real capsule physics, and cubes you can pick '
              'up and throw at anything. Open source under the MIT licence, hosted here. No install, '
              'no account, nothing loaded from another site.'),
        og_title='Cube Range \u2014 jump, land, throw a cube at it',
        og_desc='A three.js first-person range with capsule physics, a collision world you can climb and cubes you can throw.',
        h1='Cube Range',
        tagline='A first-person range with real physics, and a handful of cubes to throw around it.',
        meta=['1 player', 'Keyboard &amp; mouse', '3D \u00b7 first person'],
        hero=('Cube Range is the three.js first-person demo, and what makes it worth playing is that '
              'nothing here is a fake: the player is a capsule with gravity, friction and a step '
              'height, the world is a triangle mesh with an octree built from it, and the cubes you '
              'throw are dynamic bodies that collide with the level and with each other. So you can '
              'climb a wall that was not meant to be climbed, throw a cube at a stack and watch it '
              'come down, and jump off a ledge and land badly. The range is small and the physics are '
              'the game. The three.js authors\u2019 open-source example, MIT licensed, with Three.js '
              'and every addon it uses served from this folder \u2014 no CDN, no model server.'),
        hud=[('Time on the range', 'score')],
        hint=('W A S D walks, the mouse looks, Space jumps, Shift sprints and C crouches. Click to '
              'throw a cube. The panel in the top corner toggles the camera and the debug view.'),
        howto=[
            '<b>Move:</b> W A S D walks, the mouse looks, Space jumps. Shift sprints, C crouches, and the player has a step height, so low ledges do not need a jump.',
            '<b>Throw:</b> click to throw a cube forward. It is a physics body: it bounces, it rolls, and it knocks other cubes over.',
            '<b>Climb:</b> the range is a collision mesh, not a set of invisible walls. If the geometry has a ledge, you can stand on it \u2014 that is the point of the demo.',
            '<b>Score:</b> there is no score, so the board counts minutes on the range and says so. The debug panel shows the physics numbers if you want them.',
        ],
        tips=[
            'Sprint and jump together at a ledge: the extra speed carries further than the jump height suggests.',
            'Throw a cube at the base of a stack rather than the top. The physics does the rest.',
            'Crouch before a low opening rather than jumping into it \u2014 the capsule is taller than it looks.',
            'Turn the camera to third person in the panel if the first-person view makes the jumps hard to judge.',
        ],
        faq=[
            ('Is Cube Range free?', 'Yes \u2014 free, no account, no install, and Three.js, the addons and the world model are all served from mdnexa.online.'),
            ('Who made it?', 'Cube Range is the first-person physics example from the three.js project, MIT licensed. We host it from the project\u2019s own repository with the licence text in the game folder.'),
            ('What did you change?', 'The page imported Three.js and six addon modules from a CDN; the same version (0.170.0) is vendored into the game folder and the import map points at it.'),
            ('Does it work on a phone?', 'It loads and it draws, but it is a keyboard-and-mouse game: looking and throwing need a mouse. A computer is the screen for this one.'),
        ],
        scores_note='Minutes on the range on this visit. The demo keeps no score, so the board counts length of stay and is labelled as one.',
        links=[('/play/voxel-musou/', 'Voxel Musou'), ('/play/orb-island/', 'Orb Island'),
               ('/play/astray/', 'Astray'), ('/play/ring-battle/', 'Ring Battle'),
               ('/play/kilnheart/', 'Kilnheart'), ('/play/voxelcraft/', 'Voxelcraft')],
    ),

    # --------------------------------------------------------------- Orb Island
    page(
        slug='orb-island', title='Orb Island', ratio='16/9',
        genre=['Action', 'Arcade'], accent='#6fe3ff', accent2='#ffd166',
        kicker='3D island \u00b7 roll, jump, collect',
        meta_title='Orb Island \u2014 a free 3D ball-and-orbs game in the browser | MD Nexa',
        desc=('Orb Island is a free 3D game that runs in the browser: roll a ball over a hilly island, '
              'jump, collect the glowing orbs and leave a trail behind you. Shadows, fog, a forest and '
              'a daylit sky, all in one page. Open source under the MIT licence, hosted here. No '
              'install, no account, nothing loaded from another site.'),
        og_title='Orb Island \u2014 roll the island flat, one orb at a time',
        og_desc='A ball, a hilly 3D island and a handful of glowing orbs. Shadows, fog and a trail, in one page.',
        h1='Orb Island',
        tagline='A ball, a hillside, and a handful of orbs placed where the hill is steepest.',
        meta=['1 player', 'Arrow keys &amp; touch pad', '3D \u00b7 arcade'],
        hero=('Orb Island is the LittleJS 3D demo turned into a small game: you roll a ball across a '
              'terrain built from a height map, jump what gets in the way, and collect the orbs that '
              'are scattered up and down the island. What makes it worth a page rather than a '
              'screenshot is the scenery \u2014 real shadows, fog that gathers in the valleys, a forest '
              'of shared meshes, point lights with lens flares and a sky that does the work of a '
              'sunset. The island is small and the orbs are placed to make you take the long way '
              'round, which is all a collect-a-thon needs. It is KilledByAPixel\u2019s open-source '
              'engine demo, MIT licensed, and both the engine and the level come from this domain.'),
        hud=[('Time on the island', 'score')],
        hint=('Arrow keys roll the ball, Space jumps. On a phone the on-screen pad gives you the same '
              'arrows and a jump button.'),
        howto=[
            '<b>Roll:</b> the arrow keys push the ball across the terrain. It keeps momentum, so a slope is faster than a flat and a stop takes planning.',
            '<b>Jump:</b> Space. The ball jumps, and the island has ridges placed to make you use it.',
            '<b>Collect:</b> the orbs are the goal. They are spread across the island rather than lined up, so the route between them is the game.',
            '<b>Score:</b> the game keeps its own count on screen. This page cannot read it out of the canvas, so the board counts minutes on the island and says so.',
        ],
        tips=[
            'Build speed before a slope rather than on it \u2014 the ball loses most of its momentum climbing.',
            'The camera follows the ball, not the island: the orb you are aiming at is easier to judge against the horizon than against the ground.',
            'Collect the low orbs first; the high ones are where the jumping goes wrong.',
            'The island is generated from the same seed every load, so a second run is a route you can learn.',
        ],
        faq=[
            ('Is Orb Island free?', 'Yes \u2014 free, no account, no install, and the engine, the level and the sprites are all served from mdnexa.online.'),
            ('Who made it?', 'Orb Island is the 3D example from KilledByAPixel\u2019s open-source LittleJS engine, MIT licensed. We host the demo and its engine bundle from its own repository, with the licence in the game folder.'),
            ('What did you change?', 'The page pointed at the repository\u2019s dist folder for the engine; the engine now sits next to the game. We added an on-screen pad for touch screens.'),
            ('Does it work on a phone?', 'Yes \u2014 the engine handles touch, and we added the arrow pad and a jump button. The island is small enough for a phone screen.'),
        ],
        scores_note='Minutes on the island on this visit. The game draws its own counter into the canvas, so the board counts length of stay and is labelled as one.',
        links=[('/play/voxelcraft/', 'Voxelcraft'), ('/play/tiny-world/', 'TinyWorld'),
               ('/play/sky-isles/', 'Sky Isles'), ('/play/astray/', 'Astray'),
               ('/play/cube-range/', 'Cube Range'), ('/play/block-out/', 'Block Out')],
    ),

    # ----------------------------------------------------------------- Gem Shift
    page(
        slug='gem-shift', title='Gem Shift', ratio='4/3',
        genre=['Puzzle', 'Arcade'], accent='#c79bff', accent2='#4ed5ff',
        kicker='2D match-3 \u00b7 swap, match, cascade',
        meta_title='Gem Shift \u2014 a free match-3 puzzle game in the browser | MD Nexa',
        desc=('Gem Shift is a free match-3 puzzle that runs in the browser: swap two neighbouring '
              'gems, line up three or more, and let the cascade do the rest. A board with its own '
              'high score and a pace that keeps moving. Open source under the MIT licence, hosted '
              'here. No install, no account, nothing loaded from another site.'),
        og_title='Gem Shift \u2014 three in a row, then four by accident',
        og_desc='A match-3 board with cascades, combos and a best score kept on your device.',
        h1='Gem Shift',
        tagline='Swap two gems, line up three, and watch the board fall into a combo you did not plan.',
        meta=['1 player', 'Mouse &amp; touch', '2D \u00b7 match-3'],
        hero=('Gem Shift is match-3 with its priorities right: the board falls, the cascades chain, '
              'and a swap that looks ordinary can set off the whole screen. You swap two neighbouring '
              'gems, three or more of a colour disappear, and what falls in can match again \u2014 which '
              'is where the big scores live. There is no timer ticking you down and no lives to lose: '
              'the game is the board, a combo counter, and a best score kept on the device. It plays '
              'with a mouse on a computer or a finger on a phone, which is the right split for a puzzle '
              'like this. KilledByAPixel\u2019s open-source LittleJS, MIT licensed, engine and board '
              'served from this folder.'),
        hud=[('Time on the board', 'score')],
        hint=('Drag a gem onto a neighbour, or click one and then the other, to swap. Three in a row '
              'clears. On a phone, drag with a finger.'),
        howto=[
            '<b>Swap:</b> drag a gem onto the one next to it, or click one and then the other. A swap that does not make a match is refused and the gems go back.',
            '<b>Match:</b> three or more of the same colour in a row or a column disappear, and everything above them falls.',
            '<b>Cascade:</b> a falling gem that completes another line clears it too, and a chain of those is where the score climbs.',
            '<b>Score:</b> the game keeps its own score and its own best on the device. This page cannot read a number out of the canvas, so the board counts minutes on the board and says so.',
        ],
        tips=[
            'Work from the bottom of the board: a match low down shifts more gems than one at the top, and the cascades are bigger.',
            'Look for a swap that sets up two matches rather than one \u2014 the second is free points and a longer chain.',
            'A board with no obvious move is usually one swap away from a cascade. Check the corners before you give up on it.',
            'Do not chase a single colour. The score comes from chains, and chains come from a board that is still mixed.',
        ],
        faq=[
            ('Is Gem Shift free?', 'Yes \u2014 free, no account, no install, and the engine and the board are served from mdnexa.online.'),
            ('Who made it?', 'Gem Shift is the match-3 example from KilledByAPixel\u2019s open-source LittleJS engine, MIT licensed. We host the example and its engine bundle from the same repository.'),
            ('What did you change?', 'The example imported the engine from the repository\u2019s dist folder; the bundle now sits next to the game. The game itself is untouched.'),
            ('Does it work on a phone?', 'Yes \u2014 dragging with a finger is the natural way to play a match-3, and the board scales to the screen.'),
        ],
        scores_note='Minutes on the board on this visit. The game draws its score inside the canvas, so the board counts length of stay and is labelled as one.',
        links=[('/play/paddle-duel/', 'Paddle Duel'), ('/play/blockrain/', 'Blockrain'),
               ('/play/memory-grid/', 'Memory Grid'), ('/play/hexapipes/', 'HexaPipes'),
               ('/play/2048/', '2048'), ('/play/block-out/', 'Block Out')],
    ),

    # -------------------------------------------------------------- Paddle Duel
    page(
        slug='paddle-duel', title='Paddle Duel', ratio='4/3',
        genre=['Sports', 'Arcade'], accent='#8ce99a', accent2='#ffd166',
        kicker='2D arcade \u00b7 two paddles, one ball',
        meta_title='Paddle Duel \u2014 a free two-paddle arcade game in the browser | MD Nexa',
        desc=('Paddle Duel is a free arcade game that runs in the browser: two paddles, one ball, '
              'and a computer opponent that actually returns. Play a friend on one keyboard, or '
              'watch the computer play itself. Open source under the MIT licence, hosted here. No '
              'install, no account, nothing loaded from another site.'),
        og_title='Paddle Duel \u2014 the ball does not slow down',
        og_desc='The two-paddle arcade original, with a computer opponent, sound and a second player on the same keyboard.',
        h1='Paddle Duel',
        tagline='Two paddles, one ball, and a score that only moves when somebody misses.',
        meta=['1\u20132 players', 'Keyboard &amp; touch pad', '2D \u00b7 arcade'],
        hero=('Paddle Duel is the two-paddle arcade game, and it is still the cleanest ruleset ever '
              'put on a screen: a ball, two paddles, and the ball gets faster every time it is hit. '
              'The angle it leaves a paddle depends on where it hits, so the middle is a straight '
              'return and the edge is a shot, and the whole game is the small correction you make '
              'between those two. There is a computer opponent with a real AI \u2014 it aims, it '
              'misses, and it gets better as the rally goes on \u2014 plus a two-player mode on one '
              'keyboard and a demo mode where you can just watch. Jake Gordon\u2019s open-source '
              'Pong, MIT licensed, with its sounds and images in the folder.'),
        hud=[('Time at the table', 'score')],
        hint=('Press 1 for one player, 2 for two, 0 to watch the computer play itself. Player one '
              'uses Q and A, player two uses P and L. On a phone, the pad gives you those keys.'),
        howto=[
            '<b>Start:</b> press 1 for a single-player game against the computer, 2 for two players on one keyboard, or 0 to watch the computer play itself.',
            '<b>Move:</b> player one uses Q (up) and A (down); player two uses P (up) and L (down). Esc abandons a game.',
            '<b>Angle:</b> the ball leaves the paddle at the angle it arrived. Hit with the middle for a straight return, with the edge for a shot.',
            '<b>Score:</b> a point when the ball passes a paddle, and the ball speeds up all rally. The page counts minutes at the table because the score is drawn in the canvas, and says so.',
        ],
        tips=[
            'Return with the edge of the paddle when you can: a straight return comes back to the same place, and the computer learns that place.',
            'Do not chase the ball \u2014 move to where it will be after the bounce, not where it is now.',
            'The ball speeds up on every hit. A long rally is won by the player who makes fewer corrections, not the one who moves more.',
            'In two-player mode, the second player has the advantage of the top keys and the disadvantage of reading the ball upside down. Use it.',
        ],
        faq=[
            ('Is Paddle Duel free?', 'Yes \u2014 free, no account, no install, and the game, its sounds and its images are served from mdnexa.online.'),
            ('Who made it?', 'Paddle Duel is Jake Gordon\u2019s open-source javascript-pong, MIT licensed. We host it from its own repository with the licence text in the game folder.'),
            ('Why is it not called Pong?', 'Pong is Atari\u2019s name. The game here is the two-paddle rule set, credited to its author, under a name of its own.'),
            ('Does it work on a phone?', 'Yes \u2014 we added an on-screen pad with each player\u2019s two keys and the start key, because the original only listens for a keyboard.'),
        ],
        scores_note='Minutes at the table on this visit. The game keeps its score inside the canvas, so the board counts length of stay and is labelled as one.',
        links=[('/play/classic-pool/', 'Classic Pool'), ('/play/neon-bowling/', 'Neon Bowling'),
               ('/play/brick-storm/', 'Brick Storm'), ('/play/gem-shift/', 'Gem Shift'),
               ('/play/blockrain/', 'Blockrain'), ('/play/asteroid-field/', 'Asteroid Field')],
    ),


]

from batch8b import GAMES as GAMES_B  # noqa: E402

GAMES = GAMES + GAMES_B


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
