#!/usr/bin/env python3
"""Import Almost There (batch 14) into play/almost-there/.

Almost There ships as one HTML file. The author also ships the script they use
to make it offline (scripts/make-offline.mjs): it downloads three.js r128 and
the four Google Fonts, drops them in web/vendor/, and rewrites the page to load
them from there. This script runs that build and copies the result, so the game
we serve makes no request outside its own folder.

What is copied: index.html (2.3 MB, the whole game) and web/vendor (three.js and
the four fonts). The licence travels with it, and SOURCE.md records where it
came from and what the offline build changed.

Run from the repository root (needs node 18 or newer for fetch, and pillow for
the cover):

    python3 .github/import-almost-there.py
"""
import pathlib
import shutil
import subprocess
import sys
import tarfile

SHA = "d5c675e9c4a8e9f85345603f5248620559551c27"
OUT = pathlib.Path("play/almost-there")
COVERS = pathlib.Path("play/covers")
TARBALL = "https://codeload.github.com/baysaI/almost-there/tar.gz/" + SHA
SRC = pathlib.Path("/tmp/almost-there-src")
FONT = "https://raw.githubusercontent.com/google/fonts/main/ofl/vt323/VT323-Regular.ttf"

NOTE = """# Almost There - source note

- Upstream: https://github.com/baysaI/almost-there
- Author: Mehmet Baysal (https://baysaI.github.io/almost-there/)
- Commit served here: {sha}
- Licence: MIT (see LICENSE), which covers the game and the files inside it.
- Built with: node 22 and the author's own `scripts/make-offline.mjs`

## What we changed

Nothing in the game. The author's offline build downloads the two things the
page used to load from other sites and puts them beside it:

- three.js r128 (MIT) -> vendor/three.min.js
- VT323, Reenie Beanie, Caveat and Cormorant Garamond (Google Fonts, SIL OFL /
  Apache 2.0) -> vendor/fonts.css and vendor/fonts/*.woff2

It then rewrites the page to load those local copies, so the game makes no
request outside this folder. The inline fallback the original page keeps for a
failed CDN is left as the author wrote it; it is never reached, because three.js
is already defined by the local script above it.

## The card

play/covers/almost-there.jpg is drawn for this site, not taken from the game: the
title in the game's own font (VT323, SIL OFL), on the same near-black, with the
diagonal rain the title screen is covered in.

## Credits, as the game itself lists them

Story, design and direction: Mehmet Baysal. Engine: three.js. Fonts: VT323,
Reenie Beanie, Caveat, Cormorant Garamond. Voices and sound: ElevenLabs. The
studio's own credits screen is inside the game.
"""


def run(cmd, cwd=None):
    print("+", " ".join(str(c) for c in cmd))
    subprocess.run(cmd, cwd=cwd, check=True)


def fetch_sources():
    if SRC.exists():
        shutil.rmtree(SRC)
    tar = pathlib.Path("/tmp/almost-there.tar.gz")
    run(["curl", "-fsSL", "--retry", "3", "-o", str(tar), TARBALL])
    SRC.mkdir(parents=True)
    with tarfile.open(tar) as tf:
        tf.extractall(SRC)
    tar.unlink()
    return next(SRC.iterdir())


def build(root):
    # The author's offline build writes web/index.html next to the sources and
    # fetches only what the page needs; it is idempotent and needs no install.
    run(["node", "scripts/make-offline.mjs"], cwd=root)
    web = root / "web"
    if not (web / "index.html").exists() or not (web / "vendor" / "three.min.js").exists():
        raise SystemExit("offline build did not produce web/index.html and web/vendor")
    return web


def copy_web(web):
    game = OUT / "game"
    if game.exists():
        shutil.rmtree(game)
    game.mkdir(parents=True)
    shutil.copy2(web / "index.html", game / "index.html")
    shutil.copytree(web / "vendor", game / "vendor")
    files = sum(1 for p in game.rglob("*") if p.is_file())
    total = sum(p.stat().st_size for p in game.rglob("*") if p.is_file())
    print("game  play/almost-there/game  %d files, %.1f MB" % (files, total / 1e6))


def cover():
    """Draw the arcade card in the game's own title-screen type.

    The game ships no screenshot to crop and a real-GPU capture is not something
    CI can make, so the card is drawn instead: the title in VT323 (the font the
    game itself uses), the same off-white on near-black, and the thin diagonal
    rain the title screen is covered in.
    """
    import random
    from PIL import Image, ImageDraw, ImageFont

    font_file = pathlib.Path("/tmp/VT323-Regular.ttf")
    if not font_file.exists():
        run(["curl", "-fsSL", "--retry", "3", "-o", str(font_file), FONT])
    W, H = 480, 360
    im = Image.new("RGB", (W, H), (6, 6, 5))
    d = ImageDraw.Draw(im)
    rnd = random.Random(7)
    for _ in range(150):
        x, y = rnd.randrange(W), rnd.randrange(H)
        n = rnd.randint(4, 12)
        d.line([(x, y), (x + n // 3, y + n)], fill=(40, 39, 35), width=1)
    d.rectangle([1, 1, W - 2, H - 2], outline=(28, 27, 24))

    big = ImageFont.truetype(str(font_file), 86)
    small = ImageFont.truetype(str(font_file), 26)
    tiny = ImageFont.truetype(str(font_file), 20)

    def spaced(text, font, y, fill, track):
        widths = [d.textlength(ch, font=font) for ch in text]
        total = sum(widths) + track * (len(text) - 1)
        x = (W - total) / 2
        for ch, w in zip(text, widths):
            d.text((x, y), ch, font=font, fill=fill)
            x += w + track

    spaced("ALMOST", big, 74, (217, 212, 197), 10)
    spaced("THERE", big, 150, (217, 212, 197), 10)
    spaced("A PS1-STYLE HORROR STORY", tiny, 252, (125, 120, 108), 3)
    spaced("FIVE DAYS - ONE HOUSE", tiny, 278, (125, 120, 108), 3)
    d.line([(W // 2 - 44, 306), (W // 2 + 44, 306)], fill=(53, 50, 43))
    spaced("FREE - IN THE BROWSER", small, 318, (140, 134, 120), 2)
    im.save(COVERS / "almost-there.jpg", quality=90, optimize=True)
    print("cover play/covers/almost-there.jpg 480x360")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    COVERS.mkdir(parents=True, exist_ok=True)
    root = fetch_sources()
    web = build(root)
    copy_web(web)
    run(["curl", "-fsSL", "--retry", "3", "-o", str(OUT / "game" / "LICENSE"),
         "https://raw.githubusercontent.com/baysaI/almost-there/%s/LICENSE" % SHA])
    (OUT / "game" / "SOURCE.md").write_text(NOTE.format(sha=SHA), encoding="utf-8")
    cover()
    print("done")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        print("failed:", exc, file=sys.stderr)
        raise
