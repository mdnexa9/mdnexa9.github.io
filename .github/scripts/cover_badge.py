#!/usr/bin/env python3
"""Give the last eleven covers the same look as the rest.

These games either cannot be screenshotted (blank page or 404) or came back
blank, so they keep their old art. This script hides the old big title at the
bottom with a dark fade and draws the same small name chip at the top left.
"""
import json
import pathlib

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[2]
COVERS = ROOT / "play" / "covers"
GAMES = {g["slug"]: g["title"] for g in json.loads((ROOT / "play" / "games.json").read_text(encoding="utf-8"))}
SIDE = 512
SLUGS = ["invaders", "underrun", "six-and-seven", "highway-404", "prism-reaper",
         "slay-the-web", "dark-room", "wordpluck", "space-company", "city-builder", "hextris"]
FONTS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]


def font_at(size):
    for path in FONTS:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def chip(im, title):
    draw = ImageDraw.Draw(im)
    text = " ".join(title.replace("&amp;", "&").split()).upper()
    size = 26
    f = font_at(size)
    while size > 14 and draw.textlength(text, font=f) > SIDE - 100:
        size -= 1
        f = font_at(size)
    tw = int(draw.textlength(text, font=f))
    box = (26, 70, 26 + tw + 28, 70 + size + 18)
    layer = Image.new("RGBA", (SIDE, SIDE), (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle(box, radius=12, fill=(6, 6, 14, 200))
    im = Image.alpha_composite(im.convert("RGBA"), layer).convert("RGB")
    ImageDraw.Draw(im).text((40, 77), text, font=f, fill=(244, 242, 255))
    return im


def fade_bottom(im):
    band = 180
    grad = Image.new("L", (1, band), 0)
    for y in range(band):
        grad.putpixel((0, y), int((y / (band - 1)) ** 1.5 * 255))
    grad = grad.resize((SIDE, band))
    dark = Image.new("RGB", (SIDE, band), (7, 7, 15))
    im.paste(Image.composite(dark, im.crop((0, SIDE - band, SIDE, SIDE)), grad), (0, SIDE - band))
    return im


def main():
    done = []
    for slug in SLUGS:
        path = COVERS / (slug + ".jpg")
        if not path.exists():
            print("missing", slug)
            continue
        im = Image.open(path).convert("RGB").resize((SIDE, SIDE), Image.LANCZOS)
        im = fade_bottom(im)
        chip(im, GAMES.get(slug, slug)).save(path, "JPEG", quality=90, optimize=True, progressive=True)
        done.append(slug)
    print("done", len(done), done)


if __name__ == "__main__":
    main()
