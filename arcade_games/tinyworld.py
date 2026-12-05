#!/usr/bin/env python3
"""TinyWorld: an open-source 3D exploration game, hosted on this site.

This game is not ours. TinyWorld by the TinyWorld contributors (MIT) is a
complete browser game: three procedurally generated islands, landmarks you can
walk up to and use, keepsakes to collect, a photo mode and touch controls. The
built game is copied into play/tiny-world/game/ and runs there in an iframe, so
every byte — including Three.js and React — is served from mdnexa.online.

Nothing in the game was rewritten. The only changes to the build are packaging
ones: asset paths are relative so the game can live under /play/tiny-world/, and
the page it sits in is ours.

Files (all local, no CDN, no external request):
    play/tiny-world/game/index.html
    play/tiny-world/game/assets/*.js, *.css
    play/tiny-world/game/LICENSE-tinyworld.txt   (MIT text, author's copyright)
    play/tiny-world/game/CREDITS.txt              (what was changed, and why)
"""

from games import EN

CSS = """
.pstage.tw{background:#10241c;border-radius:22px;overflow:hidden}
.tw-frame{position:absolute;inset:0;width:100%;height:100%;border:0;display:block;background:#10241c}
.pstage.tw .ov{display:none!important}
/* A world you walk around in reads fine held upright, so on a portrait phone
   the stage takes the whole screen instead of shrinking into a letterbox. */
@media (orientation:portrait) and (max-width:860px){
 .pshell{--h:calc(100dvh - 58px);gap:0;padding:0}
 .pstage.tw{width:100vw;height:var(--h);aspect-ratio:auto;max-height:none;max-width:none;border-radius:0;box-shadow:none}
 .tw-frame{inset:0;width:100%;height:100%}
 .phint{display:none}
}
@media (orientation:landscape) and (max-height:560px){
 .pshell{--chrome:66px;--sw:min(calc(100vw - 12px),calc((100dvh - var(--chrome)) * 1.7778))}
}
"""

GAME = {
    **EN,
    'slug': 'tiny-world', 'title': 'TinyWorld',
    'genre': ['Adventure', 'Exploration'], 'accent': '#7ed957', 'accent2': '#5ec8f2',
    'ratio': '16/9',
    'kicker': 'Adventure \u00b7 3D island world',
    'own_tag': 'Open source \u00b7 MIT \u00b7 hosted here',
    'meta_title': 'TinyWorld \u2014 a free 3D island exploration game in the browser | MD Nexa',
    'desc': ('TinyWorld is a free 3D exploration game that runs in the browser: walk three small islands, '
             'find the landmarks, light the lantern, stoke the fire, read the signposts and collect the '
             'keepsakes. Open source under the MIT licence, hosted here with a shared leaderboard and a '
             'shared rating. No install, no account, nothing loaded from another site.'),
    'og_title': 'TinyWorld \u2014 a little world, waiting to be explored',
    'og_desc': 'Walk three tiny islands in 3D, use what you find on them, and post how many landmarks you discovered.',
    'h1': 'TinyWorld',
    'tagline': 'Three small islands, thirty-five things to find, and no timer telling you to hurry.',
    'meta': ['1 player', 'Touch &amp; keyboard', '3D \u00b7 exploration'],
    'hero': ('TinyWorld is a miniature open world: Greenhaven, Cairnmoor and Hearthfall, each one an island '
             'you can walk around in real time. Every landmark does something when you reach it \u2014 the '
             'watchtower lantern lights, the campfire takes another log, the signpost turns to show the path '
             'you came by, the tide bell rings out over the water. Twenty-six landmarks and nine keepsakes '
             'are spread across the three islands, and a golden beacon plus a compass always point at the '
             'next step rather than making you hunt blindly. There is a journal that lists every place as '
             'plain text, a photo mode that saves a picture of wherever you are standing, and a joystick in '
             'the corner so the whole thing works on a phone. The game is open source under the MIT licence; '
             'we built it here from its source, so the island, the interface and the sound all load from '
             'mdnexa.online.'),
    'stage_class': ' tw',
    'stage': ('    <style>' + CSS + '</style>\n'
              '    <iframe class="tw-frame" src="/play/tiny-world/game/index.html" '
              'title="TinyWorld" allow="fullscreen; autoplay" loading="eager"></iframe>'),
    'ov_title': 'Finds', 'ov_note': 'landmarks', 'again': 'Explore again',
    'hint': ('Walk with W A S D or the arrow keys, drag to look around, and press E next to something to use it. '
             'On a phone, drag the joystick at the bottom left. Hit \u201cPost finds\u201d in the top bar to put '
             'your discovery count on the shared board.'),
    'hud': [],
    'howto_label': 'How to play',
    'howto': [
        '<b>Walk:</b> W A S D or the arrow keys on a keyboard; hold Shift to sprint. On a phone, drag the joystick at the bottom left.',
        '<b>Look:</b> drag anywhere on the world, or scroll to zoom. The compass at the top right always points at your current objective.',
        '<b>Use things:</b> press E when you are standing next to a landmark, or click it. Each one has a real action: the lantern lights, the fire burns brighter, the bell rings.',
        '<b>Find everything:</b> the discovery counter in the top bar counts the landmarks on the current island. Keepsakes are the smaller things hidden along the way.',
        '<b>Read instead of looking:</b> open the journal to see every landmark as a list and select one without steering through the 3D view \u2014 the calm way to explore.',
        '<b>Post your finds:</b> the play page has a \u201cPost finds\u201d button that puts your landmark count on the shared board on this page.',
    ],
    'tips_label': 'Tips that actually help',
    'tips': [
        'Follow the golden beacon rather than wandering: it marks the current objective, and the compass keeps pointing at it.',
        'Sprint on the flat paths and walk near water, where the ground slopes and the camera swings.',
        'Spin the camera all the way around a landmark \u2014 a few interactions only show themselves from one side.',
        'Photo mode is the fastest way to see whether you have missed a corner of the island: it pulls the camera back.',
        'Progress is saved in this browser, so you can close the tab and carry on from the same spot later.',
    ],
    'faq': [
        ('Is TinyWorld free?', 'Yes \u2014 free to play, no account and no install. The game, its libraries and its assets are served from mdnexa.online; nothing is loaded from another site.'),
        ('Who made it?', 'TinyWorld is an open-source project by the TinyWorld contributors, released under the MIT licence. We built it from its source, host it here, and credit the author in the game folder; the code is theirs.'),
        ('Is it really allowed to host it?', 'Yes. The MIT licence lets anyone use, change and redistribute the code, including commercially, as long as the copyright notice and licence text travel with it. Both are in play/tiny-world/game/. The game ships no third-party models, textures or fonts, so there is no separately licensed asset to clear.'),
        ('Does it work on a phone?', 'Yes \u2014 there is a touch joystick at the bottom left, drag to look around, and the interface rearranges itself for a small screen. On a phone held upright the game takes the whole screen.'),
        ('Where do the board numbers come from?', 'The board counts landmarks discovered: press \u201cPost finds\u201d in the play page top bar and your count for this browser goes to the shared board. The game keeps your discoveries locally, so the number is yours, not a score we invent.'),
        ('Does it need a fast computer?', 'It is a small world \u2014 low-poly geometry built from primitives, no downloaded textures \u2014 so it runs on mid-range phones. It needs WebGL, which every current browser has.'),
    ],
    'footer': ('TinyWorld is an open-source game by the TinyWorld contributors, MIT licensed, built from source and hosted here. '
               'Its licence text and a note on the changes we made are in play/tiny-world/game/.'),
    'scores_label': 'Shared leaderboard',
    'scores_note': 'Landmarks found, posted by players on MD Nexa. Post yours with the \u201cPost finds\u201d button on the play page.',
    'links': [('/play/neon-vortex/', 'Neon Vortex'), ('/play/pelican-ride/', 'Pelican Coast Ride'),
              ('/play/pipeworks/', 'Pipeworks 3D'), ('/play/neon-runner/', 'Neon Runner'),
              ('/play/sky-hop/', 'Sky Hop'), ('/play/night-circuit/', 'Night Circuit')],
}


def apply(build):
    """Add the game after the batch files have filled build.GAMES."""
    for game in build.GAMES:
        if game['slug'] == GAME['slug']:
            game.update(GAME)
            return
    build.GAMES.append(dict(GAME))
