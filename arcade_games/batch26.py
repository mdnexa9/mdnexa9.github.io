#!/usr/bin/env python3
"""Batch 26: ten open-source games we host from their own folders.

Every game in this batch is somebody else's work, MIT licensed, served as a
static folder from play/<slug>/game/ with the licence, the upstream repository
and a note on what we changed next to it (SOURCE.md). None of them is built
here: they are copied as published and wrapped in a page.

Because the games run in an iframe and keep their own scoreboards, the page
board counts minutes played instead of inventing a number.
"""

from games import EN

SOURCES = {
    'pacman': ('https://github.com/mumuy/pacman', 'Haole Zheng (mumuy)', 'MIT'),
    'invaders': ('https://github.com/susam/invaders', 'Susam Pal', 'MIT'),
    'star-battle': ('https://github.com/gd4Ark/star-battle', '4Ark', 'MIT'),
    'wordpluck': ('https://github.com/knadh/wordpluck', 'Kailash Nadh', 'MIT'),
    'brickfall': ('https://github.com/jakesgordon/javascript-tetris', 'Jake Gordon', 'MIT'),
    'mahjong-solitaire': ('https://github.com/ScriptRaccoon/mahjong-solitaire', 'ScriptRaccoon', 'MIT'),
    'kaboom': ('https://github.com/pwmarcz/kaboom', 'Pawe\u0142 Marczewski', 'MIT'),
    'draughts': ('https://github.com/gartz/draughtsjs', 'Gabriel Reitz Giannattasio', 'MIT'),
    'sokoban': ('https://github.com/shunyue1320/sokoban', 'shunyue1320', 'MIT'),
    'bubble-shooter': ('https://github.com/rembound/Bubble-Shooter-HTML5', 'Rembound', 'MIT'),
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
                   'Its licence text, the upstream repository and a note on what we changed '
                   'are in play/%s/game/.' % (kw['title'], author, lic, slug)),
        'scores_label': 'Time on the board',
        'scores_note': ('Minutes played on this visit. %s keeps its own score inside the '
                        'game, so this board counts time and says so.' % kw['title']),
        'hud': [], 'hint': '',
        'links': [('/play/pacman/', 'Pac-Man'), ('/play/invaders/', 'Invaders'),
                  ('/play/star-battle/', 'Star Battle'), ('/play/wordpluck/', 'Word Pluck'),
                  ('/play/brickfall/', 'Brickfall'), ('/play/bubble-shooter/', 'Bubble Shooter')],
    })
    g.update(kw)
    return g


CSS = ('.bx-frame{display:block;width:100%;height:100%;border:0;background:#05060c}'
       '.bx .stage,.bx .frame{height:min(80vh,760px)}')

# Games whose own layout is a tall app (a board plus controls) rather than a
# landscape canvas: they get the whole screen height instead of a 4:3 pane, so
# the board is not cut off on a phone.
TALL = ('.pstage.bx{aspect-ratio:auto;height:min(84dvh,820px);max-height:none}'
        '.pstage.bx .bx-frame{height:100%}'
        '.pshell:fullscreen .pstage.bx{width:100vw;height:100dvh;max-width:none;'
        'max-height:none;aspect-ratio:auto;border-radius:0}')


GAMES = [

    # ------------------------------------------------------------------ PAC-MAN
    page(
        slug='pacman', title='Pac-Man', ratio='3/2',
        genre=['Arcade', 'Action'], accent='#ffd93d', accent2='#38e8ff',
        kicker='Arcade \u00b7 the 1980 classic \u00b7 four ghosts',
        meta_title='Pac-Man \u2014 the classic arcade game, free in your browser | MD Nexa',
        desc=('Pac-Man, the 1980 arcade game, rebuilt in HTML5 and free in your browser: '
              'clear a maze of pellets, eat a power pellet and turn the tables on four ghosts '
              'that each chase you with their own rule. Multiple levels, fruit bonuses, '
              'keyboard and touch, no install and no account.'),
        og_title='Pac-Man \u2014 four ghosts, one maze, no install',
        og_desc='The arcade original with individual ghost targeting, power pellets and fruit, in a single browser tab.',
        h1='Pac-Man',
        tagline='Four ghosts, four different ways of hunting you, and one power pellet that reverses all of it.',
        meta=['1 player', 'Arrow keys, WASD &amp; swipe', 'Arcade \u00b7 endless levels'],
        hero=('Pac-Man is the game that taught arcades that a maze could be a character. The '
              'maze here is the familiar 28-by-36 grid, and the four ghosts are not one enemy '
              'drawn four times: Blinky takes the shortest route to your tile, Pinky aims four '
              'tiles in front of your face, Inky mirrors Blinky through you and Clyde runs away '
              'when he gets close. Learn those four habits and the same maze that felt random '
              'becomes a route you can plan.\n\n'
              'This is Haole Zheng\u2019s HTML5 port, MIT licensed, and it keeps the details that '
              'matter: the ghosts alternate between scatter and chase phases, the power pellet '
              'turns them blue and edible for a few seconds and doubles the value of each one '
              'you catch in a row, and fruit appears twice a level for a fat bonus. Clear the '
              'pellets to advance, and the ghosts get faster while the fright time gets shorter '
              '\u2014 the difficulty curve is the original one, not a modern smoothing of it.'),
        hint=('Move with the arrow keys or WASD (or swipe on a phone), and press Space to pause. '
              'A power pellet makes the ghosts edible for a few seconds.'),
        howto=[
            '<b>Eat everything.</b> Clear the maze of small pellets to finish the level; the four big pellets in the corners are the power pellets.',
            '<b>Use the corners.</b> A power pellet turns every ghost blue for a few seconds. Each ghost you eat in that window is worth double the last: 200, 400, 800, 1600.',
            '<b>Watch the side tunnels.</b> The gaps left and right teleport you to the other side of the maze, and the ghosts slow down when they use them.',
            '<b>Learn the fruit.</b> A bonus appears under the ghost house twice per level. It is worth more than a hundred pellets, and it disappears quickly.',
            '<b>Pause before you commit.</b> Space pauses. In a dead end with three ghosts closing, that second is the difference between a plan and a loss.',
        ],
        tips=[
            'Do not clear the pellets around the power pellets early. Leave them as an escape route for the moment you are boxed in.',
            'Blinky speeds up as the level empties, so the last few pellets are the most dangerous part of the board, not the first.',
            'Turn at the last possible moment. The ghosts commit to a junction before you do, and a late turn sends them the wrong way.',
            'Eat ghosts in a chain. Four in one fright window is 3,000 points, which is worth more than clearing half a level of pellets.',
        ],
        faq=[
            ('Is Pac-Man free to play here?', 'Yes \u2014 free, no account, no install, and it runs on a phone as well as a desktop. Every file is served from mdnexa.online.'),
            ('Who made this version?', 'This port is Haole Zheng\u2019s (mumuy) HTML5 Pac-Man, MIT licensed. We host it, gave it a clean page and removed the original site\u2019s navigation and redirect script.'),
            ('Is this the real arcade game?', 'It is a faithful HTML5 port of the rules: the original maze layout, the four ghosts with their individual targeting, scatter and chase phases, power pellets, fruit and the level speed-up. It is not an emulation of the 1980 ROM, so the timings are close rather than cycle-exact.'),
            ('Does it work on a phone?', 'Yes. The game scales to the screen and responds to swipes as well as arrow keys.'),
            ('What changed from the original repository?', 'The publisher\u2019s header, footer, analytics and the script that redirected visitors away from copies on other domains were removed, and the page around the game was rebuilt. The game code itself is unchanged; SOURCE.md next to the game lists the commit.'),
        ],
        links=[('/play/invaders/', 'Invaders'), ('/play/star-battle/', 'Star Battle'),
               ('/play/bubble-shooter/', 'Bubble Shooter'), ('/play/brickfall/', 'Brickfall'),
               ('/play/kaboom/', 'Kaboom'), ('/play/draughts/', 'Draughts')],
    ),

    # ----------------------------------------------------------------- INVADERS
    page(
        slug='invaders', title='Invaders', ratio='4/3',
        genre=['Shooter', 'Arcade'], accent='#7dff6b', accent2='#38e8ff',
        kicker='Shooter \u00b7 one file \u00b7 waves that never stop',
        meta_title='Invaders \u2014 a free space shooter in one HTML file | MD Nexa',
        desc=('Invaders is a free browser space shooter: waves of aliens descend, you slide a '
              'ship along the bottom and shoot, with a shield, particle explosions and a local '
              'high-score list. The whole game is a single self-contained HTML file \u2014 no '
              'assets, no install, no account.'),
        og_title='Invaders \u2014 one ship, endless waves',
        og_desc='A single-file HTML5 space shooter with a shield, particle explosions and a high-score list that stays on your device.',
        h1='Invaders',
        tagline='One ship, one shield, and rows of aliens that speed up as their numbers fall.',
        meta=['1 player', 'Arrow keys &amp; Space', 'Shooter \u00b7 local high score'],
        hero=('Invaders is small in the way a good arcade game is small: one screen, one ship, '
              'one shield and a grid of aliens that walks sideways, steps down at the edge, and '
              'gets faster every time you thin it out. The tension comes from arithmetic. You '
              'can see exactly how many are left, you can see how low they have come, and you '
              'know that the next hit makes them quicker.\n\n'
              'Susam Pal\u2019s version is a single HTML file with everything inside it: the '
              'sprites are drawn from data, the explosions are particles generated at run time, '
              'the sound is synthesised, and the high scores are kept in your own browser. That '
              'makes it instant to load and the same on a phone as on a desktop, which is rare '
              'for a game from this era of the web. MIT licensed and served here unchanged.'),
        hint=('Move with the left and right arrow keys and fire with Space. The shield takes a '
              'few hits before it is gone; the aliens speed up as you clear them.'),
        howto=[
            '<b>Move and fire.</b> Left and right arrows move, Space fires. You can hold fire for a stream of shots.',
            '<b>Mind the shield.</b> The blocks above you absorb enemy fire but they erode. Where you stand decides which part of the shield is eaten first.',
            '<b>Clear the edges.</b> The formation steps down each time it reaches a wall, so killing one side first makes the descent happen sooner \u2014 or slower, if you keep them centred.',
            '<b>Do not let them land.</b> If the aliens reach your line the run is over, and they speed up with every kill.',
        ],
        tips=[
            'Move in small steps and keep firing. Standing still is how the shield over your head disappears first.',
            'Aim for the bottom row first: it is closest to you, and clearing it buys the most time before the formation steps down.',
            'The last alien in a wave moves fastest. Save a clear lane to dodge when only a few are left.',
        ],
        faq=[
            ('Is Invaders free?', 'Yes \u2014 free, no account, no install. The entire game is one HTML file served from this site, so it also works offline once loaded.'),
            ('Who made it?', 'Invaders is Susam Pal\u2019s single-file HTML5 shooter, MIT licensed. We renamed the file to index.html and host it unchanged.'),
            ('Where are the high scores kept?', 'In your browser, on your device. Nothing is uploaded, and clearing site data clears the scores.'),
            ('Does it work with touch?', 'The game is keyboard-first; on a phone it shows on-screen arrow and fire buttons instead.'),
        ],
        links=[('/play/pacman/', 'Pac-Man'), ('/play/star-battle/', 'Star Battle'),
               ('/play/asteroid-field/', 'Asteroid Field'), ('/play/bubble-shooter/', 'Bubble Shooter'),
               ('/play/brickfall/', 'Brickfall'), ('/play/kaboom/', 'Kaboom')],
    ),

    # -------------------------------------------------------------- STAR BATTLE
    page(
        slug='star-battle', title='Star Battle', ratio='2/1',
        genre=['Shooter', 'Arcade'], accent='#ff9b5e', accent2='#ff5fd2',
        kicker='Shooter \u00b7 fuel is the clock',
        meta_title='Star Battle \u2014 a free side-scrolling shooter in the browser | MD Nexa',
        desc=('Star Battle is a free side-scrolling shooter where fuel, not health, is the '
              'clock: shoot enemy ships and planets, catch the fuel canisters they drop, avoid '
              'hitting friendly ships, and post your name to a local high-score table. No '
              'install, no account, phone and desktop.'),
        og_title='Star Battle \u2014 shoot, refuel, do not hit your friends',
        og_desc='A side-scrolling shooter where the fuel bar is the real enemy and friendly fire costs you points.',
        h1='Star Battle',
        tagline='Your health bar is a fuel gauge, and every canister you miss is a second closer to the end.',
        meta=['1 player', 'WASD &amp; Space', 'Shooter \u00b7 high score'],
        hero=('Most shooters give you a health bar and a steady drip of enemies. Star Battle '
              'replaces the health bar with a fuel gauge that drains every second, so the '
              'question is never just "can I hit this?" but "is this worth the fuel?" Every '
              'enemy you kill drops a canister worth fifteen points of fuel, capped at thirty, '
              'and a collision burns fifteen at once \u2014 which means the aggressive line and '
              'the careful line have visibly different costs.\n\n'
              'The second twist is that the sky is crowded with things you should not shoot. '
              'Friendly ships drift across the screen and hitting one costs ten points; planets '
              'take two hits and pay ten. It is a shooter that asks you to aim at what is there '
              'and not at what is moving, and the high-score table at the end takes a name, '
              'which is why people keep coming back to beat the name above theirs.'),
        hint=('Fly with W, A, S and D and fire with Space. Fuel drains every second; catch the '
              'canisters that drop for +15, up to 30. P pauses and M mutes.'),
        howto=[
            '<b>Fly and shoot.</b> W, A, S and D move; Space fires. You can move and shoot at the same time, and you will need to.',
            '<b>Fuel is time.</b> You start with 15 and lose one a second. At zero the run ends, so the fuel bar is the length of your game.',
            '<b>Catch what drops.</b> Destroyed enemies leave fuel canisters: +15 fuel, capped at 30. Missing one is the same as taking a hit.',
            '<b>Do not hit friendlies.</b> Friendly ships and planets are in the same airspace. A friendly costs ten points; a planet takes two hits and pays ten.',
            '<b>Pause and mute.</b> P pauses the run, M mutes the sound.',
        ],
        tips=[
            'Chase the canister, not the kill. A kill with no canister catch is a net loss of fuel.',
            'Keep fuel below the cap only as long as you must: at 30 the drops are wasted, at 10 you are one mistake from the end.',
            'Planets are worth two shots and ten points. If a friendly is drifting past, stop firing rather than risk the ten-point penalty.',
            'The score can go negative. A run full of friendly fire is worse than not playing.',
        ],
        faq=[
            ('Is Star Battle free?', 'Yes \u2014 free, no account and no install, on phone and desktop.'),
            ('Who made it?', 'Star Battle is 4Ark\u2019s MIT-licensed HTML5 shooter. We translated the interface and instructions to English and host it here.'),
            ('Is there a leaderboard?', 'The game keeps a local high-score table on your own device and asks for a name at the end of a run. Nothing is sent anywhere.'),
            ('Why did the game end so quickly?', 'Fuel runs out in seconds if you do not refuel. Fifteen fuel is a fifteen-second run before any canister you catch, so early kills have to pay for themselves.'),
        ],
        links=[('/play/invaders/', 'Invaders'), ('/play/pacman/', 'Pac-Man'),
               ('/play/delta-strike/', 'Delta Strike'), ('/play/air-war/', 'Air War'),
               ('/play/bubble-shooter/', 'Bubble Shooter'), ('/play/kaboom/', 'Kaboom')],
    ),

    # --------------------------------------------------------------- WORDPLUCK
    page(
        slug='wordpluck', title='Word Pluck', ratio='4/3',
        genre=['Learning', 'Word'], accent='#f0c26a', accent2='#8fb8ff',
        kicker='Typing \u00b7 words fall \u00b7 you type',
        meta_title='Word Pluck \u2014 a free typing game that measures your real speed | MD Nexa',
        desc=('Word Pluck is a free browser typing game: words drift down the screen and you '
              'type them before they land, while it tracks words per minute, accuracy, level and '
              'score. A clean way to warm up your hands or actually measure how fast you type. '
              'No install, no account.'),
        og_title='Word Pluck \u2014 type the words before they land',
        og_desc='A typing game with a real words-per-minute and accuracy readout, not a score you can game.',
        h1='Word Pluck',
        tagline='Words fall, you type them, and the numbers at the side are an honest measure of how fast you really are.',
        meta=['1 player', 'Keyboard', 'Typing \u00b7 WPM &amp; accuracy'],
        hero=('Typing games usually reward the wrong thing: a combo counter that goes up whether '
              'or not you hit the right key. Word Pluck keeps the four numbers that actually '
              'describe a typist \u2014 words per minute, accuracy, words cleared and level \u2014 '
              'computed from real keystrokes, and it shows them while you play rather than at '
              'the end. Words drop from the top of the screen and you type them before they '
              'reach the bottom; a mistake does not end the run but it does show up in the '
              'accuracy figure, which is the one people watch.\n\n'
              'It is Kailash Nadh\u2019s game, MIT licensed, and it is deliberately plain: a white '
              'page, falling letters and a scoreboard. That is the point. There is no story to '
              'read and nothing to install \u2014 you type for two minutes and you know something '
              'about your hands that you did not know before.'),
        hint=('Type the falling words and press Space or Enter to submit each one. Mistakes cost '
              'accuracy, not lives; the game ends when a word reaches the bottom.'),
        howto=[
            '<b>Type what falls.</b> Each word drifts down the screen. Type it in order and submit it before it lands.',
            '<b>Watch the four numbers.</b> WPM, accuracy, words cleared and level are live. Accuracy is the honest one; WPM rewards guessing.',
            '<b>Level up.</b> Clearing words raises the level, which makes them fall faster and adds longer words.',
            '<b>Two minutes is a test.</b> The game is a warm-up as much as a score chase: your first minute is your real typing speed, the second is your speed under pressure.',
        ],
        tips=[
            'Accuracy first. A mistyped word still has to be corrected before it lands, and the correction costs more time than a slower perfect run.',
            'Keep your eyes on the word you are typing, not on the one below it: reading ahead is what makes fast typists look calm.',
            'Do not chase the score at the start of a run. The first twenty seconds set your rhythm; the level increase will test it soon enough.',
        ],
        faq=[
            ('Is Word Pluck free?', 'Yes \u2014 free, no account, no install. It loads a few files and runs entirely in the page.'),
            ('Who made it?', 'Word Pluck is Kailash Nadh\u2019s MIT-licensed typing game. We host it and added a narrow-screen layout; the game itself is unchanged.'),
            ('Does it work on a phone?', 'It loads and the layout now fits, but typing on a phone keyboard is not the same skill. A laptop or desktop keyboard is the honest place to use it.'),
            ('What is a good words-per-minute score?', 'Around 40 WPM is comfortable for most people, 60 is fast, and above 80 is a real typist \u2014 but only if the accuracy figure is above about 95%.'),
        ],
        links=[('/play/trivault/', 'Trivault'), ('/play/tic-tac-tactics/', 'Tic Tac Tactics'),
               ('/play/mahjong-solitaire/', 'Mahjong Solitaire'), ('/play/kaboom/', 'Kaboom'),
               ('/play/brickfall/', 'Brickfall'), ('/play/pacman/', 'Pac-Man')],
    ),

    # ---------------------------------------------------------------- BRICKFALL
    page(
        slug='brickfall', title='Brickfall', ratio='4/3', tall=True,
        genre=['Puzzle', 'Arcade'], accent='#b79bff', accent2='#38e8ff',
        kicker='Falling blocks \u00b7 clear lines \u00b7 get faster',
        meta_title='Brickfall \u2014 a free falling-block puzzle in the browser | MD Nexa',
        desc=('Brickfall is a free falling-block puzzle: rotate and drop each shape, complete '
              'rows to clear them, and survive as the speed climbs with every level. A faithful, '
              'readable implementation of the classic rules, in a browser tab, with no install '
              'and no account.'),
        og_title='Brickfall \u2014 rotate, drop, clear, repeat',
        og_desc='The falling-block classic with a real speed curve and a local high score, in one browser tab.',
        h1='Brickfall',
        tagline='Seven shapes, one well, and a speed curve that has been ruining evenings since 1984.',
        meta=['1 player', 'Arrow keys', 'Puzzle \u00b7 endless'],
        hero=('The falling-block puzzle is the most copied game design in the world, and almost '
              'every copy gets one thing wrong: the speed. Brickfall keeps the original arc that '
              'matters \u2014 each level drops the piece faster, and the difference between level '
              'one and level nine is not a number in a menu but the amount of time you have to '
              'think. The rules are the ones you know: seven shapes, four rotations, a preview '
              'of the next piece, and rows that vanish when they fill.\n\n'
              'Jake Gordon wrote this one as a teaching implementation: the code is short, '
              'commented and readable, and it has the details that make the game feel right '
              '\u2014 wall kicks, a soft drop that scores, a hard drop, and a board that keeps its '
              'shape as the level climbs. We list it as Brickfall rather than the name it is '
              'usually known by, because that name is a trademark we do not own; the rules '
              'inside are the classic ones.'),
        hint=('Left and right arrows move, the up arrow rotates, the down arrow soft-drops and '
              'Space hard-drops. Press Space to start a game.'),
        howto=[
            '<b>Start.</b> Press Space on the title to begin. The next piece is always shown beside the board.',
            '<b>Move and rotate.</b> Left and right arrows slide the piece, the up arrow rotates it, the down arrow drops it faster.',
            '<b>Hard drop.</b> Space slams the piece down. Use it when you already know where it goes; waiting costs you the next piece.',
            '<b>Clear lines.</b> A full row disappears and everything above it falls one row. Four rows at once is worth far more than four single rows.',
            '<b>Levels.</b> Clearing ten rows raises the level and the drop speed. The board never gets smaller, only faster.',
        ],
        tips=[
            'Keep the well flat. A staircase on one side is how a good run ends: you run out of ways to place an S or a Z.',
            'Leave a single column open for a long piece. Four rows at once is the only way to score enough to survive the higher levels.',
            'Do not rotate a piece twice to make it fit. Move first, rotate once: it is faster and it keeps your next placement obvious.',
        ],
        faq=[
            ('Is Brickfall free?', 'Yes \u2014 free, no account, no install, and it runs from a single page in the browser.'),
            ('Why is it not called Tetris?', 'Because Tetris is a registered trademark and we do not own it. The game is a falling-block puzzle of that type; the implementation is Jake Gordon\u2019s MIT-licensed javascript-tetris.'),
            ('Who made it?', 'Jake Gordon wrote this implementation and published it under the MIT licence. We host it unchanged and wrote the page around it.'),
            ('Where is the high score kept?', 'In your browser, on your device \u2014 nothing is uploaded.'),
            ('Can I play with touch?', 'The game is built around a keyboard. On a phone it loads but the controls are the desktop ones.'),
        ],
        links=[('/play/kaboom/', 'Kaboom'), ('/play/bubble-shooter/', 'Bubble Shooter'),
               ('/play/hexapipes/', 'Pipeworks 3D'), ('/play/2048/', '2048'),
               ('/play/mahjong-solitaire/', 'Mahjong Solitaire'), ('/play/pacman/', 'Pac-Man')],
    ),

    # -------------------------------------------------------- MAHJONG SOLITAIRE
    page(
        slug='mahjong-solitaire', title='Mahjong Solitaire', ratio='4/3', tall=True,
        genre=['Cards', 'Puzzle'], accent='#7b8cf8', accent2='#5be3c5',
        kicker='Tile matching \u00b7 the turtle \u00b7 endless shuffles',
        meta_title='Mahjong Solitaire \u2014 the classic tile game, free online | MD Nexa',
        desc=('Mahjong Solitaire is the classic tile-matching game: clear a turtle-shaped stack '
              'by removing pairs of free tiles, with hints, undo, shuffles and several layouts. '
              'No install, no account, and it plays on a phone as well as a desktop.'),
        og_title='Mahjong Solitaire \u2014 clear the turtle, one pair at a time',
        og_desc='The classic 144-tile solitaire with hints, undo and shuffles, played in your browser.',
        h1='Mahjong Solitaire',
        tagline='A hundred and forty-four tiles, one rule, and a board that punishes the pair you take first.',
        meta=['1 player', 'Mouse &amp; touch', 'Tile matching \u00b7 solitaire'],
        hero=('Mahjong solitaire is a one-rule game with a very long tail: you may remove two '
              'identical tiles only when both are free, meaning nothing on top of them and a '
              'free side. The stack is a 144-tile turtle five layers deep, and the first few '
              'pairs are obvious. The game is in what those first removals do to the rest of the '
              'board \u2014 peel the shell too eagerly and you uncover a layer with no matching '
              'pairs left, and there is no move to take.\n\n'
              'This version is ScriptRaccoon\u2019s MIT-licensed implementation: every tile and '
              'every background is drawn rather than photographed, so it is sharp on any screen '
              'and loads in a second. It has the things a solitaire needs to be fair \u2014 hints, '
              'undo, a shuffle and a restart \u2014 plus several layouts once the turtle stops '
              'being a challenge.'),
        hint=('Tap or click two matching free tiles to remove them. A tile is free when nothing '
              'rests on it and its left or right side is open.'),
        howto=[
            '<b>Remove pairs.</b> Click two identical tiles that are both free. A tile is free if nothing sits on top of it and at least one long side is open.',
            '<b>Watch the wings.</b> The four outermost tiles on the left and right of the turtle are the only free tiles on the bottom layer at the start. Take one and you unlock the layer above.',
            '<b>Use the buttons.</b> Hint marks a pair, undo takes a move back, shuffle re-deals the remaining tiles and restart begins the layout again.',
            '<b>Pick a layout.</b> The turtle is the classic; the other layouts are different shapes and difficulties and are in the layout menu.',
        ],
        tips=[
            'Take pairs that open the most tiles, not pairs that are easiest to see. The board is a tree: every removal either opens a branch or closes one.',
            'Leave the long center row for last. It is the spine that holds the layers together, and removing it early strands the tiles above it.',
            'If you are stuck with no pairs and no moves, use undo rather than shuffle: the mistake is usually two or three moves back, and undo teaches you where it was.',
            'Match identical tiles across layers rather than within a layer. The pairs that unlock the stack are usually the ones that cross it.',
        ],
        faq=[
            ('Is Mahjong Solitaire free?', 'Yes \u2014 free, no account, no install, and it works on a phone or a desktop.'),
            ('Is this the gambling game?', 'No. This is mahjong solitaire, a single-player tile-matching puzzle played with mahjong tiles. There is no betting, no opponent and no money involved.'),
            ('Who made it?', 'ScriptRaccoon wrote this implementation and published it under the MIT licence. We host it, removed a broken manifest link, and wrote the page around it.'),
            ('Can every board be solved?', 'Not always by the moves you pick, which is the game. Hint, undo, shuffle and restart are there for the dead ends.'),
            ('Does it work on a phone?', 'Yes \u2014 tap tiles instead of clicking them, and the board scales to the screen.'),
        ],
        links=[('/play/draughts/', 'Draughts'), ('/play/wordpluck/', 'Word Pluck'),
               ('/play/kaboom/', 'Kaboom'), ('/play/sokoban/', 'Sokoban'),
               ('/play/brickfall/', 'Brickfall'), ('/play/pacman/', 'Pac-Man')],
    ),

    # ------------------------------------------------------------------- KABOOM
    page(
        slug='kaboom', title='Kaboom', ratio='4/3', tall=True,
        genre=['Puzzle', 'Strategy'], accent='#5be3c5', accent2='#ffdd7a',
        kicker='Minesweeper \u00b7 but every board is solvable',
        meta_title='Kaboom \u2014 minesweeper with boards that are always solvable | MD Nexa',
        desc=('Kaboom is a minesweeper puzzle whose boards are generated by a SAT solver, so '
              'every one can be finished by logic without guessing. Four difficulty settings, '
              'custom board sizes, a daily board and a score for clean play. Free, in the '
              'browser, no install.'),
        og_title='Kaboom \u2014 minesweeper without the guess',
        og_desc='Every board is proven solvable by a SAT solver, so a loss is a mistake, not bad luck.',
        h1='Kaboom',
        tagline='Minesweeper where the board is proved solvable, so losing is never the board\u2019s fault.',
        meta=['1 player', 'Mouse &amp; touch', 'Logic puzzle \u00b7 daily board'],
        hero=('Everyone who has played minesweeper has hit the same wall: a 50/50 at the end of '
              'a board that was otherwise perfect, a coin flip that decides whether the run was '
              'good. Kaboom removes that. Every board it deals is generated by a SAT solver and '
              'checked to be solvable by logic alone, so when you lose it is because of a move '
              'you made, not a mine you could not have known about.\n\n'
              'That changes the game from a gamble into a proof. You learn to read the numbers as '
              'constraints rather than hints, to spot the patterns \u2014 a 1-2 on a wall, a 1-1 '
              'against the edge \u2014 and to work a section before opening it. There are four '
              'difficulties, from a gentle ten-by-ten to a board that needs real notation, plus '
              'custom sizes and a daily board that everyone gets on the same day.'),
        hint=('Click a tile to open it, right-click or long-press to flag it. A number counts the '
              'mines in the eight tiles around it \u2014 every board is solvable without guessing.'),
        howto=[
            '<b>Open and flag.</b> Click to open a tile; right-click (or long-press) to flag a mine. Opened numbers count the mines in the eight surrounding tiles.',
            '<b>Trust the board.</b> Every board is generated to be solvable by logic, so there is always a deduction available. If you cannot see it, you have not found the right constraint yet.',
            '<b>Pick a difficulty.</b> "I\u2019m too young to die" is a ten-by-ten with few mines; "Ultra-Violence" is the one that needs a pencil.',
            '<b>Custom boards.</b> Width, height and mine count can be set by hand, and the daily board is the same for everyone that day.',
        ],
        tips=[
            'Start with the corners and the edges. A 1 on a corner touches three tiles, which is the cheapest constraint on the board.',
            'Count, do not guess. Add up the mines a number still needs and compare it with the unopened tiles it touches: when they are equal, every one of them is a mine.',
            'Learn the two patterns that solve most boards: a 1-2-1 against a wall, and a 1-1 on a straight edge. They appear in almost every game.',
            'When a section is stuck, leave it and work another. The constraint you need is often revealed by opening somewhere else.',
        ],
        faq=[
            ('Is Kaboom free?', 'Yes \u2014 free, no account, no install, and it plays on a phone or a desktop.'),
            ('What makes it different from normal minesweeper?', 'The boards are generated by a SAT solver and verified to be solvable by logic alone, so there are no 50/50 guesses. That is the whole design.'),
            ('Who made it?', 'Kaboom is Pawe\u0142 Marczewski\u2019s MIT-licensed game, with its solver bundled in the repository. We host it as published and wrote the page around it.'),
            ('What is the daily board?', 'One board per day, the same for every player, generated from the date. It is the fairest comparison the game offers.'),
            ('Does it work on a phone?', 'Yes. Tap to open, long-press to flag, and the board scales to the screen width.'),
        ],
        links=[('/play/sokoban/', 'Sokoban'), ('/play/brickfall/', 'Brickfall'),
               ('/play/mahjong-solitaire/', 'Mahjong Solitaire'), ('/play/hexapipes/', 'Pipeworks 3D'),
               ('/play/2048/', '2048'), ('/play/wordpluck/', 'Word Pluck')],
    ),

    # ----------------------------------------------------------------- DRAUGHTS
    page(
        slug='draughts', title='Draughts', ratio='4/3', tall=True,
        genre=['Cards', 'Strategy'], accent='#ff8a4c', accent2='#7b8cf8',
        kicker='Checkers \u00b7 two players \u00b7 one screen',
        meta_title='Draughts \u2014 free checkers for two players, in the browser | MD Nexa',
        desc=('Draughts (checkers) for two players on one screen: 8x8 by default, 6x6 and 10x10 '
              'available, with forced capture, flying kings, backward capture and sound. A clean '
              'implementation of the rules, free in the browser with no install and no account.'),
        og_title='Draughts \u2014 checkers for two, on one screen',
        og_desc='A complete draughts board with forced capture, flying kings and three board sizes.',
        h1='Draughts',
        tagline='The board game your grandparents played, with the rules done properly: forced capture, flying kings and three sizes.',
        meta=['2 players', 'Mouse &amp; touch', 'Board game \u00b7 local'],
        hero=('Draughts is the game that proves how much rules matter. The board is eight by '
              'eight and the moves are diagonal, which sounds simple until you add forced capture: '
              'if a capture is available you must take it, and if several are available you '
              'choose which. That single rule turns the game from a casual exchange into a '
              'sequence you have to calculate, because every capture you are forced into is a '
              'square you are forced to give up.\n\n'
              'This implementation gets the details right and lets you change them. Forced '
              'capture and forced hold can be switched off for a friendlier game, kings can fly '
              'the long diagonal or move one step, backward capture can be allowed or not, and '
              'the board comes in 6x6, 8x8 and 10x10. Two players share one screen \u2014 there '
              'is no computer opponent here, which makes it a good game to play with somebody '
              'in the same room.'),
        hint=('Click a piece and then a highlighted square to move. Captures are forced by '
              'default; the options panel switches the house rules.'),
        howto=[
            '<b>Move diagonally.</b> Click a piece, then a highlighted square. Pieces move one square forward on a dark square.',
            '<b>Captures are forced.</b> If you can take a piece you must take it, and you choose which one when several are available. The rules panel can turn this off.',
            '<b>Become a king.</b> Reach the far row and the piece is crowned. Kings move and capture backwards by default, and can run the whole diagonal with "queen free run" on.',
            '<b>Set the board.</b> Fieldsize switches between 6x6, 8x8 and 10x10; the checkboxes change capture rules, and a new game starts from the options panel.',
        ],
        tips=[
            'Count the exchanges before you start one. With forced capture, a trade you begin is a trade your opponent finishes.',
            'Keep your back row for as long as you can: it is the wall that stops a king walking through your side of the board.',
            'Give pieces away to control the centre. A piece on the edge cannot be taken in some directions, which makes edges safe and centre squares valuable.',
            'In 10x10 the long diagonals matter more than the pieces. A king that reaches one is worth several pieces on the rim.',
        ],
        faq=[
            ('Is Draughts free?', 'Yes \u2014 free, no account and no install. It runs entirely in the page, on a phone or a desktop.'),
            ('Is it checkers or draughts?', 'The same family of games. This implementation uses the international-style rules: men capture forwards, kings fly, and capture is compulsory by default.'),
            ('Can I play against the computer?', 'No. This is a two-player board for one screen, which is the version people actually play together. Kaboom and Brickfall are the single-player games if you want one.'),
            ('Who made it?', 'Gabriel Reitz Giannattasio wrote draughtsjs and published it under the MIT licence. We removed its AdSense and Analytics blocks, gave it a dark shell and a fluid board, and kept the rules code unchanged.'),
        ],
        links=[('/play/mahjong-solitaire/', 'Mahjong Solitaire'), ('/play/kaboom/', 'Kaboom'),
               ('/play/tic-tac-tactics/', 'Tic Tac Tactics'), ('/play/sokoban/', 'Sokoban'),
               ('/play/wordpluck/', 'Word Pluck'), ('/play/brickfall/', 'Brickfall')],
    ),

    # ----------------------------------------------------------------- SOKOBAN
    page(
        slug='sokoban', title='Sokoban', ratio='1/1', tall=True,
        genre=['Puzzle', 'Strategy'], accent='#8ef0c0', accent2='#ffdd7a',
        kicker='Puzzle \u00b7 100 levels \u00b7 push, never pull',
        meta_title='Sokoban \u2014 100 free box-pushing puzzle levels | MD Nexa',
        desc=('Sokoban is the original box-pushing puzzle: 100 levels, one rule that never '
              'changes, and a warehouse full of ways to put a crate in a corner you cannot get '
              'it out of. Free in the browser, keyboard and touch controls, no install and no '
              'account.'),
        og_title='Sokoban \u2014 100 levels, one rule',
        og_desc='Push every crate onto a target, and remember that you can never pull one back.',
        h1='Sokoban',
        tagline='One rule, a hundred levels, and the quiet horror of a crate in a corner.',
        meta=['1 player', 'Arrows, WASD &amp; touch', 'Puzzle \u00b7 100 levels'],
        hero=('Sokoban was made in 1981 and it is still the cleanest puzzle design there is: '
              'you are a warehouse keeper, there are crates and targets, and you can push a '
              'crate but never pull one. That is the entire ruleset. Everything difficult about '
              'the game comes from that asymmetry \u2014 the moment a crate touches a wall in the '
              'wrong place it is out of the game, and the only way back is to restart the level '
              'and think again.\n\n'
              'This version packs a hundred hand-made levels, which is a lot of evenings, and '
              'keeps the controls out of the way: arrows or WASD to move, buttons for previous, '
              'next and restart, and a move counter so you can see how far from par you are. It '
              'plays with a keyboard or with the on-screen buttons, and the levels are stored as '
              'text maps, so the same page works on a phone.'),
        hint=('Move with the arrow keys or WASD. You push one crate at a time and can never pull '
              'one, so plan the order before you start. Restart is free.'),
        howto=[
            '<b>Push the crates.</b> Walk into a crate to push it one square. You cannot pull, and you cannot push two at once.',
            '<b>Fill every target.</b> The level ends when every orange target has a crate on it.',
            '<b>Restart early.</b> If a crate touches a corner, or a wall away from its target, the level is usually lost. Restart costs nothing; a stuck board costs minutes.',
            '<b>Work backwards.</b> Start from the targets and ask which crate could be the last one pushed in. The order of the last three moves is usually the whole solution.',
        ],
        tips=[
            'Never push a crate into a corner unless it is a target corner. That is the one unrecoverable mistake in the game.',
            'Move the crate that is closest to its target first: it frees the space the others need.',
            'Count the targets before you move. Some levels have more crates than targets, which means the extras are walls you have to plan around.',
            'If you are stuck for a minute, restart. The board looks different from the start, and the solution is usually obvious from there.',
        ],
        faq=[
            ('Is Sokoban free?', 'Yes \u2014 free, no account, no install, and it works with a keyboard or the on-screen buttons on a phone.'),
            ('Who made it?', 'This version is shunyue1320\u2019s MIT-licensed implementation with 100 levels. We translated the interface to English, made the canvas fit a small screen, and host it unchanged otherwise.'),
            ('Why is it so hard?', 'Because a crate can only be pushed. Every mistake narrows the space you can move in, and the game never takes one back. It is a puzzle about order, not about speed.'),
            ('Does it save my progress?', 'The level counter is kept in the page, so reloading starts again at the first level. Use Previous and Next to jump around.'),
        ],
        links=[('/play/kaboom/', 'Kaboom'), ('/play/brickfall/', 'Brickfall'),
               ('/play/mahjong-solitaire/', 'Mahjong Solitaire'), ('/play/hexapipes/', 'Pipeworks 3D'),
               ('/play/pacman/', 'Pac-Man'), ('/play/draughts/', 'Draughts')],
    ),

    # ---------------------------------------------------------- BUBBLE SHOOTER
    page(
        slug='bubble-shooter', title='Bubble Shooter', ratio='1/1',
        genre=['Puzzle', 'Arcade'], accent='#ff5fd2', accent2='#38e8ff',
        kicker='Match three \u00b7 aim \u00b7 clear the board',
        meta_title='Bubble Shooter \u2014 free match-three bubble game in the browser | MD Nexa',
        desc=('Bubble Shooter is a free browser match-three game: aim, fire and join three or '
              'more bubbles of the same colour to pop them before the board reaches the bottom. '
              'Mouse and touch, no install, no account, and it is as good in a two-minute break '
              'as it is on a desktop.'),
        og_title='Bubble Shooter \u2014 aim, match three, clear the board',
        og_desc='Aim with the sight line, fire, and clear clusters of three or more before the bubbles reach the bottom.',
        h1='Bubble Shooter',
        tagline='Aim, fire, and make three of a colour touch \u2014 the whole game is in the angle.',
        meta=['1 player', 'Mouse &amp; touch', 'Match-3 \u00b7 endless'],
        hero=('Bubble Shooter is one of the last great arcade designs: a wall of bubbles '
              'descends a row at a time, you have a launcher at the bottom, and a shot that '
              'lands next to two of the same colour removes all three. The skill is not in the '
              'colours, it is in the geometry \u2014 the shot bounces off the side walls, so the '
              'angle you fire at decides which cluster you actually reach.\n\n'
              'This version is Rembound\u2019s MIT-licensed implementation, a compact canvas game '
              'that runs at the same speed on a phone as on a laptop. It keeps the parts that '
              'make the genre work: the aiming line, the wall bounce, clusters that fall away '
              'when they are cut loose from the ceiling, and a board that drops a row closer with '
              'every shot you waste. We added touch controls, because the original listened for a '
              'mouse only.'),
        hint=('Move the pointer (or your finger) to aim, and click or tap to fire. Three or more '
              'bubbles of the same colour touching each other pop.'),
        howto=[
            '<b>Aim and fire.</b> Move the mouse or your finger and the sight line follows. Click or tap to shoot.',
            '<b>Match three.</b> When the bubble lands next to two or more of its own colour, the whole group pops.',
            '<b>Cut clusters loose.</b> A group that is no longer connected to the ceiling falls away and scores, even if it is only two bubbles.',
            '<b>Mind the descent.</b> Every few shots the ceiling drops a row closer. If the bubbles reach your launcher, the run is over.',
        ],
        tips=[
            'Bank off the walls. A shot down the side of the board reaches the top corners your straight line cannot.',
            'Aim for the ceiling, not the middle. Clearing a support drops everything hanging from it, which is worth more than a three-bubble pop.',
            'Look at the colour of the next bubble before you commit. Setting up a pair is worth more than a shot that only pops two.',
            'Keep the board low. A flat ceiling of few colours is easier to clear than a jagged one with every colour in it.',
        ],
        faq=[
            ('Is Bubble Shooter free?', 'Yes \u2014 free, no account and no install, on a phone or a desktop.'),
            ('Who made it?', 'Rembound wrote this HTML5 Bubble Shooter and published it under the MIT licence. We added touch controls, a responsive canvas and removed the demo watermark; the game code is otherwise as published.'),
            ('Does it work on a phone?', 'Yes. Tap to aim and fire; the canvas scales to the screen.'),
            ('Is there an end?', 'No \u2014 it is endless. The board drops a row closer every few shots, and runs end when the bubbles reach the launcher.'),
        ],
        links=[('/play/brickfall/', 'Brickfall'), ('/play/pacman/', 'Pac-Man'),
               ('/play/mahjong-solitaire/', 'Mahjong Solitaire'), ('/play/kaboom/', 'Kaboom'),
               ('/play/invaders/', 'Invaders'), ('/play/star-battle/', 'Star Battle')],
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
