#!/usr/bin/env python3
"""Batch 15: REGOLITH, a lunar rover survey game in one browser tab.

REGOLITH - The Silence at Anaxagoras is winch's survey game: you drive MU-7
CASSIOPEIA, a six-wheel rover on the floor of the Anaxagoras basin at 73 north,
with a drive model that slips and digs, a ground-penetrating radar that draws
its returns into the terrain, a two-link sampling arm you aim yourself, and a
mission that ends with an answer about what the outpost was for.

It is plain ES modules with no build step, no npm install and no asset files;
every texture is drawn in code and every sound is synthesised. The only library
is three.js r160, vendored by the author, so the copy served here requests
nothing outside its own folder. MIT licensed. Keyboard and mouse, gamepad, and
twin thumbsticks with a button column on a touch screen.

It has no score to post, so the play page carries no leaderboard and hides the
overlay; the frame owns the stage exactly as it does for the other hosted games.
"""

from games import EN

# The full-bleed stage the batch 6-15 imports use: the iframe owns the frame on
# a phone, and the overlay (which this game has no score for) stays hidden.
CSS = """
.pstage.bx{background:#05060a;border-radius:22px;overflow:hidden}
.bx-frame{position:absolute;inset:0;width:100%;height:100%;border:0;display:block;background:#05060a}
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
    'regolith': ('https://github.com/winchxyz/moon-rover', 'winch',
                 'https://winchxyz.github.io/moon-rover/',
                 'f5f25ba6bf7477c612b408b265c9275a4fd1200d', 'MIT'),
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
        'ov_title': 'The end', 'ov_note': 'missions', 'again': 'Begin again',
        'howto_label': 'How to play',
        'tips_label': 'Tips that actually help',
        'faq_label': EN['faq_label'],
        'footer': ('%s is an open-source game by %s, %s licensed, served from this site. '
                   'Its licence text and a note on the build we serve are in '
                   'play/%s/game/.' % (kw['title'], author, lic, slug)),
        'scores_label': 'No score',
        'no_scores': True,
    })
    g.update(kw)
    return g


GAMES = [

    # ----------------------------------------------------------------- REGOLITH
    page(
        slug='regolith', title='REGOLITH', ratio='16/9',
        genre=['Driving', 'Survey', 'Sci-fi'], accent='#6fe3f5', accent2='#cfc6b8',
        kicker='A lunar rover survey sim \u00b7 one basin, five missions, something under the floor',
        meta_title='REGOLITH \u2014 a free 3D lunar rover game in the browser | MD Nexa',
        desc=('REGOLITH is a free 3D lunar rover survey game that runs in the browser: drive a '
              'six-wheel rover across the floor of the Anaxagoras basin, sweep the ground with '
              'radar, drill core samples and work out what happened to the outpost. Keyboard, '
              'gamepad or touch, no install, open source under the MIT licence and hosted here.'),
        og_title='REGOLITH \u2014 214 days of silence, and a basin to survey',
        og_desc='Drive a rover on the far side of the Moon, read the ground with radar, and drill what it finds. Free, in the browser, no install.',
        h1='REGOLITH',
        tagline='MU-7 Cassiopeia is 214 days late, the station is silent, and the ground is the only witness.',
        meta=['1 player', 'Keyboard, mouse, gamepad &amp; touch', '3D \u00b7 survey sim'],
        hero=('REGOLITH is a survey game rather than a race: the basin is 864 metres across, the '
              'rover is 900 kilos, and the point is to work out what happened at a station that '
              'stopped transmitting. You drive across a height field that deforms under the '
              'wheels \u2014 the ruts behind you are real, the wheels slip on a slope, and a rover '
              'left spinning in one spot will dig itself a hole 48 cm deep. Everything you do is '
              'measured rather than scripted: a 400 MHz ground-penetrating radar sweeps out from '
              'the rover and its returns are drawn into the terrain\u2019s own shading, so when the '
              'wavefront comes back with something in it, that object has a position and a depth '
              'and you can drive to it and drill it. The sampling arm is a two-link chain you aim '
              'yourself, the cores come out of the same height field the wheels drive on, and the '
              'five missions and twelve codex entries build an argument about the outpost rather '
              'than telling you a story. What makes it feel like a machine instead of a toy is the '
              'cockpit discipline: a power budget that actually runs down, thermal limits, a '
              'compass and a map you navigate by, and a signal delay setting that puts you where '
              'a Lunokhod driver actually sat. It is winch\u2019s game, MIT licensed, plain ES '
              'modules on a vendored three.js r160, and it loads nothing from outside this folder.'),
        hud=[],
        hint=('W A S D to drive, the mouse to look, G to sweep the radar, R to unfold the arm and '
              'drill, E to interact and Esc for the systems menu. On a phone, twin thumbsticks '
              'drive and look, with a column of buttons beside them.'),
        howto=[
            '<b>Begin the survey:</b> press BEGIN DESCENT on the title screen. Read the mission card, then press ACKNOWLEDGE \u2014 the objective always sits in the panel at the top left, and everything else on the screen is an instrument you can ignore until you need it.',
            '<b>Drive:</b> W and S for throttle and reverse, A and D to steer (they pivot on the spot when you are stopped), Space to brake. The wheels slip in loose regolith, so on a slope give it less throttle than you think you need. X rights the chassis if you roll it.',
            '<b>Read the ground:</b> G fires a radar sweep out to 78 metres. The returns are drawn into the terrain itself; whatever comes back with a marker is something buried, and the marker carries a depth. Drive to it, unfold the sampling arm with R, aim with W A S D and drill with the left mouse button.',
            '<b>Stay inside the envelope:</b> the power, thermal and integrity gauges in the bottom left are the real rules of the game. Solar array (T) and relay beacons (B) are how you keep the mission going when the pack runs down or the horizon cuts the signal.',
            '<b>On a phone:</b> twin thumbsticks drive and look, and the buttons beside them cover the radar, the arm, the drill, the array and the codex. The HUD button clears the instruments off the screen, and a landscape phone puts every button in one row between the sticks.',
            '<b>The codex is the story:</b> twelve entries, most of them sealed until you have been somewhere or drilled something. Tab opens it on a computer and the codex button opens it on a phone. Progress is saved in this browser, so RESUME SURVEY picks up where you stopped.',
        ],
        tips=[
            'Headphones. The audio is generated, not recorded, and the motor pitch and the grind under the wheels are the clearest signal you get about grip.',
            'Trust the radar over your eyes: the basin is deliberately low-contrast, and the sweep is what turns a flat grey plain into a map of things worth drilling.',
            'Watch the battery before you commit to a long run. Driving flat out across the basin is the fastest way to walk home at a crawl.',
            'If the page feels heavy, open SYSTEMS and turn the HUD size and the effects down \u2014 it is a WebGL2 game, and it scales to the phone in your hand rather than the desktop it was written on.',
            'Signal delay under SYSTEMS is the honest mode: it puts the lag of real lunar teleoperation between your input and the rover. Try it after your first mission, not during it.',
            'The camera only drifts back behind the rover after a few seconds without the mouse. If that is not what you want, CAMERA AUTO-CENTRE under SYSTEMS turns it off.',
        ],
        faq=[
            ('Is REGOLITH free?', 'Yes \u2014 free, no account, no install, and every file is served from mdnexa.online. It is MIT licensed open source, and the licence text travels with the game in play/regolith/game/.'),
            ('Who made it?', 'REGOLITH \u2014 The Silence at Anaxagoras is winch\u2019s game: code, shaders, textures, sound and the design of the basin. It is written as plain ES modules with a vendored three.js r160, and we serve their release at a pinned commit.'),
            ('What did you change?', 'Nothing. The game needs no build step and no asset files, so index.html, src/, assets/ and vendor/ are copied exactly as they are. Only the files the page never asks for \u2014 the README screenshots, the author\u2019s local static server and its package.json \u2014 are left out.'),
            ('Does it work on a phone?', 'Yes \u2014 twin thumbsticks to drive and look, with a column of buttons for the radar, the arm, the drill, the array and the codex, and a landscape phone lays the buttons in a row between the sticks. It is a WebGL2 game, so an older phone will run it at a lower frame rate.'),
            ('Do I need a good computer?', 'No. It loads about 380 KB compressed, uses only three.js, and every texture and sound is generated on the fly. A laptop with integrated graphics runs it; a phone runs it too, with the HUD turned down.'),
            ('How long is it?', 'Five missions and twelve codex entries, roughly an hour if you survey properly and drill everything the radar finds. FREE SURVEY on the title screen is there for when you would rather just drive.'),
        ],
        scores_note=('REGOLITH is a survey game, so there is no score to post: what it keeps is your '
                     'progress through the missions and the codex, saved in this browser by the '
                     'game itself.'),
        links=[('/play/almost-there/', 'Almost There'), ('/play/loststorm/', 'The Lost Storm'),
               ('/play/cinderwatch/', 'Cinderwatch'), ('/play/baron/', 'Baron'),
               ('/play/rainline/', 'Rainline'), ('/play/littlecity/', 'Little City')],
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
