#!/usr/bin/env python3
"""Fifth batch: Night Circuit, our own pseudo-3D racer.

Same shape as the earlier batches — one dict, rendered by build.py into
play/<slug>/ and play/<slug>/play/.
"""

EN = dict(
    lang='en', rtl=False,
    rate_label='Rate this game',
    scores_label='Top scores',
    scores_note='Finish a race on the play screen to post your score to the board.',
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
     'slug': 'night-circuit', 'title': 'Night Circuit',
     'genre': ['Racing', 'Arcade'], 'accent': '#38e8ff', 'accent2': '#ff4d6d',
     'kicker': 'Racing · three laps',
     'own_tag': 'New · made by MD Nexa',
     'meta_title': 'Night Circuit — free 3D-perspective night racer in the browser | MD Nexa',
     'desc': 'Night Circuit is a free arcade racer by MD Nexa: three laps on a glowing night road, hills, hairpins and traffic to thread through. Steer by dragging, hold the throttle, drift the corners for points and post the best lap of the run. Phone and desktop, no install or account.',
     'og_title': 'Night Circuit — three laps, one night road',
     'og_desc': 'Curves, hills, traffic and drift points. Three laps against the clock in a night city.',
     'h1': 'Night Circuit',
     'tagline': 'Three laps of a night road that climbs, drops and turns — thread the traffic and drift the corners for points.',
     'meta': ['1 player', 'Drag or arrows', '3 laps'],
     'hero': 'The road is drawn in perspective, so the hills and hairpins are real: the surface lifts and falls, the curves pull the car toward the outside, and the traffic ahead grows from a dot into a car you have to place the nose of your own car around. Grass on either side kills your speed, so the fast line is the whole game — brake before a blind crest, keep the nose inside the white line and take the drift points when you can afford the slide.',
     'stage_class': '',
     'stage': '    <canvas id="c" aria-label="Night road, traffic and the player car"></canvas>',
     'ov_title': 'Finish', 'ov_note': 'points', 'again': 'Race again',
     'hint': 'Drag left or right to steer · arrow keys on a keyboard · hold ↓ to brake',
     'hud': [('Score', 'score'), ('Lap', 'lives'), ('Best lap', 'best')],
     'howto_label': 'How to play',
     'howto': [
         '<b>Steer:</b> drag anywhere on the screen left or right and the car follows; the arrow keys or A and D do the same on a desktop.',
         '<b>Brake:</b> hold the down arrow (or S) before a crest you cannot see over. The car accelerates by itself, so braking is the only decision that matters at speed.',
         '<b>Traffic:</b> the cars ahead are slower than you and they do not move over. Hitting one costs you most of your speed, so pass on the inside of the curve.',
         '<b>Drift points:</b> sliding through a long curve with the nose wide scores extra while the slide lasts. Grass at the edge stops the slide and your speed with it.',
     ],
     'tips_label': 'Tips that actually help',
     'tips': [
         'Lift off before a hill crest, not after it. You cannot see the corner on the other side and the car will not turn in time.',
         'The outside of a curve is where the traffic is. Take the inside line early and you will rarely touch anyone.',
         'Drifting is worth points but costs speed. Do it on the long sweeper, never on the straight before a crest.',
         'Your best lap is kept on this device. The second and third laps are always faster — a clean first lap is the setup, not the race.',
     ],
     'faq': [
         ('Is Night Circuit free?', 'Yes — free, no account, no install, and it runs in the browser on phone and desktop.'),
         ('How long is a race?', 'Three laps, a couple of minutes depending on how clean you drive. The car accelerates by itself, so the only way to lose time is to brake late or leave the road.'),
         ('What is the best lap?', 'Your fastest single lap, kept on this device. It is the number to chase once you can finish three laps without a crash.'),
     ],
     'footer': 'Night Circuit is our own code: the road is projected by hand on a canvas, with no engine and no third-party assets.',
     'links': [('/play/turbo-drift/', 'Turbo Drift'), ('/play/void-patrol/', 'Void Patrol'),
               ('/play/neon-runner/', 'Neon Runner'), ('/play/hole-city/', 'Hole City'),
               ('/play/neon-bowling/', 'Neon Bowling'), ('/play/slice-rush/', 'Slice Rush')]},
]
