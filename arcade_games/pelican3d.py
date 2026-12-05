#!/usr/bin/env python3
"""Pelican Coast Ride: a complete open-source 3D game, hosted on this site.

Unlike the other entries in games.py this game is not ours. It is Pelican Ride
by liyue-aigc (MIT), a full Three.js game — a pelican on a bicycle down an
endless coastal road, with coins, jumps, boosts, magnets, five cameras and 19
achievements. Its build is copied into play/pelican-ride/game/ and runs there
in an iframe, so every byte is served from mdnexa.online.

Files (all local, no CDN, no external request):
    play/pelican-ride/game/index.html
    play/pelican-ride/game/src/*.js
    play/pelican-ride/game/vendor/three.module.min.js
    play/pelican-ride/game/LICENSE, CREDITS.txt  (MIT text and attribution)

Only the user interface was translated to English; the game code and art are
the author's. A posted run also goes to the shared MD Nexa leaderboard, via
the bridge in game.js that calls this page's arcade client.
"""

from games import EN

CSS = """
.pstage.pel{background:#a9dcf0;border-radius:22px;overflow:hidden}
.pel-frame{position:absolute;inset:0;width:100%;height:100%;border:0;display:block;background:#a9dcf0}
.pstage.pel .ov{display:none!important}
.pel-turn{display:none}
/* A landscape game on a portrait phone: the stage takes the whole screen and
   the frame is turned sideways inside it, so the game gets a full landscape
   viewport instead of a 200px letterbox, and the pill says which way to hold
   the phone. Rotating the phone drops straight into the normal layout. */
@media (orientation:portrait) and (max-width:860px){
 .pshell{--h:calc(100dvh - 58px);gap:0;padding:0}
 .pstage.pel{width:100vw;height:var(--h);aspect-ratio:auto;max-height:none;max-width:none;border-radius:0;box-shadow:none}
 .pel-frame{inset:auto;top:0;left:0;width:var(--h);height:100vw;transform:translateX(100vw) rotate(90deg);transform-origin:top left}
 .pel-turn{display:block;position:absolute;left:50%;bottom:10px;transform:translateX(-50%);z-index:5;pointer-events:none;
  background:rgba(6,5,17,.74);color:#fff;font-size:12px;line-height:1;padding:8px 14px;border-radius:999px;
  border:1px solid rgba(255,255,255,.28);white-space:nowrap}
 .phint{display:none}
}
/* Landscape phone: the page keeps only its top bar, so the stage gets the
   height back that the empty HUD and the hint used to reserve. */
@media (orientation:landscape) and (max-height:560px){
 .pshell{--chrome:66px;--sw:min(calc(100vw - 12px),calc((100dvh - var(--chrome)) * 1.7778))}
}
"""

GAME = {
    **EN,
    'slug': 'pelican-ride', 'title': 'Pelican Coast Ride',
    'genre': ['Racing', 'Action'], 'accent': '#0e8fd6', 'accent2': '#ffb703',
    'ratio': '16/9',
    'kicker': 'Racing · 3D endless coast',
    'own_tag': 'Open source · hosted here',
    'meta_title': 'Pelican Coast Ride — free 3D coastal cycling game | MD Nexa',
    'desc': ('Pelican Coast Ride is a free 3D endless cycling game in the browser: a pelican on a bicycle '
             'down an endless coastal road, grabbing coins, jumping obstacles, smashing through cones on a '
             'boost and unlocking 19 achievements across five camera angles. It runs here on MD Nexa — on '
             'phone, tablet and laptop, no install, no account, no redirect to another site.'),
    'og_title': 'Pelican Coast Ride — one pelican, one bike, no end to the road',
    'og_desc': 'A 3D coastal ride with coins, jumps, boosts, magnets and 19 achievements. Free, in the browser.',
    'h1': 'Pelican Coast Ride',
    'tagline': 'A pelican on a bicycle, an endless coastal road, and a boost bar that turns every cone into points.',
    'meta': ['1 player', 'Touch, mouse &amp; keyboard', '3D coast'],
    'hero': ('This is a complete 3D game, not a sketch: the pelican pedals with two-bone leg IK, the wings fold '
             'onto the handlebars and spread when it jumps, and the road is built from procedurally textured '
             'asphalt, wet sand, guardrails, palms, street lamps and a shader-driven sea with real sun glints. '
             'Coins snap to you in strings, so a good line means a rising multiplier; hold boost and you stop '
             'avoiding cones and start smashing them for double points. Three hearts, a magnet pickup, health '
             'bottles and a combo counter keep a run moving, and a new stretch of coast is generated as you '
             'ride, so the road never repeats. Five camera angles — follow, first person, side tracking, '
             'overhead and free — plus drag-to-look and wheel zoom let you watch it from anywhere. Everything '
             'is drawn live in the browser: no video, no downloaded assets, no server.'),
    'stage_class': ' pel',
    'stage': ('    <style>' + CSS + '</style>\n'
              '    <iframe class="pel-frame" src="/play/pelican-ride/game/index.html" '
              'title="Pelican Coast Ride" allow="fullscreen; autoplay" loading="eager"></iframe>\n'
              '    <span class="pel-turn" aria-hidden="true">↻ Turn your phone sideways for the full view</span>'),
    'ov_title': 'Ride over', 'ov_note': 'points', 'again': 'Ride again',
    'hint': ('Turn your phone sideways for the widest view. The game has its own score, hearts, sound and camera '
             'buttons; on a keyboard use ← → to steer, Shift to boost, Space to jump and C for the camera.'),
    'hud': [],
    'howto_label': 'How to play',
    'howto': [
        '<b>Steer:</b> arrow keys or A/D on a keyboard, or the ◀ ▶ buttons on a phone. Leaning into a gap is faster than swerving late.',
        '<b>Boost:</b> hold Shift (or the boost button) to drain the energy bar. Boosting doubles your points and lets you smash straight through cones and crates.',
        '<b>Jump:</b> Space, or the jump button, spreads the wings and clears rocks and logs. Land on the road, not on the debris.',
        '<b>Collect:</b> coins are magnetic and refill boost energy; a magnet widens the pickup radius; a health bottle restores one of your three hearts.',
        '<b>Post your run:</b> at the end of a ride, type a name and press “Post to leaderboard” — the score goes to the shared MD Nexa board on this page.',
    ],
    'tips_label': 'Tips that actually help',
    'tips': [
        'Ride the coin line instead of the empty lane: coins pay for the boost you are about to spend.',
        'Boost is a weapon, not a sprint — save it for a stretch of cones and it pays double.',
        'Jump early over rocks; landing on one costs a heart and kills your speed.',
        'The overhead camera is the easiest way to read a long line of coins on a phone.',
        'Magnets are worth more than coins on a crowded road: they drag a whole string into you at once.',
    ],
    'faq': [
        ('Is Pelican Coast Ride free?', 'Yes — free to play, no account, no install, and no redirect: the whole game is served from mdnexa.online.'),
        ('Who made it?', 'Pelican Ride is an open-source game by liyue-aigc, released under the MIT licence. We host it here, translated its interface to English and connected its leaderboard to ours; the code, art and sound are the author’s.'),
        ('Does it work on a phone?', 'Yes. Touch steering, jump and boost buttons appear automatically on phones and tablets; in portrait the stage turns the game sideways and fills the screen.'),
        ('Does it need a fast computer?', 'It is a real 3D scene, so a recent phone or laptop is best. If the scene is heavy, the free camera and the overhead view are the lightest angles.'),
        ('Where do the scores come from?', 'Each player posts their own run at the end of a ride. The board on this page is shared by everyone playing on MD Nexa, not stored on one device.'),
    ],
    'footer': ('Pelican Coast Ride is Pelican Ride by liyue-aigc, MIT licensed, hosted here with the author’s '
               'licence text in play/pelican-ride/game/LICENSE. Interface translated by MD Nexa; the game code, '
               'art and audio are unchanged.'),
    'scores_label': 'Shared leaderboard',
    'scores_note': 'Every run posted by every player on MD Nexa, best first. Post yours at the end of a ride.',
    'links': [('/play/night-circuit/', 'Night Circuit'), ('/play/turbo-drift/', 'Turbo Drift'),
              ('/play/hole-city/', 'Hole City'), ('/play/neon-runner/', 'Neon Runner'),
              ('/play/sky-hop/', 'Sky Hop'), ('/play/hexapipes/', 'Pipeworks 3D')],
}


def apply(build):
    """Add the game after the batch files have filled build.GAMES."""
    for game in build.GAMES:
        if game['slug'] == GAME['slug']:
            game.update(GAME)
            return
    build.GAMES.append(dict(GAME))
