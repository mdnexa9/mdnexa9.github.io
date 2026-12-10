#!/usr/bin/env python3
"""Build the 480x480 cover art in play/covers/.

Two sources, both ours:
  * the painted key art listed in covers_urls.txt — downloaded once, then kept;
  * a typographic poster for the games that have no painting yet, drawn here
    with the site palette so the arcade grid never shows a placeholder.

Run from the repo root:  python3 arcade_games/build_covers.py
Downloaded paintings are kept if they already exist; the posters are redrawn
every run, so this is safe to repeat.
"""
import io
import math
import os
import pathlib
import urllib.request

from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
SITE = pathlib.Path(os.environ.get('SITE_ROOT') or ROOT)
OUT = SITE / 'play' / 'covers'
OUT.mkdir(parents=True, exist_ok=True)
URLS = HERE / 'covers_urls.txt'
UA = 'Mozilla/5.0 (X11; Linux x86_64) mdnexa-covers/1.0'
FONT_EN = ROOT / 'fonts' / 'NotoSans-Bold.ttf'
FONT_AR = ROOT / 'fonts' / 'NotoSansArabic-Bold.ttf'
FALLBACK_FONT = pathlib.Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')

# slug: (line one, line two, accent, accent two, font)
POSTERS = {
    'neon-bowling': ('NEON', 'BOWLING', '#ffd166', '#ff7a3d', FONT_EN),
    'pulse-fighter': ('PULSE', 'FIGHTER', '#ff4d6d', '#7b4dff', FONT_EN),
    'gravity-well': ('GRAVITY', 'WELL', '#5ef2c0', '#38b6ff', FONT_EN),
    'night-circuit': ('NIGHT', 'CIRCUIT', '#38e8ff', '#ff4d6d', FONT_EN),
    'hole-city': ('HOLE', 'CITY', '#a06bff', '#38e8ff', FONT_EN),
    'kalima': ('ةملك', '', '#5ef2c0', '#38b6ff', FONT_AR),
    'pelican-ride': ('PELICAN', 'COAST RIDE', '#38b6ff', '#ffb703', FONT_EN),
    'doom-clone': ('DOOM', 'CLONE', '#e8442c', '#f3d9a4', FONT_EN),
    'xx142-b2': ('XX142', 'B2.EXE', '#3df43d', '#0f7a3a', FONT_EN),
    'radius-raid': ('RADIUS', 'RAID', '#c8f56a', '#38b6ff', FONT_EN),
    'elematter': ('ELE', 'MATTER', '#f4f43d', '#f43d3d', FONT_EN),
    'stolen-sword': ('STOLEN', 'SWORD', '#ffd166', '#a06bff', FONT_EN),
    'asteroid-field': ('ASTEROID', 'FIELD', '#7ce38b', '#123a22', FONT_EN),
    'delta-strike': ('DELTA', 'STRIKE', '#38b6ff', '#ff4d6d', FONT_EN),
    'invaders': ('SPACE', 'INVADERS', '#7ce38b', '#1b3a6b', FONT_EN),
    'ring-battle': ('RING', 'BATTLE', '#38e8ff', '#ff4d6d', FONT_EN),
    'underrun': ('UNDER', 'RUN', '#ffb000', '#4de1c1', FONT_EN),
    'block-out': ('BLOCK', 'OUT', '#39d5ff', '#ff3d81', FONT_EN),
    'dark-room': ('A DARK', 'ROOM', '#ff9f43', '#3b2f2f', FONT_EN),
    'space-company': ('SPACE', 'COMPANY', '#38b6ff', '#8ef2c5', FONT_EN),
    'skifree': ('SKI', 'FREE', '#8ef2ff', '#2b5876', FONT_EN),
    'dino-run': ('DINO', 'RUN', '#9ae66e', '#1b1b1b', FONT_EN),
    'micropolis': ('MICRO', 'POLIS', '#5fd0a8', '#2b5876', FONT_EN),
    'slay-the-web': ('SLAY', 'THE WEB', '#f2c14e', '#1d3b2f', FONT_EN),
    'shattered-pixel-dungeon': ('SHATTERED', 'PIXEL DUNGEON', '#e0b060', '#7a1f2b', FONT_EN),
    'bitburner': ('BIT', 'BURNER', '#4ade80', '#1e3a5f', FONT_EN),
    'unciv': ('UNCIV', '', '#f0c26a', '#2b5876', FONT_EN),
}


def load_font(path, size):
    for candidate in (path, FALLBACK_FONT):
        try:
            return ImageFont.truetype(str(candidate), size)
        except Exception:
            pass
    return ImageFont.load_default()


def hex_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def save(im, name):
    im = im.convert('RGB').resize((480, 480), Image.LANCZOS)
    path = OUT / (name + '.jpg')
    im.save(path, 'JPEG', quality=86, optimize=True)
    print('%-18s %6d bytes' % (name, path.stat().st_size))


def fetch():
    if not URLS.exists():
        return
    for line in URLS.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        slug, _, url = line.partition(' ')
        try:
            req = urllib.request.Request(url.strip(), headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            save(Image.open(io.BytesIO(data)), slug)
        except Exception as e:  # network hiccup: keep whatever is already there
            print('%-18s kept, download failed: %s' % (slug, str(e).splitlines()[0][:100]))


def poster(slug):
    one, two, a1, a2, font_path = POSTERS[slug]
    a1, a2 = hex_rgb(a1), hex_rgb(a2)
    s = 960
    base = Image.new('RGB', (s, s))
    d = ImageDraw.Draw(base)
    for y in range(s):
        t = y / (s - 1)
        d.line([(0, y), (s, y)], fill=lerp(lerp(a1, (10, 8, 26), 0.86), lerp(a2, (5, 4, 12), 0.9), t))

    # diagonal light bands
    band = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band, 'RGBA')
    for i in range(5):
        x = -s * 0.2 + i * s * 0.3
        bd.polygon([(x, 0), (x + s * 0.09, 0), (x + s * 0.09 + s * 0.5, s), (x + s * 0.5, s)],
                   fill=a1 + (14,))
    base.paste(band, (0, 0), band)

    # grid floor
    grid = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid, 'RGBA')
    for i in range(1, 9):
        y = s * 0.62 + (s * 0.38) * (i / 8) ** 2
        gd.line([(0, y), (s, y)], fill=a1 + (26,), width=2)
    for i in range(-6, 7):
        gd.line([(s / 2 + i * 26, s * 0.62), (s / 2 + i * 170, s)], fill=a1 + (18,), width=2)
    gd.line([(0, s * 0.62), (s, s * 0.62)], fill=a1 + (150,), width=4)
    base.paste(grid, (0, 0), grid)

    # type
    mask = Image.new('L', (s, s), 0)
    md = ImageDraw.Draw(mask)
    lines = [(one, 190), (two, 150)] if two else [(one, 210)]
    y = s * 0.34 - (len(lines) - 1) * 0.06 * s
    for text, size in lines:
        f = load_font(font_path, size)
        bbox = md.textbbox((0, 0), text, font=f)
        md.text(((s - (bbox[2] - bbox[0])) / 2 - bbox[0], y - bbox[1]), text, font=f, fill=255)
        y += size * 1.02

    grad = Image.new('RGB', (s, s))
    gdd = ImageDraw.Draw(grad)
    for x in range(s):
        gdd.line([(x, 0), (x, s)], fill=lerp(a1, (255, 255, 255), x / s))
    glow = ImageChops.multiply(mask.filter(ImageFilter.GaussianBlur(26)), mask).convert('RGB')
    glow = Image.eval(glow, lambda v: int(v * 1.6))
    base = ImageChops.add(base, glow.filter(ImageFilter.GaussianBlur(18)))
    base.paste(grad, (0, 0), mask)

    save(base, slug)


if __name__ == '__main__':
    fetch()
    for slug in POSTERS:
        try:
            poster(slug)
        except Exception as e:  # one bad poster must not fail the whole run
            print('%-18s FAILED %s' % (slug, str(e).splitlines()[0][:120]))
