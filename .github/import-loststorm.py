#!/usr/bin/env python3
"""Import The Lost Storm (batch 12) into play/loststorm/.

The Lost Storm is a TypeScript game on three.js, and it already ships a
"portal" build for game portals: relative asset paths, one page, the site's
marketing and legal pages left out. That is exactly the shape a game served
from a folder needs, so this script builds that mode rather than inventing a
base path of its own.

What is copied: the page, its bundle, the fonts, the models and the textures
the game loads as it plays, and the icons. What is left upstream: the promo
videos under `landing/` and the source repository's tools and Blender files.

Run from the repository root (needs node 22 or newer and the lockfile):

    python3 .github/import-loststorm.py
"""
import pathlib
import shutil
import subprocess
import sys
import tarfile

SHA = "fb841a39a0a598c10060ffc07099d3c42f62e0ef"
OUT = pathlib.Path("play/loststorm")
COVERS = pathlib.Path("play/covers")
TARBALL = "https://codeload.github.com/marginsystems/the-lost-storm/tar.gz/" + SHA
SRC = pathlib.Path("/tmp/storm-src")
DIST = pathlib.Path("/tmp/storm-dist")

# Not part of the game: the landing page's promo clips.
SKIP = {"landing"}

NOTE = """# The Lost Storm - source note

- Upstream: https://github.com/marginsystems/the-lost-storm
- Author: Marginsystems (https://theloststorm.com)
- Commit served here: {sha}
- Licence: MIT (see LICENSE in this folder)
- Built with: node 22, `npm ci`, `vite build --mode portal`

## What we changed

Nothing in the game. We ran the author's own portal build, the one they make
for game portals, which already writes relative asset paths and leaves the
site's landing, privacy and terms pages out. We keep that output as it comes,
minus the promo videos under `landing/`, which the game itself never asks for.

The page keeps the author's title-screen credits, the CC BY 4.0 attribution
for the character models and the links to theloststorm.com's guide, privacy
and terms pages, because the licence and the credits ask for them.

Everything the game draws is loaded from this folder: no request goes to
another site.
"""


def run(cmd, cwd=None):
    print("+", " ".join(str(c) for c in cmd))
    subprocess.run(cmd, cwd=cwd, check=True)


def fetch_sources():
    if SRC.exists():
        shutil.rmtree(SRC)
    tar = pathlib.Path("/tmp/storm.tar.gz")
    run(["curl", "-fsSL", "--retry", "3", "-o", str(tar), TARBALL])
    SRC.mkdir(parents=True)
    with tarfile.open(tar) as tf:
        tf.extractall(SRC)
    tar.unlink()
    return next(SRC.iterdir())


def build(root):
    run(["npm", "ci", "--no-audit", "--no-fund"], cwd=root)
    if DIST.exists():
        shutil.rmtree(DIST)
    # tsc is not run: the build here is vite's, and the sources at this commit
    # are the author's release commit.
    run(["npx", "vite", "build", "--mode", "portal", "--outDir", str(DIST)], cwd=root)


def copy_dist():
    game = OUT / "game"
    if game.exists():
        shutil.rmtree(game)
    game.mkdir(parents=True)
    for entry in sorted(DIST.iterdir()):
        if entry.name in SKIP:
            continue
        dst = game / entry.name
        if entry.is_dir():
            shutil.copytree(entry, dst)
        else:
            shutil.copy2(entry, dst)
    files = sum(1 for p in game.rglob("*") if p.is_file())
    total = sum(p.stat().st_size for p in game.rglob("*") if p.is_file())
    print("game  play/loststorm/game  %d files, %.1f MB" % (files, total / 1e6))


def cover():
    from PIL import Image
    raw = pathlib.Path("/tmp/storm-gameplay.webp")
    run(["curl", "-fsSL", "--retry", "3", "-o", str(raw),
         "https://raw.githubusercontent.com/marginsystems/the-lost-storm/%s/docs/images/gameplay.webp" % SHA])
    im = Image.open(raw).convert("RGB")
    w, h = im.size
    # 4:3 arcade card, cropped from the middle of the author's screenshot.
    if w / h > 4 / 3:
        tw, th = int(h * 4 / 3), h
    else:
        tw, th = w, int(w * 3 / 4)
    left, top = (w - tw) // 2, (h - th) // 2
    im = im.crop((left, top, left + tw, top + th)).resize((480, 360), Image.LANCZOS)
    im.save(COVERS / "loststorm.jpg", quality=86, optimize=True)
    raw.unlink()
    print("cover play/covers/loststorm.jpg 480x360")


def main():
    COVERS.mkdir(parents=True, exist_ok=True)
    root = fetch_sources()
    build(root)
    copy_dist()
    run(["curl", "-fsSL", "--retry", "3", "-o", str(OUT / "game" / "LICENSE"),
         "https://raw.githubusercontent.com/marginsystems/the-lost-storm/%s/LICENSE" % SHA])
    (OUT / "game" / "SOURCE.md").write_text(NOTE.format(sha=SHA), encoding="utf-8")
    cover()
    print("done")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        print("failed:", exc, file=sys.stderr)
        raise
