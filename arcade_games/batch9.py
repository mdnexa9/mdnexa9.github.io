#!/usr/bin/env python3
"""Batch 9: Cinderwatch, the first of the 2026 3D imports.

Cinderwatch is a self-playing 3D isometric tower defense in one HTML file:
five lands, twenty kinds of monster, four towers with three levels each, and an
AI commander that plays from the moment the page loads until you take over.
MIT licensed, built by its author from his own sources, no asset files and no
network requests at all, so it is served here exactly as shipped.

The import script is .github/import-cinderwatch.py; it pins the commit, keeps
the licence text and a note on the source next to the game, and crops the cover
from the author's own screenshot.
"""

from games import EN

# The full-bleed stage the batch 6-8 imports use: the iframe owns the frame on
# a phone, and the overlay (which cannot read a canvas score) stays hidden.
CSS = """
.pstage.bx{background:#05040c;border-radius:22px;overflow:hidden}
.bx-frame{position:absolute;inset:0;width:100%;height:100%;border:0;display:block;background:#05040c}
.pstage.bx .ov{display:none!important}
@media (orientation:portrait) and (max-width:860px){
 .pshell{--h:calc(100dvh - 58px);gap:0;padding:0}
 .pstage.bx{width:100vw;height:var(--h);aspect-ratio:auto;max-height:none;max-width:none;border-radius:0;box-shadow:none}
 .bx-frame{inset:0;width:100%;height:100%}
 .phint{display:none}
}
@media (orientation:landscape) and (max-height:560px){
 .pshell{--chrome:66px;--sw:min(calc(100vw - 12px),calc((100dvh - var(--chrome)) * 1.7778))}
}
"""

SOURCES = {
    'cinderwatch': ('https://github.com/kevintngo/cinderwatch', 'kevintngo',
                    'https://github.com/kevintngo',
                    '6640b81286df8b1fd2e5a745b48211c4a9323f83', 'MIT'),
}


def page(**kw):
    slug = kw['slug']
    repo, author, site, sha, lic = SOURCES[slug]
    g = dict(EN)
    g.update({
        'own_tag': 'Open source \u00b7 %s \u00b7 hosted here' % lic,
        'ratio': kw.get('ratio', '16/9'),
        'stage_class': ' bx',
        'stage': ('    <style>' + CSS + '</style>\n'
                  '    <iframe class="bx-frame" src="/play/%s/game/index.html" '
                  'title="%s" allow="fullscreen; autoplay; gamepad" loading="eager"></iframe>'
                  % (slug, kw['title'])),
        'ov_title': 'Session', 'ov_note': 'minutes', 'again': 'Play again',
        'howto_label': 'How to play',
        'tips_label': 'Tips that actually help',
        'faq_label': EN['faq_label'],
        'footer': ('%s is an open-source game by %s, %s licensed, served from this site. '
                   'Its licence text and a note on the changes we made are in play/%s/game/.'
                   % (kw['title'], author, lic, slug)),
        'scores_label': 'Shared leaderboard',
    })
    g.update(kw)
    return g


GAMES = [

    # ------------------------------------------------------------- Cinderwatch
    page(
        slug='cinderwatch', title='Cinderwatch', ratio='16/9',
        genre=['Strategy', 'Action'], accent='#ff9a4c', accent2='#ff4d6d',
        kicker='3D tower defense \u00b7 a beacon, a road, and five lands',
        meta_title='Cinderwatch \u2014 a free 3D tower defense in the browser | MD Nexa',
        desc=('Cinderwatch is a free 3D tower defense that runs in the browser: four kinds of tower, '
              'three levels each, twenty kinds of monster and five lands to hold, with an AI commander '
              'that plays until you take over. Open source under the MIT licence, hosted here. No '
              'install, no account, nothing loaded from another site.'),
        og_title='Cinderwatch \u2014 hold the beacon, whatever comes up the road',
        og_desc='A 3D tower defense with five lands, a boss every fifth wave and an AI commander you can take over from.',
        h1='Cinderwatch',
        tagline='A firelit beacon, four towers, and a road that keeps bringing something worse.',
        meta=['1 player', 'Mouse &amp; touch', '3D \u00b7 tower defense'],
        hero=('Cinderwatch is a tower defense played from a miniature battlefield: a ruined keep and '
              'its beacon at the end of a road, a handful of pads in front of it, and columns of '
              'monsters walking that road to put the light out. What makes it worth your evening is '
              'the ground: the battlefield itself is rebuilt after every boss, so the road moves, the '
              'pads move and the answer you found last time stops working. There are four towers \u2014 '
              'archers, bombards, a storm spire and a guard post \u2014 each raised in three visible '
              'stages, and twenty kinds of monster that are not just bigger numbers: slimes that split, '
              'shield knights that shrug off arrows, wraiths that arrows pass through, war drummers '
              'that speed up everything near them and necromancers that raise more skeletons. An AI '
              'commander runs the defence from the first second, so you can watch a battle before you '
              'play one, and take over whenever you want. Light is the whole look: a flickering beacon, '
              'a brazier on every tower, flaming arrows and chain lightning, drawn at half resolution '
              'and then blurred like a tilt-shift photograph. It is kevintngo\u2019s open-source game, '
              'MIT licensed, one HTML file with no asset files at all \u2014 every model, texture and '
              'sound is generated in code \u2014 and it plays in the tab you are reading.'),
        hud=[('Time on the wall', 'score')],
        hint=('Click or tap an empty pad to build, a tower to upgrade or sell, and the wave plate to '
              'call the next wave early. Space calls a wave, U upgrades, C hands command to the AI. '
              'On a phone, drag to move the view and pinch to zoom.'),
        howto=[
            '<b>Build:</b> click or tap an empty pad and pick one of the four towers. Archers are cheap and hit the air, bombards splash, the storm spire chains lightning, and the guard post blocks the road.',
            '<b>Upgrade:</b> every tower has three levels and the menu shows what the next one brings. Upgrading early on a long road is usually worth more than a second tower at the end of it.',
            '<b>Waves:</b> the wave plate shows the gold you get for calling a wave early. Bosses come every fifth wave, and after each one the battlefield crumbles and rebuilds somewhere new.',
            '<b>Command:</b> the AI commander plays from the moment the page loads. Your first click takes over; press C, or click the commander plate, to hand it back.',
            '<b>Score:</b> this page cannot read the wave number out of the game\u2019s canvas, so the board counts minutes on the wall and says so. The game keeps the wave and the gold on its own plate.',
        ],
        tips=[
            'Build at the bend of the road, not at the beacon: a tower covers the road twice where it turns, and twice the time is twice the damage.',
            'Air comes early in some lands. One archer tower placed before wave three saves a run that a bombard-only start loses.',
            'Guard posts are not damage, they are time. Put one in front of your best tower and let the road queue up behind it.',
            'Call waves early when your defence is ahead of the curve: the bonus gold compounds, and a wave you called is a wave you chose the timing of.',
            'Sell with the second tap in mind \u2014 the game asks twice on purpose. A tower sold at the right moment funds the upgrade that actually stops the boss.',
            'On a phone, zoom out to the whole battlefield before a boss wave. The minimap of the fight is more useful than the face of one monster.',
        ],
        faq=[
            ('Is Cinderwatch free?', 'Yes \u2014 free, no account, no install, and every file is served from mdnexa.online. The game makes no network requests at all once the page has loaded.'),
            ('Who made it?', 'Cinderwatch is kevintngo\u2019s open-source tower defense, MIT licensed. We host it from his repository at a pinned commit, with the licence text and a note on our changes in the game folder.'),
            ('What did you change?', 'Nothing in the game. It is one self-contained HTML file with no asset files and no external requests, so it is served exactly as its author built it. We only added the page around it and the cover.'),
            ('Does it work on a phone?', 'Yes. The author built a touch layout: tap a pad to build, tap a tower to upgrade, drag to move the view, pinch or use the + and - buttons to zoom, and the bottom bar holds pause, game speed, sound and full screen. It plays in portrait and landscape and keeps clear of notches.'),
            ('Does it need a fast computer?', 'It is a real 3D scene with shadows and post-processing, so a desktop or a recent phone is the comfortable place to play it. There are no downloads to wait for: the whole game is one file.'),
            ('Is there a score to beat?', 'The game tracks your best wave on the device and keeps your mute setting. The board on this site counts time on the wall instead, because the game draws its wave count into its own canvas.'),
        ],
        scores_note='Minutes on the wall on this visit. Cinderwatch draws its wave count into its own canvas, so this board counts length of stay and is labelled as one.',
        links=[('/play/voxel-musou/', 'Voxel Musou'), ('/play/cube-range/', 'Cube Range'),
               ('/play/sunforge/', 'Sunforge'), ('/play/ring-battle/', 'Ring Battle'),
               ('/play/kilnheart/', 'Kilnheart'), ('/play/orb-island/', 'Orb Island')],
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
