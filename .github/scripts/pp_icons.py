#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Draw the favicon set from the studio mark.

The site's logo is three gradient shapes on a near-black tile. Google shows a
favicon at 16-48px on a white card, where that reads as a dark smudge — the
search result for "mdnexa" showed exactly that. Here the same geometry is drawn
white on the studio gradient, and 16-48px uses a simplified N, so it stays
legible at any size and on any background.

Writes: favicon.ico (multi-size), assets/icon-{16,32,48,96,144,180,192,256,384,512}.png,
assets/apple-touch-icon.png, assets/icon-512-rounded.png (maskable).

Needs Pillow: python3 -m pip install pillow
Run from the repo root: python3 .github/scripts/pp_icons.py
"""
from PIL import Image, ImageChops, ImageDraw

C1 = (0x4E, 0xD5, 0xFF)  # cyan
C2 = (0x9E, 0x6D, 0xF7)  # violet
SS = 4  # supersample for the mark

PNGS = [16, 32, 48, 96, 144, 180, 192, 256, 384, 512]


def gradient(size):
    """Horizontal brand ramp, cheap and exact at any size."""
    ramp = Image.new("RGB", (256, 1))
    for i in range(256):
        t = i / 255.0
        ramp.putpixel((i, 0), tuple(round(C1[j] + (C2[j] - C1[j]) * t) for j in range(3)))
    return ramp.resize((size, size), Image.NEAREST)


def mark_alpha(size, pad=0.12):
    """The logo geometry as a white silhouette, antialiased, from a 420 box."""
    s = size * SS
    layer = Image.new("L", (s, s), 0)
    d = ImageDraw.Draw(layer)
    inset = s * pad
    k = (s - 2 * inset) / 420.0
    bar = 98 * k

    def box(x, y, w, h):
        return [inset + x * k, inset + y * k, inset + x * k + w, inset + y * k + h]

    d.rounded_rectangle(box(0, 85, bar, 331), radius=26 * k, fill=255)        # left bar
    d.rounded_rectangle(box(322, 0, bar, 330), radius=26 * k, fill=255)       # right bar
    d.polygon([(inset + 140 * k, inset + 112 * k), (inset + 258 * k, inset + 164 * k),
               (inset + 272 * k, inset + 196 * k), (inset + 258 * k, inset + 250 * k),
               (inset + 140 * k, inset + 202 * k)], fill=255)                  # middle band
    return layer.resize((size, size), Image.LANCZOS)


def letter_alpha(size, pad=0.16):
    """A simplified N for 16-48px, where the three-part mark turns into a blob."""
    s = size * SS
    layer = Image.new("L", (s, s), 0)
    d = ImageDraw.Draw(layer)
    inset = s * pad
    w = s - 2 * inset
    bar = w * 0.24
    r = bar * 0.42
    d.rounded_rectangle([inset, inset, inset + bar, inset + w], radius=r, fill=255)
    d.rounded_rectangle([inset + w - bar, inset, inset + w, inset + w], radius=r, fill=255)
    d.line([(inset + bar * 0.55, inset + bar * 0.55), (inset + w - bar * 0.55, inset + w - bar * 0.55)],
           fill=255, width=int(bar * 1.05))
    return layer.resize((size, size), Image.LANCZOS)


def icon(size, pad=0.12, radius=0.22, square=False, simple=False):
    tile = gradient(size).convert("RGBA")
    white = Image.new("RGBA", (size, size), (255, 255, 255, 255))
    tile.paste(white, (0, 0), letter_alpha(size) if simple else mark_alpha(size, pad))
    if not square:
        mask = Image.new("L", (size, size), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, size - 1, size - 1],
                                               radius=int(size * radius), fill=255)
        tile.putalpha(ImageChops.multiply(tile.getchannel("A"), mask))
    return tile


def main():
    frames = [icon(s, simple=s <= 64) for s in (16, 32, 48, 64, 128, 256)]
    frames[-1].save("favicon.ico", format="ICO",
                    sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
                    append_images=frames[:-1])
    for size in PNGS:
        icon(size, simple=size <= 48).save("assets/icon-%d.png" % size)
    icon(180, pad=0.12, radius=0.0, square=True).save("assets/apple-touch-icon.png")
    icon(512, pad=0.18, radius=0.0, square=True).save("assets/icon-512-rounded.png")
    print("icons written:", 1 + len(PNGS) + 2)


if __name__ == "__main__":
    main()
