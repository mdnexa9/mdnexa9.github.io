#!/usr/bin/env python3
"""Import batch 8: ten more open-source browser games, three of them 3D.

The games come from six projects: mike007jd's voxel action (MIT), the three.js
first-person physics example (MIT), four LittleJS demos from KilledByAPixel
(MIT), Jake Gordon's Pong (MIT), henshmi's Classic Pool (MIT), dmcinnes' HTML5
Asteroids (MIT) and MahdiF's TapTapTap (MIT).

Everything is served from mdnexa.online: Three.js and the LittleJS engine are
vendored into the game folders, the Google Fonts, analytics and CDN links are
removed, and the games that only listen for a keyboard get tap-keys.js.

Run from the repository root:

    python3 .github/import-batch8.py
"""
import io
import pathlib
import re
import shutil
import tarfile
import urllib.request

ROOT = pathlib.Path('.').resolve()
PLAY = ROOT / 'play'
TMP = pathlib.Path('/tmp/batch8')
VENDOR = TMP / 'vendor'

THREE = 'https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js'

# slug -> (repo, pinned commit)
REPOS = {
    'voxel-musou': ('mike007jd/voxel-musou', 'aba5fb8f43b713e88e8ac3a3105e48f01941dc7f'),
    'cube-range': ('mrdoob/three.js', 'beab9e845f9e5ae11d648f55b24a0e910b56a85a'),
    'orb-island': ('KilledByAPixel/LittleJS', '39251f4219746fe1cd46bb34768a82a433bdc9f1'),
    'gem-shift': ('KilledByAPixel/LittleJS', '39251f4219746fe1cd46bb34768a82a433bdc9f1'),
    'paddle-duel': ('jakesgordon/javascript-pong', 'ca3240536e4f79ab7144388e56ed19de715b6662'),
    'classic-pool': ('henshmi/Classic-Pool-Game', 'f60e9b824648faabe1d931e9116b20333559da2a'),
    'asteroid-field': ('dmcinnes/HTML5-Asteroids', '930301cbda83ed3b120f64b801d937d077ee2da0'),
    'crate-climber': ('KilledByAPixel/LittleJS', '39251f4219746fe1cd46bb34768a82a433bdc9f1'),
    'brick-storm': ('KilledByAPixel/LittleJS', '39251f4219746fe1cd46bb34768a82a433bdc9f1'),
    'tap-tap-tap': ('MahdiF/taptaptap', 'da4b06a051c8ad1ddeb429232e56478f02811fb7'),
}

TITLE = {
    'voxel-musou': 'Voxel Musou', 'cube-range': 'Cube Range',
    'orb-island': 'Orb Island', 'gem-shift': 'Gem Shift',
    'paddle-duel': 'Paddle Duel', 'classic-pool': 'Classic Pool',
    'asteroid-field': 'Asteroid Field', 'crate-climber': 'Crate Climber',
    'brick-storm': 'Brick Storm', 'tap-tap-tap': 'Tap Tap Tap',
}

LICENSE = {
    'voxel-musou': ('MIT', 'mike007jd'), 'cube-range': ('MIT', 'the three.js authors'),
    'orb-island': ('MIT', 'KilledByAPixel'), 'gem-shift': ('MIT', 'KilledByAPixel'),
    'paddle-duel': ('MIT', 'Jake Gordon'), 'classic-pool': ('MIT', 'henshmi'),
    'asteroid-field': ('MIT', 'Doug McInnes'),
    'crate-climber': ('MIT', 'KilledByAPixel'), 'brick-storm': ('MIT', 'KilledByAPixel'),
    'tap-tap-tap': ('MIT', 'Mahdi F.'),
}

LICFILE = {
    'voxel-musou': 'LICENSE', 'cube-range': 'LICENSE', 'orb-island': 'LICENSE',
    'gem-shift': 'LICENSE', 'paddle-duel': 'LICENSE', 'classic-pool': 'LICENSE.txt',
    'asteroid-field': 'LICENSE', 'crate-climber': 'LICENSE', 'brick-storm': 'LICENSE',
    'tap-tap-tap': 'LICENSE',
}

# keyboard-only games: tap-keys.js is added and these action keys are listed
PAD = {
    'orb-island': 'Space',
    'paddle-duel': 'q,a,p,l,1',
    'asteroid-field': 'Space',
    'crate-climber': 'Space',
}

WHAT = {
    'voxel-musou': """- Copied the game page, its module sources and the local Three.js build it
  already ships with; nothing is fetched from another server.
- Left out the promotional GIF and MP4 in media/ (30 MB of trailer that the
  game never loads).""",
    'cube-range': """- Copied the three.js first-person example, the collision world it loads and the
  six addon modules it imports; Three.js and the addons are vendored into this
  folder, so the page opens no connection to another server.
- The import map now points at those local copies rather than the CDN.""",
    'orb-island': """- Copied the LittleJS 3D example and the engine bundle it needs; the engine is
  served from this folder instead of the repository's dist/ directory.
- Added tap-keys.js so the arrow keys and the jump key exist on a touch screen.""",
    'gem-shift': """- Copied the LittleJS match-3 example, its high-resolution sprite sheet and
  the engine module build it imports.
- The game already plays with a mouse or a finger, so no key pad is added.""",
    'paddle-duel': """- Copied the game page, the two scripts, the images and the four sounds. The
  tutorial sidebar around the canvas is hidden with one style rule so the page
  is the table, not the article about the table.
- Added tap-keys.js with the two players' keys and the start key.""",
    'classic-pool': """- Copied the page, its scripts, sprites and sounds. Everything it loads was
  already in the repository; nothing comes from a CDN.
- Added a touch bridge: a finger is turned into the mouse events the game
  already listens for, so the menus and the cue work on a phone.""",
    'asteroid-field': """- Copied the page, the game, its two sounds, jQuery and the bitmap font it
  draws the score with.
- Added tap-keys.js for the fire key; the game already draws its own on-screen
  thrust and turn buttons on touch devices.""",
    'crate-climber': """- Copied the platformer example with its level data and sprites, and the
  LittleJS module build it imports.
- Added tap-keys.js for the jump key.""",
    'brick-storm': """- Copied the breakout example with its sprites and the LittleJS module build
  it imports.
- The game already plays with a mouse or a finger, so no key pad is added.""",
    'tap-tap-tap': """- Copied the playable build with its icons, styles and sound effects.
- Removed the Google Fonts link, the Google Analytics tag and the absolute
  /favicons links, so the page opens no connection to another server.""",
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
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists():
        print('vendor', name, flush=True)
        with urllib.request.urlopen(url, timeout=180) as r:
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


def add_pad(slug, d):
    if slug not in PAD:
        return
    shutil.copy2(ROOT / 'arcade_games' / 'tap-keys.js', d / 'tap-keys.js')
    page = d / 'index.html'
    text = page.read_text(encoding='utf-8')
    tag = '<script src="tap-keys.js" data-keys="%s"></script>\n' % PAD[slug]
    if 'tap-keys.js' not in text:
        text = text.replace('</body>', tag + '</body>', 1)
        page.write_text(text, encoding='utf-8')


def credit(slug, src, d):
    repo, sha = REPOS[slug]
    lic, author = LICENSE[slug]
    found = src / LICFILE[slug]
    if not found.exists():
        raise SystemExit('%s: no licence file at %s' % (slug, LICFILE[slug]))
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
        "The author's own files, unbuilt where they shipped that way.",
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


# ---------------------------------------------------------------- builders

def build_voxel_musou():
    slug = 'voxel-musou'
    s, d = fetch(slug, *REPOS[slug]), dest(slug)
    for f in ('index.html', 'src', 'vendor'):
        cp(s, d, f)
    # The sound bank is baked at 48 kHz and the reverb impulse is built at that
    # rate, but a ConvolverNode refuses a buffer whose rate differs from the
    # context's -- and some machines run their context at 44.1 kHz whatever we
    # ask for, which made the game fail to boot with "Failed to load". Resample
    # the impulse to whatever rate the context actually picked.
    audio = d / 'src' / 'audio' / 'audio.js'
    text = audio.read_text(encoding='utf-8')
    text = text.replace(
        'const rev = ctx.createConvolver(); rev.buffer = makeIR();',
        'const rev = ctx.createConvolver(); rev.buffer = fitRate(makeIR(), ctx.sampleRate);')
    if 'function fitRate' not in text:
        text += '''
// Rebuild an impulse buffer at the context's own sample rate (linear interpolation).
function fitRate(buf, rate) {
  if (!buf || buf.sampleRate === rate) return buf;
  const out = new AudioBuffer({
    length: Math.max(1, Math.round(buf.duration * rate)),
    sampleRate: rate,
    numberOfChannels: buf.numberOfChannels,
  });
  for (let c = 0; c < buf.numberOfChannels; c++) {
    const src = buf.getChannelData(c), dst = out.getChannelData(c);
    for (let i = 0; i < dst.length; i++) {
      const at = i * src.length / dst.length;
      const j = Math.floor(at), t = at - j;
      dst[i] = (src[j] || 0) * (1 - t) + (src[j + 1] || 0) * t;
    }
  }
  return out;
}
'''
    audio.write_text(text, encoding='utf-8')
    credit(slug, s, d)


RAW = 'https://raw.githubusercontent.com/%s/%s/%s'


def raw(repo, sha, path):
    print('raw', repo, path, flush=True)
    with urllib.request.urlopen(RAW % (repo, sha, path), timeout=180) as r:
        return r.read()


def build_cube_range():
    slug = 'cube-range'
    repo, sha = REPOS[slug]
    d = dest(slug)
    page = raw(repo, sha, 'examples/games_fps.html').decode('utf-8')
    page = page.replace('"three": "../build/three.module.js"', '"three": "./three.module.js"')
    page = page.replace('"three/addons/": "./jsm/"', '"three/addons/": "./jsm/"')
    page = page.replace('</head>',
                        '<style>html,body{margin:0;height:100%;overflow:hidden}'
                        'canvas{display:block;width:100vw;height:100vh}</style></head>', 1)
    (d / 'index.html').write_text(page, encoding='utf-8')
    (d / 'models' / 'gltf').mkdir(parents=True, exist_ok=True)
    (d / 'models' / 'gltf' / 'collision-world.glb').write_bytes(
        raw(repo, sha, 'examples/models/gltf/collision-world.glb'))
    (d / 'main.css').write_bytes(raw(repo, sha, 'examples/main.css'))
    shutil.copy2(vendored('three-0.170.0.module.js', THREE), d / 'three.module.js')
    for rel in ('libs/stats.module.js', 'libs/lil-gui.module.min.js',
                'loaders/GLTFLoader.js', 'math/Octree.js', 'math/Capsule.js',
                'helpers/OctreeHelper.js', 'utils/BufferGeometryUtils.js'):
        src = vendored('jsm/' + rel.split('/')[-1],
                       'https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/' + rel)
        out = d / 'jsm' / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, out)
    src = TMP / 'three-src'
    src.mkdir(parents=True, exist_ok=True)
    (src / 'LICENSE').write_bytes(raw(repo, sha, 'LICENSE'))
    credit(slug, src, d)


def build_orb_island():
    slug = 'orb-island'
    s, d = fetch(slug, *REPOS[slug]), dest(slug)
    ex = s / 'examples' / '3d'
    for f in ('index.html', 'game.js', 'tiles.png'):
        cp(ex, d, f)
    shutil.copy2(s / 'dist' / 'littlejs.min.js', d / 'littlejs.js')
    page = d / 'index.html'
    text = page.read_text(encoding='utf-8')
    text = text.replace('../../dist/littlejs.js', 'littlejs.js')
    text = text.replace("buildText3D('LITTLEJS 3D'", "buildText3D('ORB ISLAND'")
    text = re.sub(r'<link rel=icon[^>]*>', '', text)
    page.write_text(text, encoding='utf-8')
    credit(slug, s, d)


def build_paddle_duel():
    slug = 'paddle-duel'
    s, d = fetch(slug, *REPOS[slug]), dest(slug)
    for f in ('index.html', 'game.js', 'pong.js', 'pong.css', 'images', 'sounds'):
        cp(s, d, f)
    page = d / 'index.html'
    text = page.read_text(encoding='utf-8')
    text = text.replace('<title>Pong!</title>', '<title>Paddle Duel</title>')
    style = ('<style>#sidebar{display:none!important}body{margin:0;background:#000;'
             'overflow:hidden}canvas{display:block;width:100vw;height:100vh}</style>')
    if '#sidebar{display:none' not in text:
        text = text.replace('</head>', style + '</head>', 1)
    page.write_text(text, encoding='utf-8')
    credit(slug, s, d)


POOL_TOUCH = """<script>
/* A finger is turned into the mouse events the game already listens for, so the
   menus and the cue work on a phone. Nothing in the game itself is changed. */
(function () {
  if (!('ontouchstart' in window)) return;
  function send(type, t) {
    var ev = new MouseEvent(type, {
      bubbles: true, cancelable: true, view: window,
      clientX: t.clientX, clientY: t.clientY, button: 0, buttons: type === 'mouseup' ? 0 : 1
    });
    Object.defineProperty(ev, 'which', { get: function () { return 1; } });
    (document.body || document).dispatchEvent(ev);
  }
  document.addEventListener('touchstart', function (e) {
    if (e.touches.length) { e.preventDefault(); send('mousemove', e.touches[0]); send('mousedown', e.touches[0]); }
  }, { passive: false });
  document.addEventListener('touchmove', function (e) {
    if (e.touches.length) { e.preventDefault(); send('mousemove', e.touches[0]); }
  }, { passive: false });
  document.addEventListener('touchend', function (e) {
    var t = e.changedTouches[0];
    if (t) { e.preventDefault(); send('mouseup', t); }
  }, { passive: false });
})();
</script>
"""


def build_classic_pool():
    slug = 'classic-pool'
    s, d = fetch(slug, *REPOS[slug]), dest(slug)
    for f in ('index.html', 'assets', 'css', 'script'):
        cp(s, d, f)
    page = d / 'index.html'
    text = page.read_text(encoding='utf-8')
    if 'touchstart' not in text:
        text = text.replace('</body>', POOL_TOUCH + '</body>', 1)
    page.write_text(text, encoding='utf-8')
    credit(slug, s, d)


def build_asteroid_field():
    slug = 'asteroid-field'
    s, d = fetch(slug, *REPOS[slug]), dest(slug)
    for f in ('index.html', 'game.js', 'ipad.js', 'jquery-1.4.1.min.js',
              'vector_battle_regular.typeface.js',
              '39459__THE_bizniss__laser.wav',
              '51467__smcameron__missile_explosion.wav'):
        cp(s, d, f)
    page = d / 'index.html'
    text = page.read_text(encoding='utf-8')
    if '<!doctype' not in text.lower():
        text = '<!doctype html>\n' + text
    if 'name="viewport"' not in text:
        text = text.replace('<head>',
                            '<head>\n<meta name="viewport" content="width=device-width,initial-scale=1">', 1)
    page.write_text(text, encoding='utf-8')
    credit(slug, s, d)


def build_littlejs_example(slug, folder):
    s, d = fetch(slug, *REPOS[slug]), dest(slug)
    cp(s / 'examples', d, folder)
    # flatten the example folder so index.html sits at the game root
    inner = d / folder
    for item in list(inner.iterdir()):
        shutil.move(str(item), str(d / item.name))
    inner.rmdir()
    shutil.copy2(s / 'dist' / 'littlejs.esm.min.js', d / 'littlejs.esm.js')
    for p in d.glob('*.js'):
        text = p.read_text(encoding='utf-8')
        if '../../dist/littlejs.esm.js' in text:
            p.write_text(text.replace('../../dist/littlejs.esm.js', './littlejs.esm.js'),
                         encoding='utf-8')
    page = d / 'index.html'
    text = page.read_text(encoding='utf-8')
    text = re.sub(r'<link rel=icon[^>]*>', '', text)
    page.write_text(text, encoding='utf-8')
    credit(slug, s, d)


def build_tap_tap_tap():
    slug = 'tap-tap-tap'
    s, d = fetch(slug, *REPOS[slug]), dest(slug)
    for item in (s / 'play').iterdir():
        t = d / item.name
        if item.is_dir():
            shutil.copytree(item, t)
        else:
            shutil.copy2(item, t)
    for name in ('favicons', 'images'):
        if (s / name).exists():
            shutil.copytree(s / name, d / name, dirs_exist_ok=True)
    page = d / 'index.html'
    text = page.read_text(encoding='utf-8')
    text = re.sub(r'\s*<link href="https://fonts\.googleapis\.com[^>]*>', '', text)
    text = re.sub(r'\s*<link[^>]*href="/favicons/[^>]*>', '', text)
    text = re.sub(r'\s*<script[^>]*googletagmanager[^>]*>\s*</script>', '', text)
    text = re.sub(r'\s*<script[^>]*googletagmanager[^>]*/>', '', text)
    # the analytics stub lives in its own inline script block; drop it whole
    text = re.sub(r'<script>\s*\(function\(w,d,s,l,i\).*?</script>\s*'
                  r'<script[^>]*googletagmanager[^>]*></script>\s*'
                  r'<script>.*?gtag\(.*?</script>', '', text, flags=re.S)
    page.write_text(text, encoding='utf-8')
    credit(slug, s, d)


BUILDERS = {
    'voxel-musou': build_voxel_musou,
    'cube-range': build_cube_range,
    'orb-island': build_orb_island,
    'gem-shift': lambda: build_littlejs_example('gem-shift', 'puzzle'),
    'paddle-duel': build_paddle_duel,
    'classic-pool': build_classic_pool,
    'asteroid-field': build_asteroid_field,
    'crate-climber': lambda: build_littlejs_example('crate-climber', 'platformer'),
    'brick-storm': lambda: build_littlejs_example('brick-storm', 'breakout'),
    'tap-tap-tap': build_tap_tap_tap,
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
