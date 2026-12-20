#!/usr/bin/env python3
"""Rebuild every raster site icon from the X / Facebook brand mark.

Source of truth: assets/brand-mark.jpg (the N mark used as the profile
picture on X and Facebook). The old icons showed the retired gradient
square, so itch, Bluesky, Android and browser tabs had the wrong logo.
"""
import pathlib
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "brand-mark.jpg"
A = ROOT / "assets"

SIZES = [16, 32, 48, 96, 144, 192, 256, 384, 512]


def rounded(im, radius_ratio=0.215):
    w, h = im.size
    r = int(min(w, h) * radius_ratio)
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=255)
    out = im.convert("RGBA")
    out.putalpha(mask)
    return out


def main():
    mark = Image.open(SRC).convert("RGB")
    if mark.size != (512, 512):
        mark = mark.resize((512, 512), Image.LANCZOS)
    for s in SIZES:
        mark.resize((s, s), Image.LANCZOS).save(A / f"icon-{s}.png")
    rounded(mark).resize((512, 512), Image.LANCZOS).save(A / "icon-512-rounded.png")
    for s, name in ((32, "favicon-32.png"), (192, "favicon-192.png")):
        mark.resize((s, s), Image.LANCZOS).save(A / name)
    # iOS adds its own mask, so keep the apple icon square and full-bleed.
    mark.resize((180, 180), Image.LANCZOS).save(A / "apple-touch-icon.png")
    mark.resize((256, 256), Image.LANCZOS).save(A / "icon-180.png")
    mark.save(ROOT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    print("icons rebuilt from", SRC.relative_to(ROOT))


if __name__ == "__main__":
    main()
