#!/usr/bin/env python3
"""Batch 23: Prismfall, our own match-3 game.

Prismfall is not an import: one canvas, one script, no image or audio files at
all. An eight-by-eight board of glass gems, six levels with a target score and a
move limit, cascades that multiply, burst gems that clear a ring and prisms that
empty a whole colour.

Mouse or one thumb: tap two neighbouring gems, or drag one across.
"""

from games import EN


def page(**kw):
    g = dict(EN)
    g.update({
        'own_tag': 'New \u00b7 made by MD Nexa',
        'stage_class': '',
        'stage': '    <canvas id="c" aria-label="Prismfall match-3 board"></canvas>',
        'ov_title': 'The prism cracks', 'ov_note': 'points', 'again': 'Cut again',
        'howto_label': 'How to play',
        'tips_label': 'Tips that actually help',
        'scores_label': 'Top runs',
        'scores_note': 'A run counts when the sixth level is finished. Post it from the play screen.',
        'footer': ('Prismfall is our own code: the board, the gems, the bursts and every sound are '
                   'generated in the page. No images, no audio files, no third-party assets.'),
        'links': [('/play/vellum/', 'Vellum'), ('/play/gloam/', 'Gloam'),
                  ('/play/gem-shift/', 'Gem Shift'), ('/play/hexapipes/', 'Pipeworks 3D'),
                  ('/play/memory-grid/', 'Memory Grid 3D'), ('/play/beatline/', 'Beatline')],
    })
    g.update(kw)
    return g


GAMES = [

    # --------------------------------------------------------------- PRISMFALL
    page(
        slug='prismfall', title='Prismfall',
        genre=['Match-3', 'Puzzle', 'Arcade'],
        accent='#45e0e8', accent2='#a98bff',
        kicker='Match-3 \u00b7 six levels \u00b7 cascades',
        meta_title='Prismfall \u2014 a free match-3 game in the browser | MD Nexa',
        desc=('Prismfall is a free match-3 game that runs in the browser: an eight-by-eight board '
              'of glass gems, six levels with a target score and a move limit, cascades that '
              'multiply the points, burst gems that clear a ring and prisms that empty a whole '
              'colour. Touch or mouse, no install, no account, nothing to download.'),
        og_title='Prismfall \u2014 swap, match, cascade, shatter',
        og_desc='A free match-3 game: six levels, a move limit, chains that multiply and prisms that clear a whole colour.',
        h1='Prismfall',
        tagline='Swap two neighbouring gems and the board falls. Four in a line leaves a burst, five leaves a prism, and every chain is worth more than the last.',
        meta=['1 player', 'Touch &amp; mouse', 'Match-3 \u00b7 6 levels'],
        hero=('Prismfall is a match-3 game with a board that keeps its promises. Eight by eight '
              'gems, six colours, and a gravity rule that is worked out properly: everything above '
              'a gap falls, the top refills, and the new gems can match on the way down. That is '
              'where the game lives \u2014 a single swap that sets off three chains is worth five '
              'times a flat match, and the chain multiplier climbs 1.4x, 1.8x, 2.2x with every '
              'step. The specials are the same ones the genre earned: four in a row leaves a burst '
              'gem that clears the ring around it when it is matched, and five in a row leaves a '
              'prism that takes every gem of one colour off the board. Because a burst or a prism '
              'also fires when it is caught in someone else\u2019s blast, a well-placed prism near '
              'a burst is how a level gets finished with moves to spare. The six levels raise the '
              'target and shorten the move budget rather than the board: Glass Garden asks 1,200 '
              'points in twenty moves, and The Last Facet asks 7,200 in twenty-six with all six '
              'colours in play. There is no timer and no lives to buy \u2014 the move limit is the '
              'whole pressure, so a move that does not start a match is a move you should not make. '
              'If the board runs out of legal swaps it reshuffles itself instead of ending the run, '
              'and after six idle seconds the game quietly points at a move that works.'),
        hud=[('Score', 'score'), ('Level', 'time'), ('Best', 'best')],
        hint=('Tap a gem, then a neighbour, or drag one across. Four in a line leaves a burst, five '
              'leaves a prism \u2014 and chains multiply.'),
        howto=[
            '<b>The swap:</b> tap a gem and then one next to it, or drag a gem onto its neighbour. If the swap makes no line of three, it slides back and costs you nothing.',
            '<b>Matching:</b> three or more of one colour in a row or a column shatter, everything above falls, and new gems drop in from the top. If the fall makes another line, that chains and scores more.',
            '<b>Burst:</b> four in a line leaves a burst gem with a ring on it. Match it and it takes the eight gems around it with it.',
            '<b>Prism:</b> five in a line leaves a prism. Match it and every gem of that colour on the board goes at once \u2014 the fastest way to clear a level.',
            '<b>Specials chain:</b> a burst or a prism that is caught in another blast fires too, so one swap can empty half the board.',
            '<b>Levels:</b> six of them, each with a target score and a move limit. Reach the target before the moves run out and the next board is bigger business; run out first and the run ends.',
            '<b>Score:</b> 30 a gem, multiplied by the chain \u2014 1.0x, 1.4x, 1.8x and up. Finishing a level early is worth 150 and finishing all six is worth 400 more.',
        ],
        tips=[
            'Look at the bottom two rows first. A match down there collapses the most board, and the most board means the most chances of a free cascade.',
            'Engineer the prism on purpose: build a line of five in a column you can enter from below, then set it off when a level target is close.',
            'A swap that makes two lines at once is worth more than two separate swaps, even when the second line is only three gems.',
            'Do not chase a five when a four is available. A burst fired now collapses the board; a prism you spend four moves setting up usually is not worth the moves.',
            'When the target is nearly met, stop taking risks: a swap that makes no match still costs a move.',
            'Six colours make accidental chains rarer, so on the last two levels build your matches from the bottom up instead of the middle.',
        ],
        faq=[
            ('Is Prismfall free?', 'Yes \u2014 free, no account, no install, and it runs in the browser on a phone or a computer. The gems, the bursts and every sound are generated in the page.'),
            ('Does it work on a phone?', 'Yes. Tap two neighbouring gems or drag one across; the board is sized for a phone held upright and every gem is bigger than a fingertip.'),
            ('What happens when the moves run out?', 'If the level target is met, the level is already over and the next one starts. If it is not, the run ends and the score goes to the overlay.'),
            ('What if there are no moves left on the board?', 'The board reshuffles itself with the same gems, so a dead board never ends a run. A hint also appears if you leave it idle for six seconds.'),
            ('How many levels are there?', 'Six, from Glass Garden at 1,200 points in twenty moves to The Last Facet at 7,200 in twenty-six.'),
            ('Is the score saved?', 'The best run stays on your device, and a finished run can be posted to the board from the play screen.'),
        ],
        links=[('/play/vellum/', 'Vellum'), ('/play/gloam/', 'Gloam'),
               ('/play/gem-shift/', 'Gem Shift'), ('/play/hexapipes/', 'Pipeworks 3D'),
               ('/play/memory-grid/', 'Memory Grid 3D'), ('/play/beatline/', 'Beatline')],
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
