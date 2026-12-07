#!/usr/bin/env python3
"""Draw the Vellum and Prismfall covers at 1184x880, then write 480x360 cards.

Pure Pillow, no assets: the cards and gems are the same shapes the games draw on
the canvas, so each cover is an honest still of what the game looks like.
"""
import math
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1184, 880
FONT_PATH = 'play/snakes/game/fonts/sf_fedora_titles-webfont.ttf'
SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'


def font(size, serif=False):
    for path in ([SERIF, FONT_PATH] if serif else [FONT_PATH, SERIF]):
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


def glow(im, box, colour, blur=30, alpha=150):
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box, fill=colour + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    im.alpha_composite(layer)


def vellum(out):
    im = Image.new('RGBA', (W, H), (12, 9, 22, 255))
    d = ImageDraw.Draw(im)
    for i in range(H):
        t = i / H
        d.line([(0, i), (W, i)], fill=(int(18 + 8 * t), int(13 + 5 * t), int(32 + 8 * t), 255))
    for y in range(120, H, 52):
        d.line([(52, y), (W - 52, y)], fill=(232, 196, 124, 12))
    d.line([(112, 96), (112, 786)], fill=(226, 80, 106, 30), width=3)

    glow(im, [W * 0.5 - 330, 250, W * 0.5 + 330, 780], (232, 196, 124), blur=90, alpha=40)

    def card(cx, cy, w, h, ang, tint, full=True):
        tile = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        ox, oy = 30, 30
        td.rounded_rectangle([ox, oy, ox + w, oy + h], radius=18, fill=tint + (255,),
                             outline=(74, 56, 32, 255), width=4)
        # art plate
        td.rounded_rectangle([ox + 14, oy + 14, ox + w - 14, oy + h * 0.46], radius=12,
                             fill=(247, 239, 217, 255))
        td.ellipse([ox + w / 2 - 74, oy + 30, ox + w / 2 + 74, oy + 178], fill=(238, 226, 203, 255))
        # a sword glyph
        cx0, cy0 = ox + w / 2, oy + 104
        td.line([(cx0 - 62, cy0 + 56), (cx0 + 56, cy0 - 56)], fill=(178, 44, 70, 255), width=8)
        td.line([(cx0 - 76, cy0 + 26), (cx0 - 30, cy0 + 70)], fill=(126, 92, 60, 255), width=10)
        td.line([(cx0 + 42, cy0 - 70), (cx0 + 74, cy0 - 34)], fill=(178, 44, 70, 255), width=8)
        td.ellipse([cx0 + 56, cy0 - 82, cx0 + 76, cy0 - 62], fill=(232, 196, 124, 255))
        # cost medallion
        td.ellipse([ox + 6, oy + 6, ox + 54, oy + 54], fill=(36, 28, 51, 255),
                   outline=(232, 196, 124, 255), width=3)
        td.text((ox + 22, oy + 14), '1', font=font(30), fill=(232, 196, 124, 255))
        if full:
            td.text((ox + w / 2, oy + h * 0.55), 'STRIKE', font=font(30), fill=(42, 33, 64, 255),
                    anchor='ma')
            td.text((ox + w / 2, oy + h * 0.70), 'DEAL 6 DAMAGE.', font=font(18),
                    fill=(74, 61, 92, 255), anchor='ma')
            td.rounded_rectangle([ox + 14, oy + h - 40, ox + w - 14, oy + h - 14], radius=8,
                                 fill=(226, 212, 184, 255))
            td.text((ox + w / 2, oy + h - 34), 'ATTACK', font=font(16), fill=(178, 44, 70, 255),
                    anchor='ma')
        tile = tile.rotate(ang, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(tile, (int(cx - tile.width / 2), int(cy - tile.height / 2)))

    card(W * 0.5 - 196, 596, 250, 350, 8, (233, 220, 187), full=False)
    card(W * 0.5 + 196, 596, 250, 350, -8, (233, 220, 187), full=False)
    card(W * 0.5, 600, 270, 380, 0, (247, 239, 217))

    # floating ink motes
    for i in range(26):
        x = 120 + (i * 149) % (W - 240)
        y = 240 + (i * 97) % 480
        d.ellipse([x, y, x + 4, y + 4], fill=(232, 196, 124, 90))

    # vignette
    vg = Image.new('L', (W, H), 0)
    vd = ImageDraw.Draw(vg)
    vd.ellipse([-W * 0.3, -H * 0.5, W * 1.3, H * 1.5], fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(120))
    dark = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    dark.putalpha(Image.eval(vg, lambda v: int((255 - v) * 0.62)))
    im.alpha_composite(dark)

    d = ImageDraw.Draw(im)
    f1 = font(132)
    tw = d.textlength('VELLUM', font=f1)
    tx, ty = (W - tw) / 2, 62
    for dx, dy in ((4, 0), (-4, 0), (0, 4), (0, -4)):
        d.text((tx + dx, ty + dy), 'VELLUM', font=f1, fill=(150, 104, 40, 255))
    d.text((tx, ty), 'VELLUM', font=f1, fill=(246, 233, 200, 255))
    f2 = font(30)
    sub = 'NINE DUELS  \u00b7  ONE DECK  \u00b7  NO SECOND CHANCES'
    sw = d.textlength(sub, font=f2)
    d.text(((W - sw) / 2, 264), sub, font=f2, fill=(214, 176, 110, 255))
    f3 = font(28)
    d.rectangle([128, 812, 128 + 300, 816], fill=(226, 80, 106))
    d.text((132, 826), 'A FREE CARD GAME', font=f3, fill=(226, 196, 150))

    im.convert('RGB').resize((480, 360), Image.LANCZOS).save(out, quality=86, optimize=True)


# ---------------------------------------------------------------- prismfall
GEMS = [
    ('#ff5b7f', '#b81f4a', 'circle'),
    ('#ffb347', '#c27518', 'diamond'),
    ('#b6f24a', '#6f9b18', 'hex'),
    ('#45e0e8', '#16808f', 'drop'),
    ('#a98bff', '#5b3fbf', 'star'),
    ('#6f8cff', '#2c46b8', 'square'),
]


def gem(d, cx, cy, r, c1, c2, shape, outline=None):
    pts = []
    if shape == 'circle':
        for i in range(48):
            a = i / 48 * math.tau
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    elif shape == 'diamond':
        pts = [(cx, cy - r), (cx + r * 0.86, cy), (cx, cy + r), (cx - r * 0.86, cy)]
    elif shape == 'hex':
        for i in range(6):
            a = math.pi / 6 + i * math.pi / 3
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    elif shape == 'drop':
        for i in range(30):
            a = -math.pi / 2 + i / 30 * math.tau
            pts.append((cx + math.cos(a) * r * 0.82, cy + math.sin(a) * r * (1 if math.sin(a) > 0 else 0.85)))
    elif shape == 'star':
        for i in range(10):
            rr = r if i % 2 == 0 else r * 0.46
            a = -math.pi / 2 + i * math.pi / 5
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    else:
        s = r * 0.82
        pts = [(cx - s, cy - s), (cx + s, cy - s), (cx + s, cy + s), (cx - s, cy + s)]
    d.polygon(pts, fill=c1, outline=outline or '#ffffff')
    # inner facet
    inner = [(cx + (x - cx) * 0.55, cy + (y - cy) * 0.55 - r * 0.12) for (x, y) in pts]
    d.polygon(inner, fill=c2)
    d.ellipse([cx - r * 0.42, cy - r * 0.46, cx - r * 0.02, cy - r * 0.12],
              fill=(255, 255, 255, 80))
    d.arc([cx - r * 0.74, cy - r * 0.74, cx + r * 0.74, cy + r * 0.74],
          math.radians(200), math.radians(290), fill=(255, 255, 255, 110), width=4)


def prismfall(out):
    im = Image.new('RGBA', (W, H), (8, 8, 26, 255))
    d = ImageDraw.Draw(im)
    for i in range(H):
        t = i / H
        d.line([(0, i), (W, i)], fill=(int(8 + 10 * t), int(8 + 6 * t), int(26 + 16 * t), 255))

    for (bx, col) in ((200, '#ff5b7f'), (430, '#45e0e8'), (700, '#a98bff'), (980, '#b6f24a')):
        layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.polygon([(bx - 46, 0), (bx + 46, 0), (bx + 210, H), (bx - 190, H)],
                   fill=tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)) + (26,))
        layer = layer.filter(ImageFilter.GaussianBlur(26))
        im.alpha_composite(layer)
    d = ImageDraw.Draw(im, 'RGBA')

    # board frame
    bx0, by0, cell = 372, 280, 136
    d.rounded_rectangle([bx0 - 16, by0 - 16, bx0 + cell * 4 + 16, by0 + cell * 3 + 16], radius=26,
                        fill=(22, 20, 50, 210), outline=(150, 160, 255, 90), width=3)
    picks = [
        [0, 3, 2, 4],
        [4, 1, 5, 0],
        [2, 5, 3, 1],
    ]
    for row, line in enumerate(picks):
        for col, ci in enumerate(line):
            cx = bx0 + col * cell + cell / 2
            cy = by0 + row * cell + cell / 2
            c1, c2, shape = GEMS[ci]
            glow(im, [cx - 86, cy - 86, cx + 86, cy + 86],
                 tuple(int(c1[i:i + 2], 16) for i in (1, 3, 5)), blur=34, alpha=70)
            d = ImageDraw.Draw(im, 'RGBA')
            gem(d, cx, cy, 62, c1, c2, shape)

    vg = Image.new('L', (W, H), 0)
    vd = ImageDraw.Draw(vg)
    vd.ellipse([-W * 0.3, -H * 0.5, W * 1.3, H * 1.5], fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(120))
    dark = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    dark.putalpha(Image.eval(vg, lambda v: int((255 - v) * 0.55)))
    im.alpha_composite(dark)

    d = ImageDraw.Draw(im, 'RGBA')
    f1 = font(112)
    tw = d.textlength('PRISMFALL', font=f1)
    tx, ty = (W - tw) / 2, 58
    for k, col in enumerate(('#ff5b7f', '#ffb347', '#b6f24a', '#45e0e8', '#a98bff')):
        d.text((tx + k, ty + k), 'PRISMFALL', font=f1, fill=col + 'aa')
    d.text((tx, ty), 'PRISMFALL', font=f1, fill=(240, 244, 255, 255))
    f2 = font(30)
    sub = 'SWAP  \u00b7  MATCH  \u00b7  CASCADE  \u00b7  SHATTER'
    sw = d.textlength(sub, font=f2)
    d.text(((W - sw) / 2, 196), sub, font=f2, fill=(180, 196, 255, 255))
    f3 = font(28)
    d.rectangle([78, 800, 78 + 300, 804], fill=(69, 224, 232))
    d.text((82, 814), 'A FREE MATCH-3 GAME', font=f3, fill=(170, 214, 255))

    im.convert('RGB').resize((480, 360), Image.LANCZOS).save(out, quality=86, optimize=True)


if __name__ == '__main__':
    vellum(sys.argv[1] if len(sys.argv) > 1 else 'play/covers/vellum.jpg')
    prismfall(sys.argv[2] if len(sys.argv) > 2 else 'play/covers/prismfall.jpg')
