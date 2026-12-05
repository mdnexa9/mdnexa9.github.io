#!/usr/bin/env python3
"""Neon Vortex: a 3D tunnel runner built and hosted on this site.

The game itself is play/neon-vortex/game/ — a Three.js scene (ring frames, a
tube of walls, a glowing ship) written for this site, with the library vendored
next to it so no request ever leaves mdnexa.online. This module only adds the
game to the build and renders its two pages: the game page and the play page.
The play page wraps the game in an iframe for the same reason Pelican Coast
Ride does — the game keeps full control of its canvas and input, while the page
keeps the shared rating, the leaderboard and the site chrome.

Files:
    play/neon-vortex/game/index.html
    play/neon-vortex/game/game.js
    play/neon-vortex/game/vendor/three.module.min.js
"""

from games import EN

CSS = """
.pstage.vx{background:#06040f;border-radius:22px;overflow:hidden}
.vx-frame{position:absolute;inset:0;width:100%;height:100%;border:0;display:block;background:#06040f}
.pstage.vx .ov{display:none!important}
.vx-turn{display:none}
/* A landscape game on a portrait phone: the stage takes the whole screen and
   the frame is turned sideways inside it, so the tunnel gets a full landscape
   viewport instead of a short letterbox, and the pill says which way to hold
   the phone. Rotating the phone drops straight into the normal layout. */
@media (orientation:portrait) and (max-width:860px){
 .pshell{--h:calc(100dvh - 58px);gap:0;padding:0}
 .pstage.vx{width:100vw;height:var(--h);aspect-ratio:auto;max-height:none;max-width:none;border-radius:0;box-shadow:none}
 .vx-frame{inset:auto;top:0;left:0;width:var(--h);height:100vw;transform:translateX(100vw) rotate(90deg);transform-origin:top left}
 .vx-turn{display:block;position:absolute;left:50%;bottom:10px;transform:translateX(-50%);z-index:5;pointer-events:none;
  background:rgba(6,5,17,.78);color:#fff;font-size:12px;line-height:1;padding:8px 14px;border-radius:999px;
  border:1px solid rgba(255,255,255,.28);white-space:nowrap}
 .phint{display:none}
}
/* Landscape phone: the page keeps only its top bar, so the stage gets back the
   height the empty HUD and the hint used to reserve. */
@media (orientation:landscape) and (max-height:560px){
 .pshell{--chrome:66px;--sw:min(calc(100vw - 12px),calc((100dvh - var(--chrome)) * 1.7778))}
}
"""

GAME = {
    **EN,
    'slug': 'neon-vortex', 'title': 'Neon Vortex',
    'genre': ['Action', 'Arcade'], 'accent': '#5ef2ff', 'accent2': '#ff2d95',
    'ratio': '16/9',
    'kicker': 'Arcade · 3D tunnel run',
    'own_tag': 'Made by MD Nexa · 3D',
    'meta_title': 'Neon Vortex — free 3D tunnel runner in the browser | MD Nexa',
    'desc': ('Neon Vortex is a free 3D tunnel runner made by MD Nexa: your ship rides the inside of a neon tube '
             'that keeps throwing walls at it, and you spin around the wall to slip through the gaps while the '
             'speed climbs. One thumb on the phone, arrow keys on a laptop, a shared leaderboard and a shared '
             'rating. No install, no account, nothing loaded from another site.'),
    'og_title': 'Neon Vortex — spin, slip through, do not stop',
    'og_desc': 'A 3D tunnel runner: drag to spin around the inside of a neon tube and thread the gaps as the speed climbs.',
    'h1': 'Neon Vortex',
    'tagline': 'A ship with no brakes, a tube of light, and walls that keep getting closer together.',
    'meta': ['1 player', 'Touch &amp; keyboard', '3D · endless'],
    'hero': ('The whole tunnel is drawn live: forty-six rings of light rush past, twelve rails run to the horizon '
             'and the walls are cut from the same tube you are riding, so a gap is always a real hole you can see '
             'before you commit to it. The ship rides the wall, not the floor — drag left or right to spin around '
             'the inside of the pipe, or tap a side of the screen to hop one lane and be precise about it. Every '
             'orb you catch lengthens your combo and pushes you further down the tunnel; every wall you clip costs '
             'a shield and half your speed for a moment, and three are all you get. The speed climbs on its own '
             'from the first second, the gaps narrow as the distance grows, and the run ends when you run out of '
             'shields — so the only question is how far the line in front of you goes.'),
    'stage_class': ' vx',
    'stage': ('    <style>' + CSS + '</style>\n'
              '    <iframe class="vx-frame" src="/play/neon-vortex/game/index.html" '
              'title="Neon Vortex" allow="fullscreen; autoplay" loading="eager"></iframe>\n'
              '    <span class="vx-turn" aria-hidden="true">\u21bb Turn your phone sideways for the full view</span>'),
    'ov_title': 'Run over', 'ov_note': 'metres', 'again': 'Fly again',
    'hint': ('Turn your phone sideways for the widest view. In the game: drag to spin around the tube, tap a side '
             'to hop one lane, or use \u2190 \u2192 / A D on a keyboard. Space starts a run.'),
    'hud': [],
    'howto_label': 'How to play',
    'howto': [
        '<b>Spin:</b> drag anywhere on the screen, or press \u2190 \u2192 / A D. The ship follows the wall, so the shortest way round is always the right one.',
        '<b>Hop a lane:</b> a quick tap on the left or right half of the screen moves exactly one sector — the safest way to line up a narrow gap.',
        '<b>Read the gap:</b> a wall covers most of the ring and leaves one to four sectors open. Watch the far end of the tube: the gap is visible long before the wall reaches you.',
        '<b>Orbs:</b> each orb caught adds to the combo (up to \u00d79) and pays more the longer the chain runs. A chain breaks when you hit a wall.',
        '<b>Shields:</b> three hits end the run. A hit also halves your speed for half a second, which is usually what really costs you the distance.',
        '<b>Post your run:</b> on the end screen, type a name and press \u201cPost score\u201d — it goes to the shared MD Nexa board on this page.',
    ],
    'tips_label': 'Tips that actually help',
    'tips': [
        'Look two gates ahead, not at the one in front: the tunnel is straight, so the shape of the next gap is already on screen.',
        'Tap rather than drag when the gap is one lane wide — drag is for crossing a wide face of the wall quickly.',
        'Stay on the side the free sectors keep appearing on; the pattern generator usually leaves gaps near each other.',
        'Do not chase an orb into a wall: the combo is worth far less than a shield.',
        'The first thirty seconds are slow on purpose. Get your line clean there and the rest is muscle memory.',
    ],
    'faq': [
        ('Is Neon Vortex free?', 'Yes — free to play, no account, no install. The game, the library it is drawn with and every asset are served from mdnexa.online, with no redirect and no third-party game site involved.'),
        ('Who made it?', 'It is one of our own games, built for MD Nexa. The 3D library under it is Three.js (MIT), vendored next to the game with its licence text.'),
        ('Does it work on a phone?', 'Yes — drag to spin and tap a side to hop a lane. In portrait the game is turned sideways to give you a full landscape view with a hint to rotate the phone; landscape is the widest.'),
        ('Does it need a fast computer?', 'It is a light 3D scene — one tube, a few hundred simple meshes, no textures — so it runs smoothly on mid-range phones. It still needs a browser with WebGL, which every current phone and laptop has.'),
        ('Where do the scores come from?', 'Each player posts their own run at the end. The board on this page is shared by everyone playing on MD Nexa, not stored on one device.'),
        ('How is the score counted?', 'Metres down the tunnel, plus a bonus for every orb and every link of the combo. Shields do not add points — they only keep the run alive.'),
    ],
    'footer': ('Neon Vortex is built by MD Nexa. It uses Three.js (MIT licence), vendored at '
               'play/neon-vortex/game/vendor/three.module.min.js; the rest of the game is ours.'),
    'scores_label': 'Shared leaderboard',
    'scores_note': 'Every run posted by every player on MD Nexa, best first. Post yours at the end of a run.',
    'links': [('/play/pelican-ride/', 'Pelican Coast Ride'), ('/play/neon-runner/', 'Neon Runner'),
              ('/play/sky-hop/', 'Sky Hop'), ('/play/night-circuit/', 'Night Circuit'),
              ('/play/hole-city/', 'Hole City'), ('/play/turbo-drift/', 'Turbo Drift')],
}


def apply(build):
    """Add the game after the batch files have filled build.GAMES."""
    for game in build.GAMES:
        if game['slug'] == GAME['slug']:
            game.update(GAME)
            return
    build.GAMES.append(dict(GAME))
