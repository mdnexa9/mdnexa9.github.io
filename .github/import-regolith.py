#!/usr/bin/env python3
"""Import REGOLITH (batch 15) into play/regolith/.

REGOLITH - The Silence at Anaxagoras is a lunar rover survey game by winch
(winchxyz/moon-rover): plain ES modules, no build step, no npm install and no
third-party assets. The only library it uses is three.js, which the author
vendors into vendor/three, so the copy we serve requests nothing outside its
own folder.

What is copied: index.html, src/ (the game, the UI and its stylesheet),
assets/ (the texture notes) and vendor/ (three.js r160 and the four addons the
post-processing chain imports). The licence travels with it and SOURCE.md
records where it came from.

The card is cropped from the author's own hero screenshot (docs/hero.jpg in the
repository, MIT licensed with everything else).

Run from the repository root (needs pillow for the cover):

    python3 .github/import-regolith.py
"""
import pathlib
import shutil
import subprocess
import sys
import tarfile

SHA = "f5f25ba6bf7477c612b408b265c9275a4fd1200d"
OUT = pathlib.Path("play/regolith")
COVERS = pathlib.Path("play/covers")
TARBALL = "https://codeload.github.com/winchxyz/moon-rover/tar.gz/" + SHA
SRC = pathlib.Path("/tmp/regolith-src")

NOTE = """# REGOLITH - source note

- Upstream: https://github.com/winchxyz/moon-rover
- Author: winch (https://winchxyz.github.io/moon-rover/)
- Commit served here: {sha}
- Licence: MIT (see LICENSE), which covers the game, the vendored three.js and
  the screenshots in the upstream repository.

## What we changed

Nothing in the game. The author ships it as static ES modules with no build
step and no asset files, so index.html, src/, assets/ and vendor/ are copied
exactly as they are at the pinned commit.

The only files left behind are the ones the page never asks for: docs/ (the
screenshots in the upstream README), server.js (a 40-line local static server),
CLAUDE.md and package.json (which only describes that server).

## The card

play/covers/regolith.jpg is a crop of the author's own screenshot
docs/hero.jpg - the rover on the floor of Anaxagoras with its wheel ruts
running back to the horizon - not a capture of our serving copy.

## Credits

Game, code, shaders, textures and audio: winch. Engine: three.js r160 (MIT),
vendored by the author. No third-party fonts, models or sound files: every
texture is drawn in code and every sound is synthesised.
"""

COPY = ("index.html", "src", "assets", "vendor")


def run(cmd, cwd=None):
    print("+", " ".join(str(c) for c in cmd))
    subprocess.run(cmd, cwd=cwd, check=True)


def fetch_sources():
    if SRC.exists():
        shutil.rmtree(SRC)
    tar = pathlib.Path("/tmp/regolith.tar.gz")
    run(["curl", "-fsSL", "--retry", "3", "-o", str(tar), TARBALL])
    SRC.mkdir(parents=True)
    with tarfile.open(tar) as tf:
        tf.extractall(SRC)
    tar.unlink()
    return next(SRC.iterdir())


def copy_tree(root):
    game = OUT / "game"
    if game.exists():
        shutil.rmtree(game)
    game.mkdir(parents=True)
    for name in COPY:
        src = root / name
        if not src.exists():
            raise SystemExit("missing %s at the pinned commit" % name)
        if src.is_dir():
            shutil.copytree(src, game / name)
        else:
            shutil.copy2(src, game / name)
    files = sum(1 for p in game.rglob("*") if p.is_file())
    total = sum(p.stat().st_size for p in game.rglob("*") if p.is_file())
    print("game  play/regolith/game  %d files, %.1f MB" % (files, total / 1e6))


def cover(root):
    from PIL import Image

    im = Image.open(root / "docs" / "hero.jpg").convert("RGB")
    w, h = im.size
    # Centre-crop the 2:1 hero to the 4:3 the cards use, then shrink it.
    cw = min(w, int(h * 4 / 3))
    x = (w - cw) // 2
    im = im.crop((x, 0, x + cw, h)).resize((480, 360), Image.LANCZOS)
    im.save(COVERS / "regolith.jpg", quality=88, optimize=True)
    print("cover play/covers/regolith.jpg 480x360")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    COVERS.mkdir(parents=True, exist_ok=True)
    root = fetch_sources()
    copy_tree(root)
    shutil.copy2(root / "LICENSE", OUT / "game" / "LICENSE")
    (OUT / "game" / "SOURCE.md").write_text(NOTE.format(sha=SHA), encoding="utf-8")
    cover(root)
    print("done")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        print("failed:", exc, file=sys.stderr)
        raise
