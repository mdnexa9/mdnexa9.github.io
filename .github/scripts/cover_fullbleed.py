#!/usr/bin/env python3
"""Covers: make the game art fill the square tile."""
import os, pathlib

ROOT = pathlib.Path(os.environ.get("REPO_ROOT") or pathlib.Path(__file__).resolve().parents[2])
p = ROOT / ".github/scripts/arcade_covers.py"
s = open(p, encoding="utf-8", newline="").read()
E = "\r\n" if "\r\n" in s else "\n"

start = s.index("    if 0.9 <= w / h <= 1.15:")
marker = 'label(im, title).save(dst, "JPEG", quality=90, optimize=True, progressive=True)'
end = s.index(marker, start) + len(marker)

new = E.join([
    "    # Full-bleed: the game art fills the whole square, never a small frame",
    "    # inside a dark box. A wide capture is cropped to its square middle.",
    "    im = polish(crop)",
    "",
    "    # Soft scrim at the top and the bottom so the name stays readable on",
    "    # bright art, and the tile keeps an edge next to its neighbours.",
    '    scrim = Image.new("L", (SIDE, SIDE), 0)',
    "    d = ImageDraw.Draw(scrim)",
    "    d.rectangle((0, 0, SIDE, 132), fill=104)",
    "    d.rectangle((0, SIDE - 116, SIDE, SIDE), fill=84)",
    "    scrim = scrim.filter(ImageFilter.GaussianBlur(54))",
    '    im = Image.composite(Image.blend(im, Image.new("RGB", (SIDE, SIDE), (4, 4, 12)), 0.52), im, scrim)',
    '    ' + marker,
])
s = s[:start] + new + s[end:]
open(p, "w", encoding="utf-8", newline="").write(s)
print("patched .github/scripts/arcade_covers.py")
