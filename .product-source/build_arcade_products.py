#!/usr/bin/env python3
"""Build the source packages, README/licence files and 1280x720 covers
for the new MD Nexa arcade games (Level Liar, Tiny Planet, ECHO: Survivors,
ECHO: Cosmos) and the two bundles."""
import os, shutil, zipfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
PKG = os.path.join(ROOT, '.product-source', 'packages')
COVERS = os.path.join(ROOT, 'assets', 'covers')

LICENCE = """{title} — commercial licence
© 2026 MD Nexa

You may:
- ship this game inside any number of apps, sites and pages of your own, for you
  or for clients, free or paid, with ads or without;
- edit, rebrand, retheme, translate and extend the file however you like;
- keep using the game after this licence ends.

You may not:
- resell, sublicense or give away the game file itself, edited or not;
- publish the file, or a close copy of it, as your own game, template or
  source product;
- include it in a bundle, course or template library you sell.

No warranty. The game is provided as is.

Support: mdnexa9@gmail.com
"""

GAMES = {
    'level-liar': dict(
        title='Level Liar',
        accent=(255, 77, 109),
        sub='100 trap rooms in one HTML file',
        kb=119,
        readme="""Level Liar — a 100-room trap platformer in one HTML file
MD Nexa · support: mdnexa9@gmail.com

WHAT THIS IS
One file, index.html (about 120 KB). Open it in any modern browser and the game
runs. No server, no build step, no npm, no account, no tracking, no network
call. It works offline, on a desktop and on a phone.

THE GAME
Every room shows you one thing and does another: the floor collapses, spikes
drop from the ceiling, the exit slides away and some signs lie. There are 100
rooms in ten chapters, a room select, a pause menu and a death counter per run.
Every jump is one full jump, so a tap and a long press give the same arc.

Controls
  Left / Right or A / D   move
  Space or Up             jump
  R                       restart the room
  Phone                   on-screen pad: left, right, jump
  Esc / P                 pause menu

HOW TO EDIT
The game is plain HTML, CSS and JavaScript inside index.html. The room list is
the LEVELS array in the script near the bottom of the file (search for
"const LEVELS"); each room is a small block of text that draws walls, spikes,
the door and the trick it plays. The colours sit in the :root block at the top
of the <style> tag. Save the file and reload the page.

LICENCE
See LICENSE.txt. Use the game in your own apps and sites, including paid ones.
Do not resell or republish the game file itself.

Play it free: https://mdnexa.online/play/level-liar/
"""),
    'tiny-planet': dict(
        title='Tiny Planet',
        accent=(120, 220, 255),
        sub='A 3D planet runner in one HTML file',
        kb=21,
        readme="""Tiny Planet — a 3D endless runner on a small planet, one HTML file
MD Nexa · support: mdnexa9@gmail.com

WHAT THIS IS
One file, index.html (about 21 KB). Open it in any modern browser and the game
runs. No server, no build step, no npm, no account, no tracking, no network
call. It works offline, on a desktop and on a phone.

THE GAME
A WebGL endless runner played on the outside of a tiny sphere. The planet turns
under the runner, so the road climbs, drops and wraps around the horizon. Jump
the ridges and spikes, collect crystals, and every ten crystals charges a
shield that absorbs one hit. The speed climbs the longer you stay alive. Best
score stays in the browser.

Controls
  Left / Right or A / D   turn the runner around the planet (short taps)
  Up or Space             jump (only when on the ground)
  Phone                   on-screen left, right and jump buttons
  M                       mute / unmute

HOW TO EDIT
The game is plain HTML, CSS and JavaScript inside index.html. The tuning
numbers sit in the "constants" block near the top of the <script> tag
(search for "constants"): speed, jump height, spike and gem spacing, and the
palette for each world. Save the file and reload the page.

LICENCE
See LICENSE.txt. Use the game in your own apps and sites, including paid ones.
Do not resell or republish the game file itself.

Play it free: https://mdnexa.online/play/tiny-planet/
"""),
    'echo-survivors': dict(
        title='ECHO: Survivors',
        accent=(56, 232, 255),
        sub='Neon survival arena in one HTML file',
        kb=33,
        readme="""ECHO: Survivors — a neon survival arena in one HTML file
MD Nexa · support: mdnexa9@gmail.com

WHAT THIS IS
One file, index.html (about 33 KB). Open it in any modern browser and the game
runs. No server, no build step, no npm, no account, no tracking, no network
call. It works offline, on a desktop and on a phone.

THE GAME
A top-down survival arena. You drag a small neon ship; it fires on its own at
the nearest enemy. The swarm gets harder every 45 seconds and drops health,
weapon crates, overcharge, shields, bombs, freeze and magnets. The sonar pulse
pushes the whole swarm back. Between runs you spend gold in the upgrade shop,
pick new weapons and chase a shareable score. A daily challenge gives every
player the same seed for the day.

Controls
  Drag, or WASD / arrow keys   move (the ship aims and fires itself)
  Space or PULSE button        sonar pulse
  Phone                        drag to move, on-screen pulse button

HOW TO EDIT
The game is plain HTML, CSS and JavaScript inside index.html: a 2D canvas with
sound from the browser audio engine. The balance numbers sit in the game block
near the top of the <script> tag (search for "---------- game ----------").
The share text and link are in the share function near the end; change
"mdnexa.online" there to your own site. Save the file and reload the page.

LICENCE
See LICENSE.txt. Use the game in your own apps and sites, including paid ones.
Do not resell or republish the game file itself.

Play it free: https://mdnexa.online/play/echo-survivors/
"""),
    'echo-cosmos': dict(
        title='ECHO: Cosmos',
        accent=(160, 107, 255),
        sub='Planet merge puzzle in one HTML file',
        kb=409,
        readme="""ECHO: Cosmos — a planet merge puzzle in one HTML file
MD Nexa · support: mdnexa9@gmail.com

WHAT THIS IS
One file, index.html (about 410 KB). Open it in any modern browser and the game
runs. No server, no build step, no npm, no account, no tracking, no network
call. It works offline, on a desktop and on a phone.

THE GAME
A merge puzzle played inside a glass jar. Drop planets from the top; two of the
same kind that touch merge into the next one up the scale, from stardust to
the Sun. Chain combos, use comets and black holes, keep the pile below the
line. There is a daily challenge, themes and a shareable score.

Controls
  Move the pointer / finger   aim the drop
  Click / tap                 drop the planet
  Keyboard                    arrows and Enter
  Phone                       tap to drop

HOW TO EDIT
The game is plain HTML, CSS and JavaScript inside index.html: a 2D canvas with
layered synthesized sound. The eleven planets and their sizes and points are in
the RD / PTS / NM arrays near the top of the sound section (search for
"planets (index 0 = comet wildcard)"). The share link "mdnexa.online" is in the
share function near the end; change it to your own site. Save and reload.

Sound credit: the instrument samples are from the FluidR3_GM soundfont by
Frank Wen, CC BY 3.0, as noted in the file header (github.com/gleitz/midi-js-soundfonts).

LICENCE
See LICENSE.txt. Use the game in your own apps and sites, including paid ones.
Do not resell or republish the game file itself.

Play it free: https://mdnexa.online/play/echo-cosmos/
"""),
}

BUNDLES = {
    'echo-universe-bundle': dict(
        title='ECHO Universe Bundle',
        sub='ECHO + ECHO: Survivors + ECHO: Cosmos · source included',
        games=['echo-cosmos', 'echo-survivors'],
        extra_parent='echo',
        accent=(56, 232, 255),
    ),
    'arcade-source-bundle': dict(
        title='MD Nexa Arcade Bundle',
        sub='Level Liar + Tiny Planet + ECHO: Survivors + ECHO: Cosmos',
        games=['level-liar', 'tiny-planet', 'echo-survivors', 'echo-cosmos'],
        accent=(255, 172, 77),
    ),
}


def font(size):
    return ImageFont.load_default(size=size)


def cover_for_game(slug, title, sub, accent, out):
    src = os.path.join(ROOT, 'play', 'covers', slug + '.jpg')
    W, H = 1280, 720
    bg = Image.open(src).convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(26))
    dark = Image.new('RGB', (W, H), (6, 7, 18))
    bg = Image.blend(bg, dark, 0.62)
    # accent glow on the left
    glow = Image.new('RGB', (W, H), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-220, -120, 640, 620), fill=tuple(int(c * 0.35) for c in accent))
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    bg = Image.blend(bg, Image.blend(bg, glow, 0.55), 0.5)

    art = Image.open(src).convert('RGB').resize((512, 512), Image.LANCZOS)
    mask = Image.new('L', (512, 512), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 511, 511), radius=44, fill=255)
    ax, ay = 704, 104
    # shadow
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((ax + 8, ay + 20, ax + 520, ay + 532), radius=48, fill=(0, 0, 0, 170))
    sh = sh.filter(ImageFilter.GaussianBlur(24))
    bg = Image.alpha_composite(bg.convert('RGBA'), sh).convert('RGB')
    bg.paste(art, (ax, ay), mask)
    d = ImageDraw.Draw(bg)
    # cover border
    for i in range(3):
        d.rounded_rectangle((ax - i, ay - i, ax + 511 + i, ay + 511 + i), radius=44 + i, outline=(255, 255, 255, 40))

    # left text
    d.rectangle((72, 132, 78, 168), fill=accent)
    d.text((96, 134), 'MD NEXA ARCADE  ·  SOURCE INCLUDED', font=font(22), fill=(226, 230, 255))
    # title wrapped to 600px
    words, lines, line = title.split(), [], ''
    for w in words:
        test = (line + ' ' + w).strip()
        if d.textlength(test, font=font(92)) > 600 and line:
            lines.append(line); line = w
        else:
            line = test
    lines.append(line)
    y = 222
    for ln in lines:
        d.text((70, y), ln, font=font(92), fill=(255, 255, 255))
        y += 104
    # subtitle wrapped
    words, slines, line = sub.split(), [], ''
    for w in words:
        test = (line + ' ' + w).strip()
        if d.textlength(test, font=font(30)) > 600 and line:
            slines.append(line); line = w
        else:
            line = test
    slines.append(line)
    y += 10
    for ln in slines:
        d.text((72, y), ln, font=font(30), fill=(200, 206, 235))
        y += 40
    d.text((72, 628), 'Play free: mdnexa.online/play/' + slug + '/', font=font(26), fill=tuple(min(255, c + 60) for c in accent))
    bg.save(out, 'JPEG', quality=88, optimize=True)


def cover_for_bundle(slug, b):
    W, H = 1280, 720
    bg = Image.new('RGB', (W, H), (7, 8, 20))
    gd = ImageDraw.Draw(bg)
    accent = b['accent']
    gd.ellipse((-250, -180, 720, 700), fill=tuple(int(c * 0.30) for c in accent))
    gd.ellipse((620, 320, 1500, 1100), fill=tuple(int(c * 0.16) for c in accent))
    bg = bg.filter(ImageFilter.GaussianBlur(110))
    d = ImageDraw.Draw(bg)
    d.rectangle((72, 132, 78, 168), fill=accent)
    d.text((96, 134), 'MD NEXA ARCADE  ·  BUNDLE', font=font(22), fill=(226, 230, 255))
    words, lines, line, y = b['title'].split(), [], '', 190
    for w in words:
        test = (line + ' ' + w).strip()
        if d.textlength(test, font=font(80)) > 1140 and line:
            lines.append(line); line = w
        else:
            line = test
    lines.append(line)
    for ln in lines:
        d.text((70, y), ln, font=font(80), fill=(255, 255, 255)); y += 92
    words, slines, line = b['sub'].split(), [], ''
    for w in words:
        test = (line + ' ' + w).strip()
        if d.textlength(test, font=font(30)) > 1120 and line:
            slines.append(line); line = w
        else: line = test
    slines.append(line)
    y += 8
    for ln in slines:
        d.text((72, y), ln, font=font(30), fill=(205, 212, 240)); y += 40
    # tiles
    names = b['games']
    size = 160
    gap = 26
    total = len(names) * size + (len(names) - 1) * gap
    x = (W - total) // 2
    ty = 496
    mask = Image.new('L', (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), radius=28, fill=255)
    for i, g in enumerate(names):
        tile = Image.open(os.path.join(ROOT, 'play', 'covers', g + '.jpg')).convert('RGB').resize((size, size), Image.LANCZOS)
        bg.paste(tile, (x + i * (size + gap), ty), mask)
    d.text((72, 676), 'Try every game free at mdnexa.online/play/', font=font(24), fill=tuple(min(255, c + 70) for c in accent))
    bg.save(os.path.join(COVERS, slug + '.jpg'), 'JPEG', quality=88, optimize=True)


def zip_dir(src_dir, out_zip, arc):
    with zipfile.ZipFile(out_zip, 'w', zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(src_dir):
            for f in sorted(files):
                p = os.path.join(root, f)
                z.write(p, os.path.join(arc, os.path.relpath(p, src_dir)))


def main():
    os.makedirs(PKG, exist_ok=True)
    os.makedirs(COVERS, exist_ok=True)
    for slug, g in GAMES.items():
        d = os.path.join(PKG, slug)
        if os.path.isdir(d):
            shutil.rmtree(d)
        os.makedirs(d)
        shutil.copyfile(os.path.join(ROOT, 'play', slug, 'game', 'index.html'), os.path.join(d, 'index.html'))
        with open(os.path.join(d, 'README.txt'), 'w') as f:
            f.write(g['readme'])
        with open(os.path.join(d, 'LICENSE.txt'), 'w') as f:
            f.write(LICENCE.format(title=g['title']))
        z = os.path.join(PKG, 'md-nexa-%s-v1.0.zip' % slug)
        zip_dir(d, z, 'md-nexa-' + slug)
        cover_for_game(slug, g['title'], g['sub'], g['accent'], os.path.join(COVERS, slug + '.jpg'))
        print('game', slug, os.path.getsize(z), 'bytes')
    # bundle zips (all games + one shared readme + licence)
    for bslug, b in BUNDLES.items():
        d = os.path.join(PKG, bslug)
        if os.path.isdir(d):
            shutil.rmtree(d)
        os.makedirs(d)
        for gslug in b['games']:
            sub = os.path.join(d, gslug)
            shutil.copytree(os.path.join(PKG, gslug), sub)
        if 'extra_parent' in b:
            p = os.path.join(d, 'echo')
            os.makedirs(p)
            shutil.copyfile(os.path.join(ROOT, '.product-source', 'echo', 'zip', 'index.html'), os.path.join(p, 'index.html'))
            with open(os.path.join(p, 'README.txt'), 'w') as f:
                f.write("ECHO — a 3D sonar horror game in one HTML file\nMD Nexa · support: mdnexa9@gmail.com\n\n"
                        "One file, index.html (about 1.5 MB with Three.js inside). Open it in any modern browser; "
                        "no server, no build step, no network call. Controls: WASD/arrows move, mouse look, Space or click sonar ping, "
                        "Q shoot, F or right click decoy, Shift sneak. Phone: left thumb moves, right thumb looks, buttons bottom right.\n\n"
                        "Settings sit on one line near the top of the game code: life=3, dc=3, need=3, G=27, and the field of view in "
                        "new THREE.PerspectiveCamera(75,1,.05,80).\n\nThree.js is bundled under the MIT licence.\n"
                        "Play it free: https://mdnexa.online/play/echo/\n")
            with open(os.path.join(p, 'LICENSE.txt'), 'w') as f:
                f.write(open(os.path.join(ROOT, '.product-source', 'echo', 'LICENSE.txt')).read())
        with open(os.path.join(d, 'README.txt'), 'w') as f:
            f.write("%s\nMD Nexa · support: mdnexa9@gmail.com\n\n" % b['title'] + b['sub'] + "\n\n")
            for gslug in b['games']:
                f.write("== %s ==\n" % GAMES[gslug]['title'] + GAMES[gslug]['readme'] + "\n")
            if 'extra_parent' in b:
                f.write("== ECHO — 3D sonar horror game ==\nSee echo/README.txt inside this bundle.\n\n")
            f.write("LICENCE\nEvery game in this bundle is covered by LICENSE.txt in its own folder: use the games in your own "
                    "apps and sites, including paid ones; do not resell or republish the game files themselves.\n")
        z = os.path.join(PKG, 'md-nexa-%s-v1.0.zip' % bslug)
        zip_dir(d, z, 'md-nexa-' + bslug)
        cover_for_bundle(bslug, b)
        print('bundle', bslug, os.path.getsize(z), 'bytes')


if __name__ == '__main__':
    main()
