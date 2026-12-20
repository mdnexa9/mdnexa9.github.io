#!/usr/bin/env python3
"""Links between game pages and articles, in both languages.

build.py (English landing pages) and tools/build_arabic.py (Arabic landing
pages) read this table so every game links to the writing that explains it,
and every topic article links back to the games it names.
"""

GUIDE = ('/articles/own-games-arcade-guide/', 'How the MD Nexa arcade is built')

EN = {
    'level-liar': [('/articles/level-liar-trap-design/', 'Level Liar: 100 trap rooms that still play fair')],
    'tiny-planet': [('/articles/tiny-planet-webgl-phone/', 'Tiny Planet: a 3D world that runs on a phone')],
    'echo': [('/articles/echo-one-html-file/', 'A 3D horror game in one HTML file'),
             ('/articles/free-game-19-source/', 'Free to play, $19 with the source')],
    'echo-survivors': [('/articles/own-games-arcade-guide/', 'A tour of the MD Nexa arcade')],
    'echo-cosmos': [('/articles/own-games-arcade-guide/', 'A tour of the MD Nexa arcade')],
    'dodge': [('/articles/browser-game-on-google-play/', 'A browser game on Google Play'),
              ('/articles/html5-games-no-build-step/', 'Five HTML5 games, no build step')],
    '2048': [('/articles/html5-games-no-build-step/', 'Five HTML5 games, no build step')],
}

AR = {
    'level-liar': [('/play/platform-games/', 'ألعاب المنصات في الأركيد')],
    'kalima': [('/ar/articles/kalima-word-game-guide/', 'كيف تلعب «كلمة»: دليل الحروف الستة')],
}

AR_GUIDE = ('/ar/articles/arabic-browser-games-guide/', 'دليل الألعاب العربية المجانية في المتصفح')

AR_PUZZLE = [
    ('/articles/best-offline-puzzle-games/', 'أفضل ألعاب ألغاز تعمل بدون إنترنت'),
    ('/play/puzzle-games/', 'ألعاب الألغاز في الأركيد'),
]


def en_articles(g):
    links = list(EN.get(g['slug'], []))
    if GUIDE not in links:
        links.append(GUIDE)
    return links[:4]


def ar_articles(g):
    links = list(AR.get(g['slug'], []))
    if g.get('category') == 'puzzle':
        links = AR_PUZZLE + links
    if AR_GUIDE not in links:
        links.append(AR_GUIDE)
    return links[:4]
