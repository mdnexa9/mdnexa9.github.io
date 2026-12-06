#!/usr/bin/env python3
"""Sky Isles: an open-source 3D sky-exploration game, hosted on this site.

This game is not ours. Sky Isles by Stanislav Sorokin (Bles Software), MIT, is
a complete browser game: nine floating islands, rope bridges and jump pads, an
ancient glowing tree, hidden temples, a koi waterfall, and a five-chime puzzle
that opens a portal to a star isle. The built game is copied into
play/sky-isles/game/ and runs there in an iframe, so every byte — including
Three.js — is served from mdnexa.online.

Nothing in the game was rewritten. The only changes to the build are packaging
ones: asset paths are relative so the game can live under /play/sky-isles/, the
shipped source map is dropped, and the page it sits in is ours.

Files (all local, no CDN, no external request):
    play/sky-isles/game/index.html
    play/sky-isles/game/assets/index-*.js
    play/sky-isles/game/LICENSE                  (MIT text from the project)
    play/sky-isles/game/LICENSE-skyisles.txt     (the same text again, named)
    play/sky-isles/game/CREDITS.txt              (what was changed, and why)
"""

from games import EN

CSS = """
.pstage.sk{background:#e9d8f2;border-radius:22px;overflow:hidden}
.sk-frame{position:absolute;inset:0;width:100%;height:100%;border:0;display:block;background:#e9d8f2}
.pstage.sk .ov{display:none!important}
/* A world you walk around in reads fine held upright, so on a portrait phone
   the stage takes the whole screen instead of shrinking into a letterbox. */
@media (orientation:portrait) and (max-width:860px){
 .pshell{--h:calc(100dvh - 58px);gap:0;padding:0}
 .pstage.sk{width:100vw;height:var(--h);aspect-ratio:auto;max-height:none;max-width:none;border-radius:0;box-shadow:none}
 .sk-frame{inset:0;width:100%;height:100%}
 .phint{display:none}
}
@media (orientation:landscape) and (max-height:560px){
 .pshell{--chrome:66px;--sw:min(calc(100vw - 12px),calc((100dvh - var(--chrome)) * 1.7778))}
}
"""

GAME = {
    **EN,
    'slug': 'sky-isles', 'title': 'Sky Isles',
    'genre': ['Adventure', 'Exploration'], 'accent': '#cdb4f0', 'accent2': '#a8e6cf',
    'ratio': '16/9',
    'kicker': 'Adventure \u00b7 3D sky world',
    'own_tag': 'Open source \u00b7 MIT \u00b7 hosted here',
    'meta_title': 'Sky Isles \u2014 a free 3D floating-islands game in the browser | MD Nexa',
    'desc': ('Sky Isles is a free 3D exploration game that runs in the browser: nine pastel islands '
             'floating above a cloud sea, rope bridges and jump pads between them, an ancient tree, a '
             'koi waterfall, five wind chimes to ring in the mural\u2019s order and a portal to a star isle. '
             'Open source under the MIT licence, hosted here with a shared leaderboard and a shared '
             'rating. No install, no account, nothing loaded from another site.'),
    'og_title': 'Sky Isles \u2014 nine islands above the clouds',
    'og_desc': 'Walk, double-jump and glide across a dreamlike sky world, ring the five chimes and open the portal.',
    'h1': 'Sky Isles',
    'tagline': 'Nine islands above a cloud sea, and five chimes standing between you and the star isle.',
    'meta': ['1 player', 'Touch &amp; keyboard', '3D \u00b7 exploration'],
    'hero': ('Sky Isles is a small dream of a world: nine grass-topped islands drifting at different '
             'heights over an endless animated cloud sea, joined by rope bridges and springy jump pads. '
             'You move as a tiny caped explorer who can double-jump and, by holding jump in mid-air, '
             'spread the cape and glide across the gaps. Every island has something on it \u2014 a glowing '
             'ancient tree, a hidden temple, a koi waterfall, signposts, mushrooms, lanterns \u2014 and the '
             'home island holds the puzzle the game is built around: five wind chimes, each with its own '
             'colour and note, and a mural that shows the order to ring them in. Get the song right and '
             'a portal opens on the home isle; step through and you land on a star isle high above, with '
             'a glowing crystal and a sky full of stars. Get it wrong and the chimes fall silent and you '
             'start the sequence again. It is open source under the MIT licence; we built it from its '
             'source and host it here, so the world, the interface and the sound all load from '
             'mdnexa.online.'),
    'stage_class': ' sk',
    'stage': ('    <style>' + CSS + '</style>\n'
              '    <iframe class="sk-frame" src="/play/sky-isles/game/index.html" '
              'title="Sky Isles" allow="fullscreen; autoplay" loading="eager"></iframe>'),
    'ov_title': 'Sky points', 'ov_note': 'points', 'again': 'Explore again',
    'hint': ('Walk with W A S D or the arrow keys, drag to look around, Space to jump and hold it in the '
             'air to glide. On a phone use the joystick at the bottom left and the JUMP button. Press E '
             'next to a chime to ring it, or tap the chime itself. Hit \u201cPost progress\u201d in the top '
             'bar to put your sky points on the shared board.'),
    # the game draws its own chime dots inside the frame, so the page only adds
    # the one number the game does not show: the points the board will get
    'hud': [('Sky points', 'score')],
    'howto_label': 'How to play',
    'howto': [
        '<b>Move:</b> W A S D or the arrow keys on a keyboard; drag the joystick at the bottom left on a phone. Movement follows the camera, so steer where you are looking.',
        '<b>Jump and glide:</b> Space jumps, a second Space in the air double-jumps, and holding jump while falling spreads the cape into a glide that carries you over a gap.',
        '<b>Look around:</b> drag anywhere on the world to orbit the camera, and scroll to zoom in or out. On a phone, drag on the part of the screen that is not the joystick.',
        '<b>Ring the chimes:</b> walk up to a chime and press E, or tap the chime itself on a phone. Read the mural on the home isle first \u2014 it shows the order.',
        '<b>Open the portal:</b> ring all five chimes in the mural\u2019s order and a portal appears on the home isle. Step into it to reach the star isle; the green portal there brings you back.',
        '<b>Post your progress:</b> the play page reads your chimes, the portal and the star isle and turns them into sky points \u2014 press \u201cPost progress\u201d to put them on the shared board.',
    ],
    'tips_label': 'Tips that actually help',
    'tips': [
        'Read the mural before touching a chime. One wrong note resets the whole sequence, and the reset is silent apart from a low tone.',
        'Jump pads throw you high enough to glide a long way \u2014 jump off the pad and hold jump at the top of the arc.',
        'Falling off an island is not fatal: you reappear at the last solid ground you stood on, so use the edges to scout the next island.',
        'The camera follows behind you, so turn it before you jump, not in the air.',
        'On a phone the joystick is camera-relative: push up to walk away from the camera, and drag the rest of the screen to turn.',
    ],
    'faq': [
        ('Is Sky Isles free?', 'Yes \u2014 free to play, no account and no install. The game, its library and its assets are served from mdnexa.online; nothing is loaded from another site.'),
        ('Who made it?', 'Sky Isles is an open-source project by Stanislav Sorokin (Bles Software), released under the MIT licence. We built it from its source, host it here, and keep the author\u2019s copyright and licence text in the game folder; the code is theirs.'),
        ('Is it really allowed to host it?', 'Yes. The MIT licence lets anyone use, change and redistribute the code, including commercially, as long as the copyright notice and licence text travel with it. Both are in play/sky-isles/game/. The game ships no third-party models, textures, fonts or music \u2014 every object and sound is generated in code \u2014 so there is no separately licensed asset to clear.'),
        ('Does it work on a phone?', 'Yes. It has a virtual joystick with a deadzone, a JUMP button that also glides, tap-to-ring chimes and a camera tuned a little higher for portrait screens. On a phone held upright the game takes the whole screen.'),
        ('Where do the board numbers come from?', 'From the game\u2019s own state: 100 points for each of the five chimes rung, 200 for opening the portal and 300 for reaching the star isle, so 1000 is a finished run. The play page reads that state and only sends it when you press \u201cPost progress\u201d.'),
        ('Does it need a fast computer?', 'It is a small world \u2014 low-poly geometry and procedural textures, no downloaded art \u2014 and it lowers its pixel ratio on touch devices, so it runs on mid-range phones. It needs WebGL, which every current browser has.'),
    ],
    'footer': ('Sky Isles is an open-source game by Stanislav Sorokin (Bles Software), MIT licensed, built from source and hosted here. '
               'Its licence text and a note on the changes we made are in play/sky-isles/game/.'),
    'scores_label': 'Shared leaderboard',
    'scores_note': 'Sky points, posted by players on MD Nexa. Post yours with the \u201cPost progress\u201d button on the play page.',
    'links': [('/play/tiny-world/', 'TinyWorld'), ('/play/neon-vortex/', 'Neon Vortex'),
              ('/play/pelican-ride/', 'Pelican Coast Ride'), ('/play/pipeworks/', 'Pipeworks 3D'),
              ('/play/neon-runner/', 'Neon Runner'), ('/play/sky-hop/', 'Sky Hop')],
}


def apply(build):
    """Add the game after the batch files have filled build.GAMES."""
    for game in build.GAMES:
        if game['slug'] == GAME['slug']:
            game.update(GAME)
            return
    build.GAMES.append(dict(GAME))
