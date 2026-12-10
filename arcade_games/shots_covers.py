#!/usr/bin/env python3
"""Turn real gameplay screenshots into the 360x360 cover art.

The typographic posters in build_covers.py are fine for small games, but a
visitor judges an arcade by its thumbnails. For the big titles we take a real
screenshot of the game running (arcade_games/shots/<slug>.png), crop it square
on the busy part of the frame, and draw the name on it, so the card shows the
game and not a logo.

    python3 arcade_games/shots_covers.py

SHOTS maps a slug to the square crop: centre x, centre y and side length in
pixels of the 1280x800 screenshot.
"""
import pathlib

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
SHOTS_DIR = HERE / 'shots'
OUT = ROOT / 'play' / 'covers'
FONT_CANDIDATES = [ROOT / 'fonts' / 'NotoSans-Bold.ttf',
                   pathlib.Path('/tmp/fonts2/NotoSans-Bold.ttf'),
                   pathlib.Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),
                   pathlib.Path('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf')]

# slug: (title line 1, title line 2, crop centre x, crop centre y, crop side, accent)
SHOTS = {
    'shattered-pixel-dungeon': ('', '', 640, 330, 720, '#7ee08a'),
    'doom': ('DOOM', '', 640, 290, 580, '#e0402c'),
    'bitburner': ('BITBURNER', '', 620, 400, 760, '#4ade80'),
    'unciv': ('UNCIV', '', 640, 400, 800, '#f0c26a'),
    'openttd': ('OPENTTD', '', 250, 300, 500, '#ffb454'),
}

SIZE = 720  # draw big, then shrink for the JPEG


def hex_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def cover(slug):
    one, two, cx, cy, side, accent = SHOTS[slug]
    src = Image.open(SHOTS_DIR / ('%s.png' % slug)).convert('RGB')
    w, h = src.size
    left = max(0, min(cx - side // 2, w - side))
    top = max(0, min(cy - side // 2, h - side))
    sq = src.crop((left, top, left + side, top + side)).resize((SIZE, SIZE), Image.LANCZOS)

    # soften the bottom so the title always reads
    shade = Image.new('L', (1, SIZE))
    for y in range(SIZE):
        t = y / (SIZE - 1)
        shade.putpixel((0, y), int(235 * max(0.0, (t - 0.42)) / 0.58))
    alpha = shade.resize((SIZE, SIZE))
    dark = Image.new('RGB', (SIZE, SIZE), (4, 5, 12))
    sq = Image.composite(dark, sq, alpha.point(lambda v: int(v * 0.92)))

    d = ImageDraw.Draw(sq)
    a = hex_rgb(accent)
    def font(px):
        for path in FONT_CANDIDATES:
            try:
                return ImageFont.truetype(str(path), px)
            except Exception:
                pass
        return ImageFont.load_default()

    if one or two:
        # The arcade cards crop a square cover to 4:3 and put a Play button at
        # the bottom left, so the label sits at 70% of the height: inside the
        # visible part of both the square and the card, and above the button.
        bottom = int(SIZE * 0.70)
        if two:
            d.text((44, bottom - 54), two, font=font(44), fill=(226, 232, 246), anchor='ls',
                   stroke_width=3, stroke_fill=(6, 7, 14))
            bottom -= 62
        if one:
            d.text((44, bottom), one, font=font(88), fill=(255, 255, 255), anchor='ls',
                   stroke_width=4, stroke_fill=(6, 7, 14))
            bottom -= 92
        d.rectangle([44, bottom - 6, 44 + 128, bottom - 2], fill=a)
    else:
        d.rectangle([0, SIZE - 4, SIZE, SIZE - 1], fill=a)

    out = sq.resize((360, 360), Image.LANCZOS)
    dest = OUT / ('%s.jpg' % slug)
    out.save(dest, 'JPEG', quality=74, optimize=True, progressive=True)
    return dest.stat().st_size


def main():
    for slug in SHOTS:
        try:
            print('%-26s %6d bytes' % (slug, cover(slug)))
        except Exception as e:  # one bad shot must not stop the rest
            print('%-26s FAILED %s' % (slug, str(e).splitlines()[0][:120]))


if __name__ == '__main__':
    main()
