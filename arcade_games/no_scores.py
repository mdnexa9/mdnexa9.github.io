#!/usr/bin/env python3
"""Drop the shared scoreboard from the landing page of a story game.

Almost every game on the arcade posts a score, so build.py renders the board
panel on every landing page. A story game has nothing to post, and the board's
own empty state ("be the first on the board") reads as an invitation to do
something the game cannot do. For those slugs the panel is removed here, after
the pages are rendered, instead of teaching build.py about one game.

Run from build_all.py, right after build.main().
"""
import re

# Games with no score at all.
SLUGS = {'almost-there', 'regolith', 'kart-royale'}

PANEL = re.compile(r'\n *<section class="panel scores">.*?</section>', re.S)


def apply(build):
    for game in build.GAMES:
        if game['slug'] not in SLUGS:
            continue
        page = build.OUT / game['slug'] / 'index.html'
        if not page.exists():
            continue
        html = page.read_text(encoding='utf-8')
        stripped = PANEL.sub('', html, count=1)
        if stripped != html:
            page.write_text(stripped, encoding='utf-8')
            print('scores panel dropped: %s' % game['slug'])
