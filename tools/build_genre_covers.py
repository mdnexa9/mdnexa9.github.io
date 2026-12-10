#!/usr/bin/env python3
"""Covers for the genre links that appear under a game page.

Those links show a small cover of the genre next to its name. Eight of the
files they ask for were never made, so the browser showed a broken image on
115 game pages. This script builds each one as a 2x2 collage of the four
best-rated covers in that genre — no text, because the link already carries
the label.

    python3 tools/build_genre_covers.py
"""
import json
import pathlib

from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAY = ROOT / "play"
COVERS = PLAY / "covers"
SIZE = 360
HALF = SIZE // 2
GAP = 3

GENRES = {
    "idle-games": "idle",
    "strategy-games": "strategy",
    "card-games": "cards",
    "rpg-games": "rpg",
    "tower-defence-games": "tower",
    "puzzle-games": "puzzle",
    "tycoon-games": "tycoon",
    "shooting-games": "shooter",
}


def square(path, side):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    edge = min(w, h)
    im = im.crop(((w - edge) // 2, (h - edge) // 2, (w + edge) // 2, (h + edge) // 2))
    return im.resize((side, side), Image.LANCZOS)


def main():
    rows = json.loads((PLAY / "games.json").read_text(encoding="utf-8"))
    for name, cat in GENRES.items():
        picks = sorted((g for g in rows if g["category"] == cat), key=lambda g: -g["score"])[:4]
        if len(picks) < 4:
            picks += [g for g in rows if g["slug"] not in {p["slug"] for p in picks}][:4 - len(picks)]
        canvas = Image.new("RGB", (SIZE, SIZE), (7, 9, 18))
        for i, g in enumerate(picks):
            tile = square(COVERS / (g["slug"] + ".jpg"), HALF - GAP)
            x = (i % 2) * HALF + (GAP if i % 2 else 0)
            y = (i // 2) * HALF + (GAP if i // 2 else 0)
            canvas.paste(tile, (x, y))
        veil = Image.new("RGB", (SIZE, SIZE), (5, 6, 15))
        canvas = Image.blend(canvas, veil, 0.22)
        ImageDraw.Draw(canvas).rectangle([0, 0, SIZE - 1, SIZE - 1], outline=(30, 40, 70), width=2)
        out = COVERS / (name + ".jpg")
        canvas.save(out, "JPEG", quality=84, optimize=True, progressive=True)
        print(out.name, len(picks), "games:", ", ".join(g["slug"] for g in picks))


if __name__ == "__main__":
    main()
