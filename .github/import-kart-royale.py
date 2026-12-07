#!/usr/bin/env python3
"""Import Kart Royale (batch 16) into play/kart-royale/.

Kart Royale is ryancampbell/kart-royale, a kart racer with no art assets at all:
every mesh, texture, livery, sound and note is generated in code at load time.
It is TypeScript on three.js, so unlike the plain-module games we host it does
need a build, and this script runs the author's own build (`tsc --noEmit &&
vite build`) at the pinned commit rather than serving a bundle from anywhere
else.

What is served: the Vite output in play/kart-royale/game/ (index.html, one
hashed JS chunk and one hashed stylesheet, plus the web manifest), built with
`--base=./` so it addresses its own folder and requests nothing outside it.
Source maps are not copied.

What is kept beside it: the whole source tree in play/kart-royale/game/source/
so the game we serve can be read and rebuilt, the licence, and SOURCE.md.

The card is cropped from the author's own screenshot docs/hero-drift.png (MIT
licensed with everything else).

Run from the repository root (needs node, npm and pillow for the cover):

    python3 .github/import-kart-royale.py
"""
import pathlib
import shutil
import subprocess
import sys
import tarfile

SHA = "036c0efb025f5ecf8fc31c405e9d818c61e03e21"
OUT = pathlib.Path("play/kart-royale")
COVERS = pathlib.Path("play/covers")
TARBALL = "https://codeload.github.com/ryancampbell/kart-royale/tar.gz/" + SHA
SRC = pathlib.Path("/tmp/kart-royale-src")

NOTE = """# Kart Royale - source note

- Upstream: https://github.com/ryancampbell/kart-royale
- Author: Ryan Campbell (https://racing.ryancampbell.com)
- Commit served here: {sha}
- Licence: MIT (see LICENSE), which covers the code and the screenshots in the
  upstream repository.

## What we changed

Nothing in the game. The author ships TypeScript and Vite, so we run their own
build at the pinned commit (`npm ci`, `tsc --noEmit`, `vite build --base=./`)
and serve the output. `--base=./` is the only build argument that differs from
`npm run build`, and it is there so the game loads from /play/kart-royale/game/
instead of asking for files at the root of the site.

The complete source tree is in source/ beside this note (src/, public/, the
test harnesses in tools/, the package files, the README and the art bible), so
this page can be rebuilt without going anywhere else. Only the upstream
screenshots in docs/, the .git folder and the source maps are left out.

## The card

play/covers/kart-royale.jpg is a crop of the author's own screenshot
docs/hero-drift.png - a tier-2 drift through the village section - not a
capture of our serving copy.

## Credits

Game, code, shaders, models, textures, liveries and audio: Ryan Campbell.
Runtime libraries: three.js, postprocessing, n8ao and simplex-noise (all MIT),
installed from the pinned package-lock.json and bundled into the served chunk.
There are no third-party image, model, font or sound files: there is not a
single art asset in the project.
"""

SERVED = "dist"
SOURCE = ("src", "public", "tools", "index.html", "package.json",
          "package-lock.json", "README.md", "ART_DIRECTION.md", "FEEDBACK.md")


def run(cmd, cwd=None):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run(cmd, cwd=cwd, check=True)


def fetch_sources():
    if SRC.exists():
        shutil.rmtree(SRC)
    tar = pathlib.Path("/tmp/kart-royale.tar.gz")
    run(["curl", "-fsSL", "--retry", "3", "-o", str(tar), TARBALL])
    SRC.mkdir(parents=True)
    with tarfile.open(tar) as tf:
        tf.extractall(SRC)
    tar.unlink()
    return next(SRC.iterdir())


def build(root):
    run(["npm", "ci", "--no-audit", "--no-fund"], cwd=root)
    run(["npx", "tsc", "--noEmit"], cwd=root)
    run(["npx", "vite", "build", "--base=./"], cwd=root)


def copy_served(root):
    game = OUT / "game"
    if game.exists():
        shutil.rmtree(game)
    game.mkdir(parents=True)
    dist = root / SERVED
    if not dist.is_dir():
        raise SystemExit("the build produced no dist/")
    for path in dist.rglob("*"):
        if path.is_dir() or path.suffix == ".map":
            continue
        target = game / path.relative_to(dist)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
    files = sum(1 for p in game.rglob("*") if p.is_file())
    total = sum(p.stat().st_size for p in game.rglob("*") if p.is_file())
    print("served  play/kart-royale/game  %d files, %.1f MB" % (files, total / 1e6))


def copy_source(root):
    source = OUT / "game" / "source"
    source.mkdir(parents=True)
    for name in SOURCE:
        src = root / name
        if not src.exists():
            raise SystemExit("missing %s at the pinned commit" % name)
        if src.is_dir():
            shutil.copytree(src, source / name)
        else:
            shutil.copy2(src, source / name)
    files = sum(1 for p in source.rglob("*") if p.is_file())
    total = sum(p.stat().st_size for p in source.rglob("*") if p.is_file())
    print("source  play/kart-royale/game/source  %d files, %.1f MB" % (files, total / 1e6))


def cover(root):
    from PIL import Image

    im = Image.open(root / "docs" / "hero-drift.png").convert("RGB")
    w, h = im.size
    # Centre-crop the wide screenshot to the 4:3 the cards use, then shrink it.
    cw = min(w, int(h * 4 / 3))
    x = (w - cw) // 2
    im = im.crop((x, 0, x + cw, h)).resize((480, 360), Image.LANCZOS)
    im.save(COVERS / "kart-royale.jpg", quality=88, optimize=True)
    print("cover play/covers/kart-royale.jpg 480x360")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    COVERS.mkdir(parents=True, exist_ok=True)
    root = fetch_sources()
    build(root)
    copy_served(root)
    copy_source(root)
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
