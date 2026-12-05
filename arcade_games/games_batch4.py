#!/usr/bin/env python3
"""Fourth batch: Hole City, our own take on the swallow-the-city arcade idea.

Same shape as games.py, games_batch2.py and games_batch3.py — one dict per
game, rendered by build.py into play/<slug>/ and play/<slug>/play/.
"""

EN = dict(
    lang='en', rtl=False,
    rate_label='Rate this game',
    scores_label='Top scores',
    scores_note='Finish a run on the play screen to post your score to the board.',
    faq_label='Questions',
    arcade='Arcade',
    all_games='All games',
    about_label='About the game',
    more_label='More from the studio',
    play_label='Play now',
    game_page='Game page',
    back_label='Back to the game page',
    own_tag='Made by MD Nexa',
)

GAMES = [
    {**EN,
     'slug': 'hole-city', 'title': 'Hole City',
     'genre': ['Arcade', 'Action'], 'accent': '#a06bff', 'accent2': '#38e8ff',
     'kicker': 'Arcade · three minutes',
     'own_tag': 'New · made by MD Nexa',
     'meta_title': 'Hole City — free swallow-the-city arcade game in the browser | MD Nexa',
     'desc': 'Hole City is a free arcade game by MD Nexa: you are a hole in the street with three minutes to swallow a whole city block. Start with people, bins and cars, grow wide enough to take the buildings, and keep the combo alive. Phone and desktop, no install or account.',
     'og_title': 'Hole City — three minutes, one hole, a whole city',
     'og_desc': 'Eat everything smaller than you, grow, and take the buildings down before the clock runs out.',
     'h1': 'Hole City',
     'tagline': 'You are the hole. Swallow the street until the buildings fit, and do it before the clock runs out.',
     'meta': ['1 player', 'Drag or arrows', '3 minutes'],
     'hero': 'Every object in the city has a size, and your hole has one too. People, hydrants, benches, trees and cars go down easily, and each one widens the hole a little; the buildings only fall once your mouth is wider than their roof, so the first minute is about eating everything small and the last minute is about taking whole blocks. Keep swallowing without a gap and the multiplier climbs to five, and the biggest buildings are worth the wait.',
     'stage_class': '',
     'stage': '    <canvas id="c" aria-label="Hole City street and buildings"></canvas>',
     'ov_title': 'Time', 'ov_note': 'points', 'again': 'Swallow again',
     'hint': 'Drag anywhere — the hole follows · arrow keys or WASD on a keyboard · eat everything smaller than you',
     'hud': [('Score', 'score'), ('Time', 'lives'), ('Best', 'best')],
     'howto_label': 'How to play',
     'howto': [
         '<b>Move:</b> drag anywhere on the street — the hole runs toward your finger, so you can steer with one thumb. Arrow keys or WASD work on a desktop.',
         '<b>Eat:</b> anything narrower than the hole falls in when you roll over it. Each swallow widens the hole by a little, so the small stuff is how you grow.',
         '<b>Big buildings:</b> a building only opens up when the hole is wider than its roof. Leave it, eat the street, and come back for the block.',
         '<b>Combo:</b> swallow again before the streak timer runs out and the multiplier climbs, up to five times the points.',
     ],
     'tips_label': 'Tips that actually help',
     'tips': [
         'Do not chase one big building for the whole run. Sweep the small props around it — they are what makes the hole wide enough to take it.',
         'Keep moving in circles, not straight lines: a loop through a busy block keeps the combo alive while you clear it.',
         'Cars are the best value per mouthful early on. Roads are full of them and they are easy to catch in a sweep.',
         'In the last thirty seconds, go for the biggest roof you can fit. One big building is worth a whole street of bins.',
     ],
     'faq': [
         ('Is Hole City free?', 'Yes — free, no account, no install, and it runs in the browser on phone and desktop.'),
         ('How long is a run?', 'Three minutes. The clock is in the header, and the run ends with your score on the board and your best kept on this device.'),
         ('Why can I not eat that building?', 'The hole has to be wider than the roof. Eat the small things around it first and come back — the rim flashes when the hole grows enough to take a new size.'),
     ],
     'footer': 'Hole City is our own code, drawn on a canvas and scored on this site. No third-party assets.',
     'links': [('/play/neon-runner/', 'Neon Runner'), ('/play/turbo-drift/', 'Turbo Drift'),
               ('/play/slice-rush/', 'Slice Rush'), ('/play/void-patrol/', 'Void Patrol'),
               ('/play/neon-bowling/', 'Neon Bowling'), ('/play/gravity-well/', 'Gravity Well')]},
]
