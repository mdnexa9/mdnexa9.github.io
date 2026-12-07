#!/usr/bin/env python3
"""Import Rainline (batch 13) into play/rainline/.

Rainline is a TypeScript game on three.js that already ships a "portal" build:
relative asset paths, one page, the site's own landing page left out. That is
exactly the shape a game served from a folder needs, so this script builds that
mode rather than inventing a base path of its own.

What is copied: the page, its bundle and fonts, the car and traffic models, the
textures, the HDRI skies, the music and the icons - everything the game asks
for as it plays. The licence, the author's ASSETS.md (which lists every model,
texture and sound with its source and licence) and the two licence texts travel
with the game.

Run from the repository root (needs node 22.18 or newer and the lockfile):

    python3 .github/import-rainline.py
"""
import pathlib
import shutil
import subprocess
import sys
import tarfile

SHA = "164d57d590302eea469e9246fbc7eee54de42117"
OUT = pathlib.Path("play/rainline")
COVERS = pathlib.Path("play/covers")
TARBALL = "https://codeload.github.com/marginsystems/rainline/tar.gz/" + SHA
SRC = pathlib.Path("/tmp/rainline-src")
DIST = None  # set to <repo>/dist-portal after the sources are fetched

NOTE = """# Rainline - source note

- Upstream: https://github.com/marginsystems/rainline
- Author: Marginsystems (https://rainline.openwebarcade.com)
- Commit served here: {sha}
- Licence: MIT for the code and the files made for the game (see LICENSE);
  the models, textures, sounds and fonts keep the licences listed in ASSETS.md
  (CC0 1.0, CC BY 4.0, SIL OFL 1.1), and those credits are kept here.
- Built with: node 22, `npm ci`, `vite build --mode portal`

## What we changed

Nothing in the game. We ran the author's own portal build, the one they make
for game portals, which already writes relative asset paths and leaves the
site's landing page out.

The private `public/local/` folder the author uses for sounds licensed from
Splice is not in the repository and is not served here: the game runs fully
offline and makes no request outside this folder.

The credits stay where the author put them: ASSETS.md in this folder lists every
shipped file with its source, its changes and its licence, and the licence texts
are beside it.
"""


def run(cmd, cwd=None):
    print("+", " ".join(str(c) for c in cmd))
    subprocess.run(cmd, cwd=cwd, check=True)


def fetch_sources():
    if SRC.exists():
        shutil.rmtree(SRC)
    tar = pathlib.Path("/tmp/rainline.tar.gz")
    run(["curl", "-fsSL", "--retry", "3", "-o", str(tar), TARBALL])
    SRC.mkdir(parents=True)
    with tarfile.open(tar) as tf:
        tf.extractall(SRC)
    tar.unlink()
    return next(SRC.iterdir())


def build(root):
    global DIST
    run(["npm", "ci", "--no-audit", "--no-fund"], cwd=root)
    # The portal build writes the project's own dist-portal, the same folder the
    # author's `npm run build:portal` uses: vite only copies `public/` into its
    # default output folder, so building somewhere else would leave the models,
    # textures and music behind.
    DIST = root / "dist-portal"
    if DIST.exists():
        shutil.rmtree(DIST)
    # tsc is not run: the build here is vite's, and the sources at this commit
    # are the author's release commit.
    run(["npx", "vite", "build", "--mode", "portal"], cwd=root)


def copy_dist():
    game = OUT / "game"
    if game.exists():
        shutil.rmtree(game)
    game.mkdir(parents=True)
    for entry in sorted(DIST.iterdir()):
        dst = game / entry.name
        if entry.is_dir():
            shutil.copytree(entry, dst)
        else:
            shutil.copy2(entry, dst)
    files = sum(1 for p in game.rglob("*") if p.is_file())
    total = sum(p.stat().st_size for p in game.rglob("*") if p.is_file())
    print("game  play/rainline/game  %d files, %.1f MB" % (files, total / 1e6))


def cover():
    from PIL import Image
    raw = pathlib.Path("/tmp/rainline-night.png")
    run(["curl", "-fsSL", "--retry", "3", "-o", str(raw),
         "https://raw.githubusercontent.com/marginsystems/rainline/%s/docs/night-circuit.png" % SHA])
    im = Image.open(raw).convert("RGB")
    w, h = im.size
    # 4:3 arcade card, cropped from the middle of the author's screenshot.
    if w / h > 4 / 3:
        tw, th = int(h * 4 / 3), h
    else:
        tw, th = w, int(w * 3 / 4)
    left, top = (w - tw) // 2, (h - th) // 2
    im = im.crop((left, top, left + tw, top + th)).resize((480, 360), Image.LANCZOS)
    im.save(COVERS / "rainline.jpg", quality=88, optimize=True)
    raw.unlink()
    print("cover play/covers/rainline.jpg 480x360")


def main():
    COVERS.mkdir(parents=True, exist_ok=True)
    root = fetch_sources()
    build(root)
    copy_dist()
    for name in ("LICENSE", "ASSETS.md"):
        run(["curl", "-fsSL", "--retry", "3", "-o", str(OUT / "game" / name),
             "https://raw.githubusercontent.com/marginsystems/rainline/%s/%s" % (SHA, name)])
    lic = OUT / "game" / "licenses"
    if lic.exists():
        shutil.rmtree(lic)
    lic.mkdir(parents=True)
    for name in ("CC0-1.0.txt", "CC-BY-4.0.txt"):
        run(["curl", "-fsSL", "--retry", "3", "-o", str(lic / name),
             "https://raw.githubusercontent.com/marginsystems/rainline/%s/licenses/%s" % (SHA, name)])
    (OUT / "game" / "SOURCE.md").write_text(NOTE.format(sha=SHA), encoding="utf-8")
    cover()
    print("done")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        print("failed:", exc, file=sys.stderr)
        raise
