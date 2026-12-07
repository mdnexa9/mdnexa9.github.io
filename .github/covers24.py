#!/usr/bin/env python3
"""Draw the seven batch-24 covers at 1184x880, then write 480x360 cards.

Pure Pillow, no assets: every shape is something the game itself draws on its
canvas, so each cover is an honest still of what the game looks like.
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


def vgrad(im, top, bottom):
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))


def glow(im, box, colour, blur=40, alpha=140):
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse(box, fill=colour + (alpha,))
    im.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur)))


def vignette(im, strength=0.55):
    vg = Image.new('L', (W, H), 0)
    ImageDraw.Draw(vg).ellipse([-W * 0.3, -H * 0.5, W * 1.3, H * 1.5], fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(120))
    dark = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    dark.putalpha(Image.eval(vg, lambda v: int((255 - v) * strength)))
    im.alpha_composite(dark)


def title(im, text, y, size, fill, glow_col=None, sub=None, sub_col=None, sub_y=None):
    d = ImageDraw.Draw(im)
    f = font(size)
    tw = d.textlength(text, font=f)
    x = (W - tw) / 2
    if glow_col:
        for k in range(4, 0, -1):
            d.text((x, y), text, font=f, fill=glow_col + (40 // k,))
    for dx, dy in ((3, 0), (-3, 0), (0, 3), (0, -3)):
        d.text((x + dx, y + dy), text, font=f, fill=(0, 0, 0, 120))
    d.text((x, y), text, font=f, fill=fill)
    if sub:
        f2 = font(30)
        sw = d.textlength(sub, font=f2)
        d.text(((W - sw) / 2, sub_y if sub_y is not None else y + size + 6), sub, font=f2, fill=sub_col or fill)


def save(im, out):
    im.convert('RGB').resize((480, 360), Image.LANCZOS).save(out, quality=86, optimize=True)


# ------------------------------------------------------------------ trivault
def trivault(out):
    im = Image.new('RGBA', (W, H), (12, 10, 24, 255))
    vgrad(im, (18, 15, 36), (8, 7, 14))
    d = ImageDraw.Draw(im)
    cxl, cyl = W / 2, 508
    glow(im, [cxl - 300, cyl - 300, cxl + 300, cyl + 300], (240, 194, 106), blur=100, alpha=60)
    d = ImageDraw.Draw(im)
    for r in (270, 236, 202, 168):
        d.ellipse([cxl - r, cyl - r, cxl + r, cyl + r], outline=(240, 194, 106, 90), width=3)
    d.ellipse([cxl - 150, cyl - 150, cxl + 150, cyl + 150], fill=(26, 21, 40, 255),
              outline=(240, 194, 106, 200), width=5)
    for k in range(12):
        a = k / 12 * math.tau
        d.line([(cxl + math.cos(a) * 176, cyl + math.sin(a) * 176),
                (cxl + math.cos(a) * 214, cyl + math.sin(a) * 214)], fill=(240, 194, 106, 120), width=6)
    d.arc([cxl - 96, cyl - 96, cxl + 96, cyl + 96], 200, 340, fill=(240, 194, 106, 220), width=12)
    d.ellipse([cxl - 18, cyl - 18, cxl + 18, cyl + 18], fill=(240, 194, 106, 255))

    # five answer tiles with ticks
    for i in range(5):
        x = 262 + i * 132
        y = 770
        col = (99, 214, 140) if i != 1 else (226, 80, 106)
        d.rounded_rectangle([x, y, x + 98, y + 54], radius=12, fill=(20, 17, 32, 255),
                            outline=col + (255,), width=3)
        if i != 1:
            d.line([(x + 30, y + 28), (x + 44, y + 42), (x + 70, y + 14)], fill=col + (255,), width=6)
        else:
            d.line([(x + 32, y + 16), (x + 66, y + 40)], fill=col + (255,), width=6)
            d.line([(x + 66, y + 16), (x + 32, y + 40)], fill=col + (255,), width=6)

    title(im, 'TRIVAULT', 54, 116, (246, 233, 200, 255), (240, 194, 106),
          'FIVE QUESTIONS  \u00b7  EVERY DAY', (214, 176, 110, 255), 182)
    d = ImageDraw.Draw(im)
    d.rectangle([78, 800, 78 + 300, 804], fill=(240, 194, 106))
    d.text((82, 814), 'A FREE DAILY TRIVIA GAME', font=font(26), fill=(214, 196, 160, 255))
    vignette(im, 0.5)
    save(im, out)


# ------------------------------------------------------------------- foundry
def foundry(out):
    im = Image.new('RGBA', (W, H), (14, 10, 8, 255))
    vgrad(im, (22, 16, 13), (9, 7, 6))
    d = ImageDraw.Draw(im)
    # bricks
    for y in range(90, 700, 44):
        d.line([(0, y), (W, y)], fill=(255, 255, 255, 8), width=2)
        for x in range((y // 44 % 2) * 70, W, 140):
            d.line([(x, y), (x, y + 44)], fill=(255, 255, 255, 8), width=2)
    fx, fy = 500, 470
    glow(im, [fx - 300, fy - 200, fx + 300, fy + 400], (255, 150, 60), blur=110, alpha=110)
    d = ImageDraw.Draw(im)
    d.rectangle([fx - 44, 150, fx + 44, 330], fill=(43, 35, 32, 255))
    d.rectangle([fx - 58, 140, fx + 58, 166], fill=(58, 47, 42, 255))
    d.pieslice([fx - 176, fy - 210, fx + 176, fy + 142], 180, 360, fill=(51, 38, 33, 255))
    d.rounded_rectangle([fx - 104, fy - 10, fx + 104, fy + 168], radius=18, fill=(26, 19, 16, 255))
    for yy in range(0, 168, 4):
        t = yy / 168
        col = (int(255 - 30 * t), int(235 - 150 * t), int(150 - 120 * t))
        d.rectangle([fx - 92, fy + 168 - yy - 4, fx + 92, fy + 168 - yy], fill=col + (255,))
    # anvil
    ax, ay = fx, fy + 196
    d.ellipse([ax - 118, ay + 42, ax + 118, ay + 64], fill=(14, 11, 10, 255))
    d.polygon([(ax - 96, ay), (ax + 96, ay), (ax + 66, ay + 24), (ax - 66, ay + 24)], fill=(75, 81, 92, 255))
    d.rounded_rectangle([ax - 40, ay + 24, ax + 40, ay + 58], radius=6, fill=(59, 65, 75, 255))
    d.rounded_rectangle([ax - 72, ay + 56, ax + 72, ay + 76], radius=8, fill=(44, 49, 58, 255))
    # sparks
    for i in range(60):
        x = fx + (i * 97 % 360) - 180
        y = fy - 120 + (i * 53 % 260)
        d.ellipse([x, y, x + 824 % 4 + 2, y + 4], fill=(255, 200, 130, 150))
    # big faint numbers
    f = font(150)
    d.text((110, 300), '1.2M', font=f, fill=(255, 160, 74, 26))
    title(im, 'FOUNDRY', 52, 112, (255, 232, 205, 255), (255, 140, 60),
          'TAP  \u00b7  BUY  \u00b7  MULTIPLY', (255, 170, 100, 255), 174)
    d = ImageDraw.Draw(im)
    d.rectangle([78, 800, 78 + 300, 804], fill=(255, 160, 74))
    d.text((82, 814), 'A FREE IDLE GAME', font=font(26), fill=(240, 200, 160, 255))
    vignette(im, 0.55)
    save(im, out)


# ------------------------------------------------------------------- rampart
def rampart(out):
    im = Image.new('RGBA', (W, H), (7, 14, 14, 255))
    vgrad(im, (10, 22, 24), (5, 10, 11))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 74):
        d.line([(x, 240), (x, H)], fill=(255, 255, 255, 6), width=2)
    for y in range(240, H, 74):
        d.line([(0, y), (W, y)], fill=(255, 255, 255, 6), width=2)

    pts = [(230, 250), (230, 420), (860, 420), (860, 560), (300, 560), (300, 700), (880, 700), (880, 830)]
    d.line(pts, fill=(27, 42, 44, 255), width=64, joint='curve')
    d.line(pts, fill=(36, 58, 61, 255), width=44, joint='curve')
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]; x2, y2 = pts[i + 1]
        n = int(math.hypot(x2 - x1, y2 - y1) / 34)
        for k in range(n):
            f = k / max(1, n)
            x = x1 + (x2 - x1) * f; y = y1 + (y2 - y1) * f
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(140, 220, 200, 50))

    towers = [(430, 398, '#8ef0c0'), (770, 540, '#6fd8ff'), (380, 690, '#ffa04a')]
    for x, y, col in towers:
        glow(im, [x - 60, y - 60, x + 60, y + 60], tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)),
             blur=30, alpha=110)
        d = ImageDraw.Draw(im)
        d.ellipse([x - 30, y - 30, x + 30, y + 30], fill=(18, 27, 29, 255), outline=col, width=4)
        d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=col)
        d.line([(x, y), (x + 40, y - 18)], fill=col, width=10)
    for i, (x, y) in enumerate([(240, 288), (240, 318), (700, 452), (742, 462), (330, 612)]):
        r = 16 if i != 3 else 24
        d.ellipse([x - r, y - r, x + r, y + r], fill=(226, 80, 106, 255))
        d.ellipse([x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6], fill=(143, 31, 55, 255))

    title(im, 'RAMPART', 46, 118, (236, 255, 246, 255), (142, 240, 192),
          'TWELVE WAVES  \u00b7  ONE ROAD  \u00b7  THREE TOWERS', (150, 220, 200, 255), 172)
    d = ImageDraw.Draw(im)
    d.rectangle([78, 806, 78 + 300, 810], fill=(142, 240, 192))
    d.text((82, 820), 'A FREE TOWER DEFENCE GAME', font=font(25), fill=(160, 210, 195, 255))
    vignette(im, 0.45)
    save(im, out)


# ------------------------------------------------------------------ inklands
def inklands(out):
    im = Image.new('RGBA', (W, H), (5, 13, 18, 255))
    vgrad(im, (8, 24, 28), (4, 10, 13))
    d = ImageDraw.Draw(im)
    cs = 26
    bx, by = (W - 16 * cs) / 2, 300
    blobs = [
        (0, (78, 240, 192), 5, 9, 3.3),
        (1, (255, 91, 127), 11, 3, 2.6),
        (2, (255, 179, 71), 3, 4, 2.1),
        (3, (169, 139, 255), 13, 11, 2.4),
    ]
    for owner, col, cc, rr, rad in blobs:
        for r in range(16):
            for c in range(16):
                if math.hypot(c - cc, r - rr) < rad + (0.8 if (c + r) % 5 == 0 else 0):
                    d.rectangle([bx + c * cs, by + r * cs, bx + c * cs + cs - 2, by + r * cs + cs - 2],
                                fill=col + (135,))
    # trail
    trail = [(5, 9), (5, 2), (10, 2), (10, 9), (6, 9)]
    d.line([(bx + (c + 0.5) * cs, by + (r + 0.5) * cs) for c, r in trail],
           fill=(78, 240, 192, 255), width=11, joint='curve')
    d.ellipse([bx + 6 * cs - 8, by + 9 * cs - 8, bx + 6 * cs + 14, by + 9 * cs + 14], fill=(182, 255, 223, 255))

    title(im, 'INKLANDS', 46, 122, (232, 255, 250, 255), (78, 240, 192),
          'CLAIM  \u00b7  CLOSE THE LOOP  \u00b7  CUT THE REST', (120, 220, 200, 255), 178)
    d = ImageDraw.Draw(im)
    d.rectangle([78, 806, 78 + 300, 810], fill=(78, 240, 192))
    d.text((82, 820), 'A FREE TERRITORY GAME', font=font(26), fill=(150, 220, 205, 255))
    vignette(im, 0.45)
    save(im, out)


# ------------------------------------------------------------------ doubloon
RANKS = [
    ('#d99a6c', '#8a4f2c', 'C'), ('#e6eaf2', '#8d97ab', 'S'), ('#ffdd7a', '#c3912a', 'G'),
    ('#ffe9a8', '#b8862c', '\u265b'), ('#ff8fa6', '#a3123c', '\u2666'), ('#8ff0b4', '#0f7a44', '\u25c6'),
    ('#8fc4ff', '#12459c', '\u2726'), ('#fff3b0', '#c98200', '\u2605'), ('#d9e3ff', '#4c5fa8', '\u263e'),
    ('#ffd0a0', '#d4470f', '\u2600'), ('#c8ffe8', '#0b8a7a', '\u2604'), ('#ffe9a8', '#7a4bd0', '\u2727'),
]


def coin(d, x, y, r, rank):
    c1, c2, mark = RANKS[rank]
    d.ellipse([x - r, y - r + r * 0.35, x + r, y + r + r * 0.35], fill=(0, 0, 0, 90))
    d.ellipse([x - r, y - r, x + r, y + r], fill=c1, outline=c2, width=4)
    d.ellipse([x - r * 0.74, y - r * 0.74, x + r * 0.74, y + r * 0.74], outline=c2, width=2)
    d.ellipse([x - r * 0.5, y - r * 0.56, x - r * 0.06, y - r * 0.2], fill=(255, 255, 255, 90))
    f = font(int(r * 0.95))
    tw = d.textlength(mark, font=f)
    d.text((x - tw / 2, y - r * 0.64), mark, font=f, fill=c2)


def doubloon(out):
    im = Image.new('RGBA', (W, H), (11, 8, 23, 255))
    vgrad(im, (38, 26, 66), (8, 6, 16))
    glow(im, [W / 2 - 340, 300, W / 2 + 340, 860], (255, 221, 122), blur=120, alpha=70)
    d = ImageDraw.Draw(im)
    coin(d, W / 2, 560, 150, 11)
    coin(d, W / 2 - 250, 610, 96, 9)
    coin(d, W / 2 + 250, 610, 96, 7)
    coin(d, W / 2 - 400, 470, 68, 4)
    coin(d, W / 2 + 400, 470, 68, 5)
    title(im, 'DOUBLOON', 46, 118, (255, 246, 220, 255), (255, 221, 122),
          'MERGE  \u00b7  CLIMB  \u00b7  TWELVE RANKS', (255, 225, 150, 255), 176)
    d = ImageDraw.Draw(im)
    d.rectangle([78, 806, 78 + 300, 810], fill=(255, 221, 122))
    d.text((82, 820), 'A FREE MERGE GAME', font=font(26), fill=(240, 215, 170, 255))
    vignette(im, 0.42)
    save(im, out)


# ------------------------------------------------------------------ riftjump
def riftjump(out):
    im = Image.new('RGBA', (W, H), (20, 8, 40, 255))
    vgrad(im, (22, 10, 46), (255, 122, 60))
    d = ImageDraw.Draw(im)
    sg = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sg).ellipse([W - 480, 430, W - 200, 710], fill=(255, 226, 160, 220))
    im.alpha_composite(sg.filter(ImageFilter.GaussianBlur(26)))
    d = ImageDraw.Draw(im)
    d.ellipse([W - 470, 440, W - 210, 700], fill=(255, 232, 175, 235))
    # ridges
    d.polygon([(0, 700)] + [(x, 690 + math.sin(x * 0.007) * 55 + math.sin(x * 0.02) * 22) for x in range(0, W + 10, 16)] + [(W, 880), (0, 880)],
              fill=(30, 10, 44, 255))
    d.polygon([(0, 800)] + [(x, 790 + math.sin(x * 0.011 + 1.4) * 36) for x in range(0, W + 10, 14)] + [(W, 880), (0, 880)],
              fill=(18, 6, 30, 255))
    # islands
    for x, y, w in [(80, 800, 330), (520, 790, 260), (880, 810, 330)]:
        d.rectangle([x, y, x + w, 880], fill=(18, 10, 32, 255))
        d.rectangle([x, y, x + w, y + 6], fill=(255, 179, 94, 255))
    # runner
    rx, ry = 470, 700
    d.line([(rx - 6, ry), (rx + 18, ry + 26)], fill=(242, 230, 216, 255), width=10)
    d.line([(rx + 4, ry), (rx - 16, ry + 22)], fill=(242, 230, 216, 255), width=10)
    d.rounded_rectangle([rx - 14, ry - 52, rx + 14, ry + 4], radius=10, fill=(242, 230, 216, 255))
    d.rectangle([rx - 14, ry - 30, rx + 14, ry - 22], fill=(126, 240, 255, 255))
    d.ellipse([rx - 10, ry - 80, rx + 16, ry - 54], fill=(255, 224, 200, 255))
    d.line([(rx + 2, ry - 56), (rx - 46, ry - 40)], fill=(255, 91, 127, 255), width=9)
    # orbs arc
    for i in range(6):
        f = i / 5
        x = 250 + f * 520
        y = 690 - math.sin(f * math.pi) * 130
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(255, 233, 168, 255))
        d.ellipse([x - 20, y - 20, x + 20, y + 20], outline=(255, 200, 90, 60), width=3)
    title(im, 'RIFTJUMP', 46, 118, (255, 246, 230, 255), (255, 179, 94),
          'ONE BUTTON  \u00b7  NO BRAKES  \u00b7  NO END', (255, 210, 160, 255), 176)
    d = ImageDraw.Draw(im)
    d.rectangle([78, 806, 78 + 300, 810], fill=(255, 179, 94))
    d.text((82, 820), 'A FREE ONE-BUTTON RUNNER', font=font(25), fill=(255, 225, 195, 255))
    vignette(im, 0.3)
    save(im, out)


# --------------------------------------------------------------------- kiosk
def kiosk(out):
    im = Image.new('RGBA', (W, H), (18, 12, 20, 255))
    vgrad(im, (34, 22, 36), (14, 9, 16))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 74):
        d.line([(x, 290), (x, 720)], fill=(255, 255, 255, 8), width=2)
    for y in range(290, 720, 74):
        d.line([(0, y), (W, y)], fill=(255, 255, 255, 8), width=2)
    # neon
    glow(im, [W / 2 - 240, 226, W / 2 + 240, 330], (255, 111, 174), blur=50, alpha=80)
    d = ImageDraw.Draw(im)
    f = font(58)
    tw = d.textlength('KIOSK', font=f)
    d.text(((W - tw) / 2, 238), 'KIOSK', font=f, fill=(255, 198, 228, 255))
    # counter
    d.rectangle([0, 660, W, 760], fill=(58, 38, 32, 255))
    d.rectangle([0, 660, W, 676], fill=(138, 90, 58, 255))
    # customers
    for i, (x, col) in enumerate([(330, '#4a6fa8'), (520, '#a84a6f'), (710, '#4aa87a')]):
        y = 600 - i * 6
        cc = tuple(int(col[j:j + 2], 16) for j in (1, 3, 5))
        d.rounded_rectangle([x - 34, y - 96, x + 34, y], radius=16, fill=cc + (255,))
        d.ellipse([x - 22, y - 132, x + 22, y - 88], fill=(255, 224, 200, 255))
        d.pieslice([x - 24, y - 140, x + 24, y - 96], 180, 360, fill=(42, 26, 20, 255))
        d.rounded_rectangle([x - 40, y - 214, x + 40, y - 158], radius=14, fill=(255, 255, 255, 235))
        d.polygon([(x - 8, y - 160), (x + 8, y - 160), (x, y - 148)], fill=(255, 255, 255, 235))
        letter = 'CSJ'[i]
        f2 = font(34)
        d.text((x - d.textlength(letter, font=f2) / 2, y - 206), letter, font=f2, fill=(58, 38, 32, 255))
    # item buttons
    for i in range(4):
        x = 230 + i * 190
        col = ['#c98a52', '#e8c46a', '#ff9ab8', '#ffb347'][i]
        d.rounded_rectangle([x, 782, x + 160, 840], radius=14, fill=(255, 255, 255, 20),
                            outline=tuple(int(col[j:j + 2], 16) for j in (1, 3, 5)) + (255,), width=3)
    title(im, 'KIOSK', 52, 118, (255, 240, 246, 255), (255, 154, 208),
          'OPEN  \u00b7  SERVE  \u00b7  UPGRADE', (255, 190, 220, 255), 182)
    d = ImageDraw.Draw(im)
    d.rectangle([78, 806, 78 + 300, 810], fill=(255, 154, 208))
    d.text((82, 820), 'A FREE SHOP TYCOON', font=font(26), fill=(240, 200, 220, 255))
    vignette(im, 0.4)
    save(im, out)


if __name__ == '__main__':
    base = sys.argv[1] if len(sys.argv) > 1 else 'play/covers'
    for name, fn in (('trivault', trivault), ('foundry', foundry), ('rampart', rampart),
                     ('inklands', inklands), ('doubloon', doubloon), ('riftjump', riftjump),
                     ('kiosk', kiosk)):
        fn('%s/%s.jpg' % (base, name))
        print('cover', name)
