#!/usr/bin/env python3
"""Batch 22: Vellum, our own deckbuilding card duel.

Vellum is not an import: one canvas, one script, no image or audio files at all.
Nine duels, a ten-card starting deck, three energy a turn, and a card of your
choice after every win. Block is spent by your next turn and burn keeps ticking,
so every hand is a real decision.

Mouse or one thumb: tap a card to play it, tap End turn.
"""

from games import EN


def page(**kw):
    g = dict(EN)
    g.update({
        'own_tag': 'New \u00b7 made by MD Nexa',
        'stage_class': '',
        'stage': '    <canvas id="c" aria-label="Vellum card duel table"></canvas>',
        'ov_title': 'The book closes', 'ov_note': 'duels and vitality', 'again': 'Deal again',
        'howto_label': 'How to play',
        'tips_label': 'Tips that actually help',
        'scores_label': 'Top runs',
        'scores_note': 'A run counts when the ninth duel is won. Post it from the play screen.',
        'footer': ('Vellum is our own code: the deck, the ink creatures, the card art and every '
                   'sound are generated in the page. No images, no audio files, no third-party '
                   'assets.'),
        'links': [('/play/gloam/', 'Gloam'), ('/play/beatline/', 'Beatline'),
                  ('/play/gauntlet/', 'Gauntlet'), ('/play/sunforge/', 'Sunforge'),
                  ('/play/node-nine/', 'Node Nine'), ('/play/kart-royale/', 'Kart Royale')],
    })
    g.update(kw)
    return g


GAMES = [

    # ------------------------------------------------------------------- VELLUM
    page(
        slug='vellum', title='Vellum',
        genre=['Cards', 'Roguelike', 'Deckbuilder'],
        accent='#e8c47c', accent2='#e2506a',
        kicker='Cards \u00b7 nine duels \u00b7 one deck',
        meta_title='Vellum \u2014 a free deckbuilding card game in the browser | MD Nexa',
        desc=('Vellum is a free deckbuilding card game that runs in the browser: nine duels '
              'against ink creatures, three energy a turn, and one new card of your choice after '
              'every win. Block is spent by your next turn and burn keeps ticking, so each hand is '
              'a real decision. Mouse or touch, no install, no account, nothing to download.'),
        og_title='Vellum \u2014 nine duels, one deck, no second chances',
        og_desc='A free card duel game: three energy a turn, block that expires, burn that keeps ticking. Build a deck across nine fights.',
        h1='Vellum',
        tagline='Nine duels against ink. Three energy a turn. Every win adds one card \u2014 and every card you add makes the deck you draw from.',
        meta=['1 player', 'Mouse &amp; touch', 'Card duels \u00b7 9 fights'],
        hero=('Vellum is a deckbuilding duel game with one idea at its centre: your deck is the '
              'whole run. You begin with five Strikes, four Guards and a Feint \u2014 ten cards, '
              'nothing clever \u2014 and after every duel you add exactly one card from three '
              'choices. That single decision compounds. Take heavy attacks and you kill faster but '
              'block less; take guards and burn and you survive the fights where the creature hits '
              'for sixteen. By the sixth duel the deck you are drawing from is nothing like the one '
              'you started with, and the last three fights are built to punish whatever you left '
              'out. The combat rules are deliberately tight. You get three energy a turn, your '
              'block is wiped when your next turn begins, and burn damages the creature at the '
              'start of its turn before it acts, so a Brand played early is worth more than one '
              'played late. Every creature shows its next move above its head \u2014 a sword and a '
              'number, a shield, a flame \u2014 so you always know whether this is the turn to '
              'block or the turn to commit. Nine duels, three of them elites, and The Eraser at the '
              'end with seventy-four vitality and a sixteen-damage swing. If you lose, the run is '
              'over: the deck resets, the ink wins, and you start again knowing a little more about '
              'what a good ten-card deck looks like.'),
        hud=[('Score', 'score'), ('Duel', 'time'), ('Best', 'best')],
        hint=('Tap a card to play it, then End turn. Block disappears when your next turn starts, '
              'so spend it on the turn you gain it.'),
        howto=[
            '<b>The run:</b> nine duels in a row. Win one and you pick one of three cards to add to your deck for the rest of the run. Lose one and the run is over.',
            '<b>Energy:</b> you get three every turn. Each card has a cost in its top-left corner; when you cannot pay, the card is dimmed and cannot be played.',
            '<b>Block:</b> a shield absorbs damage until your next turn begins, then it is gone. Blocking early is wasted; block on the turn the creature is actually attacking.',
            '<b>Burn:</b> a creature with burn takes that much damage at the start of its own turn, then one point less. It ignores block, which makes it the best answer to a guarding elite.',
            '<b>Intents:</b> the bubble above the creature is what it will do at the end of your turn \u2014 a sword and a number is an attack, a shield is block, a flame is burn on you.',
            '<b>Computer:</b> <b>1</b>\u2013<b>9</b> play that card, <b>Space</b> ends the turn, <b>R</b> restarts the run. <b>Phone:</b> tap a card, tap End turn.',
            '<b>Score:</b> depth, remaining vitality and damage dealt. Every third win you also recover six vitality at camp. The best run stays on your device.',
        ],
        tips=[
            'Do not take every card you are offered. A ten-card deck draws its best card twice as often as a twenty-card deck, and skipping a reward is a real choice.',
            'Read the intent before you spend energy. If the creature is blocking this turn, your attacks are halved; play a Brand and let the burn work through the shield instead.',
            'Upgrade order matters more than raw damage: Heavy Blow at two energy is the best card in the early pool, and Aegis is what gets you through The Censor.',
            'The Censor guards for eight and then hits for twelve. Bank block on the guarding turn, because the turn it attacks you will want all three energy for damage.',
            'Burn stacks. Two Brands on an elite is eight damage a turn that ignores its block, which is usually better than two attacks into a shield.',
            'Vitality does not come back on its own outside camp, so trade a little damage for a Siphon when your deck has no healing at all.',
        ],
        faq=[
            ('Is Vellum free?', 'Yes \u2014 free, no account, no install, and it runs in the browser on a phone or a computer. The deck, the creatures and the card art are drawn in the page.'),
            ('Does it work on a phone?', 'Yes. Tap a card to play it and tap End turn; the whole table is built for a phone held upright, and no card is ever smaller than a fingertip.'),
            ('What happens when I lose?', 'The run ends and the score is posted to the overlay. Nothing is lost permanently: the next run starts from the same ten-card deck.'),
            ('Is it the same run every time?', 'The nine creatures are the same, so a run is a puzzle you can learn. The three cards offered after each win are drawn from the pool at random, so the deck you build is different every time.'),
            ('How long is a run?', 'Nine duels, usually eight to fifteen minutes. A duel is three to six turns.'),
            ('Is the score saved?', 'The best run stays on your device, and a finished run can be posted to the board from the play screen.'),
        ],
        links=[('/play/gloam/', 'Gloam'), ('/play/beatline/', 'Beatline'),
               ('/play/gauntlet/', 'Gauntlet'), ('/play/sunforge/', 'Sunforge'),
               ('/play/node-nine/', 'Node Nine'), ('/play/kart-royale/', 'Kart Royale')],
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
