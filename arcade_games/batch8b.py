#!/usr/bin/env python3
"""Batch 8, second half: five more pages.

Split from batch8.py so neither file carries all ten games; batch8.py imports
this list and appends it after its own five.
"""
from batch8 import page

GAMES = [

    # ------------------------------------------------------------ Classic Pool
    page(
        slug='classic-pool', title='Classic Pool', ratio='16/9',
        genre=['Sports', 'Strategy'], accent='#7ee07e', accent2='#ffd166',
        kicker='2D billiards \u00b7 eight ball, one computer',
        meta_title='Classic Pool \u2014 a free 8-ball billiards game in the browser | MD Nexa',
        desc=('Classic Pool is a free eight-ball billiards game that runs in the browser: a full table, '
              'real cue physics, a computer opponent that plays its own shots, and the run of the '
              'table to think about. Open source under the MIT licence, hosted here. No install, no '
              'account, nothing loaded from another site.'),
        og_title='Classic Pool \u2014 eight ball, one computer, no excuses',
        og_desc='A proper billiards table with cue spin, a computer opponent and eight-ball rules, in a browser tab.',
        h1='Classic Pool',
        tagline='A full table, a cue you can put spin on, and a computer that does not hand you the frame.',
        meta=['1\u20132 players', 'Mouse &amp; touch', '2D \u00b7 billiards'],
        hero=('Classic Pool is eight-ball billiards with a real physics loop: the cue ball takes spin, '
              'the cushions are not sticky, and the balls collide the way they should, which means a '
              'shot you can picture is usually a shot you can make. The computer opponent is not a '
              'wall \u2014 it aims, it plays safe when it has nothing, and it will clear a table if you '
              'leave it one. The rules are the ones you know: solids and stripes, call the pocket on '
              'the eight, and a foul gives the table away. It looks like a pub table rather than a '
              'tech demo, which is the right call, and it runs from a folder in this repository with '
              'its own sprites and sounds. henshmi\u2019s open-source project, MIT licensed.'),
        hud=[('Time at the table', 'score')],
        hint=('Point with the mouse, hold the button and drag back to set power, release to shoot. The '
              'spin control is at the bottom of the screen. On a phone, the same gestures with a finger.'),
        howto=[
            '<b>Aim:</b> move the mouse around the cue ball to aim. The guide line shows the first contact, not the whole shot.',
            '<b>Shoot:</b> hold the left button and drag away from the ball to pull the cue back, then release. Further back is harder, and the power meter tells you where you are.',
            '<b>Spin:</b> the ball control at the bottom sets follow, draw and side. It is the difference between a pot and position, and position is the game.',
            '<b>Rules:</b> solids or stripes, and the eight last. A foul hands the table over, so a safe shot is often better than a hopeful pot.',
        ],
        tips=[
            'Play position, not pots: the table is won by leaving yourself an easy next shot, not by the shot you just made.',
            'On a thin cut, aim to make the ball rather than to make it beautifully. A scrappy pot with position beats a perfect miss.',
            'When you have no shot, play safe into a cushion rather than a wild attempt \u2014 the computer punishes a loose table.',
            'Draw is the most useful spin for a beginner: it stops the cue ball where it lands instead of letting it run into trouble.',
        ],
        faq=[
            ('Is Classic Pool free?', 'Yes \u2014 free, no account, no install, and the table, sprites and sounds are served from mdnexa.online.'),
            ('Who made it?', 'Classic Pool is henshmi\u2019s open-source eight-ball game, MIT licensed. We host it from its own repository and keep the licence text in the game folder.'),
            ('What did you change?', 'Added a touch bridge so a finger produces the mouse events the game already listens for. The physics and the rules are the author\u2019s.'),
            ('Does it work on a phone?', 'Yes \u2014 aiming and power work with a finger, and the table scales to the screen. It is easier with a mouse, because the cue needs small movements.'),
        ],
        scores_note='Minutes at the table on this visit. A frame has a winner rather than a score, so the board counts length of stay and is labelled as one.',
        links=[('/play/neon-bowling/', 'Neon Bowling'), ('/play/chess/', 'Chess'),
               ('/play/block-out/', 'Block Out'), ('/play/chess/', 'Chess'),
               ('/play/tic-tac-tactics/', 'Tic-Tac-Tactics'), ('/play/2048/', '2048')],
    ),

    # --------------------------------------------------------- Asteroid Field
    page(
        slug='asteroid-field', title='Asteroid Field', ratio='4/3',
        genre=['Shooter', 'Arcade'], accent='#9be15d', accent2='#4ed5ff',
        kicker='2D vector arcade \u00b7 turn, thrust, fire',
        meta_title='Asteroid Field \u2014 a free vector Asteroids game in the browser | MD Nexa',
        desc=('Asteroid Field is a free vector arcade game that runs in the browser: turn, thrust and '
              'fire at rocks that split when you hit them, with momentum that does not forgive a '
              'panic. The 1979 arcade rule set with a modern canvas. Open source under the MIT '
              'licence, hosted here. No install, no account, nothing loaded from another site.'),
        og_title='Asteroid Field \u2014 the rocks split, the momentum stays',
        og_desc='Turn, thrust and fire at asteroids that break into smaller ones. Vector arcade shooting with real inertia.',
        h1='Asteroid Field',
        tagline='No brakes, no friction, and rocks that turn into more rocks the moment you hit them.',
        meta=['1 player', 'Keyboard, touch controls &amp; pad', '2D \u00b7 vector arcade'],
        hero=('Asteroid Field is the 1979 vector arcade game, and the thing that still makes it hard '
              'is not the rocks \u2014 it is the inertia. The ship does not stop when you let go of the '
              'key; it keeps going, which means every thrust is a decision you live with for the next '
              'few seconds. Shoot a large asteroid and it splits into two smaller and faster ones, so '
              'a reckless first shot is a screen full of problems. The ship wraps at the edges, the '
              'rocks wrap too, and the only defence is a hyperspace jump that might put you somewhere '
              'worse. It is Doug McInnes\u2019s open-source HTML5 Asteroids, MIT licensed, with its own '
              'sounds and its bitmap font in the folder. Simple to learn, genuinely difficult to play '
              'well.'),
        hud=[('Time in the field', 'score')],
        hint=('Left and right arrows turn, up thrusts, Space fires. On a touch screen the game draws '
              'its own thrust, turn and fire buttons; we added a fire button to the pad as well.'),
        howto=[
            '<b>Turn and thrust:</b> the left and right arrows rotate the ship, the up arrow fires the engine. There is no brake and no friction: the ship keeps its momentum.',
            '<b>Fire:</b> Space. Large rocks split into two medium ones, medium into two small, and small ones disappear. The smaller they are, the faster they move.',
            '<b>Wrap around:</b> the ship and the rocks leave one edge of the screen and come back on the other. A rock that vanishes at the top is not gone.',
            '<b>Score:</b> points per rock, more for the small fast ones. This page counts minutes in the field because the game keeps its score in the canvas, and it says so.',
        ],
        tips=[
            'Thrust in short taps. A long burn is a ship you cannot stop before the next rock arrives.',
            'Clear the small rocks first when the screen is crowded \u2014 they are the ones that hit you from behind.',
            'Do not shoot the big rock you are flying towards. Go round it, then shoot it from a distance.',
            'Hyperspace is a last resort: it can drop you inside a rock, and the game does not warn you.',
        ],
        faq=[
            ('Is Asteroid Field free?', 'Yes \u2014 free, no account, no install, and the game, its sounds and its font are served from mdnexa.online.'),
            ('Who made it?', 'Asteroid Field is Doug McInnes\u2019s open-source HTML5 Asteroids, MIT licensed. We host it from its own repository with the licence text in the game folder.'),
            ('What did you change?', 'Added a viewport meta tag so the page fits a phone, and a fire key to the touch pad. The game and its physics are untouched.'),
            ('Does it work on a phone?', 'Yes \u2014 the game draws its own touch buttons for thrust, left, right and fire, and we added a fire button to the shared pad as a fallback.'),
        ],
        scores_note='Minutes in the field on this visit. The game keeps its score in the canvas, so the board counts length of stay and is labelled as one.',
        links=[('/play/asteroid-field/', 'Asteroid Field'), ('/play/void-patrol/', 'Void Patrol'),
               ('/play/delta-strike/', 'Delta Strike'), ('/play/ring-battle/', 'Ring Battle'),
               ('/play/brick-storm/', 'Brick Storm'), ('/play/gem-shift/', 'Gem Shift')],
    ),

    # ----------------------------------------------------------- Crate Climber
    page(
        slug='crate-climber', title='Crate Climber', ratio='16/9',
        genre=['Platformer', 'Action'], accent='#ffa54c', accent2='#8ce99a',
        kicker='2D platformer \u00b7 dig, climb, break everything',
        meta_title='Crate Climber \u2014 a free destructible-terrain platformer | MD Nexa',
        desc=('Crate Climber is a free platformer that runs in the browser: a generated level of '
              'crates and terrain you can break, ladders to climb, enemies to stomp and a run that '
              'rewards going up rather than going carefully. Open source under the MIT licence, hosted '
              'here. No install, no account, nothing loaded from another site.'),
        og_title='Crate Climber \u2014 the level is made of things you can break',
        og_desc='A generated platformer where the terrain is destructible and the only way is up.',
        h1='Crate Climber',
        tagline='A level of crates and dirt you are allowed to smash, and a climb that rewards impatience.',
        meta=['1 player', 'Keyboard, mouse &amp; touch', '2D \u00b7 platformer'],
        hero=('Crate Climber is the LittleJS platformer demo, and its one idea is destructible terrain: '
              'the level is made of tiles and crates that break when you hit them, so the route up is '
              'not fixed \u2014 you can dig through a wall, drop a crate on an enemy and open a shortcut '
              'that was not there when the level was generated. The level is procedural, with ladders, '
              'enemies and crates placed as you climb, so the second run is not the first one with a '
              'better memory. It is a starter project rather than a finished game, and it plays like '
              'one in the good sense: the physics are solid, the rules are obvious, and the fun is in '
              'the smashing. KilledByAPixel\u2019s LittleJS, MIT licensed, engine and level served from '
              'this folder.'),
        hud=[('Time on the climb', 'score')],
        hint=('Arrow keys or A D to move, up or W to jump, down or S to drop through a platform. On a '
              'phone the on-screen pad gives you the arrows and jump, and the game takes touch input '
              'directly.'),
        howto=[
            '<b>Move and jump:</b> the arrow keys walk, up jumps. Holding jump while landing on an enemy is a stomp; landing on one without it is not.',
            '<b>Break things:</b> crates break when you hit them from above or the side. The terrain is destructible, so a wall is a suggestion rather than a fact.',
            '<b>Climb:</b> ladders take you up, and the level keeps generating as you go. There is no finish line in the demo \u2014 the climb is the run.',
            '<b>Score:</b> the game keeps its own counter. This page counts minutes on the climb because the score lives in the canvas, and the page says so.',
        ],
        tips=[
            'Fall deliberately: a drop through a hole you made is faster than climbing back down a ladder.',
            'A crate above an enemy is worth more than the enemy itself \u2014 hit it and let gravity do the work.',
            'Do not break every wall. Some of them are holding up the route you are about to take.',
            'Jump late rather than early near the top of a ladder; the character has a little coyote time and it is generous.',
        ],
        faq=[
            ('Is Crate Climber free?', 'Yes \u2014 free, no account, no install, and the engine, the level data and the sprites are served from mdnexa.online.'),
            ('Who made it?', 'Crate Climber is the platformer example from KilledByAPixel\u2019s open-source LittleJS engine, MIT licensed. We host the example and its engine bundle from the same repository.'),
            ('What did you change?', 'The example imported the engine from the repository\u2019s dist folder; the bundle now sits next to the game. We added a jump key to the touch pad.'),
            ('Does it work on a phone?', 'Yes \u2014 the engine reads touch by itself, and the shared pad gives you the arrows and jump on top of that.'),
        ],
        scores_note='Minutes on the climb on this visit. The game keeps its own counter in the canvas, so the board counts length of stay and is labelled as one.',
        links=[('/play/tower-climb/', 'Tower Climb'), ('/play/sky-hop/', 'Sky Hop'),
               ('/play/neon-runner/', 'Neon Runner'), ('/play/dino-run/', 'Dino Run'),
               ('/play/orb-island/', 'Orb Island'), ('/play/voxel-musou/', 'Voxel Musou')],
    ),

    # ------------------------------------------------------------- Brick Storm
    page(
        slug='brick-storm', title='Brick Storm', ratio='16/9',
        genre=['Action', 'Puzzle'], accent='#ff8fd0', accent2='#6fe3ff',
        kicker='2D brick breaker \u00b7 one paddle, no mercy',
        meta_title='Brick Storm \u2014 a free brick-breaker with a glow in the browser | MD Nexa',
        desc=('Brick Storm is a free brick breaker that runs in the browser: a paddle, a ball, a wall '
              'of bricks and a particle system that makes every hit feel like something. Mouse, '
              'finger or gamepad. Open source under the MIT licence, hosted here. No install, no '
              'account, nothing loaded from another site.'),
        og_title='Brick Storm \u2014 the wall comes down one hit at a time',
        og_desc='A brick breaker with proper particles: paddle, ball, a wall of bricks and a glow on every hit.',
        h1='Brick Storm',
        tagline='A paddle, a ball, and a wall that behaves a lot better than you expect on the first try.',
        meta=['1 player', 'Mouse, touch &amp; gamepad', '2D \u00b7 brick breaker'],
        hero=('Brick Storm is the brick breaker with its priorities in the right order: the ball is '
              'fast, the paddle is honest, and the feedback is the point. Every brick you break throws '
              'particles, the screen shakes a little on a hard hit, and the wall is arranged so that '
              'clearing a column is a strategy rather than a lucky bounce. The paddle follows the '
              'mouse or a finger, so the game is about reading the angle rather than fighting the '
              'input, and a lost ball is your mistake rather than the game\u2019s. It is the breakout '
              'example that ships with KilledByAPixel\u2019s LittleJS, MIT licensed, with the engine, '
              'the bricks and the sprites in this folder.'),
        hud=[('Time at the wall', 'score')],
        hint=('Move the mouse to move the paddle; the ball bounces off it at the angle you meet it. On '
              'a phone, drag a finger. A gamepad works too.'),
        howto=[
            '<b>Paddle:</b> the paddle follows the mouse or a finger across the bottom of the screen, so there is no key to time.',
            '<b>Angle:</b> the ball leaves the paddle at the angle it arrived. Hit the ball with the side of the paddle to send it sideways, and with the middle to send it straight.',
            '<b>Clear the wall:</b> every brick is one hit. What is left of the wall is the state of the game, and a narrow gap is a ball you will lose.',
            '<b>Score:</b> the game keeps its own counter. This page counts minutes at the wall because the score is drawn in the canvas, and it says so rather than guessing.',
        ],
        tips=[
            'Keep the ball above the wall line rather than chasing it along the bottom \u2014 the higher it bounces, the more time you have.',
            'Use the paddle edges deliberately: a straight bounce is a ball that comes back to the same place.',
            'Clear a column rather than the middle. A hole in the wall is a route for the ball, and a wall with no hole is a wall you keep hitting.',
            'Do not move the paddle after the ball has passed it. The recovery is what loses the run.',
        ],
        faq=[
            ('Is Brick Storm free?', 'Yes \u2014 free, no account, no install, and the engine and sprites are served from mdnexa.online.'),
            ('Who made it?', 'Brick Storm is the breakout example from KilledByAPixel\u2019s open-source LittleJS engine, MIT licensed. We host it and its engine bundle from the same repository.'),
            ('What did you change?', 'The example imported the engine from the repository\u2019s dist folder; the bundle now sits next to the game. The game itself is untouched.'),
            ('Does it work on a phone?', 'Yes \u2014 the paddle follows a finger, which is arguably the better way to play a brick breaker. The stage is 16:9 and scales to the screen.'),
        ],
        scores_note='Minutes at the wall on this visit. The game draws its score in the canvas, so the board counts length of stay and is labelled as one.',
        links=[('/play/brick-breaker/', 'Brick Breaker'), ('/play/block-out/', 'Block Out'),
               ('/play/blockrain/', 'Blockrain'), ('/play/paddle-duel/', 'Paddle Duel'),
               ('/play/asteroid-field/', 'Asteroid Field'), ('/play/neon-stack/', 'Neon Stack')],
    ),

    # ------------------------------------------------------------- Tap Tap Tap
    page(
        slug='tap-tap-tap', title='Tap Tap Tap', ratio='9/16',
        genre=['Arcade', 'Action'], accent='#4ed5ff', accent2='#ffe066',
        kicker='2D reflex \u00b7 the whole game is one finger',
        meta_title='Tap Tap Tap \u2014 a free one-finger reflex game in the browser | MD Nexa',
        desc=('Tap Tap Tap is a free reflex game that runs in the browser and is played with one '
              'finger: hit the shapes as they appear, keep the pace, and do not tap the wrong thing. '
              'Built for a phone, works on a computer. Open source under the MIT licence, hosted here. '
              'No install, no account, nothing loaded from another site.'),
        og_title='Tap Tap Tap \u2014 one finger, no thinking',
        og_desc='A one-finger reflex game built for a phone: hit the shapes, keep the rhythm, do not miss.',
        h1='Tap Tap Tap',
        tagline='One finger, one rule: hit what lights up and keep the pace.',
        meta=['1 player', 'Touch &amp; mouse', '2D \u00b7 reflex'],
        hero=('Tap Tap Tap is the rare browser game built for a phone first: one finger, one target '
              'at a time, and a pace that does not wait for you. Shapes appear, you hit them, and the '
              'speed climbs until your finger is the limiting factor. There is no story and no '
              'learning curve \u2014 the whole game is the reflex loop, which is why it works in a '
              'queue as well as it works on a sofa. It runs in portrait, it takes a tap anywhere on '
              'the target, and it keeps its own best score on the device. Mahdi F.\u2019s open-source '
              'project, MIT licensed, with its icons, styles and sound effects in this folder.'),
        hud=[('Time tapping', 'score')],
        hint=('Tap the shapes as they appear. On a computer, click them. Nothing else is needed \u2014 '
              'no keyboard, no drag.'),
        howto=[
            '<b>Tap:</b> hit the target that appears. A tap anywhere on it counts, so precision is not the test \u2014 timing is.',
            '<b>Pace:</b> the targets come faster as you go. Missing one costs you; the game does not slow down to let you catch up.',
            '<b>Best score:</b> the game keeps its own best on the device, so a run can be compared to your last one.',
            '<b>Board:</b> this page cannot read the game\u2019s canvas score, so the shared board counts minutes tapping and says so.',
        ],
        tips=[
            'Use one thumb and keep it moving between targets rather than lifting it high \u2014 the distance is what costs you at speed.',
            'Play in portrait. The layout is built for it, and the targets are closer to your thumb.',
            'Do not chase a target you have already missed; the next one is already coming.',
            'A short session is the right session \u2014 the game is a sprint, not a marathon.',
        ],
        faq=[
            ('Is Tap Tap Tap free?', 'Yes \u2014 free, no account, no install, and every icon, style and sound is served from mdnexa.online.'),
            ('Who made it?', 'Tap Tap Tap is Mahdi F.\u2019s open-source tapping game, MIT licensed. We host the playable build from its own repository with the licence text in the game folder.'),
            ('What did you change?', 'Removed the Google Fonts link, the Google Analytics tag and the absolute favicon links, so the page opens no connection to another server.'),
            ('Does it work on a phone?', 'Yes \u2014 it is built for one. The stage is portrait, the controls are taps, and it fits a phone screen without scrolling.'),
        ],
        scores_note='Minutes tapping on this visit. The game keeps its score inside the canvas, so the board counts length of stay and is labelled as one.',
        links=[('/play/slice-rush/', 'Slice Rush'), ('/play/sky-hop/', 'Sky Hop'),
               ('/play/neon-stack/', 'Neon Stack'), ('/play/gem-shift/', 'Gem Shift'),
               ('/play/paddle-duel/', 'Paddle Duel'), ('/play/hole-city/', 'Hole City')],
    ),

]
