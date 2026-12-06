#!/usr/bin/env python3
"""Import batch 6: ten upstream games, built from their own sources.

Every game here is fetched from its repository at a pinned commit, built the way
its own project builds (a vite build for the seven from Bles Software; nothing
at all for lumen-isles, HexGL and Tower Game, which ship runnable files), copied
into play/<slug>/game/ and credited. Nothing is downloaded by the site at
runtime.

Run from the repository root inside GitHub Actions:

    python3 .github/import-batch6.py
"""
import io
import pathlib
import re
import shutil
import subprocess
import tarfile
import urllib.request

ROOT = pathlib.Path('.').resolve()
PLAY = ROOT / 'play'
TMP = pathlib.Path('/tmp/batch6')

# slug -> (repo, commit, branch)
VITE = {
    'sunforge': ('stas4000/sunforge', '40eb71dcd3e904233a3e489cf7c96990bbb585e2', 'main'),
    'ring-battle': ('stas4000/ring-battle', '84a2c98b07a5ad1d69fb83cfd0f2300f9bdb3f00', 'main'),
    'voidsea': ('stas4000/voidsea-odyssey', '1aa4634e643f4bd32be5f16b215e16f16f2cfdd8', 'main'),
    'tropical-island': ('stas4000/tropical-island', '44a04b6f1e681d503a543acec03fd56fb03b5917', 'main'),
    'skyline': ('stas4000/skyline-flight-simulator', '76b6df6a0dc9f019ecd5c0fcc0c8fb73f2ae0837', 'main'),
    'air-war': ('stas4000/aircraft-war-simulation', '141dd0296fac10c91b1eae5c81954c1e1205ee2e', 'main'),
    'luminous-lake': ('stas4000/luminous-lake', '77cfe63aa78e7aa4e9b5937f8ac64066f8fb1304', 'main'),
}

STATIC = {
    'lumen-isles': ('stas4000/lumen-isles', 'fa667b0c40d6952e2350c92a1577a2538f9656a9', 'main'),
    'hexgl': ('BKcore/HexGL', '6addc95a2fce3bf05f4d751823cc054c61a16d68', 'master'),
    'tower-game': ('iamkun/tower_game', 'c6fa84afe179b661fa71cf7cc8788d0c47ca2875', 'master'),
}

AUTHOR = {
    'sunforge': 'Stas Sorokin (Bles Software) - https://bles-software.com',
    'ring-battle': 'Stas Sorokin (Bles Software) - https://bles-software.com',
    'voidsea': 'Stas Sorokin (Bles Software) - https://bles-software.com',
    'tropical-island': 'Stas Sorokin (Bles Software) - https://bles-software.com',
    'skyline': 'Stas Sorokin (Bles Software) - https://bles-software.com',
    'air-war': 'Stas Sorokin (Bles Software) - https://bles-software.com',
    'lumen-isles': 'Stas Sorokin (Bles Software) - https://bles-software.com',
    'luminous-lake': 'Stas Sorokin (Bles Software) - https://bles-software.com',
    'hexgl': 'Thibaut Despoulain - https://bkcore.com',
    'tower-game': 'iamkun and contributors',
}

TITLE = {
    'sunforge': 'Sunforge', 'ring-battle': 'Ring Battle', 'voidsea': 'Voidsea Odyssey',
    'tropical-island': 'Tropical Island', 'skyline': 'Skyline',
    'air-war': 'Aircraft War Simulation', 'lumen-isles': 'Lumen Isles',
    'luminous-lake': 'Luminous Lake', 'hexgl': 'HexGL', 'tower-game': 'Tower Game',
}

FONTS_NOTE = ('Removed the <link> tags that loaded DM Mono / Manrope / Inter / Cinzel '
              'from fonts.googleapis.com, so the page makes no request to another '
              'server; the CSS font stacks fall back to the system sans and mono fonts.')

# Each author ships a screenshot we can crop; the lake keeps its in docs/.
COVER_SRC = {
    'sunforge': 'docs/cover.jpg',
    'ring-battle': 'docs/cover.jpg',
    'voidsea': 'docs/cover.jpg',
    'tropical-island': 'docs/cover.jpg',
    'skyline': 'docs/cover.jpg',
    'air-war': 'docs/cover.jpg',
    'lumen-isles': 'docs/cover.jpg',
    'luminous-lake': 'docs/lake-day.png',
}


def sh(cmd, cwd):
    print('+', ' '.join(cmd), '(%s)' % cwd, flush=True)
    subprocess.run(cmd, cwd=cwd, check=True)


def fetch(slug, repo, sha):
    """Download one repository at a pinned commit and unpack it."""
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


def drop_font_links(path):
    src = path.read_text(encoding='utf-8')
    out = []
    changed = False
    for line in src.splitlines(True):
        low = line.lower()
        if 'fonts.googleapis.com' in low or 'fonts.gstatic.com' in low:
            changed = True
            continue
        out.append(line)
    if changed:
        path.write_text(''.join(out), encoding='utf-8')
        print('  fonts: links removed from', path.name, flush=True)
    return changed


def game_dir(slug):
    d = PLAY / slug / 'game'
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    return d


def credit(slug, src_root, dest, extra):
    lic = None
    for name in ('LICENSE', 'LICENSE.md', 'License.md', 'LICENSE.txt', 'COPYING'):
        p = src_root / name
        if p.exists():
            lic = p
            break
    if lic is None:
        raise SystemExit('%s: no licence file in the repository' % slug)
    shutil.copy2(lic, dest / ('LICENSE-' + slug + '.txt'))
    source = VITE.get(slug) or STATIC[slug]
    text = [
        '%s - hosted copy' % TITLE[slug],
        '',
        'Upstream: %s' % source[0],
        'Commit:   %s' % source[1],
        'Author:   %s' % AUTHOR[slug],
        'Licence:  MIT (see LICENSE-%s.txt in this folder)' % slug,
        '',
        'What is in this folder',
        '----------------------',
        'The upstream files, built the way the project itself builds them. Nothing',
        'was rewritten: the game, its renderer, its audio and its generated art are',
        "the author's.",
        '',
        'What we changed',
        '---------------',
        extra,
        '',
        'The game ships no third-party models, textures, fonts or music beyond the',
        'MIT-licensed Three.js it bundles (HexGL bundles its own Three.js build;',
        'Tower Game bundles its own canvas engine). Every asset it draws is in this',
        'folder, so nothing is fetched from another site at play time.',
        '',
    ]
    (dest / 'CREDITS.txt').write_text('\n'.join(text), encoding='utf-8')


def build_vite(slug, repo, sha):
    src = fetch(slug, repo, sha)
    drop_font_links(src / 'index.html')
    sh(['npm', 'ci', '--no-audit', '--no-fund'], src)
    sh(['npx', 'vite', 'build', '--base=./'], src)
    dist = src / 'dist'
    if not (dist / 'index.html').exists():
        raise SystemExit('%s: vite build produced no dist/index.html' % slug)
    dest = game_dir(slug)
    for item in dist.rglob('*'):
        if item.is_dir() or item.suffix == '.map':
            # source maps are development only: they triple the size of a build
            # and nobody reads them from a hosted copy.
            continue
        target = dest / item.relative_to(dist)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(item, target)
    credit(slug, src, dest, '\n'.join([
        "- Built with the project's own toolchain (`npm ci && vite build`) and",
        '  served from /play/%s/game/. Bundles are relative, so the game runs from' % slug,
        '  this folder with no server configuration.',
        '- ' + FONTS_NOTE,
    ]))
    print('built', slug, flush=True)


def copy_static_tree(src, dest, names, skip_suffix=('.coffee',)):
    for name in names:
        path = src / name
        if not path.exists():
            raise SystemExit('missing %s in %s' % (name, src))
        target = dest / name
        if path.is_dir():
            for item in path.rglob('*'):
                if item.is_dir() or item.suffix in skip_suffix:
                    continue
                rel = item.relative_to(path)
                (target / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(item, target / rel)
        else:
            shutil.copy2(path, target)


def build_lumen():
    slug = 'lumen-isles'
    repo, sha, _ = STATIC[slug]
    src = fetch(slug, repo, sha)
    dest = game_dir(slug)
    for name in ('index.html', 'three.module.min.js', 'three.core.min.js'):
        shutil.copy2(src / name, dest / name)
    page = dest / 'index.html'
    text = page.read_text(encoding='utf-8')
    # three is imported as a bare specifier; give the page a local map to it.
    if 'importmap' not in text:
        anchor = '<script type="module">'
        assert anchor in text
        text = text.replace(
            anchor,
            ('<script type="importmap">\n'
             '{"imports":{"three":"./three.module.min.js"}}\n'
             '</script>\n' + anchor), 1)
    # the page pointed its social preview at the author's domain; ours is here
    text = text.replace('https://lumen-isles.bles-software.com/og.jpg',
                        'https://mdnexa.online/play/covers/lumen-isles.jpg')
    text = text.replace("encodeURIComponent('https://lumen-isles.bles-software.com/')",
                        "encodeURIComponent('https://mdnexa.online/play/lumen-isles/')")
    page.write_text(text, encoding='utf-8')
    credit(slug, src, dest, '\n'.join([
        '- Added an import map at the top of index.html so the bare `three` import',
        '  resolves to the copy of Three.js in this folder instead of a CDN.',
        '- Pointed the social preview and the share link at mdnexa.online.',
    ]))


def build_hexgl():
    slug = 'hexgl'
    repo, sha, _ = STATIC[slug]
    src = fetch(slug, repo, sha)
    dest = game_dir(slug)
    copy_static_tree(src, dest, ['index.html', 'launch.js', 'bkcore', 'bkcore.coffee',
                                 'css', 'libs', 'geometries', 'textures', 'audio',
                                 'favicon.png'])
    page = dest / 'index.html'
    text = page.read_text(encoding='utf-8')
    text = text.replace('http://hexgl.bkcore.com/favicon.png', 'favicon.png')
    text = text.replace('manifest="cache.appcache"', '')
    page.write_text(text, encoding='utf-8')
    credit(slug, src, dest, '\n'.join([
        '- Copied the public release (index.html, launch.js, libs, geometries,',
        '  textures, audio, css) and left out the development extras: the CoffeeScript',
        '  sources, the replay files, textures.full and package.zip.',
        '- Pointed the favicon at the copy in this folder instead of bkcore.com.',
    ]))


def build_tower():
    slug = 'tower-game'
    repo, sha, _ = STATIC[slug]
    src = fetch(slug, repo, sha)
    dest = game_dir(slug)
    copy_static_tree(src, dest, ['index.html', 'assets', 'dist'])
    page = dest / 'index.html'
    text = page.read_text(encoding='utf-8')
    # The page ends with a Google Analytics tag that shares a line with the end of
    # the game's own init script, so it is removed tag by tag rather than line by
    # line: taking the line would take the game with it.
    text = re.sub(r'<script async src="https://www.googletagmanager.com[^"]*"[^>]*></script>',
                  '', text)
    text = re.sub(r'<script>function gtag\(\)[^<]*</script>', '', text)
    page.write_text(text, encoding='utf-8')
    assert 'googletagmanager' not in text
    credit(slug, src, dest, '\n'.join([
        '- Copied the shipped game (index.html, assets, the built main.js in dist/).',
        '- Removed the Google Analytics tag the page loaded, so the game opens no',
        '  connection to another server. Nothing else in the page changed.',
    ]))


def make_cover(src_path, slug):
    from PIL import Image
    im = Image.open(src_path).convert('RGB')
    w, h = im.size
    side = min(w, h)
    box = ((w - side) // 2, (h - side) // 2, (w - side) // 2 + side, (h - side) // 2 + side)
    im.crop(box).resize((480, 480), Image.LANCZOS).save(
        PLAY / 'covers' / (slug + '.jpg'), quality=86, optimize=True)
    print('cover from upstream art:', slug, flush=True)


def main():
    TMP.mkdir(parents=True, exist_ok=True)
    for slug, (repo, sha, _) in VITE.items():
        build_vite(slug, repo, sha)
    build_lumen()
    build_hexgl()
    build_tower()

    # covers from the authors' own art, for the repositories that ship it
    for slug, rel in COVER_SRC.items():
        src = TMP / slug / rel
        if not src.exists():
            print('no cover art for', slug, flush=True)
            continue
        make_cover(src, slug)

    for slug in list(VITE) + list(STATIC):
        d = PLAY / slug / 'game'
        size = sum(f.stat().st_size for f in d.rglob('*') if f.is_file())
        print('%-16s %8.2f MB' % (slug, size / 1048576.0), flush=True)


if __name__ == '__main__':
    main()
