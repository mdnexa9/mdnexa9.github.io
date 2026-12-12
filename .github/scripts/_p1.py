#!/usr/bin/env python3
"""Build every arcade cover.

MODE=old-design  recapture only the games that still have the old cover
MODE=all         recapture every game
MODE=art         rebuild the six games with no usable game screen from their
                 own artwork, cut above and below the old big title
MODE=weak        recapture only the games whose cover shows a start screen or
                 an end screen: start the game and keep the frame that moves
"""
import base64
import io
import json
import os
import pathlib
import re
import statistics
import sys
import time

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageStat

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # art mode needs Pillow only
    sync_playwright = None

ROOT = pathlib.Path(__file__).resolve().parents[2]
GAMES = json.loads((ROOT / "play" / "games.json").read_text(encoding="utf-8"))
OUT = ROOT / "play" / "covers"
OUT.mkdir(parents=True, exist_ok=True)
SITE = "https://mdnexa.online"
SIDE = 512
MODE = os.environ.get("MODE", "old-design")
ART_DIR = pathlib.Path(os.environ.get("ART_DIR", ""))

# Games with no usable game screen: their page is blank, a 404 or a paused frame.
# highway-404 and prism-reaper keep their art as it is: it holds no title.
KEEP = {"slay-the-web", "dark-room", "wordpluck", "space-company", "city-builder",
        "hextris", "invaders", "six-and-seven", "highway-404", "prism-reaper"}

# Covers that caught a start screen, an instruction card or an end screen.
WEAK = {"tropical-island", "tinyworld", "slice-rush", "astray", "kilnheart", "minipunk"}

# Rows of the old artwork that hold no big title, top and bottom.
CROPS = {
    "dark-room": (305, 470),
    "hextris": (180, 330),
    "invaders": (222, 360),
    "six-and-seven": (0, 118),
    "slay-the-web": (312, 470),
    "underrun": (315, 470),
}

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]

LAUNCH_ARGS = [
    "--use-gl=angle",
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
    "--autoplay-policy=no-user-gesture-required",
    "--disable-dev-shm-usage",
    "--mute-audio",
]

HIDE_GATE = "#prot{display:none!important}"

# Pointer path and keys that wake a game that waits for input.
PLAY_PATH = [(0.32, 0.60), (0.68, 0.42), (0.50, 0.70), (0.36, 0.36), (0.64, 0.58)]
PLAY_KEYS = ["Space", "Enter", "ArrowLeft", "ArrowRight", "KeyW", "KeyD"]


def font_at(size):
    for path in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def looks_blank(path):
    try:
        with Image.open(path) as im:
            px = list(im.convert("L").resize((64, 64)).getdata())
        return statistics.pstdev(px) < 8
    except Exception:
        return True


def label(im, title):
    draw = ImageDraw.Draw(im)
    text = " ".join(title.replace("&amp;", "&").split()).upper()
    size = 26
    f = font_at(size)
    while size > 14 and draw.textlength(text, font=f) > SIDE - 100:
        size -= 1
        f = font_at(size)
    tw = int(draw.textlength(text, font=f))
    box = (26, 70, 26 + tw + 28, 70 + size + 18)
    chip = Image.new("RGBA", (SIDE, SIDE), (0, 0, 0, 0))
    ImageDraw.Draw(chip).rounded_rectangle(box, radius=12, fill=(6, 6, 14, 205))
    im = Image.alpha_composite(im.convert("RGBA"), chip).convert("RGB")
    ImageDraw.Draw(im).text((26 + 14, 70 + 7), text, font=f, fill=(244, 242, 255))
    return im


def polish(im):
    im = ImageEnhance.Color(im).enhance(1.14)
    im = ImageEnhance.Contrast(im).enhance(1.06)
    return im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=90, threshold=2))


def badge(dst, title):
    """Put the name chip on a cover that keeps its old artwork."""
    if not dst.exists():
        return
    im = Image.open(dst).convert("RGB").resize((SIDE, SIDE), Image.LANCZOS)
    strip = im.crop((0, 0, SIDE, 190))
    im.paste(Image.blend(strip, Image.new("RGB", (SIDE, 190), (4, 4, 12)), 0.45), (0, 0))
    foot = im.crop((0, SIDE - 130, SIDE, SIDE))
    im.paste(Image.blend(foot, Image.new("RGB", (SIDE, 130), (4, 4, 12)), 0.55), (0, SIDE - 130))
    label(im, title).save(dst, "JPEG", quality=90, optimize=True, progressive=True)


