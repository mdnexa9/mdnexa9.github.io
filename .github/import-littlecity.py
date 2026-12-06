#!/usr/bin/env python3
"""Import Little City (batch 10) into play/littlecity/.

Little City is a TypeScript game built with Vite, so this script does what the
author's own deploy does: it takes the sources at a pinned commit, installs the
locked dependencies, builds the browser bundle with the site's base path, and
keeps only what the game asks for at runtime (the page, its assets, the guide
pictures and the music). The analytics key is left empty on purpose, which
switches the game's PostHog client off entirely, so the copy served here makes
no request to anyone.

Upstream assets are not copied: every building, every line and every sound of
the town is drawn or made in code. Only the guide's proof pictures and the
piano pieces are files, and both are served from this folder.

Run from the repository root (needs node 22 and the repo's package-lock):

    python3 .github/import-littlecity.py
"""
import os
import pathlib
import shutil
import subprocess
import sys
import tarfile

SHA = "8f376b15d0e38d6b4e91ebae531a599166c9592a"
BASE = "/play/littlecity/game/"
OUT = pathlib.Path("play/littlecity")
COVERS = pathlib.Path("play/covers")
TARBALL = "https://codeload.github.com/yaoderek/littlecity/tar.gz/" + SHA
SRC = pathlib.Path("/tmp/littlecity-src")
DIST = pathlib.Path("/tmp/littlecity-dist")

# What the page and its modules ask for at runtime. dist/guide and dist/music are
# reached through import.meta.env.BASE_URL, the icons and the manifest through
# the head of index.html. The promo video and the social card are not part of
# the game, so they stay upstream.
KEEP = ["index.html", "assets", "guide", "music", "favicon.svg", "favicon.ico",
        "favicon.png", "favicon-32.png", "favicon-96.png", "apple-touch-icon.png",
        "icon-192.png", "icon-512.png", "manifest.webmanifest"]

NOTE = """# Little City - source note

- Upstream: https://github.com/yaoderek/littlecity
- Author: Derek Yao (https://github.com/yaoderek), with Nano-AI
- Commit served here: {sha}
- Licence: MIT (see LICENSE in this folder)
- Built with: node 22, `npm ci`, `vite build --base={base}`

## What we changed

We built the author's sources and kept the output the game needs at runtime.
Two things are different from the author's own deploy:

- The analytics key is empty. The game reads `VITE_POSTHOG_KEY` at build time
  and, with no key, never imports its PostHog client at all, so this copy sends
  no events anywhere.
- `index.html` has its canonical and preview tags rewritten by the build, and
  the links to the upstream `/about/` and `/guide/` pages are removed from the
  hidden page description, because those pages are not part of the game. The
  in-game guide, which is built from the game's own data and pictures, is kept.

The game is otherwise the author's build, unmodified. Nothing is loaded from
another site: the buildings are drawn in code, and the guide pictures and the
piano pieces are served from this folder.
"""


def run(cmd, cwd=None, env=None):
    print("+", " ".join(str(c) for c in cmd))
    subprocess.run(cmd, cwd=cwd, env=env, check=True)


def fetch_sources():
    if SRC.exists():
        shutil.rmtree(SRC)
    tar = pathlib.Path("/tmp/littlecity.tar.gz")
    run(["curl", "-fsSL", "--retry", "3", "-o", str(tar), TARBALL])
    SRC.mkdir(parents=True)
    with tarfile.open(tar) as tf:
        tf.extractall(SRC)
    tar.unlink()
    return next(SRC.iterdir())


def build(root):
    run(["npm", "ci", "--no-audit", "--no-fund"], cwd=root)
    env = dict(os.environ)
    # An empty key is the game's own switch for "no analytics".
    env["VITE_POSTHOG_KEY"] = ""
    env["VITE_POSTHOG_HOST"] = ""
    if DIST.exists():
        shutil.rmtree(DIST)
    run(["npx", "vite", "build", "--base=" + BASE, "--outDir", str(DIST)],
        cwd=root, env=env)


def copy_dist():
    game = OUT / "game"
    if game.exists():
        shutil.rmtree(game)
    game.mkdir(parents=True)
    for name in KEEP:
        src = DIST / name
        dst = game / name
        if src.is_dir():
            shutil.copytree(src, dst)
        else:
            shutil.copy2(src, dst)
    files = sum(1 for p in game.rglob("*") if p.is_file())
    total = sum(p.stat().st_size for p in game.rglob("*") if p.is_file())
    print("game  play/littlecity/game  %d files, %.1f MB" % (files, total / 1e6))


def strip_external_links():
    """Drop the canonical tag and the links to pages we do not serve."""
    page = OUT / "game" / "index.html"
    text = page.read_text(encoding="utf-8")
    text = text.replace('<link rel="canonical" href="https://littlecity.io/" />', "")
    text = text.replace(
        '<nav><a href="/about/" tabindex="-1">About Little City</a> \u00b7 '
        '<a href="/guide/" tabindex="-1">The guide: every special building and how to get it</a></nav>',
        "")
    page.write_text(text, encoding="utf-8")


def cover():
    from PIL import Image
    raw = pathlib.Path("/tmp/littlecity-welcome.jpg")
    run(["curl", "-fsSL", "--retry", "3", "-o", str(raw),
         "https://raw.githubusercontent.com/yaoderek/littlecity/%s/docs/readme/welcome.jpg" % SHA])
    im = Image.open(raw).convert("RGB")
    w, h = im.size
    # 4:3 arcade card, cropped from the middle of the author's 16:9 screenshot.
    if w / h > 4 / 3:
        tw, th = int(h * 4 / 3), h
    else:
        tw, th = w, int(w * 3 / 4)
    left, top = (w - tw) // 2, (h - th) // 2
    im = im.crop((left, top, left + tw, top + th)).resize((480, 360), Image.LANCZOS)
    im.save(COVERS / "littlecity.jpg", quality=86, optimize=True)
    raw.unlink()
    print("cover play/covers/littlecity.jpg 480x360")


def main():
    COVERS.mkdir(parents=True, exist_ok=True)
    root = fetch_sources()
    build(root)
    copy_dist()
    strip_external_links()
    run(["curl", "-fsSL", "--retry", "3", "-o", str(OUT / "game" / "LICENSE"),
         "https://raw.githubusercontent.com/yaoderek/littlecity/%s/LICENSE" % SHA])
    (OUT / "game" / "SOURCE.md").write_text(NOTE.format(sha=SHA, base=BASE), encoding="utf-8")
    cover()
    print("done")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        print("failed:", exc, file=sys.stderr)
        raise
