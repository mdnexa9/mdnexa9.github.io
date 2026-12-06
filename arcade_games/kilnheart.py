#!/usr/bin/env python3
"""Kilnheart: an open-source isometric action RPG, hosted on this site.

This game is not ours. Kilnheart by Stanislav Sorokin (Bles Software), MIT, is a
complete browser game: a little clay hero with a mallet, four hand-shaped zones,
waves of husks, shardlings and brutes, upgrade cards between zones and the
Kilnwright waiting at the end. The game is copied into play/kilnheart/game/ and
runs there in an iframe, so every byte — including Three.js — is served from
mdnexa.online.

No game code was rewritten. It already ships its own Three.js build and loads
every module with a relative path, so hosting it is a copy: no CDN, no build
step, no external request. The one edit is a media query in index.html so the
HIT button fits the width of a 360px phone; CREDITS.txt in the game folder says
exactly what it does.

Files (all local):
    play/kilnheart/game/index.html
    play/kilnheart/game/game.js, engine.js, clay.js
    play/kilnheart/game/three.module.min.js   (Three.js, MIT, bundled upstream)
    play/kilnheart/game/three.core.min.js     (the core split Three.js r180 imports)
    play/kilnheart/game/LICENSE-kilnheart.txt (MIT text, author's copyright)
    play/kilnheart/game/CREDITS.txt           (what was changed, and why)
"""

from games import EN

CSS = """
.pstage.kh{background:#efe0cc;border-radius:22px;overflow:hidden}
.kh-frame{position:absolute;inset:0;width:100%;height:100%;border:0;display:block;background:#efe0cc}
.pstage.kh .ov{display:none!important}
/* An isometric world reads fine held upright, so on a portrait phone the stage
   takes the whole screen instead of shrinking into a letterbox. */
@media (orientation:portrait) and (max-width:860px){
 .pshell{--h:calc(100dvh - 58px);gap:0;padding:0}
 .pstage.kh{width:100vw;height:var(--h);aspect-ratio:auto;max-height:none;max-width:none;border-radius:0;box-shadow:none}
 .kh-frame{inset:0;width:100%;height:100%}
 .phint{display:none}
}
@media (orientation:landscape) and (max-height:560px){
 .pshell{--chrome:66px;--sw:min(calc(100vw - 12px),calc((100dvh - var(--chrome)) * 1.7778))}
}
"""

GAME = {
    **EN,
    'slug': 'kilnheart', 'title': 'Kilnheart',
    'genre': ['Action', 'RPG'], 'accent': '#e6a49b', 'accent2': '#8fb8d6',
    'ratio': '16/9',
    'kicker': 'Action RPG \u00b7 clay world',
    'own_tag': 'Open source \u00b7 MIT \u00b7 hosted here',
    'meta_title': 'Kilnheart \u2014 a free clay-toy action RPG in the browser | MD Nexa',
    'desc': ('Kilnheart is a free isometric action RPG that runs in the browser: you are a little clay '
             'hero with a mallet, dashing and bursting through four hand-shaped zones of husks, '
             'shardlings and brutes, picking an upgrade after every zone, all the way to the Kilnwright. '
             'Open source under the MIT licence, hosted here with a shared leaderboard and a shared '
             'rating. No install, no account, nothing loaded from another site.'),
    'og_title': 'Kilnheart \u2014 one clay hero, one mallet, four zones',
    'og_desc': 'Smash the husks back into soft clay, pick an upgrade, and go deeper. A free isometric action RPG in the browser.',
    'h1': 'Kilnheart',
    'tagline': 'One little clay hero, a mallet, and four zones standing between you and the Kilnwright.',
    'meta': ['1 player', 'Touch &amp; keyboard', '3D \u00b7 action RPG'],
    'hero': ('Kilnheart is a small isometric action RPG, and it plays like a toy come to life. You are a '
             'clay hero with a mallet in a world someone shaped by hand. The Kiln is firing everything '
             'hard, hollow and angry, and the husks it spits out have to be smashed back into soft clay. '
             'The loop is quick: walk into a zone, fight off its waves, break the big one at the end, then '
             'pick one of three upgrades before the next zone opens. Four zones lead from the soft ground of '
             'the yard, through the wheel row where the potters worked and up onto the hot kiln terrace, to '
             'the bed of the Kilnwright itself. It is quick to start, hard to put down, and it has no adverts '
             'and no download. We build and host it here; the game, its Three.js library and its sound all '
             'load from mdnexa.online.'),
    'stage_class': ' kh',
    'stage': ('    <style>' + CSS + '</style>\n'
              '    <iframe class="kh-frame" src="/play/kilnheart/game/index.html" '
              'title="Kilnheart" allow="fullscreen; autoplay" loading="eager"></iframe>'),
    'ov_title': 'Clay points', 'ov_note': 'points', 'again': 'Fight again',
    'hint': ('On a keyboard: point with the mouse, W to run at the cursor, A and D to strafe, S to back '
             'off, click to swing the mallet, Space to dash and E for the clay burst. On a phone drag '
             'anywhere on the left half to move and use the HIT, DASH and BURST buttons. Press "Post '
             'progress" in the top bar to put your clay points on the shared board.'),
    # the game draws its own vitals and skill bar inside the frame, so the page
    # only adds the number the game does not show: what the board will get
    'hud': [('Clay points', 'score')],
    'howto_label': 'How to play',
    'howto': [
        '<b>Move:</b> on a keyboard the hero runs to the cursor — W runs at the pointer, A and D strafe around it, S backs away. On a phone drag anywhere on the left half of the screen to bring up the stick.',
        '<b>Swing the mallet:</b> click, or tap HIT on a phone. Three swings chain into a combo that ends in a heavier shockwave hit; on touch the mallet finds the nearest husk in reach, so you do not need pin-point aiming.',
        '<b>Dash out of trouble:</b> Space, or the DASH button. A dash has a moment of invulnerability, which is what gets you out of a brute\u2019s slam.',
        '<b>Clay burst:</b> the blue bar fills as you fight. When it is full, E or BURST knocks back and stuns everything around you.',
        '<b>Pick an upgrade:</b> clearing a zone offers three cards — more body, a heavier mallet, faster feet, a longer reach, a quicker dash or a hungrier Kiln. Pick one and the next zone opens.',
        '<b>Post your clay points:</b> the play page reads your smashed husks and how deep you got, and presses "Post progress" puts that number on the shared board.',
    ],
    'tips_label': 'Tips that actually help',
    'tips': [
        'Keep moving. Standing still under a wave is how a run ends; a dash through a group costs you nothing.',
        'Save the clay burst for when husks surround you — it stuns everything in the ring and buys you room.',
        'Shardlings throw from a distance and keep their range. Close them first, or they will chip you down while you fight brutes.',
        'Upgrades stack over a run. Thicker Clay plus Hungry Kiln is the safest way deeper; Heavy Head is the fastest way through a zone.',
        'On a phone the HIT button aims for you, so keep tapping it while you move rather than trying to line enemies up.',
    ],
    'faq': [
        ('Is Kilnheart free?', 'Yes — free to play, no account and no install. The game, its Three.js library and its sound are served from mdnexa.online; nothing is loaded from another site.'),
        ('Who made it?', 'Kilnheart is an open-source project by Stanislav Sorokin (Bles Software), released under the MIT licence. We host it here and keep the author\u2019s copyright and licence text in the game folder; the code is theirs.'),
        ('Is it really allowed to host it?', 'Yes. The MIT licence lets anyone use, change and redistribute the code, including commercially, as long as the copyright notice and licence text travel with it. Both are in play/kilnheart/game/. The game ships no third-party models, textures, fonts or music \u2014 clay models, ground, effects and sound are all generated in code \u2014 so there is no separately licensed asset to clear.'),
        ('Does it work on a phone?', 'Yes. Kilnheart has its own touch scheme: a floating stick on the left half of the screen and HIT, DASH and BURST buttons on the right, with the mallet finding the nearest enemy in reach. On a phone held upright the game takes the whole screen.'),
        ('Where do the board numbers come from?', 'From the game\u2019s own state: 10 points for every husk smashed, plus 250 for each zone you reach, so a run that gets all the way to the Kilnwright is worth well over a thousand. The play page reads that state and only sends it when you press "Post progress".'),
        ('Does it need a fast computer?', 'It is a small, low-poly world with procedural clay materials, and it lowers its own render quality when frames start to slip, so it runs on mid-range phones. It needs WebGL, which every current browser has.'),
    ],
    'footer': ('Kilnheart is an open-source game by Stanislav Sorokin (Bles Software), MIT licensed, hosted here. '
               'Its licence text and a note on the changes we made are in play/kilnheart/game/.'),
    'scores_label': 'Shared leaderboard',
    'scores_note': 'Clay points, posted by players on MD Nexa. Post yours with the "Post progress" button on the play page.',
    'links': [('/play/sky-isles/', 'Sky Isles'), ('/play/tiny-world/', 'TinyWorld'),
              ('/play/neon-vortex/', 'Neon Vortex'), ('/play/pelican-ride/', 'Pelican Coast Ride'),
              ('/play/hexapipes/', 'Pipeworks 3D'), ('/play/neon-runner/', 'Neon Runner')],
}


def apply(build):
    """Add the game after the batch files have filled build.GAMES."""
    for game in build.GAMES:
        if game['slug'] == GAME['slug']:
            game.update(GAME)
            return
    build.GAMES.append(dict(GAME))
