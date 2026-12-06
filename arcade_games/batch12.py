#!/usr/bin/env python3
"""Batch 12: The Lost Storm, an isometric action RPG in the browser.

The Lost Storm is a TypeScript game on three.js: an isometric action RPG with a
skill tree, flasks, an inventory of rolled loot and a world to walk through.
MIT licensed, by Marginsystems.

It already ships a portal build (relative paths, one page, the site's marketing
pages left out), and .github/import-loststorm.py builds exactly that, keeps the
licence text and a note on the build beside the game, and crops the cover from
the author's own screenshot.
"""

from games import EN

# The full-bleed stage the batch 6-12 imports use: the iframe owns the frame on
# a phone, and the overlay (which cannot read a canvas score) stays hidden.
CSS = """
.pstage.bx{background:#060b12;border-radius:22px;overflow:hidden}
.bx-frame{position:absolute;inset:0;width:100%;height:100%;border:0;display:block;background:#060b12}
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
    'loststorm': ('https://github.com/marginsystems/the-lost-storm', 'Marginsystems',
                  'https://theloststorm.com',
                  'fb841a39a0a598c10060ffc07099d3c42f62e0ef', 'MIT'),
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
                   'Its licence text, its credits and a note on the build we serve are in '
                   'play/%s/game/.' % (kw['title'], author, lic, slug)),
        'scores_label': 'Shared leaderboard',
    })
    g.update(kw)
    return g


GAMES = [

    # ----------------------------------------------------------- The Lost Storm
    page(
        slug='loststorm', title='The Lost Storm', ratio='16/9',
        genre=['Action RPG', 'Isometric'], accent='#7f9ecb', accent2='#c9a24a',
        kicker='3D action RPG \u00b7 an isometric world to walk into',
        meta_title='The Lost Storm \u2014 a free isometric 3D action RPG in the browser | MD Nexa',
        desc=('The Lost Storm is a free isometric action RPG that runs in the browser: click to '
              'move, attack and pick up, fill a skill tree, roll loot into a character and walk '
              'into a world with its own weather. Open source under the MIT licence, hosted here. '
              'No install, no account, nothing loaded from another site.'),
        og_title='The Lost Storm \u2014 an isometric action RPG you can walk into',
        og_desc='Click to move and fight, spend a skill point, roll a better sword, and see what is past the next doorway.',
        h1='The Lost Storm',
        tagline='The In-Between, seen from above: a floor to clear, a skill to spend, and something waiting past the doorway.',
        meta=['1 player', 'Mouse &amp; keyboard', '3D \u00b7 action RPG'],
        hero=('The Lost Storm is an action RPG in the old sense of the phrase: a world seen from '
              'above and a character you point at things. Left-click moves, attacks and picks up; '
              'shift and left-click attacks where you stand, which is how you fight without walking '
              'into the swing. Two flasks hang on the belt, one for life and one for mana, and the '
              'rest of the game opens from there: an inventory of things that dropped, a character '
              'sheet of numbers that grew, and a skill tree you spend points in until the character '
              'is yours rather than the one the game handed you. The world around it is a real 3D '
              'scene, built and lit rather than painted: stone doorways and broken columns, water '
              'with a surface, and weather that moves through it. It is in alpha, and it says so on '
              'the title screen \u2014 which is the honest thing for a game this size to say, and '
              'also why it is interesting to look at now: what is there is already a game you can '
              'lose an evening in, and the parts that are still rough are rough in the way early '
              'action RPGs are rough, not in the way a demo is. It is Marginsystems\u2019 '
              'open-source game, MIT licensed, built in TypeScript on three.js, and the models and '
              'textures it loads are served from this folder like everything else on the page.'),
        hud=[('Time in the storm', 'score')],
        hint=('Left-click to move, attack and pick up; shift and left-click to attack in place. '
              '1 and 2 drink the life and mana flasks, I opens the inventory, C the character, T '
              'the skill tree, M the world map and Tab the minimap. Alt shows item names on the '
              'ground, Esc opens the menu and F3 the frame rate.'),
        howto=[
            '<b>Move and hit:</b> left-click the ground to walk there, left-click a monster to walk up and hit it. Shift and left-click attacks in place, which is how you fight a crowd without stepping into it.',
            '<b>Pick things up:</b> loot on the floor is picked up by clicking it, and Alt shows the names of everything lying around so you are not clicking blind. The inventory (I) is where it goes.',
            '<b>Spend, do not hoard:</b> the character sheet (C) shows what the numbers actually do, and the skill tree (T) is where a point turns into a build. A point spent early is worth more than a point saved for a perfect plan.',
            '<b>Flasks are the fight:</b> life and mana come back from the two flasks, not from standing still. Drink early rather than at the last sliver, and let them refill between packs.',
            '<b>Know where you are:</b> Tab is the minimap and M the world map. The game remembers the character on this device, so a session can be left and picked up.',
        ],
        tips=[
            'Attack in place (shift-click) is the single biggest upgrade to your survival. Walking into a swing is how a fight goes wrong.',
            'Clear a room before you open the next doorway. The game is built around packs, and a pack fought from behind is a pack you chose the ground for.',
            'Hold Alt while you walk through a cleared room. Loot you did not see is the only loot you lose.',
            'Put the first few skill points into one thing rather than spreading them. A build starts working when it is lopsided, not when it is balanced.',
            'The flasks refill as you kill. If you are empty and the room is not, back off and let the pack come to you one at a time.',
            'It is an alpha: if a fight feels unfair, it usually means the gear or the level is not there yet, and the map has somewhere easier to be.',
        ],
        faq=[
            ('Is The Lost Storm free?', 'Yes \u2014 free, no account, no install, and every file is served from mdnexa.online, including the models and textures the game loads as you play.'),
            ('Who made it?', 'The Lost Storm is Marginsystems\u2019 open-source action RPG, MIT licensed. We build it from their repository at a pinned commit with their own portal build, keep the licence, the credits and a note on the build in the game folder, and serve the result ourselves.'),
            ('What did you change?', 'Nothing in the game. We ran the author\u2019s own portal build, which already writes relative paths and leaves the site\u2019s landing and legal pages out, and left the promo videos behind. The credits, including the CC BY 4.0 attribution for the character models, are kept on the title screen.'),
            ('Does it work on a phone?', 'It is built for a mouse and a keyboard, so a desktop is the honest answer. It opens on a phone, but the controls are the desktop ones, and the game says as much on its own title screen.'),
            ('Does it need a fast computer?', 'It is a real 3D scene with lighting and weather, so a desktop with a graphics card is the comfortable place to play it. The first load is the big one \u2014 the models and textures come down as the game asks for them, and the browser keeps them for the next visit.'),
            ('Is there a score to beat?', 'The game keeps your character and your progress on this device. The board on this site counts minutes in the storm instead, because the game draws its numbers into its own canvas.'),
        ],
        scores_note='Minutes in the storm on this visit. The Lost Storm keeps its character, its loot and its progress in its own screens, so this board counts length of stay and is labelled as one.',
        links=[('/play/littlecity/', 'Little City'), ('/play/baron/', 'Baron'),
               ('/play/sunforge/', 'Sunforge'), ('/play/cinderwatch/', 'Cinderwatch'),
               ('/play/voxel-musou/', 'Voxel Musou'), ('/play/kilnheart/', 'Kilnheart')],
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
