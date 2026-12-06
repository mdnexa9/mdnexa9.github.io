#!/usr/bin/env python3
"""Import batch 7: ten more upstream games, pruned and credited.

Six of these repositories are written as tutorial pages with the whole game in one
HTML file, so they are copied rather than built. Two of them used to load a
library from a public CDN; that library is vendored into the game folder and the
tag is rewritten. The Google Fonts links go, the OGG copies of the music go
(MP3 stays), and the games that only speak keyboard get tap-keys.js so they can
be played on a phone.

Run from the repository root:

    python3 .github/import-batch7.py
"""
import io
import pathlib
import re
import shutil
import tarfile
import urllib.request

ROOT = pathlib.Path('.').resolve()
PLAY = ROOT / 'play'
TMP = pathlib.Path('/tmp/batch7')
VENDOR = TMP / 'vendor'

THREE = 'https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js'
JSZIP = 'https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js'

# slug -> (repo, pinned commit)
REPOS = {
    'outrun-racer': ('jakesgordon/javascript-racer', '3e8a060b5900755db27f899612a74a77427c853e'),
    'astray': ('wwwtyro/Astray', 'd3c4f61f2cbbe35752fbfa205f85a41d7f9fe0f0'),
    'block-out': ('janmagura/AI_3D_BlocksGame', 'f32e423a724bc4deccc28057cbca1bc6e99814d7'),
    'voxelcraft': ('bridge-mind/voxelcraft', '30e8a2a2f7c8be9450983fa1d57aa197e875faf6'),
    'dino-run': ('wayou/t-rex-runner', '5455bfa408ec6b707c7300ff194b7390733a766d'),
    'delta-strike': ('jakesgordon/javascript-delta', 'ef19b22f9afe7f6054dae3fbf7dc8a4510725c88'),
    'gauntlet': ('jakesgordon/javascript-gauntlet', '2f9020dc642ba3bf98fd20a5251bed5c9d84d924'),
    'tower-climb': ('jakesgordon/javascript-tower-platformer', 'd242450d05af9e43c5901f8797935228d5f8ee6b'),
    'snakes': ('jakesgordon/javascript-snakes', '4ed98daa36d1c219576dabd3e67bc19236ab2b0b'),
    'blockrain': ('Aerolab/blockrain.js', 'ba6d4192370d2ce4f75ce31796f345eb5711b489'),
}

LICENSE = {
    'outrun-racer': ('MIT', 'Jake Gordon'), 'astray': ('Unlicense', 'wwwtyro'),
    'block-out': ('MIT', 'Jan Magura'), 'voxelcraft': ('MIT', 'bridge-mind'),
    'dino-run': ('BSD 3-Clause', 'the Chromium team'), 'delta-strike': ('MIT', 'Jake Gordon'),
    'gauntlet': ('MIT', 'Jake Gordon'), 'tower-climb': ('MIT', 'Jake Gordon'),
    'snakes': ('MIT', 'Jake Gordon'), 'blockrain': ('MIT', 'Aerolab'),
}

TITLE = {
    'outrun-racer': 'Outrun Racer', 'astray': 'Astray', 'block-out': 'Block Out',
    'voxelcraft': 'Voxelcraft', 'dino-run': 'Dino Run', 'delta-strike': 'Delta Strike',
    'gauntlet': 'Gauntlet', 'tower-climb': 'Tower Climb', 'snakes': 'Snakes',
    'blockrain': 'Blockrain',
}

# games that only listen for keyboard events: the pad is added, and its action
# keys are listed here
PAD = {
    'outrun-racer': 'Space',
    'delta-strike': 'Space',
    'gauntlet': 'Space,1,2,3,4',
    'tower-climb': 'Space',
    'snakes': 'Enter',
}

WHAT = {
    'outrun-racer': """- Copied the final demo page (v4.final.html) as index.html, with the library
  files it loads (common.js, stats.js, common.css) and its images and music, and
  hid the tutorial furniture (the demo-stage menu, the resolution and lane
  pickers, the FPS counter) with one style rule so the page is the game.
- Removed the OGG copy of the theme; the MP3 is kept and plays instead.""",
    'astray': """- Copied the game page and the four libraries it loads from its own folder
  (Three.js, Box2D, jQuery, keyboard.js). Nothing is fetched from a CDN.""",
    'block-out': """- Vendored Three.js r128 into the folder and pointed the page's script tag at
  the local copy instead of cdnjs.
- Removed the Google Fonts link; the page now uses the system font stack.""",
    'voxelcraft': """- Vendored Three.js r128 and JSZip into the folder and pointed the page at the
  local copies instead of cdnjs.""",
    'dino-run': """- Kept the runner, its sprite sheets and its stylesheet; dropped the README GIF
  gallery, which is documentation rather than game art.
- Removed the Google Fonts link for Open Sans; the stylesheet falls back to the
  system sans font.""",
    'delta-strike': """- Removed the Google Fonts link and kept the MP3 copies of the music and effects
  (the OGG duplicates are gone, so the folder is half the size).
- Added tap-keys.js: an on-screen pad that sends the arrow and fire keys, because
  the game only listens for a keyboard.""",
    'gauntlet': """- Removed the Google Fonts link and kept the MP3 copies of the music and effects.
- Added tap-keys.js with the four arrows, attack and the four class keys.
- Left the levels, tiles and character sprites exactly as the author shipped them.""",
    'tower-climb': """- Removed the Google Fonts link from the page.
- Added tap-keys.js for left, right and jump.""",
    'snakes': """- Hosted the minified single-player build (snakes.min.js and snakes.min.css) with
  its sprites and MP3 sound effects; the packaged Chrome-app copies are not here.
- Added tap-keys.js with the four directions and Enter for the menu.""",
    'blockrain': """- Copied the demo build with its own jQuery, themes and images; nothing is loaded
  from a CDN, and the demo page's Google Fonts link is removed.""",
}


def fetch(slug, repo, sha):
    dest = TMP / slug
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    url = 'https://codeload.github.com/%s/tar.gz/%s' % (repo, sha)
    print('fetch', url, flush=True)
    with urllib.request.urlopen(url, timeout=180) as r:
        data = r.read()
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as tar:
        for member in tar.getmembers():
            head = member.name.split('/', 1)[-1]
            if not head or member.name == head:
                continue
            member.name = head
            tar.extract(member, dest)
    return dest


def vendored(name, url):
    VENDOR.mkdir(parents=True, exist_ok=True)
    p = VENDOR / name
    if not p.exists():
        print('vendor', name, flush=True)
        with urllib.request.urlopen(url, timeout=120) as r:
            p.write_bytes(r.read())
    return p


def dest(slug):
    d = PLAY / slug / 'game'
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    return d


def cp(src, d, rel, new=None):
    s = src / rel
    t = d / (new or rel)
    t.parent.mkdir(parents=True, exist_ok=True)
    if s.is_dir():
        shutil.copytree(s, t)
    else:
        shutil.copy2(s, t)


def strip_fonts(p):
    text = p.read_text(encoding='utf-8')
    lines = text.splitlines(True)
    out = [l for l in lines if 'fonts.googleapis.com' not in l and 'fonts.gstatic.com' not in l]
    if len(out) != len(lines):
        p.write_text(''.join(out), encoding='utf-8')


def drop_ogg(root):
    for p in root.rglob('*.ogg'):
        p.unlink()


def add_pad(slug, d):
    if slug not in PAD:
        return
    src = ROOT / 'arcade_games' / 'tap-keys.js'
    shutil.copy2(src, d / 'tap-keys.js')
    page = d / 'index.html'
    text = page.read_text(encoding='utf-8')
    tag = '<script src="tap-keys.js" data-keys="%s"></script>\n' % PAD[slug]
    if 'tap-keys.js' not in text:
        text = text.replace('</body>', tag + '</body>', 1)
        page.write_text(text, encoding='utf-8')


def credit(slug, src, d):
    repo, sha = REPOS[slug]
    lic, author = LICENSE[slug]
    found = None
    for name in ('LICENSE', 'LICENSE.txt', 'LICENSE.md', 'license', 'License.md', 'Copyright'):
        p = src / name
        if p.exists():
            found = p
            break
    if found is None:
        raise SystemExit('%s: no licence file in the repository' % slug)
    shutil.copy2(found, d / ('LICENSE-' + slug + '.txt'))
    text = [
        '%s - hosted copy' % TITLE[slug],
        '',
        'Upstream: %s' % repo,
        'Commit:   %s' % sha,
        'Author:   %s' % author,
        'Licence:  %s (see LICENSE-%s.txt in this folder)' % (lic, slug),
        '',
        'What is in this folder',
        '----------------------',
        "The author's own files, unbuilt and unminified where they shipped that way.",
        'The game, its art, its sound and its code are theirs.',
        '',
        'What we changed',
        '---------------',
        WHAT[slug],
        '',
        'The game draws everything it needs from this folder, so nothing is fetched',
        'from another server at play time.',
        '',
    ]
    (d / 'CREDITS.txt').write_text('\n'.join(text), encoding='utf-8')


def build_outrun():
    slug = 'outrun-racer'
    s, d = fetch(slug, *REPOS[slug]), dest(slug)
    for f in ('LICENSE', 'common.css', 'common.js', 'stats.js', 'images', 'music/racer.mp3'):
        cp(s, d, f)
    cp(s, d, 'v4.final.html', 'index.html')
    page = d / 'index.html'
    text = page.read_text(encoding='utf-8')
    text = text.replace('<source src="music/racer.ogg">', '')
    if 'game-only' not in text:
        text = text.replace('</head>',
                            '  <style id="game-only">\n'
                            '  #controls,#stats,#fps,#instructions{display:none!important}\n'
                            '  body{background:#000;margin:0;padding:0;overflow:hidden}\n'
                            '  #racer{margin:0 auto}\n'
                            '  </style>\n</head>', 1)
    page.write_text(text, encoding='utf-8')
    drop_ogg(d)
    credit(slug, s, d)


def build_astray():
    slug = 'astray'
    s, d = fetch(slug, *REPOS[slug]), dest(slug)
    for f in ('License.md', 'index.html', 'Three.js', 'keyboard.js', 'jquery.js',
              'maze.js', 'Box2dWeb.min.js', 'ball.png', 'brick.png', 'concrete.png'):
        cp(s, d, f)
    credit(slug, s, d)


def build_blockout():
    slug = 'block-out'
    s, d = fetch(slug, *REPOS[slug]), dest(slug)
    cp(s, d, 'LICENSE')
    cp(s, d, 'game.js')
    shutil.copy2(vendored('three.min.js', THREE), d / 'three.min.js')
    text = (s / 'index.html').read_text(encoding='utf-8')
    text = text.replace(THREE, 'three.min.js')
    text = re.sub(r'\s*<link href="https://fonts\.googleapis\.com[^>]*>', '', text)
    (d / 'index.html').write_text(text, encoding='utf-8')
    credit(slug, s, d)


def build_voxelcraft():
    slug = 'voxelcraft'
    s, d = fetch(slug, *REPOS[slug]), dest(slug)
    cp(s, d, 'LICENSE')
    shutil.copy2(vendored('three.min.js', THREE), d / 'three.min.js')
    shutil.copy2(vendored('jszip.min.js', JSZIP), d / 'jszip.min.js')
    text = (s / 'index.html').read_text(encoding='utf-8')
    text = text.replace(THREE, 'three.min.js').replace(JSZIP, 'jszip.min.js')
    (d / 'index.html').write_text(text, encoding='utf-8')
    credit(slug, s, d)


def build_dino():
    slug = 'dino-run'
    s, d = fetch(slug, *REPOS[slug]), dest(slug)
    for f in ('LICENSE', 'index.html', 'index.css', 'index.js',
              'assets/default_100_percent', 'assets/default_200_percent'):
        cp(s, d, f)
    strip_fonts(d / 'index.html')
    credit(slug, s, d)


def build_delta():
    slug = 'delta-strike'
    s, d = fetch(slug, *REPOS[slug]), dest(slug)
    for f in ('LICENSE', 'index.html', 'css', 'js', 'images', 'sounds'):
        cp(s, d, f)
    drop_ogg(d)
    strip_fonts(d / 'index.html')
    credit(slug, s, d)


def build_gauntlet():
    slug = 'gauntlet'
    s, d = fetch(slug, *REPOS[slug]), dest(slug)
    for f in ('LICENSE', 'index.html', 'css', 'js', 'images', 'levels', 'sounds'):
        cp(s, d, f)
    drop_ogg(d)
    strip_fonts(d / 'index.html')
    credit(slug, s, d)


def build_tower():
    slug = 'tower-climb'
    s, d = fetch(slug, *REPOS[slug]), dest(slug)
    for f in ('license', 'index.html', 'js', 'images', 'levels'):
        cp(s, d, f)
    strip_fonts(d / 'index.html')
    credit(slug, s, d)


def build_snakes():
    slug = 'snakes'
    s, d = fetch(slug, *REPOS[slug]), dest(slug)
    for f in ('LICENSE', 'index.html', 'snakes.min.js', 'snakes.min.css', 'images',
              'sounds', 'fonts'):
        cp(s, d, f)
    drop_ogg(d)
    credit(slug, s, d)


def build_blockrain():
    slug = 'blockrain'
    s, d = fetch(slug, *REPOS[slug]), dest(slug)
    for f in ('LICENSE.txt', 'demo.html', 'assets', 'src'):
        cp(s, d, f)
    cp(s, d, 'demo.html', 'index.html')
    strip_fonts(d / 'index.html')
    credit(slug, s, d)


BUILDERS = {
    'outrun-racer': build_outrun, 'astray': build_astray, 'block-out': build_blockout,
    'voxelcraft': build_voxelcraft, 'dino-run': build_dino,
    'delta-strike': build_delta, 'gauntlet': build_gauntlet,
    'tower-climb': build_tower, 'snakes': build_snakes, 'blockrain': build_blockrain,
}


def main():
    TMP.mkdir(parents=True, exist_ok=True)
    for slug in REPOS:
        BUILDERS[slug]()
        add_pad(slug, PLAY / slug / 'game')
    for slug in REPOS:
        d = PLAY / slug / 'game'
        size = sum(f.stat().st_size for f in d.rglob('*') if f.is_file())
        print('%-14s %7.2f MB' % (slug, size / 1048576.0), flush=True)


if __name__ == '__main__':
    main()
