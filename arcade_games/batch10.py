#!/usr/bin/env python3
"""Batch 10: Little City, a hand-drawn 3D city builder.

Little City is a TypeScript game built with Vite and three.js: you place a few
blocks on an island, they turn into a town, and people move in and start living
there. Every building, every line and every sound is drawn or made in code.
MIT licensed, by Derek Yao with Nano-AI.

Unlike the other imports this one is built from the author's sources at a pinned
commit by .github/import-littlecity.py, which also keeps the licence text and a
note on the source beside the game, and crops the cover from the author's own
screenshot.
"""

from games import EN

# The full-bleed stage the batch 6-10 imports use: the iframe owns the frame on
# a phone, and the overlay (which cannot read a canvas score) stays hidden.
CSS = """
.pstage.bx{background:#f2ede3;border-radius:22px;overflow:hidden}
.bx-frame{position:absolute;inset:0;width:100%;height:100%;border:0;display:block;background:#f2ede3}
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
    'littlecity': ('https://github.com/yaoderek/littlecity', 'Derek Yao',
                   'https://github.com/yaoderek',
                   '8f376b15d0e38d6b4e91ebae531a599166c9592a', 'MIT'),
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
                   'Its licence text, its sources and a note on the build we serve are in '
                   'play/%s/game/.' % (kw['title'], author, lic, slug)),
        'scores_label': 'Shared leaderboard',
    })
    g.update(kw)
    return g


GAMES = [

    # ------------------------------------------------------------- Little City
    page(
        slug='littlecity', title='Little City', ratio='16/9',
        genre=['City builder', 'Creative'], accent='#e9a86b', accent2='#7fb3a3',
        kicker='3D city builder \u00b7 an island drawn in ink and pencil',
        meta_title='Little City \u2014 a free hand-drawn 3D city builder in the browser | MD Nexa',
        desc=('Little City is a free hand-drawn 3D city builder that runs in the browser: place a '
              'few blocks on an island and they become a town, then people move in, carry flour to '
              'the bakery, sail out for fish and hold a wedding on the square. Over eighty special '
              'buildings and events to find. Open source under the MIT licence, hosted here. No '
              'install, no account, nothing loaded from another site.'),
        og_title='Little City \u2014 place a few blocks, then watch the town live',
        og_desc='A hand-drawn 3D city builder: houses, a harbour, a lighthouse and a castle, all drawn in code on one island.',
        h1='Little City',
        tagline='A few blocks on an island, and then a whole town that lives without you.',
        meta=['1 player', 'Mouse &amp; touch', '3D \u00b7 city builder'],
        hero=('Little City is a city builder on a diorama: an island the size of a table, drawn in '
              'ink and coloured pencil, with a sea around it and a pencil line where the paper ends. '
              'You do not lay roads or balance budgets. You place a handful of blocks, and the town '
              'reads them: a house beside a tall tower becomes a chapel, four blocks stacked by the '
              'sea become a lighthouse, a wall of shops along a quay becomes a harbour. Then people '
              'move in and the place runs on its own \u2014 the miller carries flour to the bakery, '
              'boats go out for fish and come back, dogs cross the green, and some days there is a '
              'market, a wedding on the square or snow on the roofs. The seasons turn and the lamps '
              'come on at dusk. There are more than eighty special buildings and events to find, and '
              'the game keeps its own illustrated guide of what you have met and what a building '
              'needs to become. Or press grow and it builds a whole town for you on a new island \u2014 '
              'a harbour town, a castle town, a farming village \u2014 and you can fly down into it '
              'and just watch. It is Derek Yao\u2019s open-source game, MIT licensed, made with '
              'Nano-AI: a real 3D scene in three.js where every building, every line and every sound '
              'is drawn or made in code, with no art files at all, and it plays in the tab you are '
              'reading.'),
        hud=[('Time in the town', 'score')],
        hint=('Left-drag or one finger to turn the island, right-drag or two fingers to move, the '
              'wheel or a pinch to zoom. Pick a piece from the bar at the bottom and click the '
              'ground to place it; Esc shows the whole island, Ctrl+Z undoes, and F flies you down '
              'to street level.'),
        howto=[
            '<b>Place, do not plan:</b> pick a piece from the bottom bar \u2014 a house, a tower, a light, an arch \u2014 and click the ground. A house is a house until it has neighbours; put a tall tower next to it and the town decides it is a chapel.',
            '<b>Let it read the town:</b> the guide in the top-left corner lists every special building and the little recipe that makes it. You are not building a city, you are giving it something to notice.',
            '<b>Grow a town:</b> the grow button builds a whole island for you \u2014 harbour, castle or farming village \u2014 and hands it over still running. It is the fastest way to see what the game can do before you build your own.',
            '<b>Look around:</b> drag to turn, wheel or pinch to zoom, and press F to fly down to street level and follow people. Esc brings the whole island back. There is nothing to lose by looking.',
            '<b>Mischief:</b> the last tab holds the things you should not do to a town you like, including the one with the mushroom cloud. The town rebuilds itself afterwards, which is the point.',
        ],
        tips=[
            'Build by the water first. A quay, a dock and a lighthouse are three of the easiest special buildings to reach, and a harbour town grows faster than an inland one.',
            'Stack, do not spread. The town reads what is next to what, so four pieces in one corner become something; four pieces in four corners stay four houses.',
            'Open the guide early. It shows the recipe for every building you have not met yet, which turns the game from guessing into looking for the right pair.',
            'Grow one town before you build one. Watching a grown town for five minutes teaches you more about what the pieces want than building for an hour.',
            'Press F and follow one person for a while. The miller, the fisherman and the baker each have a round, and the round is where the town shows you what it needs.',
            'Undo is free (Ctrl+Z), and so is a new island. Nothing here is a mistake you have to live with.',
        ],
        faq=[
            ('Is Little City free?', 'Yes \u2014 free, no account, no install, and every file is served from mdnexa.online. The copy here sends no analytics anywhere: it is built with the telemetry key empty, which switches the game\u2019s analytics off entirely.'),
            ('Who made it?', 'Little City is Derek Yao\u2019s open-source city builder, MIT licensed, made with Nano-AI. We build it from his repository at a pinned commit, keep the licence text and a note on the build in the game folder, and serve the result ourselves.'),
            ('What did you change?', 'We built the author\u2019s sources with the arcade\u2019s base path and no analytics key, and removed the links to his own about and guide pages from the hidden page description, because those pages are not part of the game. The game itself is unmodified.'),
            ('Does it work on a phone?', 'Yes \u2014 it was built for it. One finger turns the island, two fingers move and zoom, and the piece bar sits along the bottom of the screen. It plays in portrait and keeps clear of notches.'),
            ('Does it need a fast computer?', 'It is a real 3D scene, so a desktop or a recent phone is the comfortable place to play it, and it lowers its own detail when the frames get slow. The whole game is a few megabytes, and it loads once.'),
            ('Is there a score to beat?', 'The game counts the people in your town and keeps your town on the device. The board on this site counts minutes spent in the town instead, because the game draws its numbers into its own canvas.'),
        ],
        scores_note='Minutes in the town on this visit. Little City draws its people and its counters into its own canvas, so this board counts length of stay and is labelled as one.',
        links=[('/play/cinderwatch/', 'Cinderwatch'), ('/play/voidsea/', 'Voidsea Odyssey'),
               ('/play/tropical-island/', 'Tropical Island'), ('/play/sunforge/', 'Sunforge'),
               ('/play/kilnheart/', 'Kilnheart'), ('/play/neon-vortex/', 'Neon Vortex')],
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
