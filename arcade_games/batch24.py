#!/usr/bin/env python3
"""Batch 24: seven games, seven kinds.

Trivault (daily trivia), Foundry (idle), Rampart (tower defence), Inklands
(territory), Doubloon (merge), Riftjump (one-button runner) and Kiosk (small
shop tycoon). None of them imports anything: one canvas, one script each, no
images and no audio files.
"""

from games import EN


def page(**kw):
    g = dict(EN)
    g.update({
        'own_tag': 'New \u00b7 made by MD Nexa',
        'stage_class': '',
        'ov_title': 'The run ends', 'ov_note': 'points', 'again': 'Play again',
        'howto_label': 'How to play',
        'tips_label': 'Tips that actually help',
        'scores_label': 'Top runs',
        'scores_note': 'Post a finished run from the play screen.',
        'footer': ('This game is our own code: the board, the art and every sound are generated '
                   'in the page. No images, no audio files, no third-party assets.'),
        'links': [('/play/vellum/', 'Vellum'), ('/play/prismfall/', 'Prismfall'),
                  ('/play/gloam/', 'Gloam'), ('/play/beatline/', 'Beatline'),
                  ('/play/memory-grid/', 'Memory Grid 3D'), ('/play/hexapipes/', 'Pipeworks 3D')],
    })
    g.update(kw)
    return g


GAMES = [

    # ------------------------------------------------------------------ TRIVAULT
    page(
        slug='trivault', title='Trivault',
        stage='    <canvas id="c" aria-label="Trivault daily quiz board"></canvas>',
        genre=['Trivia', 'Quiz', 'Daily'],
        accent='#f0c26a', accent2='#e2506a',
        kicker='Trivia \u00b7 five questions \u00b7 every day',
        meta_title='Trivault \u2014 a free daily trivia game in the browser | MD Nexa',
        desc=('Trivault is a free daily trivia game that runs in the browser: five questions, the '
              'same five for everyone in the world until midnight UTC, twenty seconds each and four '
              'answers to choose from. Finishing the daily keeps a streak alive, and the result is '
              'a row of squares you can copy and send to a friend. No install, no account.'),
        og_title='Trivault \u2014 five questions, one score, every day',
        og_desc='A free daily trivia run: five questions, twenty seconds each, a shareable result and a streak that only counts if you come back tomorrow.',
        h1='Trivault',
        tagline='Five questions. The same five for everyone, all day. Twenty seconds each, and a score you can paste into a group chat.',
        meta=['1 player', 'Touch &amp; keyboard', 'Trivia \u00b7 daily'],
        hero=('Trivault is a daily trivia game built around one small ritual: five questions, the '
              'same five for every player in the world, reset at midnight UTC. There is no account '
              'and nothing to install \u2014 you open the page, answer five questions and get a '
              'number. The questions are drawn from a bank that spans world geography, science, '
              'history, film and music, sport, food and technology, and the daily set is seeded '
              'from the UTC date, so two friends in two countries are answering exactly the same '
              'five questions at the same time. Each question gives you four answers and twenty '
              'seconds; a correct answer is worth a hundred points plus ten for every second you '
              'had left, and every correct answer in a row adds fifteen per cent to the next one. '
              'That means the game rewards two different things at once: knowing the answer, and '
              'being willing to commit to it. A wrong answer costs nothing but the points, and the '
              'right one is always shown before the next question, so a run is also a short lesson. '
              'At the end you get a row of green and red squares that copies to your clipboard with '
              'one tap, along with your score and your streak \u2014 the whole point of a daily game '
              'is that somebody else played the same one. Practice mode draws five questions at '
              'random and never touches the streak, so you can warm up without risking it.'),
        hud=[('Score', 'score'), ('Question', 'time'), ('Best', 'best')],
        hint=('Tap an answer, or press 1\u20134. A correct answer is worth more the faster you take it.'),
        howto=[
            '<b>The daily:</b> five questions, the same five for everyone until midnight UTC. It counts once a day for the streak, but you can replay it for a better score.',
            '<b>Practice:</b> five questions at random. Nothing about the streak changes, so it is the place to warm up.',
            '<b>Scoring:</b> 100 for a correct answer plus 10 for every second left on the clock. Each correct answer in a row adds 15% to the next one.',
            '<b>The clock:</b> twenty seconds per question. When it runs out the question is marked wrong and the right answer is shown.',
            '<b>The streak:</b> finish the daily on consecutive days and the counter climbs. Miss a day and it starts again at one.',
            '<b>Sharing:</b> the row of squares under your score copies to the clipboard when you tap it \u2014 no spoilers, just green and red.',
            '<b>Computer:</b> <b>1</b>\u2013<b>4</b> answer, <b>Enter</b> starts the daily, <b>2</b> on the menu starts practice. <b>Phone:</b> tap an answer.',
        ],
        tips=[
            'Answer early. Ten points a second is more than the difference between most questions, and a guess costs nothing but the points.',
            'If two answers look plausible, go with the one you can explain. The bank avoids trick questions and facts that change.',
            'The streak is the real score. A 60-point run you finish every day beats a 300 you only play once.',
            'Practice is free information: it never touches the streak, and the questions repeat across days.',
            'On the last question, commit. There is no penalty for being wrong, only for running the clock out.',
            'Tap the result row after a run \u2014 it copies cleanly into WhatsApp with no spoilers in the text.',
        ],
        faq=[
            ('Is Trivault free?', 'Yes \u2014 free, no account, no install, and it runs in the browser on a phone or a computer.'),
            ('Is the daily the same for everyone?', 'Yes. The five questions are seeded from the UTC date, so every player gets the same set until midnight UTC, whatever their timezone.'),
            ('What happens if I miss a day?', 'The streak resets to one the next time you finish the daily. Nothing else is lost.'),
            ('Do I need an account to keep my streak?', 'No. The streak, your best score and the days you have played live on this device in the browser\u2019s local storage.'),
            ('Can I replay the daily?', 'Yes \u2014 you can play it again for a better score, but it only counts once towards the streak and the days played.'),
            ('How many questions are there?', 'The bank holds 128 questions across eight categories, and the daily draws five of them without repeats. Practice draws from the whole bank.'),
        ],
        links=[('/play/doubloon/', 'Doubloon'), ('/play/inklands/', 'Inklands'),
               ('/play/riftjump/', 'Riftjump'), ('/play/rampart/', 'Rampart'),
               ('/play/foundry/', 'Foundry'), ('/play/kiosk/', 'Kiosk')],
    ),

    # ------------------------------------------------------------------- FOUNDRY
    page(
        slug='foundry', title='Foundry',
        stage='    <canvas id="c" aria-label="Foundry idle machine board"></canvas>',
        genre=['Idle', 'Clicker', 'Simulation'],
        accent='#ffa04a', accent2='#ff5f3a',
        kicker='Idle \u00b7 tap, buy, multiply',
        meta_title='Foundry \u2014 a free idle clicker game in the browser | MD Nexa',
        desc=('Foundry is a free idle game that runs in the browser: tap the anvil to smelt ore, then '
              'spend it on machines that smelt while you do something else. Eight machines, costs '
              'that climb 15% each time, glove upgrades for your tap, and half-rate earnings while '
              'the page is closed. No install, no account.'),
        og_title='Foundry \u2014 tap the anvil, buy the machines, watch the numbers climb',
        og_desc='A free idle game: eight machines, a tap upgrade, offline earnings and a number that never stops growing.',
        h1='Foundry',
        tagline='Tap the anvil once. Then buy a drill, a hopper, a conveyor \u2014 until the ore arrives whether you are watching or not.',
        meta=['1 player', 'Mouse &amp; touch', 'Idle \u00b7 eight machines'],
        hero=('Foundry is an idle game about the oldest loop there is: work, buy a machine, work less. '
              'You start with an anvil and a tap worth one ore. Fifteen ore buys a hand drill that '
              'smelts a fifth of an ore a second; a hundred buys a coal hopper; seven hundred a '
              'conveyor. Every machine costs fifteen per cent more than the one before it, so the '
              'question is never whether you can afford something but whether the thing you can '
              'afford now is the thing that gets you to the next machine fastest. There are eight '
              'of them, from a hand drill to an ore rig that eats a hillside, and the difference '
              'between the first and the last is a factor of a hundred and ninety thousand. The tap '
              'never becomes useless either: gloves double its value for a price that doubles with '
              'it, which makes the anvil a real decision rather than a chore. Ore keeps arriving '
              'while the page is open, and half of it keeps arriving while the page is closed, up '
              'to three hours, so closing the tab is a pause rather than a loss. The one thing the '
              'game asks of you is a cash-out: the score is the ore you smelted in the run, so at '
              'some point you stop buying machines, bank the number and start again with nothing '
              'but an anvil.'),
        hud=[('Ore', 'score'), ('Lifetime', 'time'), ('Best', 'best')],
        hint=('Tap the anvil to smelt. Tap a machine row to buy it \u2014 the BUY \u00d71 / \u00d710 / \u00d725 button changes how many.'),
        howto=[
            '<b>The anvil:</b> tap anywhere above the control strip, or press Space, to smelt ore by hand. Gloves raise what a tap is worth.',
            '<b>Machines:</b> eight of them, each smelting a fixed amount per second. Tap a row to buy. The price of the next one is 15% higher than the last.',
            '<b>Buy mode:</b> the BUY \u00d7 button cycles between one, ten and twenty-five at a time. Buying ten at once is cheaper than ten separate buys.',
            '<b>The strip:</b> your ore, the rate per second and what a tap is worth sit at the top. The rate is the sum of every machine you own.',
            '<b>Offline:</b> ore keeps arriving at half rate while the page is closed, for up to three hours. It is paid the moment you come back.',
            '<b>Cashing out:</b> the score is the ore smelted in this run. Cash out banks it and starts a fresh run, keeping your best.',
            '<b>Computer:</b> <b>Space</b> smelts, <b>1</b>\u2013<b>8</b> buys that machine, <b>G</b> buys gloves, <b>B</b> changes buy mode, <b>C</b> cashes out.',
        ],
        tips=[
            'Buy the cheapest machine that raises your rate the most per ore spent, not the most expensive one you can barely afford.',
            'The first ten minutes belong to the drill and the hopper. Do not save for a conveyor while the drill is still at zero.',
            'Save for the \u00d710 buy when you can: the bulk price is lower than ten separate ones, so a run with disciplined bulk buys ends higher.',
            'Gloves are worth it early and again late. A tap that pays 5 keeps the first minute moving; a tap that pays 40 keeps the last one honest.',
            'Cash out when a new machine costs more than several minutes of your whole income. The score is what you smelted, not what you own.',
            'Closing the tab is not a loss: half rate for three hours is usually more than you would have tapped.',
        ],
        faq=[
            ('Is Foundry free?', 'Yes \u2014 free, no account, no install, and it runs in the browser. Every sound is generated in the page.'),
            ('Does it keep running when I close the tab?', 'Ore is paid at half rate for the time you were away, up to three hours. The game does not run in the background while the page is closed.'),
            ('Is my progress saved?', 'Yes, in this browser\u2019s local storage. It is saved every few seconds and when the page is hidden.'),
            ('What is the score?', 'The ore you smelted in the current run. Cash out to bank it, then start a new run with a fresh anvil.'),
            ('Are there eight machines or more?', 'Eight, from a hand drill at 15 ore to an ore rig at 5.5 million. There is no prestige layer beyond cashing out.'),
            ('Does it work on a phone?', 'Yes. Tap the anvil to smelt and tap a row to buy; the control strip is sized for a thumb.'),
        ],
        links=[('/play/kiosk/', 'Kiosk'), ('/play/trivault/', 'Trivault'),
               ('/play/vellum/', 'Vellum'), ('/play/hexapipes/', 'Pipeworks 3D'),
               ('/play/memory-grid/', 'Memory Grid 3D'), ('/play/prismfall/', 'Prismfall')],
    ),

    # ------------------------------------------------------------------- RAMPART
    page(
        slug='rampart', title='Rampart',
        stage='    <canvas id="c" aria-label="Rampart tower defence map"></canvas>',
        genre=['Tower defence', 'Strategy', 'Arcade'],
        accent='#8ef0c0', accent2='#6fd8ff',
        kicker='Tower defence \u00b7 twelve waves \u00b7 three towers',
        meta_title='Rampart \u2014 a free tower defence game in the browser | MD Nexa',
        desc=('Rampart is a free tower defence game that runs in the browser: one road, twelve waves '
              'and three towers \u2014 archers, frost and cannon. Place them on the buildable tiles, '
              'upgrade each one twice, and hold the gate against a boss with four thousand hit '
              'points. Touch or mouse, no install, no account.'),
        og_title='Rampart \u2014 one road, twelve waves, three towers',
        og_desc='A free tower defence game: place archers, frost and cannon along a fixed road, upgrade them twice and hold the gate for twelve waves.',
        h1='Rampart',
        tagline='One road from the top of the map to the gate at the bottom. Archers, frost and cannon. Twelve waves, and the last one is a boss.',
        meta=['1 player', 'Touch &amp; keyboard', 'Tower defence \u00b7 12 waves'],
        hero=('Rampart is a tower defence game with a deliberately small number of decisions and no '
              'wasted ones. The road is fixed \u2014 a single snake of forty-two tiles from the top of '
              'the map to the gate at the bottom \u2014 so there is no maze to build and no pathing to '
              'break. What you choose is where three kinds of tower stand along it. Archers are '
              'cheap, fast and weak, and they are the backbone of the first four waves. Frost does '
              'almost no damage but slows everything it touches, which turns a long straight into '
              'four extra seconds of archer fire. Cannon is expensive, slow and splashes, and it is '
              'the only answer to a wave of twelve runners arriving at once. Every tower upgrades '
              'twice: the second level is three quarters more damage and a little more range, and '
              'the third is worth the wait. Gold comes from kills, from the wave-clear bonus and '
              'from calling a wave early, because the bonus timer starts the moment the road is '
              'quiet \u2014 waiting is safe, but waiting is not free. Twelve waves, each a different '
              'mix of grunts, runners and armoured brutes, and a final boss with four thousand hit '
              'points that walks through anything you left unfinished. Lose all twenty lives and '
              'the gate falls; hold it and the run ends with a bonus for every life still standing.'),
        hud=[('Score', 'score'), ('Wave', 'time'), ('Best', 'best')],
        hint=('Tap a tower card, then a tile. Tap a built tower to upgrade it \u2014 three levels each. Space calls the next wave.'),
        howto=[
            '<b>The road:</b> enemies walk a fixed path from IN at the top to the GATE at the bottom. You cannot build on it and you cannot block it.',
            '<b>Towers:</b> Archers (40g) for steady damage, Frost (70g) to slow a column, Cannon (110g) for packed waves. Select a card, then tap a free tile.',
            '<b>Upgrades:</b> tap a built tower to upgrade it. Level two is +75% damage and a little range; level three is the same again. There is no sell button, so place with care.',
            '<b>Gold:</b> every kill pays, and clearing a wave pays a bonus. Calling the next wave earlier means more time at the higher bonus, so the pace is yours.',
            '<b>Lives:</b> twenty. A grunt that reaches the gate costs one, the boss costs eight.',
            '<b>Waves:</b> twelve, mixing grunts, fast runners and armoured brutes. The twelfth is a boss; killing it with the gate intact ends the run.',
            '<b>Computer:</b> <b>1</b>\u2013<b>3</b> pick a tower, arrows move, <b>Enter</b> places or upgrades, <b>Space</b> starts the wave, <b>S</b> toggles 2\u00d7 speed.',
        ],
        tips=[
            'Frost first, damage second. A single frost tower at the top of the long straight is worth two archers, because every tower behind it gets more shots.',
            'Do not spread archers evenly. Cluster three around one corner and upgrade the middle one; concentrated damage kills, spread damage wounds.',
            'Cannon is for wave six onward. Before that the packs are small and the 110 gold buys three archers.',
            'Upgrade before you expand. A level-three archer costs less than three level-one archers and does more damage in the same tile.',
            'The wave-clear bonus starts when the road is empty. If you have gold banked and the next wave is easy, call it early.',
            'Keep one frost near the gate. It is the only thing that saves you when a brute slips through the middle.',
        ],
        faq=[
            ('Is Rampart free?', 'Yes \u2014 free, no account, no install, and it runs in the browser on a phone or a computer.'),
            ('Can I build my own maze?', 'No. The road is fixed, so the game is about tower placement and upgrades rather than pathing.'),
            ('How many waves are there?', 'Twelve. The last one is a boss with 4,200 hit points and eight grunts in front of it.'),
            ('What happens if I lose all my lives?', 'The gate falls and the run ends. The score is posted to the overlay and the best is kept on the device.'),
            ('Is there a fast-forward?', 'Yes \u2014 the 1\u00d7 / 2\u00d7 button, or S on a keyboard.'),
            ('Does it work on a phone?', 'Yes. Tap a card and then a tile; the board is sized so a tile is bigger than a fingertip.'),
        ],
        links=[('/play/inklands/', 'Inklands'), ('/play/foundry/', 'Foundry'),
               ('/play/riftjump/', 'Riftjump'), ('/play/vellum/', 'Vellum'),
               ('/play/gloam/', 'Gloam'), ('/play/beatline/', 'Beatline')],
    ),

    # ------------------------------------------------------------------ INKLANDS
    page(
        slug='inklands', title='Inklands',
        stage='    <canvas id="c" aria-label="Inklands territory map"></canvas>',
        genre=['Territory', 'Arcade', 'Action'],
        accent='#4ef0c0', accent2='#a98bff',
        kicker='Territory \u00b7 four players \u00b7 two minutes',
        meta_title='Inklands \u2014 a free territory capture game in the browser | MD Nexa',
        desc=('Inklands is a free territory game that runs in the browser: leave a trail of ink, close '
              'the loop back into your own land and everything inside it becomes yours. Three bots '
              'play by the same rules, any line you touch bursts you, and the first to 45% of the map '
              'takes it. Touch or keyboard, no install, no account.'),
        og_title='Inklands \u2014 claim the map, cut the rest',
        og_desc='A free territory game: leave a line, close the loop, take the ground inside it. Three bots, two minutes, one map.',
        h1='Inklands',
        tagline='Leave a line of ink behind you. Come back to your own land and everything you closed in is yours. Touch any line and you burst.',
        meta=['1 player vs 3 bots', 'Touch &amp; keyboard', 'Territory \u00b7 2 minutes'],
        hero=('Inklands is a territory game with four players on one map and a rule that is easy to '
              'say and hard to survive: your land only grows when you close a loop. You start in a '
              'corner with a small square of ink and you move continuously \u2014 you cannot stop, '
              'only turn. Every cell you cross outside your own land leaves a trail, and the moment '
              'that trail touches your territory again the game floods the map from the border and '
              'everything it cannot reach becomes yours. That is the whole strategy: a short loop is '
              'safe and pays a little, a long loop through the middle of the map pays enormously and '
              'leaves a line that anyone can cut. Because touching any trail bursts you \u2014 your '
              'own included \u2014 a big lead is also a big target, and a rival\u2019s long loop is the '
              'best moment to take a third of their land. Three bots play exactly the same rules, '
              'with the same weaknesses: they prefer empty ground, they avoid the edges, and they '
              'will happily cut a line that crosses their path. Two minutes, a map of four thousand '
              'cells, and a win at forty-five per cent. If nobody gets there, the map is scored as it '
              'stands, so the last ten seconds are worth playing properly.'),
        hud=[('Land', 'score'), ('Time', 'time'), ('Best', 'best')],
        hint=('Swipe or use the arrow keys to turn. Close a loop into your own ink to claim everything inside it.'),
        howto=[
            '<b>Moving:</b> you move one cell at a time and never stop. Arrow keys or WASD turn; on a phone, swipe or tap the side of the board you want to go to.',
            '<b>The trail:</b> every cell you cross outside your own colour leaves a line. The line is what everyone else can cut.',
            '<b>Closing:</b> step back into your own land with a trail behind you and the game floods the map from the border. Everything it cannot reach becomes yours, including rival land.',
            '<b>Bursting:</b> touch any trail \u2014 yours or a bot\u2019s \u2014 and you burst, losing a third of your land and respawning at your base with a short shield.',
            '<b>The bots:</b> three of them, same rules. They prefer empty ground and avoid the edges, which is exactly how you trap one.',
            '<b>Winning:</b> hold 45% of the map, or have the most land when the two minutes end.',
            '<b>Scoring:</b> land as a share of the map, plus 120 for every rival you cut, minus 20 for every time you burst.',
        ],
        tips=[
            'Take the edges first. A loop along the border is short, safe, and the ground behind it is very hard for a bot to contest.',
            'Never start a long loop with a bot behind you. Turn back the moment a rival head is on your line.',
            'A cut is worth more than a claim: 120 points and a third of their map, for one cell of their trail.',
            'The bots avoid the outer two rows. Herd one into a corner and its own avoidance does the rest.',
            'Do not chase 45% in one loop. Three medium loops beat one huge one that gets cut at 40%.',
            'With twenty seconds left, stop expanding. Land you already hold is what gets scored.',
        ],
        faq=[
            ('Is Inklands free?', 'Yes \u2014 free, no account, no install, and it runs in the browser on a phone or a computer.'),
            ('Is it multiplayer?', 'It is you against three bots that play by the same rules. There is no network play.'),
            ('What happens when I burst?', 'You lose a third of your land, respawn at your base with a short shield, and the rival who cut you gets the credit.'),
            ('How long is a round?', 'Two minutes, or less if somebody reaches 45% of the map.'),
            ('Does it work on a phone?', 'Yes. Swipe to turn, or tap the part of the board you want to head towards.'),
            ('Is the best score saved?', 'Yes, on this device. A finished round can be posted from the overlay.'),
        ],
        links=[('/play/rampart/', 'Rampart'), ('/play/doubloon/', 'Doubloon'),
               ('/play/riftjump/', 'Riftjump'), ('/play/prismfall/', 'Prismfall'),
               ('/play/vellum/', 'Vellum'), ('/play/kiosk/', 'Kiosk')],
    ),

    # ------------------------------------------------------------------ DOUBLOON
    page(
        slug='doubloon', title='Doubloon',
        stage='    <canvas id="c" aria-label="Doubloon merge board"></canvas>',
        genre=['Merge', 'Puzzle', 'Arcade'],
        accent='#ffdd7a', accent2='#b78bff',
        kicker='Merge \u00b7 twelve ranks \u00b7 one chest',
        meta_title='Doubloon \u2014 a free merge puzzle game in the browser | MD Nexa',
        desc=('Doubloon is a free merge game that runs in the browser: tap two neighbouring coins of '
              'the same rank and they become the next one \u2014 copper, silver, gold, crown, ruby, '
              'emerald, sapphire, star, moon, sun, comet and the doubloon. Every fourth merge drops a '
              'new copper, so the board fills while you climb. Touch or keyboard, no install.'),
        og_title='Doubloon \u2014 merge the coins, climb the ranks',
        og_desc='A free merge puzzle: twelve ranks from copper to doubloon, a board that fills up, and a multiplier for merging fast.',
        h1='Doubloon',
        tagline='Two copper coins make a silver. Two silvers make gold. Twelve ranks later there is one doubloon, and the board is not getting any bigger.',
        meta=['1 player', 'Touch &amp; keyboard', 'Merge \u00b7 12 ranks'],
        hero=('Doubloon is a merge game with a board of thirty-six squares and a ladder of twelve '
              'coins. Copper, silver, gold, crown, ruby, emerald, sapphire, star, moon, sun, comet '
              'and finally the doubloon: every rank is made by tapping two neighbours of the rank '
              'below it together. The board starts with twenty-four coins and twelve empty squares, '
              'and every fourth merge drops a new copper into one of them. That is the whole tension '
              '\u2014 merging makes a space, and the board fills it back in, so the run ends when '
              'thirty-six coins are packed in and no two neighbours match. The answer is not to '
              'merge everything you can see: a pair that stays on the board is a pair you can use '
              'later, and the board rewards players who keep low coins near each other instead of '
              'scattering them. Merging again within two seconds builds a multiplier that goes up in '
              'half steps to five, which is how a good run gets its score: a chain of four merges '
              'pays two and a half times what the same four merges pay apart. One shuffle is free '
              'per run, and it is worth saving for the moment the board is one pair away from dead '
              'rather than spending it early.'),
        hud=[('Score', 'score'), ('Best coin', 'time'), ('Best', 'best')],
        hint=('Tap a coin, then tap a neighbour of the same rank. Merging again within two seconds builds the multiplier.'),
        howto=[
            '<b>The board:</b> six by six. Two neighbours of the same rank merge into the next rank up, and the merged coin stays in the square you tapped second.',
            '<b>The ranks:</b> copper, silver, gold, crown, ruby, emerald, sapphire, star, moon, sun, comet, doubloon. Twelve in all.',
            '<b>The multiplier:</b> merge again within two seconds and it climbs by half a step, up to \u00d75. The bar under the score shows how long you have.',
            '<b>New coins:</b> every fourth merge drops a copper into a random empty square. The board fills as you climb, so space is the resource.',
            '<b>The end:</b> the run is over when the board is full and no two neighbours match. One shuffle is free per run; use it to avoid exactly that.',
            '<b>Scoring:</b> a merge pays ten times the square of the new rank, multiplied by the chain. The doubloon pays a jackpot of five thousand.',
            '<b>Computer:</b> arrows move, <b>Space</b> picks up or drops, <b>S</b> shuffles.',
        ],
        tips=[
            'Keep low ranks together. Two coppers on opposite corners are two dead squares; two coppers side by side are a silver waiting to happen.',
            'Do not merge a pair just because you can. If the board has space, leave the pair and merge it when it continues a chain.',
            'Chain deliberately: set up two pairs next to each other, then merge them one after the other inside the two-second window.',
            'The multiplier is worth more than the rank. Four chained merges at \u00d72.5 beat six scattered ones at \u00d71.',
            'Clear a corner and keep it clear. A single empty square is enough to absorb the next copper and keep the board alive.',
            'Save the shuffle for a board with one empty square and no pairs, not for a board that is merely awkward.',
        ],
        faq=[
            ('Is Doubloon free?', 'Yes \u2014 free, no account, no install, and it runs in the browser.'),
            ('How many coins are there?', 'Twelve ranks, from copper to the doubloon. Two doubloons merge for a jackpot instead of a thirteenth rank.'),
            ('What happens when the board fills?', 'If no two neighbours match, the run ends and the score goes to the overlay. One free shuffle per run is there to prevent it.'),
            ('Is there a timer?', 'No. The only pressure is the board filling and the two-second chain window.'),
            ('Does it work on a phone?', 'Yes. Tap a coin then a neighbour; each square is bigger than a fingertip.'),
            ('Is the best score saved?', 'Yes, on this device. A finished run can be posted from the overlay.'),
        ],
        links=[('/play/prismfall/', 'Prismfall'), ('/play/trivault/', 'Trivault'),
               ('/play/inklands/', 'Inklands'), ('/play/vellum/', 'Vellum'),
               ('/play/hexapipes/', 'Pipeworks 3D'), ('/play/memory-grid/', 'Memory Grid 3D')],
    ),

    # ------------------------------------------------------------------ RIFTJUMP
    page(
        slug='riftjump', title='Riftjump',
        stage='    <canvas id="c" aria-label="Riftjump runner course"></canvas>',
        genre=['Runner', 'Reflex', 'Arcade'],
        accent='#ffb35e', accent2='#7ef0ff',
        kicker='One button \u00b7 endless \u00b7 no brakes',
        meta_title='Riftjump \u2014 a free one-button runner in the browser | MD Nexa',
        desc=('Riftjump is a free one-button runner that runs in the browser: hold to jump higher, tap '
              'again in the air for a second jump, and clear broken islands, spikes and drones while '
              'the speed climbs forever. Orbs pay a bonus for the line you took. Touch or keyboard, '
              'no install, no account.'),
        og_title='Riftjump \u2014 one button, one road, no brakes',
        og_desc='A free one-button runner: hold for a higher jump, double-jump the gaps, and keep going while the speed climbs.',
        h1='Riftjump',
        tagline='One button. The ground is broken into islands and the speed never stops climbing. Hold for height, tap again in the air for a second jump.',
        meta=['1 player', 'Touch &amp; keyboard', 'Runner \u00b7 endless'],
        hero=('Riftjump is a one-button runner with exactly one verb and a lot of grammar. Tap to '
              'jump; hold and the jump goes higher, because gravity is halved for the first fifth of '
              'a second you keep your finger down. Tap once more in the air and you get a second '
              'jump, which is the difference between clearing a gap and falling into it. The ground '
              'is not a line but a chain of islands with gaps between them, and each island sits a '
              'little higher or lower than the last, so the jump is never quite the same twice. '
              'Spikes sit at the far end of some islands, drones drift over the gaps at head height, '
              'and the orbs hang in an arc over the gap \u2014 following the arc is the safe line and '
              'the expensive one at the same time, because the arc is where the drone is. Speed '
              'climbs by seven and a half pixels a second, every second, so a run that lasts two '
              'minutes is moving more than twice as fast as the one that started it. There are no '
              'lives and no checkpoints: one spike, one drone, one gap you misjudged and the run is '
              'over at whatever distance you reached.'),
        hud=[('Score', 'score'), ('Distance', 'time'), ('Best', 'best')],
        hint=('Tap or press Space to jump. Keep holding for a higher jump, and tap once more in the air.'),
        howto=[
            '<b>Jumping:</b> tap anywhere, or press Space. Holding the button halves gravity for the first fifth of a second, so a held jump clears roughly a third more distance.',
            '<b>The second jump:</b> one tap in the air gives you a second jump. It is a little weaker than the first, and it is the only way to save a short take-off.',
            '<b>The islands:</b> the ground is broken into islands with gaps. Every island sits higher or lower than the last, so read the next one before you leave this one.',
            '<b>Spikes:</b> dark triangles at the far end of some islands. Jump early, not late \u2014 landing on the last metre is where they get you.',
            '<b>Drones:</b> they bob over the gaps at head height. A high jump goes over them; a straight line goes into them.',
            '<b>Orbs:</b> 25 points each. The arc over a gap is usually the safe line, and usually where the drone is.',
            '<b>Scoring:</b> distance plus orbs. Speed climbs forever, so the score per second climbs with it.',
        ],
        tips=[
            'Do not hold every jump. A tap is enough for a short gap; holding wastes the arc you need for the next island.',
            'Watch the island after the next one. Because heights change, the jump that works now may be too short in two seconds.',
            'Jump before the edge, not at it. The second jump exists to fix a late take-off, not to make a habit of it.',
            'The drone sits at head height over the middle of the gap. If you are going to clear a gap anyway, hold for the extra height.',
            'Take the orb arc only when there is no drone. 25 points is not worth a run that was going to be four hundred.',
            'Speed climbs for ever, so the run ends when your reading of the next island gets slower than the island arrives. Look further ahead, not harder at your feet.',
        ],
        faq=[
            ('Is Riftjump free?', 'Yes \u2014 free, no account, no install, and it runs in the browser.'),
            ('How do I jump higher?', 'Hold the button or the Space bar. Gravity is halved for the first fifth of a second of the hold, so a held jump peaks higher and travels further.'),
            ('Is there a double jump?', 'Yes, one per airtime. Tap again after the first jump.'),
            ('Does it get faster?', 'Yes, by 7.5 pixels per second every second, with no cap.'),
            ('Does it work on a phone?', 'Yes. Tap anywhere to jump and keep your thumb down to hold.'),
            ('Is the best distance saved?', 'The best score is saved on this device, and a finished run can be posted from the overlay.'),
        ],
        links=[('/play/inklands/', 'Inklands'), ('/play/rampart/', 'Rampart'),
               ('/play/beatline/', 'Beatline'), ('/play/night-circuit/', 'Night Circuit'),
               ('/play/prismfall/', 'Prismfall'), ('/play/kiosk/', 'Kiosk')],
    ),

    # --------------------------------------------------------------------- KIOSK
    page(
        slug='kiosk', title='Kiosk',
        stage='    <canvas id="c" aria-label="Kiosk shop counter"></canvas>',
        genre=['Tycoon', 'Management', 'Arcade'],
        accent='#ff9ad0', accent2='#8ef0c0',
        kicker='Tycoon \u00b7 one shop \u00b7 one long day',
        meta_title='Kiosk \u2014 a free shop tycoon game in the browser | MD Nexa',
        desc=('Kiosk is a free shop tycoon game that runs in the browser: customers queue at your '
              'counter wanting coffee, a sandwich, cake or juice, and you tap what they want before '
              'they lose patience. Serve fast for bigger tips, spend them on a second till, a bigger '
              'menu, a barista and a neon sign. Touch or keyboard, no install, no account.'),
        og_title='Kiosk \u2014 open the shutters, serve the queue',
        og_desc='A free shop tycoon: tap the item each customer wants before they walk out, then spend the tips on tills, menus, a barista and a sign.',
        h1='Kiosk',
        tagline='One counter, one long day, and a queue that does not care how you are doing. Tap what each customer wants before the ring around them empties.',
        meta=['1 player', 'Touch &amp; keyboard', 'Tycoon \u00b7 3-minute days'],
        hero=('Kiosk is a small shop tycoon with no map and no walking: everything happens at one '
              'counter, and the whole game is the three seconds after a customer reaches it. Each '
              'customer wants one of four things \u2014 coffee, a sandwich, cake or juice \u2014 and '
              'shows it in a speech bubble above their head. You serve by tapping that item, and the '
              'tip depends on how much patience they had left when you did: a customer served the '
              'moment they arrive pays nearly twice what one served at the last second pays. Serve '
              'the wrong thing and nothing happens except a lost streak and a lost second, which on a '
              'busy day is the same thing. Every fifth customer served in a row adds to a streak that '
              'pays a bonus on every tip, so the game is really about not breaking the chain. Five '
              'customers who walk out and the shutters come down; three minutes later the day ends '
              'and the till is your score. Between customers you spend: a second till serves two at '
              'once, a bigger menu unlocks juice and then cake, a barista serves the front of the '
              'queue on their own, and a neon sign brings more people in and gives each of them a '
              'little more patience. Those four upgrades are the whole economy, and the order you buy '
              'them in is the run.'),
        hud=[('Till', 'score'), ('Served', 'time'), ('Best', 'best')],
        hint=('Tap the item the front customer wants. The ring around them is their patience \u2014 serve early for a bigger tip.'),
        howto=[
            '<b>The queue:</b> customers arrive on their own and queue from the right. Only the front customer can be served, and the ring around them is their patience.',
            '<b>Serving:</b> tap the item in their speech bubble, or press <b>1</b>\u2013<b>4</b>. The quicker you serve, the bigger the tip \u2014 up to double the price.',
            '<b>The streak:</b> every customer served in a row without a mistake adds to the streak and pays a bonus. A wrong item or a walkout resets it to zero.',
            '<b>Walkouts:</b> five customers lost and the shutters come down. You can see the ring empty in real time, so a walkout is a decision, not an accident.',
            '<b>Upgrades:</b> a second till (and a third), a bigger menu, a barista who serves on their own, and a neon sign that brings more customers with more patience.',
            '<b>The day:</b> three minutes. When the clock runs out the till is your score, and a new day starts from zero.',
            '<b>Computer:</b> <b>1</b>\u2013<b>4</b> serve that item, <b>Space</b> serves whatever the front customer wants, <b>U</b> buys the first upgrade.',
        ],
        tips=[
            'Serve the front customer the instant they ask. The tip is a patience multiplier, and a queue served early never becomes a queue.',
            'Do not buy the second till before the barista. One till and a barista is two servers for 90; two tills are two servers for 40 but neither of them is automatic.',
            'The bigger menu is a trap early: a fourth item means a fourth button to hit and one more way to break the streak.',
            'The sign pays for itself in a day if you can keep the queue moving \u2014 more customers and more patience is twice the value.',
            'Keep the streak above ten and the tips are worth more than any upgrade. Protect it before you spend.',
            'When two customers want the same thing, serve the one with less patience first \u2014 but you can only serve the front, so read the bubble the moment it appears.',
        ],
        faq=[
            ('Is Kiosk free?', 'Yes \u2014 free, no account, no install, and it runs in the browser.'),
            ('How long is a day?', 'Three minutes. The till at the end is the score, and the next day starts empty.'),
            ('What happens if five customers walk out?', 'The shutters come down and the day ends early with whatever is in the till.'),
            ('Do upgrades carry over?', 'No \u2014 every day starts with one till, two items and no barista. The best day is kept on the device.'),
            ('Does it work on a phone?', 'Yes. The four item buttons are at the bottom of the screen, sized for a thumb.'),
            ('Can I pause?', 'The clock stops if you close the page, but the day is lost. There is no pause button.'),
        ],
        links=[('/play/foundry/', 'Foundry'), ('/play/trivault/', 'Trivault'),
               ('/play/rampart/', 'Rampart'), ('/play/doubloon/', 'Doubloon'),
               ('/play/vellum/', 'Vellum'), ('/play/gloam/', 'Gloam')],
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
