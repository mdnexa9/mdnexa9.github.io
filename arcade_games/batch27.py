#!/usr/bin/env python3
"""Batch 27: ten more open-source games, chosen for name value and depth.

Every game here is somebody else's work and is served as a static folder from
play/<slug>/game/ with its licence, upstream repository and a note on what we
changed (SOURCE.md). They keep their own scoreboards, so this page's board
counts minutes played and says so.
"""

from games import EN

SOURCES = {
    'chess': ('https://github.com/lhartikk/simple-chess-ai', 'Lauri Hartikka', 'Apache-2.0'),
    'flappy': ('https://github.com/nebez/floppybird', 'Nebez Briefkani', 'Apache-2.0'),
    'skifree': ('https://github.com/basicallydan/skifree.js', 'Dan Hough', 'MIT'),
    'tower-defense': ('https://github.com/oldj/html5-tower-defense', 'oldj', 'MIT'),
    'doodle-jump': ('https://github.com/omackenzie/Doodle-Jump-in-JS', 'Oliver MacKenzie', 'MIT'),
    'solitaire': ('https://github.com/jonv11/jonv11-solitaire-onepager', 'jonv11', 'MIT'),
    'dark-room': ('https://github.com/doublespeakgames/adarkroom', 'Michael Townsend', 'MPL-2.0'),
    'hextris': ('https://github.com/Hextris/hextris', 'Hextris contributors', 'GPL-3.0'),
    'city-builder': ('https://github.com/victorqribeiro/isocity', 'Victor Ribeiro', 'MIT'),
    'space-company': ('https://github.com/sparticle999/SpaceCompany', 'sparticle999', 'MIT'),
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
        'links': [],
    })
    g.update(kw)
    return g


CSS = ('.bx-frame{display:block;width:100%;height:100%;border:0;background:#05060c}'
       '.bx .stage,.bx .frame{height:min(80vh,760px)}'
       '.pstage.bx{max-width:calc(100vw - 24px);margin-inline:auto}')

# Games whose own layout is a responsive app, not a fixed-size canvas: they get
# the free height of the window, and in fullscreen they fill the whole screen
# instead of being letterboxed into the canvas ratio.
TALL = ('.pstage.bx{aspect-ratio:auto;height:min(84dvh,820px);max-height:none}'
        '.pstage.bx .bx-frame{height:100%}'
        '.pshell:fullscreen .pstage.bx{width:100vw;height:100dvh;max-width:none;'
        'max-height:none;aspect-ratio:auto;border-radius:0}')


GAMES = [

    # -------------------------------------------------------------------- CHESS
    page(
        slug='chess', title='Chess', ratio='1/1', tall=True,
        genre=['Strategy', 'Cards'], accent='#c9a227', accent2='#e8e2d0',
        kicker='Strategy \u00b7 you play White \u00b7 five AI levels',
        meta_title='Chess \u2014 play a full game against the computer | MD Nexa',
        desc=('A complete game of chess against the computer: you play White, drag a piece to '
              'move it, and the engine answers with a minimax search you can set from one to '
              'five moves deep. Legal moves only, castling, en passant, promotion and check, '
              'free in the browser with no account.'),
        og_title='Chess \u2014 a real game against a real engine',
        og_desc='Full chess rules, drag to move, and five search depths from casual to punishing.',
        h1='Chess',
        tagline='The whole game, legal moves only, against an engine you can turn up when it starts winning.',
        meta=['1 player', 'Drag to move', 'Strategy \u00b7 five AI levels'],
        hero=('Chess is the one game in this collection where losing teaches you something. You '
              'play White, every piece moves by the real rules \u2014 castling, en passant, '
              'promotion, checkmate \u2014 and the computer answers with a minimax search instead '
              'of a scripted reply. The search depth is the difficulty dial: one or two moves is '
              'a friendly opponent that misses forks, four or five is an engine that will take '
              'the pawn you left hanging and then take the piece behind it.\n\n'
              'The board is draggable and tells you when a move is illegal, so you can learn the '
              'pieces without a rulebook open in another tab. If you have never played, start at '
              'depth one and play the whole game out: the checkmate at the end is the best '
              'explanation of how the pieces work.'),
        hint=('Drag a white piece to the square you want. The engine replies as Black. Use the '
              'search depth menu to make it stronger or weaker.'),
        howto=[
            '<b>You are White, and White moves first.</b> Drag a piece to its destination; the computer answers as Black.',
            '<b>Pick your level.</b> Search depth 1\u20132 is a beginner that hangs pieces. Depth 4\u20135 sees most short tactics and will punish a loose pawn.',
            '<b>The full rules are on.</b> Castling, en passant and promotion all work, and the board refuses an illegal move instead of letting you play it.',
            '<b>Watch the move list.</b> Every move is recorded, so you can go back over the game afterwards and see where it turned.',
        ],
        tips=[
            'In the opening, move a centre pawn and a knight before you move the same piece twice.',
            'Before every move, look at what your opponent just attacked. At depth 5 that is usually the piece you forgot.',
            'Do not trade pieces just because you can. With fewer pieces on the board the engine calculates deeper, and so do you.',
            'If you are losing, castle and simplify. A queen trade is the fastest way back into a game.',
        ],
        faq=[
            ('Is this a full game of chess?', 'Yes \u2014 the real rules, including castling, en passant, promotion, check and checkmate, on the standard 8x8 board. You play White against the computer.'),
            ('How strong is the computer?', 'It is a minimax engine with a material and position score. At depth 1\u20132 it is beatable by a beginner; at depth 5 it sees most short tactics and is a real opponent. It is not a grandmaster engine.'),
            ('Who made it?', 'Lauri Hartikka wrote the engine and board code and published it under the Apache 2.0 licence. We host it, removed the debug counters from the page and gave it a proper dark layout.'),
            ('Does it work on a phone?', 'Yes. The board scales to the screen and you move pieces by dragging.'),
            ('Can I take a move back?', 'Not with a button, but the move list lets you replay the game from the start and try a different line.'),
        ],
        links=[('/play/draughts/', 'Draughts'), ('/play/tower-defense/', 'Tower Defense'),
               ('/play/solitaire/', 'Solitaire'), ('/play/hextris/', 'Hextris'),
               ('/play/city-builder/', 'City Builder'), ('/play/space-company/', 'Space Company')],
    ),

    # ------------------------------------------------------------------- FLAPPY
    page(
        slug='flappy', title='Flappy Bird', ratio='9/16', tall=True,
        genre=['Action', 'Arcade'], accent='#f7d51d', accent2='#5ec7e8',
        kicker='Arcade \u00b7 one tap \u00b7 the bird that started a thousand clones',
        meta_title='Flappy Bird \u2014 tap, flap and thread the pipes | MD Nexa',
        desc=('Flappy Bird in the browser: tap or click to flap, thread the gaps between the '
              'pipes, and chase the medal and your best score. Sounds, the original art and a '
              'scoreboard that stays on your device; free, no install, no account.'),
        og_title='Flappy Bird \u2014 one tap, one gap at a time',
        og_desc='The tap-to-flap classic: bronze, silver, gold and platinum medals, and a best score that stays on your device.',
        h1='Flappy Bird',
        tagline='One tap, one gap at a time, and a bird that falls faster than you expect.',
        meta=['1 player', 'Tap, click or Space', 'Arcade \u00b7 best score saved'],
        hero=('Flappy Bird is the cleanest difficulty curve ever put in a browser game. There is '
              'one input \u2014 a flap \u2014 and one thing to do with it: put the bird through the '
              'gap. The pipes are always the same width, the gaps are always the same height, and '
              'the only variable is how well you time the tap. That is why it is still worth '
              'playing a decade after it broke the internet.\n\n'
              'This is Nebez Briefkani\u2019s recreation, with the original art, the sounds and the '
              'medal screen at 10, 20, 30 and 40 pipes. Your best score is kept on your own '
              'device, so a personal record means something the next time you open the page.'),
        hint=('Click, tap or press Space to flap. Do not hold \u2014 each tap is one flap, so '
              'the rhythm is the game.'),
        howto=[
            '<b>Tap to flap.</b> Every tap gives the bird one upward push; gravity does the rest. Click, tap or press Space.',
            '<b>Aim for the middle of the gap.</b> Clipping the pipe edge is the same as hitting it.',
            '<b>Do not rush the start.</b> The first two pipes are the ones people lose on, because the bird is still near the ground.',
            '<b>Chase the medals.</b> Bronze at 10, silver at 20, gold at 30, platinum at 40. The scoreboard saves your best.',
        ],
        tips=[
            'Tap in a steady rhythm rather than reacting. Flappy rewards a metronome, not reflexes.',
            'If you are rising too fast, stop tapping and let two full falls happen before the next one.',
            'Look at the gap, not at the bird. Your hand follows your eyes, and the bird is where it was half a second ago.',
            'On a phone, tap with the same finger every time; switching thumbs changes the rhythm more than you think.',
        ],
        faq=[
            ('Is this the original Flappy Bird?', 'It is Nebez Briefkani\u2019s open-source recreation of Dong Nguyen\u2019s game, with the original art style, sounds and medal thresholds. It is not a copy of the 2013 app binary.'),
            ('Is it free?', 'Yes \u2014 free, no account and no install, on a phone or a desktop.'),
            ('Where is my best score kept?', 'On your own device, in the browser. It is not uploaded anywhere and it does not follow you between devices.'),
            ('Does sound work?', 'Yes, and the game starts with sound on. Turn the device volume down if you are playing somewhere quiet.'),
        ],
        links=[('/play/skifree/', 'SkiFree'), ('/play/doodle-jump/', 'Doodle Jump'),
               ('/play/riftjump/', 'Riftjump'), ('/play/neon-runner/', 'Neon Runner'),
               ('/play/hextris/', 'Hextris'), ('/play/solitaire/', 'Solitaire')],
    ),

    # ------------------------------------------------------------------ SKIFREE
    page(
        slug='skifree', title='SkiFree', ratio='4/3', tall=True,
        genre=['Sports', 'Arcade'], accent='#8fd7ff', accent2='#ffffff',
        kicker='Arcade \u00b7 the 1991 Windows classic \u00b7 and the yeti',
        meta_title='SkiFree \u2014 the classic ski game, yeti included | MD Nexa',
        desc=('SkiFree, the game that came with Windows 3.1, in the browser: ski down an endless '
              'slope, dodge trees and rocks, take the jumps, and try to stay ahead of the yeti '
              'that eats you if you stop. Free, no install, works with keys, mouse or touch.'),
        og_title='SkiFree \u2014 ski, dodge trees, outrun the yeti',
        og_desc='The 1991 classic rebuilt in JavaScript: endless slope, five skiers, jumps, and a yeti that only catches you if you slow down.',
        h1='SkiFree',
        tagline='An endless slope, five skiers, and a yeti who only catches the ones who stop.',
        meta=['1 player', 'Keys, mouse or touch', 'Arcade \u00b7 endless slope'],
        hero=('SkiFree is a game about not stopping. The slope never ends, the trees get denser, '
              'and the yeti appears when you slow down \u2014 which turns a simple downhill run into '
              'a game of nerve. You have five skiers, and the score is distance travelled, so the '
              'only way to a record is to keep the speed up and thread the trees.\n\n'
              'Dan Hough\u2019s JavaScript port keeps the sprites, the jumps and the yeti from Chris '
              'Pirih\u2019s 1991 original, and runs it at any screen size with the mouse, the arrow '
              'keys or a finger. The HUD in the corner shows distance, skiers left, high score '
              'and current speed \u2014 speed is the number that matters, because everything on the '
              'slope is trying to bring it down.'),
        hint=('Move the pointer or use the arrow keys / WASD to steer. Skiing straight is fast and '
              'dangerous; the yeti comes for anyone who stops.'),
        howto=[
            '<b>Steer with the mouse or the keys.</b> The skier follows the pointer, or the arrow keys and WASD on a keyboard.',
            '<b>Keep the speed up.</b> Your score is distance, and the yeti appears when you slow down or stop. There is no brake worth using.',
            '<b>Trees end the skier, not the run.</b> You start with five skiers; hit a tree and the next one starts further down the slope.',
            '<b>Use the jumps.</b> Small ramps throw you over the trees and the rocks, and you land further down the hill than you would have skied.',
        ],
        tips=[
            'Aim for the gaps between tree clusters rather than the gaps between single trees; the clusters always come in groups of three or more.',
            'Do not hug the edge of the screen. The slope continues sideways and the edge is where the trees are thickest.',
            'When the yeti appears, do not try to dodge it. Ski straight and fast; it only catches a skier who slows down.',
            'The high score is distance, not time. A long clean run beats a careful one.',
        ],
        faq=[
            ('Is this the original SkiFree?', 'It is Dan Hough\u2019s JavaScript port of Chris Pirih\u2019s 1991 game, with the original sprites, the yeti and the five skiers. It is not the Windows executable running in an emulator.'),
            ('Who made it?', 'Chris Pirih wrote SkiFree in 1991; Dan Hough rebuilt it in JavaScript and published the code under the MIT licence. We host it and removed the original page\u2019s banners and analytics.'),
            ('Does it work on a phone?', 'Yes. The skier follows your finger, and the slope fills the screen.'),
            ('Is there an end?', 'No. The slope is endless, and the score is how far you got before the last skier hit a tree.'),
        ],
        links=[('/play/flappy/', 'Flappy Bird'), ('/play/doodle-jump/', 'Doodle Jump'),
               ('/play/neon-runner/', 'Neon Runner'), ('/play/sky-hop/', 'Sky Hop'),
               ('/play/riftjump/', 'Riftjump'), ('/play/chess/', 'Chess')],
    ),

    # ------------------------------------------------------------- TOWER DEFENSE
    page(
        slug='tower-defense', title='Tower Defense', ratio='4/3', tall=True,
        genre=['Strategy', 'Tower'], accent='#7ddc6b', accent2='#ffd166',
        kicker='Strategy \u00b7 waves, gold and upgrades \u00b7 the 2011 canvas classic',
        meta_title='Tower Defense \u2014 build, upgrade and hold the line | MD Nexa',
        desc=('A classic HTML5 tower defence: monsters walk the path, you spend gold on towers, '
              'upgrade them between waves and sell what stops working. Wave after wave, with '
              'bosses and a score at the end. Free in the browser, no install.'),
        og_title='Tower Defense \u2014 gold, towers, waves',
        og_desc='Spend gold, place towers, upgrade what works and survive the waves. The 2011 canvas classic, still one of the deepest games on the site.',
        h1='Tower Defense',
        tagline='Monsters walk the path. You decide what is waiting for them, and what it costs.',
        meta=['1 player', 'Mouse or touch', 'Strategy \u00b7 endless waves'],
        hero=('Tower defence is the strategy genre at its most readable: a path, a budget and a '
              'clock. Every wave is a sum you can do in your head \u2014 how much gold you have, how '
              'much damage each tower does per second, and how much health the next thing walking '
              'down the road has. Get the sum wrong and the monsters reach the end; get it right '
              'and you have gold left over to upgrade before the wave after.\n\n'
              'This is oldj\u2019s HTML5 tower defence, first published in 2011 and still one of the '
              'tightest games of its kind: build on the grass, not on the road, upgrade a tower '
              'instead of adding a bad one, and sell a tower when the wave in front of you is the '
              'wrong shape for it. It plays with a mouse or a finger and it does not need an '
              'account or an install.'),
        hint=('Click a build spot beside the road, choose a tower and spend the gold. Select a '
              'tower to upgrade or sell it between waves.'),
        howto=[
            '<b>Build beside the road, not on it.</b> Towers only shoot what walks past them, so a corner covers more road than a straight.',
            '<b>Upgrade before you expand.</b> A level-two tower usually beats two level-one towers of the same price.',
            '<b>Read the wave before you spend.</b> Fast monsters need different towers from armoured ones; the wave list tells you what is coming.',
            '<b>Sell what is not working.</b> You get gold back, and a tower that covers an empty stretch is gold doing nothing.',
        ],
        tips=[
            'Cover the corners. A monster spends the longest time inside the range of a tower on a bend.',
            'Keep a reserve. The wave you cannot afford to answer is the one that ends the run.',
            'Upgrade the tower nearest the start of the path first; it gets more shots at everything behind it.',
            'Do not build a wall of cheap towers. Six weak towers cost more than three good ones and do less damage.',
        ],
        faq=[
            ('Is Tower Defense free?', 'Yes \u2014 free, no account and no install, on a phone or a desktop.'),
            ('Who made it?', 'oldj published this HTML5 tower defence in 2011 under the MIT licence. We host the English build, removed the publisher\u2019s header and links, and made the canvas fit the screen.'),
            ('How long is a game?', 'It is endless: waves keep coming and get harder. A careful run lasts twenty minutes or more; a bad start lasts two.'),
            ('Does it work on a phone?', 'Yes. Tap to build and upgrade; the board scales to the screen.'),
        ],
        links=[('/play/chess/', 'Chess'), ('/play/rampart/', 'Rampart'),
               ('/play/node-nine/', 'Node Nine'), ('/play/cinderwatch/', 'Cinderwatch'),
               ('/play/city-builder/', 'City Builder'), ('/play/space-company/', 'Space Company')],
    ),

    # --------------------------------------------------------------- DOODLE JUMP
    page(
        slug='doodle-jump', title='Doodle Jump', ratio='5/8',
        genre=['Runner', 'Platformer'], accent='#9ee37d', accent2='#f7f4e9',
        kicker='Runner \u00b7 climb forever \u00b7 one screen, no floor',
        meta_title='Doodle Jump \u2014 climb the endless platforms | MD Nexa',
        desc=('Doodle Jump in the browser: steer the little doodler left and right, bounce from '
              'platform to platform, dodge the monsters and never fall off the bottom. An '
              'endless climb with a best score that stays on your device.'),
        og_title='Doodle Jump \u2014 keep climbing',
        og_desc='Steer left and right, bounce up the platforms, dodge the monsters, and never look down.',
        h1='Doodle Jump',
        tagline='One screen, no floor, and a doodler who can only go up.',
        meta=['1 player', 'Arrow keys / A-D', 'Runner \u00b7 endless climb'],
        hero=('Doodle Jump is a game about the thing you cannot do: look down. The doodler bounces '
              'off every platform it touches, so the only control is left and right, and the only '
              'failure is falling past the bottom of the screen. The platforms are not evenly '
              'spaced, some of them move, some of them break, and the monsters are there to make '
              'you take the longer route.\n\n'
              'This build keeps the simple loop that made the original a phone obsession: steer '
              'with the arrow keys or A and D, land on the green platforms, and treat every bounce '
              'as a chance to line up the next one. The score is height, the best score stays on '
              'your device, and the difficulty is entirely in how long you can keep choosing the '
              'right side.'),
        hint=('Use the arrow keys or A and D to steer. You bounce automatically when you land, so '
              'the only thing you control is where you come down.'),
        howto=[
            '<b>Steer, do not jump.</b> The doodler bounces by itself; left and right is the whole control set.',
            '<b>Land in the middle.</b> A platform you clip the edge of sends you sideways, and sideways is how runs end.',
            '<b>Take the moving platforms.</b> They carry you further per bounce, which is the only way to gain on the screen.',
            '<b>Never stop looking up.</b> The next platform is chosen while you are still rising from the last one.',
        ],
        tips=[
            'Hold the direction rather than tapping it; the doodler accelerates and a long hold crosses the screen.',
            'If a monster is in the way, go around it rather than over it \u2014 the bounce carries you past more often than you think.',
            'Aim for the highest platform you can reach, not the nearest one. Height is the score.',
            'When the screen starts scrolling, keep the doodler in the middle third. The edges are where the platforms run out.',
        ],
        faq=[
            ('Is this the original Doodle Jump?', 'It is an open-source JavaScript remake in the style of Lima Sky\u2019s Doodle Jump, with the same one-screen endless-climb idea. It is not the official app.'),
            ('Who made it?', 'Oliver MacKenzie wrote this version and published it under the MIT licence. We host it, made the canvas fill the screen and removed the original page wrapper.'),
            ('Does it work on a phone?', 'It is built for a keyboard. On a phone the canvas fills the screen, but steering needs the arrow keys, so a desktop or a tablet with a keyboard is the better experience.'),
            ('Is there an end?', 'No. The climb is endless and the score is how high you got before you fell.'),
        ],
        links=[('/play/flappy/', 'Flappy Bird'), ('/play/skifree/', 'SkiFree'),
               ('/play/neon-runner/', 'Neon Runner'), ('/play/riftjump/', 'Riftjump'),
               ('/play/tower-climb/', 'Tower Climb'), ('/play/crate-climber/', 'Crate Climber')],
    ),

    # ----------------------------------------------------------------- SOLITAIRE
    page(
        slug='solitaire', title='Solitaire', ratio='4/3', tall=True,
        genre=['Cards', 'Puzzle'], accent='#1f7a45', accent2='#f4f1e6',
        kicker='Cards \u00b7 Klondike \u00b7 undo, hints and a timer',
        meta_title='Solitaire \u2014 free Klondike with hints and undo | MD Nexa',
        desc=('Klondike solitaire in the browser: draw from the deck, build the four suits from '
              'ace to king, undo a mistake, ask for a hint and race the clock. Moves, score and '
              'time on screen, statistics kept on your device, free with no install.'),
        og_title='Solitaire \u2014 Klondike, with hints and undo',
        og_desc='The card game everyone knows, with undo, hints, auto-play and a clock. No install, no account.',
        h1='Solitaire',
        tagline='Klondike, with undo, hints, auto-play and a clock that keeps you honest.',
        meta=['1 player', 'Mouse or touch', 'Cards \u00b7 Klondike'],
        hero=('Klondike is the card game that taught a generation how to use a mouse, and it is '
              'still the best solitaire there is: seven columns, four foundations, and a deck that '
              'gives you one card at a time. The rules are simple enough to explain in a sentence '
              '\u2014 build down in alternating colours, build the foundations up by suit \u2014 and the '
              'game is deep enough that a deal can take twenty minutes and still be lost.\n\n'
              'This version keeps score, moves and time on screen, has undo for the move you regret '
              'and a hint for the move you cannot see, and auto-plays the cards that have nowhere '
              'else to go. Your statistics stay on your own device, so the win rate means something '
              'after a week of playing.'),
        hint=('Click the deck to draw, drag cards to build down in alternating colours, and double-click '
              'a card to send it to its foundation.'),
        howto=[
            '<b>Build the tableau down in alternating colours.</b> A red six goes on a black seven; only a king can start an empty column.',
            '<b>Build the foundations up by suit.</b> Aces first, then two to king. When all four reach king, you have won.',
            '<b>Draw from the deck when you are stuck.</b> The stock turns over one card at a time; when it is empty, click it to turn the waste back over.',
            '<b>Use undo and hints, but count them.</b> A win with three undos is still a win; a win without them is a better one.',
        ],
        tips=[
            'Turn over a facedown card before you do anything clever. Information is worth more than a tidy tableau.',
            'Empty a column early if you can. A free column is the only place a king can go, and kings block everything.',
            'Do not rush cards to the foundations. A card on the tableau can still be useful; a card on the foundation cannot come back.',
            'Watch the clock only after you have a plan. Solitaire rewards patience more than speed.',
        ],
        faq=[
            ('Which solitaire is this?', 'Klondike, the standard one-card-draw game: seven tableau columns, four foundations, and a stock you turn over one card at a time.'),
            ('Is it free?', 'Yes \u2014 free, no account and no install, on a phone or a desktop.'),
            ('Does it save my game?', 'The page keeps your statistics on your own device. If you reload in the middle of a deal, that deal starts again.'),
            ('Who made it?', 'jonv11 wrote this Klondike implementation and published it under the MIT licence. We host it and added a local copy of the one library it loads from a CDN, so it works offline.'),
        ],
        links=[('/play/mahjong-solitaire/', 'Mahjong Solitaire'), ('/play/chess/', 'Chess'),
               ('/play/draughts/', 'Draughts'), ('/play/vellum/', 'Vellum'),
               ('/play/kaboom/', 'Kaboom'), ('/play/hextris/', 'Hextris')],
    ),

    # ---------------------------------------------------------------- DARK ROOM
    page(
        slug='dark-room', title='A Dark Room', ratio='4/3', tall=True,
        genre=['RPG', 'Idle'], accent='#e8a33d', accent2='#141210',
        kicker='RPG \u00b7 a text adventure that starts with one fire',
        meta_title='A Dark Room \u2014 the text adventure that starts with a fire | MD Nexa',
        desc=('A Dark Room is a minimalist text adventure: light a fire, gather wood, build a '
              'village, then walk out into a world that is much bigger and much colder than the '
              'room you started in. Famous, strange, and free in the browser.'),
        og_title='A Dark Room \u2014 light the fire, then keep going',
        og_desc='The celebrated minimalist text adventure: one fire, one room, and a world that opens up the longer you survive.',
        h1='A Dark Room',
        tagline='It starts with a fire and a stranger. It ends somewhere you would not believe from here.',
        meta=['1 player', 'Mouse, keyboard or touch', 'RPG \u00b7 saves on your device'],
        hero=('A Dark Room is the game that proved a text adventure could be a horror game, a city '
              'builder and a survival game at once \u2014 without ever showing you a face. It begins '
              'with a fire going out and one button: stoke the fire. Then a stranger arrives, then '
              'a hut, then a village, then a map, and by the time you understand what kind of game '
              'you are in, you have been playing for an hour and you are afraid of the dark.\n\n'
              'It is deliberately slow. Wood is gathered by hand at first, and every upgrade costs '
              'more than it feels like it should. That is the point: the game is about the '
              'difference between surviving and living, and it makes you feel the difference in '
              'the number of people in your village and the number of supplies in your pack. Your '
              'progress saves on your own device, so you can leave and come back.'),
        hint=('Click the buttons as they appear. Stoke the fire, gather wood, then build. The game '
              'opens up in stages; do not rush it.'),
        howto=[
            '<b>Stoke the fire.</b> The first thing you do is keep the room warm. Wood is the first resource and everything starts there.',
            '<b>Gather, then build.</b> A hut brings a builder, a trap brings food, and each new building brings a new resource and a new problem.',
            '<b>Read the log.</b> The story arrives in the text, not in cutscenes. The lines you skip are the ones that explain what is happening.',
            '<b>Leave the room eventually.</b> The village is only the first act; the map is where the game becomes something else entirely.',
        ],
        tips=[
            'Keep the fire high enough that the room does not freeze, but do not burn wood you need for the next building.',
            'Population is production. Every person you add costs food and gives you a job you did not have before.',
            'Buy the compass as soon as you can afford it. The map without it is a good way to die with a full pack.',
            'Save before you leave the village. The world outside does not forgive a short pack.',
        ],
        faq=[
            ('What kind of game is A Dark Room?', 'It starts as a minimalist text survival game, becomes a village builder, then a turn-based exploration and combat game. It is best played without reading too much about it first.'),
            ('Who made it?', 'Michael Townsend and contributors made A Dark Room and published the source under the Mozilla Public License 2.0. We host it, removed the analytics and store links, and made the page fit a phone.'),
            ('Does it save?', 'Yes. Progress is kept in your browser on your own device, and the game tells you when it saves.'),
            ('Does it work on a phone?', 'Yes. The layout is built for a narrow screen and the buttons are large.'),
            ('Is it scary?', 'It is unsettling rather than gory: darkness, cold, and things in the text. There are no jump scares.'),
        ],
        links=[('/play/vellum/', 'Vellum'), ('/play/gauntlet/', 'Gauntlet'),
               ('/play/foundry/', 'Foundry'), ('/play/chess/', 'Chess'),
               ('/play/almost-there/', 'Almost There'), ('/play/space-company/', 'Space Company')],
    ),

    # ------------------------------------------------------------------ HEXTRIS
    page(
        slug='hextris', title='Hextris', ratio='4/3', tall=True,
        genre=['Puzzle', 'Arcade'], accent='#3aa7d8', accent2='#ecf0f1',
        kicker='Puzzle \u00b7 a hexagon, falling blocks \u00b7 the one-more-go classic',
        meta_title='Hextris \u2014 the hexagon puzzle that never lets you stop | MD Nexa',
        desc=('Hextris is a fast hexagon puzzle: blocks fall from six directions, you rotate the '
              'ring to line up three of a colour, and the speed keeps climbing. One of the most '
              'played browser puzzles ever made, free and with no install.'),
        og_title='Hextris \u2014 rotate, match, keep up',
        og_desc='Blocks fall from six sides, you spin the hexagon, and the speed never stops climbing. The classic browser puzzle.',
        h1='Hextris',
        tagline='Six directions of falling blocks, one rotating hexagon, and a speed that never stops climbing.',
        meta=['1 player', 'Arrow keys / A-D', 'Puzzle \u00b7 endless'],
        hero=('Hextris takes the falling-block idea and bends it into a circle. Blocks fall from '
              'the six edges of a hexagon, and you spin the ring so that three of the same colour '
              'meet and vanish. The twist is that the blocks do not fall straight down \u2014 they '
              'fall towards the centre \u2014 so the thing you are rotating is the floor, and the '
              'thing you are managing is six piles at once.\n\n'
              'It is fast, it is unfair in the way arcade games are unfair, and it is impossible '
              'to play once. The speed climbs with your score, the colours get less convenient, '
              'and the high score on the page is your own. It has been played hundreds of '
              'millions of times for a reason: the loop is ten seconds long and the next run is '
              'always one tap away.'),
        hint=('Use the left and right arrow keys (or A and D) to rotate the hexagon. Three blocks '
              'of the same colour touching each other disappear.'),
        howto=[
            '<b>Rotate the hexagon.</b> Left and right arrows, or A and D, or drag on a touch screen.',
            '<b>Match three of a colour.</b> Blocks land on the six spokes; three touching blocks of the same colour clear.',
            '<b>Do not let the spokes overflow.</b> If a block reaches the centre, the run is over.',
            '<b>Chase combos.</b> Clearing several groups in quick succession raises the multiplier, which is how the high scores happen.',
        ],
        tips=[
            'Keep the six spokes balanced. A single tall pile is what ends most runs, not the speed.',
            'Clear the outside blocks first; an inner block is one step from the centre and the outside ones are keeping it there.',
            'Do not rotate twice for one block. Every rotation costs you time on the other five spokes.',
            'When the speed climbs, stop looking at the whole hexagon and watch the spoke that is closest to the middle.',
        ],
        faq=[
            ('Is Hextris free?', 'Yes \u2014 free, no account and no install, on a phone or a desktop.'),
            ('Who made it?', 'Hextris was made by a small group of contributors and published under the GNU GPL version 3. We host it unmodified apart from removing the ad script, the analytics and two store badges, and the full source and licence are in the game folder.'),
            ('Why is the source included?', 'The GPL requires that anyone who receives the game can also get its source. The complete, unminified source sits next to the game in play/hextris/game/.'),
            ('Does it work on a phone?', 'Yes. Drag left and right on the hexagon, or use the on-screen controls.'),
        ],
        links=[('/play/solitaire/', 'Solitaire'), ('/play/chess/', 'Chess'),
               ('/play/gem-shift/', 'Gem Shift'), ('/play/prismfall/', 'Prismfall'),
               ('/play/tower-defense/', 'Tower Defense'), ('/play/kaboom/', 'Kaboom')],
    ),

    # ------------------------------------------------------------- CITY BUILDER
    page(
        slug='city-builder', title='City Builder', ratio='4/3', tall=True,
        genre=['Tycoon', 'Strategy'], accent='#8fb8a8', accent2='#e6d9b8',
        kicker='Tycoon \u00b7 an isometric sandbox with no fail state',
        meta_title='City Builder \u2014 an isometric city sandbox in the browser | MD Nexa',
        desc=('An isometric city builder you can play in a browser tab: pick a building, drop it '
              'on the grid, and watch a town appear tile by tile. Roads, houses, towers and trees, '
              'with money and population counters and no way to lose.'),
        og_title='City Builder \u2014 place a tile, grow a town',
        og_desc='A calm isometric sandbox: choose a building, place it on the grid, and build a city with no fail state.',
        h1='City Builder',
        tagline='No fail state, no clock, no wrong answer \u2014 just tiles turning into a town.',
        meta=['Sandbox', 'Mouse or touch', 'Tycoon \u00b7 no fail state'],
        hero=('City Builder is the calm end of the strategy shelf. There is a grid, a palette of '
              'buildings and a budget, and no way to lose. You place a road, then a house next to '
              'it, then a tower where the house looks small, and a town appears one isometric tile '
              'at a time. The counters at the side track money, population and buildings, but '
              'nothing is chasing you and nothing expires.\n\n'
              'Victor Ribeiro\u2019s IsoCity is deliberately small: a handful of building types, a '
              'grid that snaps, and a camera you can drag. It is the game to open when you want '
              'to make something rather than beat something, and it works with a mouse or a '
              'finger on the screen.'),
        hint=('Pick a building from the palette and click a tile to place it. Drag the map to '
              'move around.'),
        howto=[
            '<b>Pick from the palette.</b> Each tile in the side panel is a building type. Click one to select it.',
            '<b>Click a tile to place it.</b> The grid snaps, so the city lines up without effort.',
            '<b>Watch the counters.</b> Money, population and building count update as you place. Nothing can fail, but the budget is real.',
            '<b>Drag to move the camera.</b> The map continues past the edge of the screen; drag to see the rest of it.',
        ],
        tips=[
            'Lay a road first and build along it; the town reads better from above when the roads connect.',
            'Mix heights. A skyline is more interesting than a field of identical houses, and the isometric view rewards depth.',
            'Leave gaps for trees and water. The empty tiles are what make the built ones look built.',
            'Build in one direction rather than scattering. A town that grows from a centre looks like a town.',
        ],
        faq=[
            ('Is there a goal?', 'No. It is a sandbox: place buildings, spend the budget and build a city. There is no fail state and no timer.'),
            ('Who made it?', 'Victor Ribeiro made IsoCity and published it under the MIT licence. We host it, removed the external page metadata and made the layout fit a narrow screen.'),
            ('Does it work on a phone?', 'Yes. Tap a building, tap a tile, and drag to move the camera.'),
            ('Can I save a city?', 'Not in this build. The city lasts as long as the page is open.'),
        ],
        links=[('/play/tower-defense/', 'Tower Defense'), ('/play/space-company/', 'Space Company'),
               ('/play/littlecity/', 'Little City'), ('/play/chess/', 'Chess'),
               ('/play/solitaire/', 'Solitaire'), ('/play/hextris/', 'Hextris')],
    ),

    # ------------------------------------------------------------ SPACE COMPANY
    page(
        slug='space-company', title='Space Company', ratio='4/3', tall=True,
        genre=['Idle', 'Tycoon'], accent='#8f6bff', accent2='#d9d3ff',
        kicker='Idle \u00b7 mine a planet, then leave it',
        meta_title='Space Company \u2014 the idle space mining game | MD Nexa',
        desc=('Space Company is a deep idle game: mine metal and gems, build machines that mine '
              'for you, research better ones, then take the whole operation to the next planet. '
              'Runs while you watch, saves in your browser, free.'),
        og_title='Space Company \u2014 mine, build, research, leave the planet',
        og_desc='An idle game with real depth: resources, buildings, research and a solar system to strip mine, one upgrade at a time.',
        h1='Space Company',
        tagline='Start with a pickaxe and a patch of ground. End with a solar system.',
        meta=['1 player', 'Mouse or touch', 'Idle \u00b7 saves on your device'],
        hero=('Space Company is what an idle game looks like when somebody thought about the '
              'second hour. It starts the way they all start \u2014 a metal counter that goes up '
              'slowly \u2014 and then it keeps going: miners that mine for you, smelters that turn '
              'ore into plates, storage that stops the counter at a ceiling you have to raise, '
              'research that unlocks the next tier, and eventually rockets and other planets. '
              'The loop is always the same and always one step ahead of you.\n\n'
              'It is a browser game in the old sense: a left-hand column of resources, a middle '
              'column of buttons, and a save that lives in your own browser. Leave it open in a '
              'tab while you do something else and come back to a bigger number; that is the '
              'genre working as intended.'),
        hint=('Start by clicking a resource to gather it by hand. Buy a miner as soon as you can '
              '\u2014 the game is about replacing your clicks with machines.'),
        howto=[
            '<b>Gather by hand first.</b> Click metal and wood until you can afford your first machine; everything after that is automation.',
            '<b>Raise your storage.</b> Production stops at the ceiling. A bigger store is often worth more than another miner.',
            '<b>Follow the research tree.</b> New tiers unlock new resources, and the game is balanced around you taking them in order.',
            '<b>Do not hoard.</b> Idle games reward spending: an upgrade that pays for itself in ten minutes is better than a full warehouse.',
        ],
        tips=[
            'Buy the cheapest upgrade that increases production per second, not the most impressive one.',
            'Leave the tab open. The game keeps producing while you are on another tab.',
            'Check the research panel whenever you unlock a new resource; that is where the next tier is hiding.',
            'Save before you leave. The game stores progress in your browser, and clearing site data clears the company.',
        ],
        faq=[
            ('What kind of game is this?', 'An idle or incremental game: you gather resources, spend them on machines that gather for you, and unlock the next tier. It is meant to be left running.'),
            ('Who made it?', 'sparticle999 made Space Company and published it under the MIT licence. We host the static build, removed the external links to the store pages and made the page readable on a phone.'),
            ('Does it save?', 'Yes, in your browser on your own device. It does not sync between devices.'),
            ('Does it work on a phone?', 'Yes, the resource column and the buttons stack into a single column.'),
            ('Is there an end?', 'There is a lot of content \u2014 resources, research, rockets and other planets \u2014 but it is an idle game, so the end is whenever you stop.'),
        ],
        links=[('/play/city-builder/', 'City Builder'), ('/play/foundry/', 'Foundry'),
               ('/play/kiosk/', 'Kiosk'), ('/play/tower-defense/', 'Tower Defense'),
               ('/play/dark-room/', 'A Dark Room'), ('/play/chess/', 'Chess')],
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
