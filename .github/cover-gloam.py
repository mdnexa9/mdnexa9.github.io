#!/usr/bin/env python3
"""Draw the Gloam cover at 1184x880, then write the 480x360 arcade card.

Pure Pillow: the same palette, tiles, lantern cone and hooded figure the game
draws in the canvas, so the card is an honest still of what the game looks like.
"""
import math
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1184, 880
FONT_PATH = 'play/snakes/game/fonts/sf_fedora_titles-webfont.ttf'


def font(size):
    try:
        return ImageFont.truetype(FONT_PATH, size)
    except Exception:
        return ImageFont.load_default()


def glow(im, box, colour, blur=26, alpha=170):
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box, fill=colour + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    im.alpha_composite(layer)


def cone(im, apex, angle, length, half, colour):
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    pts = [apex]
    steps = 26
    for i in range(steps + 1):
        a = angle - half + 2 * half * (i / steps)
        pts.append((apex[0] + math.cos(a) * length, apex[1] + math.sin(a) * length))
    d.polygon(pts, fill=colour + (58,))
    layer = layer.filter(ImageFilter.GaussianBlur(10))
    im.alpha_composite(layer)


def main():
    im = Image.new('RGBA', (W, H), (5, 8, 16, 255))
    d = ImageDraw.Draw(im)

    # deep sky-blue wash
    for i in range(H):
        t = i / H
        d.line([(0, i), (W, i)], fill=(int(6 + 6 * t), int(12 + 10 * t), int(24 + 14 * t), 255))

    # floor tiles
    tile = 88
    ox, oy = -24, 120
    for row in range(10):
        for col in range(15):
            x0 = ox + col * tile
            y0 = oy + row * tile
            shade = 16 if (row + col) % 2 else 20
            d.rectangle([x0, y0, x0 + tile - 3, y0 + tile - 3], fill=(9 + shade // 3, 14 + shade // 2, 26 + shade))
            d.rectangle([x0, y0, x0 + tile - 3, y0 + 1], fill=(30, 48, 78))

    # wall blocks
    walls = [(88, 296), (176, 296), (264, 296), (88, 384), (440, 384), (528, 384),
             (880, 296), (968, 296), (968, 384), (88, 472), (176, 472)]
    for (x0, y0) in walls:
        d.rectangle([x0, y0, x0 + 85, y0 + 85], fill=(12, 18, 32))
        d.rectangle([x0 + 3, y0 + 3, x0 + 82, y0 + 74], fill=(28, 43, 70))
        d.rectangle([x0 + 3, y0 + 3, x0 + 82, y0 + 10], fill=(52, 78, 116))

    # a soft shadow patch
    shadow = Image.new('RGBA', im.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([560, 640, 980, 830], radius=64, fill=(1, 3, 7, 245))
    shadow = shadow.filter(ImageFilter.GaussianBlur(26))
    im.alpha_composite(shadow)
    for i in range(26):
        sx = 596 + (i * 53) % 350
        sy = 672 + (i * 37) % 130
        d.ellipse([sx, sy, sx + 5, sy + 5], fill=(24, 88, 108))

    # lantern cone and guard
    gx, gy = 915, 470
    cone(im, (gx, gy), math.radians(196), 620, 0.30, (255, 190, 100))
    glow(im, [gx - 110, gy - 110, gx + 110, gy + 110], (255, 190, 110), blur=46, alpha=90)
    d = ImageDraw.Draw(im)
    d.ellipse([gx - 34, gy - 34, gx + 34, gy + 34], fill=(38, 26, 34), outline=(120, 82, 56), width=5)
    d.ellipse([gx + 22, gy - 10, gx + 44, gy + 12], fill=(255, 210, 140))

    # hooded figure in the dark
    px, py = 720, 720
    glow(im, [px - 120, py - 120, px + 120, py + 120], (60, 220, 200), blur=48, alpha=70)
    d = ImageDraw.Draw(im)
    d.ellipse([px - 58, py + 26, px + 58, py + 62], fill=(0, 0, 0))
    d.polygon([(px, py - 72), (px + 62, py + 28), (px + 36, py + 56),
               (px - 36, py + 56), (px - 62, py + 28)], fill=(28, 130, 124))
    d.line([(px, py - 72), (px + 62, py + 28), (px + 36, py + 56),
            (px - 36, py + 56), (px - 62, py + 28), (px, py - 72)],
           fill=(160, 250, 240), width=5)
    d.ellipse([px - 23, py - 46, px + 23, py + 2], fill=(7, 12, 22))
    d.ellipse([px - 13, py - 28, px - 3, py - 16], fill=(180, 253, 255))
    d.ellipse([px + 3, py - 28, px + 13, py - 16], fill=(180, 253, 255))

    # sigil
    sx, sy = 400, 620
    glow(im, [sx - 80, sy - 80, sx + 80, sy + 80], (56, 232, 255), blur=34, alpha=120)
    d = ImageDraw.Draw(im)
    d.polygon([(sx, sy - 34), (sx + 24, sy), (sx, sy + 34), (sx - 24, sy)], fill=(180, 250, 255),
              outline=(56, 232, 255))

    # vignette
    vg = Image.new('L', (W, H), 0)
    vd = ImageDraw.Draw(vg)
    vd.ellipse([-W * 0.35, -H * 0.55, W * 1.35, H * 1.55], fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(120))
    dark = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    dark.putalpha(Image.eval(vg, lambda v: int((255 - v) * 0.72)))
    im.alpha_composite(dark)

    # title
    d = ImageDraw.Draw(im)
    f1 = font(168)
    tx, ty = 78, 90
    for dx, dy in ((4, 0), (-4, 0), (0, 4), (0, -4)):
        d.text((tx + dx, ty + dy), 'GLOAM', font=f1, fill=(30, 160, 170))
    d.text((tx, ty), 'GLOAM', font=f1, fill=(226, 253, 255))
    f2 = font(34)
    d.text((84, 282), 'THREE FLOORS  ·  TWO SIGILS  ·  NO FOOTSTEPS', font=f2, fill=(120, 200, 214))

    # bottom label
    f3 = font(30)
    d.rectangle([78, 800, 78 + 330, 804], fill=(56, 232, 255))
    d.text((82, 814), 'A FREE STEALTH GAME', font=f3, fill=(150, 214, 226))

    out = im.convert('RGB')
    out.resize((480, 360), Image.LANCZOS).save(sys.argv[1] if len(sys.argv) > 1 else 'cover.jpg',
                                               quality=86, optimize=True)


if __name__ == '__main__':
    main()
