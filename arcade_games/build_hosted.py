#!/usr/bin/env python3
"""Build the pages for the third-party games we host ourselves.

A hosted game lives in play/<slug>/game/ and runs in an iframe. Its landing
page and its play page use the same look as the games build.py writes, so the
arcade stays one site. The CSS is taken from the shapez pages, which are the
reference for this layout.

    python3 arcade_games/build_hosted.py
"""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
SITE = HERE.parent
PLAY = SITE / 'play'
BASE = 'https://mdnexa.online'
ORIGIN = BASE
COVER = ORIGIN + '/play/covers/%s.jpg'


def css_from(path, which=0):
    text = (SITE / path).read_text(encoding='utf-8')
    blocks = re.findall(r'<style>(.*?)</style>', text, re.S)
    return blocks[which]


LANDING_CSS = css_from('play/shapez/index.html')
PLAY_CSS = css_from('play/shapez/play/index.html')

PLAY_EXTRA = """
.pshell{padding:0;gap:0;--chrome:0px}
.pstage.bx{width:100%;height:100%;aspect-ratio:auto;max-width:none;max-height:none;border-radius:0;box-shadow:none}
.pstage.bx .bx-frame{position:absolute;inset:0;width:100%;height:100%;border:0;display:block;background:#05060c}
.pstage.bx{flex:1 1 auto}
.pshell{flex:1 1 auto;min-height:0}
"""


GAMES = [
    {
        'slug': 'shattered-pixel-dungeon',
        'ld_genre': ['Roguelike'],
        'title': 'Shattered Pixel Dungeon',
        'meta_title': 'Shattered Pixel Dungeon — free roguelike in the browser | MD Nexa',
        'desc': ('Shattered Pixel Dungeon is the open-source roguelike: six heroes, twenty-six floors, '
                 'hundreds of items and a dungeon that fights back. Full game, free in the browser, '
                 'no install and no account.'),
        'og_title': 'Shattered Pixel Dungeon — descend, fight, learn, die',
        'og_desc': 'The full open-source roguelike in a browser tab. Six heroes, 26 floors, no install.',
        'kicker': 'Roguelike · turn-based · mouse, keys or touch',
        'tagline': ('Pick a hero, enter the sewers and take one step at a time. Every floor is new, '
                    'every death teaches you something, and the next run starts in one click.'),
        'about': ('You wake up at the top of a dungeon with nothing and go down. Each floor is a small '
                  'grid of rooms with monsters, traps, chests and stairs. You move one tile at a time, '
                  'so you always have the time to read the room, drink a potion or run. Hunger pushes '
                  'you down, and the bosses at the end of each region close the run until you beat them.\n\n'
                  'This is the complete game by Evan Debenham, built for the browser from the public '
                  'web port of the source. It has six playable heroes with their own talents, more than '
                  'two hundred items, twenty-six floors in five regions, and it saves your run in this '
                  'browser.'),
        'meta': ['Roguelike', '1 player', 'Turn-based', '26 floors'],
        'accent': '#e0b060',
        'accent2': '#7a1f2b',
        'howto': [
            '<b>Choose a hero.</b> The warrior is the easiest start. Tap a tile to walk to it, and tap a monster to attack it.',
            '<b>Read before you step.</b> Nothing moves until you move, so look at the room, the doors and the health of your enemies first.',
            '<b>Use what you find.</b> Drink unknown potions when you can afford to lose the hit points. Throw things. Read the scrolls.',
            '<b>Find the stairs.</b> Each floor ends at a staircase down. A boss guards the last floor of each region.',
        ],
        'tips': [
            'Keep the door between you and a group. Monsters that come one at a time are much easier.',
            'Quest rewards and the shop are worth the detour: an upgrade scroll on the right weapon wins fights.',
            'Hunger kills slowly. Ration your food and do not sleep on a full stomach.',
            'You can throw a potion at a monster. Fire, poison and paralysis work at a distance that way.',
        ],
        'faq': [
            ('Is this the full game?',
             'Yes. This is the complete Shattered Pixel Dungeon, built from the open-source code. There are no paid levels.'),
            ('Do I need an account?',
             'No. The run saves in this browser, and nothing is sent to us.'),
            ('Does it work on a phone?',
             'Yes. The game draws its own controls on the screen, so tapping works, and a mouse or keyboard works on a computer.'),
            ('Who made it?',
             'Evan Debenham (00-Evan) made Shattered Pixel Dungeon and released it under the GPL-3.0. The browser build comes from the public web port of that source. Both licences and the source links are in the game folder.'),
        ],
        'hint': 'Tap a tile to move and a monster to attack. Open the menu to read your bag.',
        'own_tag': 'Open source · GPL-3.0 · hosted here',
        'repo': 'https://github.com/00-Evan/shattered-pixel-dungeon',
        'license': 'GPL-3.0',
        'license_full': 'GNU General Public License v3.0',
        'author': 'Evan Debenham (00-Evan), web port by glassesmonkey',
        'category': 'rpg',
        'score': 4.8,
        'blurb': ('The open-source roguelike: six heroes, 26 floors and hundreds of items, played one '
                  'step at a time in the browser.'),
    },
    {
        'slug': 'bitburner',
        'ld_genre': ['Idle', 'Programming'],
        'title': 'Bitburner',
        'meta_title': 'Bitburner — free hacking game in the browser | MD Nexa',
        'desc': ('Bitburner is the open-source programming game: write JavaScript, root servers, earn '
                 'money and climb from script kiddie to the top of the net. Free in the browser, no '
                 'install, saves on your device.'),
        'og_title': 'Bitburner — write scripts, hack the net, get rich',
        'og_desc': 'An idle hacking game where the real weapon is JavaScript. Full open-source build.',
        'kicker': 'Hacking · programming · idle · keyboard',
        'tagline': ('Start with one script and one small server. Grow into a botnet, buy augments, and '
                    'restart stronger each time.'),
        'about': ('Bitburner is an incremental game about hacking, and the tool is code. You connect to '
                  'servers, run scripts on them, and those scripts earn money and experience while you '
                  'think about the next move. The interface is a terminal, a script editor and a set of '
                  'panels for servers, factions and upgrades.\n\n'
                  'The game ships with a tutorial that teaches its own scripting API, so you do not need '
                  'to know the game first. Later you buy augmentations that reset your progress and make '
                  'the next run faster, which is the real loop. This is the full open-source build, with '
                  'its documentation, served from this site.'),
        'meta': ['Idle', '1 player', 'JavaScript', 'Long game'],
        'accent': '#4ade80',
        'accent2': '#1e3a5f',
        'howto': [
            '<b>Open the terminal.</b> The tutorial asks you to run <code>hack</code> on a neighbour server. Follow it, it teaches the rest.',
            '<b>Write a script.</b> Open the script editor, write a few lines that call <code>hack()</code> in a loop, and run it with <code>run</code>.',
            '<b>Buy the small things first.</b> Home RAM and more script slots pay back faster than anything else at the start.',
            '<b>Read the docs in the game.</b> The help tab lists every function. The game rewards players who read it.',
        ],
        'tips': [
            'A script keeps running while you are on another screen, and even while the tab is in the background for a while.',
            'Root a server before you hack it. <code>nuke</code> needs the right port programs, which cost money.',
            'Keep one script that only grows money and one that only grows experience. Mixing them slows both.',
            'Before you install augmentations, spend the money: the reset takes the cash with it.',
        ],
        'faq': [
            ('Do I need to know JavaScript?',
             'No. The tutorial starts from zero and the in-game documentation explains every function. Knowing a little code makes it faster.'),
            ('Does the game save?',
             'Yes. The save lives in this browser, and you can export it to a file from the options.'),
            ('Does it work on a phone?',
             'It runs, but the terminal and the editor need a keyboard. Use a computer.'),
            ('Who made it?',
             'Daniel Y Xie made Bitburner and released the source under the Apache 2.0 licence with a Commons Clause. We serve the official build from this site, free and without ads.'),
        ],
        'hint': 'Open the terminal and type help. The tutorial walks you through the first script.',
        'own_tag': 'Open source · Apache-2.0 · hosted here',
        'repo': 'https://github.com/bitburner-official/bitburner-src',
        'license': 'Apache-2.0',
        'license_full': 'Apache License 2.0 with Commons Clause',
        'author': 'Daniel Y Xie and contributors',
        'category': 'idle',
        'score': 4.8,
        'blurb': ('An idle hacking game where the weapon is JavaScript: write scripts, root servers and '
                  'climb the net.'),
    },
    {
        'slug': 'unciv',
        'ld_genre': ['Strategy', '4X'],
        'title': 'Unciv',
        'meta_title': 'Unciv — free civilization strategy game in the browser | MD Nexa',
        'desc': ('Unciv is the open-source remake of the classic civilization game: found cities, research '
                 'tech, build wonders and win by science, culture or conquest. Free in the browser, no '
                 'install.'),
        'og_title': 'Unciv — build a civilization that lasts six thousand years',
        'og_desc': 'The open-source 4X strategy game, complete and free in a browser tab.',
        'kicker': 'Strategy · 4X · turns · mouse or touch',
        'tagline': ('One settler, one warrior, one map. Six thousand years later you either win or you '
                    'learn why you did not.'),
        'about': ('Unciv is a full 4X game: explore the map, expand with new cities, exploit the land and '
                  'exterminate your rivals. You move units on a hex grid, take one turn at a time, and '
                  'every decision has a cost in gold, happiness or production. The tech tree, the '
                  'wonders, the city screen and the diplomacy are all here.\n\n'
                  'The game is a faithful open-source remake of the classic civilization game, with the '
                  'same rules and a much smaller size. It runs here as the official browser build, and '
                  'it saves your game in this browser.'),
        'meta': ['4X strategy', '1 player', 'Turn-based', 'Hours long'],
        'accent': '#f0c26a',
        'accent2': '#2b5876',
        'howto': [
            '<b>Found a city first.</b> Move the settler one or two tiles to a spot with food and production, then press the found-city button.',
            '<b>Set the city to work.</b> Open the city, lock the tiles that give food and hammers, and start a worker or a warrior.',
            '<b>Research what your land needs.</b> Pottery and writing early pay back for a long time.',
            '<b>Meet your neighbours with a unit.</b> A scout that sees the map early finds the good city spots and the incoming armies.',
        ],
        'tips': [
            'A city on a hill next to fresh water grows and defends better than one on open grass.',
            'Do not build every wonder. Pick the two that match your victory plan.',
            'Happiness is a brake. If it drops, growth stops, so connect luxury resources before you expand again.',
            'Save before a big war. Unciv keeps a save in the menu, and the browser copy is the same game.',
        ],
        'faq': [
            ('Is this the full game?',
             'Yes. This is the complete open-source game with all the rules, units, buildings and civilizations.'),
            ('Do I need an account?',
             'No. The game saves in this browser. Nothing is sent to us.'),
            ('Does it work on a phone?',
             'It runs, and the interface scales, but a large map is much easier on a computer screen.'),
            ('Who made it?',
             'Yair Morgenstern and a large group of contributors made Unciv and released it under the MPL-2.0. This is the official browser build, served from this site.'),
        ],
        'hint': 'Found your first city, then set the city to work the tiles around it.',
        'own_tag': 'Open source · MPL-2.0 · hosted here',
        'repo': 'https://github.com/yairm210/Unciv',
        'license': 'MPL-2.0',
        'license_full': 'Mozilla Public License 2.0',
        'author': 'Yair Morgenstern and contributors',
        'category': 'strategy',
        'score': 4.7,
        'blurb': ('The open-source 4X game: found cities, research, build wonders and win by science, '
                  'culture or conquest.'),
    },
    {
        'slug': 'doom',
        'ld_genre': ['Shooter', 'First-person'],
        'title': 'DOOM',
        'meta_title': 'DOOM — play the 1993 classic free in the browser | MD Nexa',
        'desc': ('DOOM, the shooter that started first-person games, running in the browser at full '
                 'speed: one marine, one shotgun, one base full of demons. Free, no install, no '
                 'account, and it works on a phone.'),
        'og_title': 'DOOM — the 1993 classic, free in a browser tab',
        'og_desc': 'Chocolate Doom compiled to WebAssembly with the free Freedoom art. Full episode, no install.',
        'kicker': 'Shooter · 3D · keyboard, mouse or touch',
        'tagline': ('Open a door, hear the growl, and keep moving. Doom is still the fastest way to learn '
                    'a level: run, strafe, fire, and take the health pack when the number drops.'),
        'about': ('You are the last marine on a research base on Phobos, and the base is full of demons. '
                  'Each level is a maze of corridors and rooms with keys, secret doors, a working shotgun '
                  'and a very small armoury at the start. There is no aim assist and no cover: you move, '
                  'you shoot, you keep the trigger down, and you find the exit.\n\n'
                  'This is the real Doom engine, Chocolate Doom built for the browser with WebAssembly, '
                  'playing the free Freedoom episode. Freedoom is a complete, freely licensed set of '
                  'levels, monsters and sounds made to run on the Doom engine, so the whole game loads '
                  'from this site with no id Software files and no download on your side. Controls are '
                  'drawn on the screen for a phone, and the keyboard and mouse work on a computer.'),
        'meta': ['Shooter', '1 player', '3D', 'Full episode'],
        'accent': '#c8342a',
        'accent2': '#1b0708',
        'howto': [
            '<b>Move.</b> Arrow keys or W A S D to walk, and hold Shift to run. Running is how you avoid a fireball.',
            '<b>Look and fire.</b> Turn with the left and right arrows or with the mouse, then press Ctrl or the mouse button to shoot.',
            '<b>Open doors.</b> Press Space at a door or a switch. The automap on Tab shows where you have not been.',
            '<b>Read the bar.</b> The face at the bottom tells you how hurt you are. Health is the number in the middle, and armour soaks up the hits.',
        ],
        'tips': [
            'Strafe with the arrow keys and keep moving sideways. A moving target takes fewer hits, and the imps aim where you were.',
            'The shotgun is the best weapon in the first levels. Save the pistol for barrels.',
            'Do not open a door and stand in it. Open it, step back, and let the room come to you.',
            'Secrets are marked by a different wall texture. Press Space on walls that look wrong.',
        ],
        'faq': [
            ('Is this the real Doom?',
             'It is the real Doom engine. The levels and art come from Freedoom, a free replacement for the commercial Doom game files, so this page can host the whole thing legally.'),
            ('Do I need to own Doom to play?',
             'No. Freedoom ships its own art, levels, monsters and sound, and the engine is open source. Nothing is loaded from id Software or from another site.'),
            ('Can I play on a phone?',
             'Yes. The game draws a pad under the screen: turn, walk, fire, use, run and the weapon keys. On a computer the keyboard and mouse are better.'),
            ('Does it save?',
             'The level restarts when you reload the page. Doom saves in the game menu, in this browser only, and nothing is sent to us.'),
            ('Who made it?',
             'id Software made Doom in 1993. Chocolate Doom is the open-source engine, the Freedoom team made the free game data, and this browser build is by danborden1. Licences and source links are in the game folder.'),
        ],
        'hint': 'Shoot the barrels when a demon stands next to one. Press Space to open doors.',
        'own_tag': 'Open source · GPL-2.0 · hosted here',
        'repo': 'https://github.com/danborden1/doom-web',
        'license': 'GPL-2.0',
        'license_full': 'GNU General Public License v2.0 (engine), Freedoom art under BSD-3-Clause',
        'author': 'id Software and Chocolate Doom, Freedoom art, browser build by danborden1',
        'category': 'shooter',
        'score': 4.7,
        'blurb': ('The 1993 shooter that started the genre, at full speed in the browser with the free '
                  'Freedoom levels: one marine, one shotgun, one base full of demons.'),
    },
    {
        'slug': 'openttd',
        'ld_genre': ['Strategy', 'Business simulation'],
        'title': 'OpenTTD',
        'meta_title': 'OpenTTD — free transport tycoon in the browser | MD Nexa',
        'desc': ('OpenTTD is the open-source transport tycoon: lay rail, roads, docks and airports, buy '
                 'trains, trucks, ships and planes, and grow a map of towns into a network that pays. '
                 'Free, no install, saves in your browser.'),
        'og_title': 'OpenTTD — build a transport empire in a browser tab',
        'og_desc': 'The full open-source transport tycoon, with free graphics and sound, on a map that runs for a century.',
        'kicker': 'Tycoon · transport · mouse, keys or touch',
        'tagline': ('Start with one coal line and a loan. Ten in-game years later you own the map, the '
                    'towns have grown around your stations, and the trains still need a better signal.'),
        'about': ('OpenTTD is a business game about moving things. You build the tracks, roads, docks and '
                  'airports, buy the vehicles, and set the routes; the towns and industries grow or die by '
                  'how well the network works. Money comes from delivered cargo, and the loan is a real '
                  'trap when a line loses money.\n\n'
                  'The game has more than a hundred years of play, computer rivals that build their own '
                  'companies, a terrain and town generator, and a signal system deep enough to keep you '
                  'busy for hours. This build is the complete game with the free OpenGFX graphics, '
                  'OpenSFX sound and OpenMSX music, so no Transport Tycoon Deluxe files are needed. '
                  'It saves in this browser.'),
        'meta': ['Tycoon', '1 player', '100+ years', 'Free graphics'],
        'accent': '#ffb454',
        'accent2': '#123a1c',
        'howto': [
            '<b>Start a game.</b> Pick New Game, then Generate. Terrain and climate change how hard the map is; the default random map is a good first run.',
            '<b>Build one line.</b> Open the rail toolbar, lay track between an industry and a town, then place a station at each end.',
            '<b>Buy a train.</b> Open the depot at one station, buy a train, then click the depot and give it orders: go to the other station, then back.',
            '<b>Watch the money.</b> The bar at the bottom shows your balance. Pause the game while you build, and unpause to let the income arrive.',
        ],
        'tips': [
            'Coal and wood earn fast in the first year. A single coal train pays back its cost in a few months.',
            'Signals are the whole game later. A line with two trains and one signal will jam; put signals on both sides of a passing loop.',
            'Build stations where the town covers more houses. A station far from the houses collects almost nothing.',
            'The loan costs interest every year. Repay part of it before you buy the next train.',
        ],
        'faq': [
            ('Do I need Transport Tycoon Deluxe?',
             'No. This build includes OpenGFX graphics, OpenSFX sound and OpenMSX music, all free. Nothing is asked from your computer.'),
            ('Can I save?',
             'Yes. Saves go in this browser only, so they stay on this device and are never uploaded.'),
            ('Does it work on a phone?',
             'It runs and the touch controls work, but a mouse is much better: this game is built around small buttons and right-click menus.'),
            ('How long does a game last?',
             'As long as you want. The map runs from 1950 to 2050 by default, and you can keep playing after the last year.'),
            ('Who made it?',
             'OpenTTD is an open-source project by its contributors, based on Transport Tycoon by Chris Sawyer. The browser build comes from the public WebAssembly port. Licences and source links are in the game folder.'),
        ],
        'hint': 'Pause the game while you build. Click a toolbar button, then drag on the map.',
        'own_tag': 'Open source · GPL-2.0 · hosted here',
        'repo': 'https://github.com/OpenTTD/OpenTTD',
        'license': 'GPL-2.0',
        'license_full': 'GNU General Public License v2.0 (game, OpenGFX, OpenMSX), sound under CC BY-SA 3.0',
        'author': 'OpenTTD contributors, browser build by swords02',
        'category': 'tycoon',
        'score': 4.8,
        'blurb': ('The open-source transport tycoon: rail, roads, docks and airports, a map that runs for '
                  'a century, and computer rivals that build back.'),
    },
]

RELATED = {
    'shattered-pixel-dungeon': [('/play/slay-the-web/', 'Slay the Web'),
                                ('/play/rpg-games/', 'RPG & roguelike games'),
                                ('/play/doom-clone/', 'DOOM clone'),
                                ('/play/micropolis/', 'MicropolisJS')],
    'bitburner': [('/play/idle-games/', 'Idle games'),
                  ('/play/space-company/', 'Space Company'),
                  ('/play/antimatter-dimensions/', 'Antimatter Dimensions'),
                  ('/play/strategy-games/', 'Strategy games')],
    'unciv': [('/play/strategy-games/', 'Strategy games'),
              ('/play/micropolis/', 'MicropolisJS'),
              ('/play/hexapipes/', 'HexaPipes'),
              ('/play/chess/', 'Chess')],
    'doom': [('/play/shooting-games/', 'Shooting games'),
             ('/play/doom-clone/', 'DOOM clone'),
             ('/play/delta-strike/', 'Delta Strike'),
             ('/play/invaders/', 'Space Invaders')],
    'openttd': [('/play/tycoon-games/', 'Tycoon games'),
                ('/play/micropolis/', 'MicropolisJS'),
                ('/play/strategy-games/', 'Strategy games'),
                ('/play/shapez/', 'shapez')],
}

# Category page and its label, for the links on a landing page.
CAT = {
    'rpg': ('rpg-games', 'RPG & roguelike'),
    'idle': ('idle-games', 'Idle games'),
    'strategy': ('strategy-games', 'Strategy games'),
    'shooter': ('shooting-games', 'Shooting games'),
    'tycoon': ('tycoon-games', 'Tycoon games'),
}


def ld_json(g):
    game = {
        '@context': 'https://schema.org', '@type': 'VideoGame', 'name': g['title'],
        'url': '%s/play/%s/' % (BASE, g['slug']), 'description': g['desc'],
        'genre': g['ld_genre'],
        'gamePlatform': ['Web browser', 'Mobile browser'], 'applicationCategory': 'Game',
        'operatingSystem': 'Any', 'playMode': 'SinglePlayer',
        'author': {'@type': 'Organization', 'name': g['author']},
        'publisher': {'@type': 'Organization', 'name': 'MD Nexa', 'url': ORIGIN + '/'},
        'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
        'inLanguage': 'en', 'image': COVER % g['slug'],
    }
    faq = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
        for q, a in g['faq']]}
    crumbs = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'MD Nexa', 'item': ORIGIN + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': 'Arcade', 'item': ORIGIN + '/play/'},
        {'@type': 'ListItem', 'position': 3, 'name': g['title'],
         'item': '%s/play/%s/' % (BASE, g['slug'])}]}
    howto = {'@context': 'https://schema.org', '@type': 'HowTo', 'name': 'How to play ' + g['title'],
             'totalTime': 'PT5M', 'step': [
                 {'@type': 'HowToStep', 'position': i + 1, 'name': 'Step %d' % (i + 1),
                  'text': re.sub(r'<[^>]+>', '', s).replace('&amp;', '&').strip()}
                 for i, s in enumerate(g['howto'])]}
    return [json.dumps(x, ensure_ascii=False) for x in (game, faq, crumbs, howto)]


def landing(g):
    url = '%s/play/%s/' % (BASE, g['slug'])
    howto = '\n        '.join('<li>%s</li>' % x for x in g['howto'])
    tips = '\n          '.join('<li>%s</li>' % x for x in g['tips'])
    faq = '\n      '.join('<p><b>%s</b>%s</p>' % qa for qa in g['faq'])
    meta = '\n        '.join('<li>%s</li>' % m for m in g['meta'])
    rel = '\n      '.join(
        '<a class="relcard" href="%s"><span class="rimg"><img src="/play/covers/%s.jpg" alt="" '
        'loading="lazy" onerror="this.remove()"></span><span>%s</span></a>'
        % (href, href.strip('/').split('/')[-1], title) for href, title in RELATED[g['slug']])
    lds = '\n'.join('<script type="application/ld+json">%s</script>' % x for x in ld_json(g))
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{g['meta_title']}</title>
<meta name="description" content="{g['desc']}">
<meta name="keywords" content="{g['title']}, {g['slug']}, {g['category']} game, free browser game, play {g['title']} online, no download, HTML5 game, MD Nexa">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{url}">
<link rel="alternate" hreflang="ar" href="{ORIGIN}/ar/play/{g['slug']}/">
<link rel="alternate" hreflang="x-default" href="{url}">
<meta name="theme-color" content="#060511">
<meta property="og:type" content="website">
<meta property="og:site_name" content="MD Nexa">
<meta property="og:title" content="{g['og_title']}">
<meta property="og:description" content="{g['og_desc']}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{COVER % g['slug']}">
<meta property="og:image:alt" content="{g['title']} cover art">
<meta name="twitter:description" content="{g['og_desc']}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{g['og_title']}">
<meta name="twitter:image" content="{COVER % g['slug']}">
<meta name="robots" content="max-image-preview:large">
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="any">
<style>{LANDING_CSS}</style>
{lds}
<script src="/assets/track.js" defer></script>
</head>
<body style="--a:{g['accent']};--b:{g['accent2']}">
<header class="top">
  <a class="brand" href="/"><i></i>MD Nexa</a>
  <nav><a href="/play/">Arcade</a><a href="/ar/play/{g['slug']}/" hreflang="ar" lang="ar">بالعربية</a><a href="/products/">Apps</a><a href="/">Studio</a></nav>
</header>

<main class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">MD Nexa</a><span>·</span><a href="/play/">Arcade</a><span>·</span><span>{g['title']}</span></nav>

  <section class="hero">
    <div class="art">
      <div class="inner">
        <span class="letter" aria-hidden="true">{g['title'][:1]}</span>
        <img src="/play/covers/{g['slug']}.jpg" alt="{g['title']} cover" width="480" height="480" fetchpriority="high" onerror="this.remove()">
        <span class="glare"></span>
        <span class="tag">{g['own_tag']}</span>
      </div>
    </div>
    <div class="copy">
      <p class="kicker"><i></i>{g['kicker']}</p>
      <h1>{g['title']}</h1>
      <p class="tagline">{g['tagline']}</p>
      <div class="cta">
        <a class="btn" href="https://mdnexa.online/play/{g['slug']}/play/">Play now <span>▶</span></a>
        <p class="free"><b>Free</b> · no install<br>no account · saves in your browser</p>
      </div>
      <ul class="meta">
        <li><a href="/play/{CAT[g['category']][0]}/" style="color:var(--a)">{CAT[g['category']][1]}</a></li>
        {meta}
      </ul>
      <div class="ratebox">
        <span class="rate-label">Rate this game</span>
        <div class="rate" data-rate="{g['slug']}"></div>
      </div>
      <div data-xp style="margin:14px 0 0;max-width:430px"></div>
    </div>
  </section>

  <div class="grid2">
    <section class="panel">
      <h2>About the game</h2>
      <p>{g['about']}</p>
      <h2 style="margin-top:22px">How to play</h2>
      <ul>
        {howto}
      </ul>
    </section>
    <aside>
      <section class="panel scores">
        <h2>Your progress</h2>
        <div data-scores="{g['slug']}" data-limit="10"></div>
        <p style="margin:12px 0 0;font-size:12.5px;color:#817da6">This game keeps its own save inside this browser, so there is no second scoreboard here. Open the game and it continues where you stopped.</p>
      </section>
      <section class="panel">
        <h2>Tips that actually help</h2>
        <ul>
          {tips}
        </ul>
      </section>
    </aside>
  </div>

  <section class="panel">
    <h2>Questions</h2>
    <div class="faq">
      {faq}
    </div>
  </section>

  <section class="panel">
    <h2>More from the studio</h2>
    <div class="rel">
      {rel}
    </div>
  </section>
</main>

<footer class="site">
  {g['title']} is {g['author']}'s open-source game, {g['license']} licensed, served from this site. The licence text and the source link are in play/{g['slug']}/game/.
  <br>
  <a href="/play/">All games</a> · <a href="/play/{g['slug']}/play/">Play now</a> · <a href="/play/{CAT[g['category']][0]}/">{CAT[g['category']][1]}</a>
  · <a href="/ar/play/{g['slug']}/" hreflang="ar" lang="ar">العب {g['title']} بالعربية</a>
</footer>

<script src="/play/points.js" defer></script>
<script src="/play/ratings.js" defer></script>
<script src="/play/player.js" defer></script>
</body>
</html>
'''


def play(g):
    url = '%s/play/%s/' % (BASE, g['slug'])
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
<title>{g['title']} — play | MD Nexa</title>
<meta name="description" content="{g['desc']}">
<link rel="canonical" href="{url}">
<meta name="robots" content="noindex,follow">
<meta name="theme-color" content="#04030c">
<meta property="og:type" content="website">
<meta property="og:title" content="{g['og_title']}">
<meta property="og:description" content="{g['og_desc']}">
<meta property="og:url" content="{url}play/">
<meta property="og:image" content="{COVER % g['slug']}">
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="any">
<style>{PLAY_CSS}{PLAY_EXTRA}</style>
</head>
<body class="playbody wide" style="--a:{g['accent']};--b:{g['accent2']}">
<div class="pbar">
  <a class="pbrand" href="/play/" aria-label="All games" title="All games"><i aria-hidden="true"></i><b>Arcade</b></a>
  <a class="pback pexit" href="/play/" aria-label="Exit to all games" title="Exit to all games (Esc)"><span aria-hidden="true">←</span><b>Exit</b></a>
  <div class="ptitle">{g['title']} <s>{g['own_tag']}</s></div>
  <div class="pactions">
    <button id="re" class="ico" type="button" title="Reload the game" aria-label="Reload">↺</button>
    <button id="fs" class="ico" type="button" title="Fullscreen" aria-label="Fullscreen">⛶</button>
  </div>
</div>

<div class="pshell">
  <div class="pstage bx">
    <a class="pfloat" href="/play/" aria-label="All games" title="All games"><i aria-hidden="true"></i><b>Arcade</b></a>
    <iframe class="bx-frame" src="/play/{g['slug']}/game/index.html" title="{g['title']}" allow="fullscreen; autoplay; clipboard-write; gamepad" loading="eager"></iframe>
    <div class="pload" aria-hidden="true"><span>Loading…</span></div>
  </div>
</div>

<script src="/play/points.js" defer></script>
<script src="/play/ratings.js" defer></script>
<script src="/play/player.js" defer></script>
<script>
(function(){{
  var st=document.querySelector('.pstage');if(!st)return;var f=st.querySelector('iframe');
  var v=st.querySelector('.pload');
  var off=function(){{if(!v)return;v.classList.add('off');setTimeout(function(){{if(v.parentNode)v.parentNode.removeChild(v)}},400)}};
  if(f){{f.addEventListener('load',function(){{setTimeout(off,600)}});setTimeout(off,40000);}}
  var fs=document.getElementById('fs'),shell=document.querySelector('.pshell');
  if(fs&&shell&&shell.requestFullscreen){{fs.addEventListener('click',function(){{document.fullscreenElement?document.exitFullscreen():shell.requestFullscreen().catch(function(){{}})}})}}
  var re=document.getElementById('re');
  if(re&&f){{re.addEventListener('click',function(){{f.src=f.src;}}) }}
  document.addEventListener('keydown',function(e){{if(e.key==='Escape'&&!document.fullscreenElement)location.href='/play/';}});
}})();
</script>
</body>
</html>
'''


def main():
    for g in GAMES:
        d = PLAY / g['slug']
        d.mkdir(parents=True, exist_ok=True)
        (d / 'index.html').write_text(landing(g), encoding='utf-8')
        pd = d / 'play'
        pd.mkdir(parents=True, exist_ok=True)
        (pd / 'index.html').write_text(play(g), encoding='utf-8')
        print('%-26s play/%s/ + play page' % (g['slug'], g['slug']))


if __name__ == '__main__':
    main()
