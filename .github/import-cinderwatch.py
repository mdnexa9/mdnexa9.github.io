#!/usr/bin/env python3
"""Import Cinderwatch (batch 9) into play/cinderwatch/.

Cinderwatch is one built HTML file: every model, texture and sound is generated
in code, so there is nothing to install, build or rewrite. The script copies the
file at a pinned commit, keeps the author's licence text and a short note on the
source next to it, and crops the arcade cover from the author's screenshot.

Run from the repository root:  python3 .github/import-cinderwatch.py
"""
import pathlib
import subprocess

SHA = "6640b81286df8b1fd2e5a745b48211c4a9323f83"
RAW = "https://raw.githubusercontent.com/kevintngo/cinderwatch/%s/" % SHA
OUT = pathlib.Path("play/cinderwatch")
COVERS = pathlib.Path("play/covers")

NOTE = """# Cinderwatch - source note

- Upstream: https://github.com/kevintngo/cinderwatch
- Author: kevintngo (https://github.com/kevintngo)
- Commit served here: {sha}
- Licence: MIT (see LICENSE in this folder)
- File served: index.html, the author's own build (`python3 tools/build.py` in
  the upstream repository joins src/*.js and inlines three.js from vendor/).

## What we changed

Nothing. The game is a single self-contained HTML file: all models, textures
and sounds are generated in code, and it makes no network requests, so it is
served here exactly as its author built it. The arcade cover is cropped from
the author's own `media/screenshot.jpg`.

The upstream repository's `src/`, `tools/`, `vendor/` and `media/` folders are
not needed at runtime and are not copied here; they stay available upstream at
the commit above.
"""


def fetch(name, dest):
    subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", str(dest), RAW + name], check=True)


def main():
    (OUT / "game").mkdir(parents=True, exist_ok=True)
    COVERS.mkdir(parents=True, exist_ok=True)

    fetch("index.html", OUT / "game" / "index.html")
    print("game  play/cinderwatch/game/index.html %d bytes" %
          (OUT / "game" / "index.html").stat().st_size)

    fetch("LICENSE", OUT / "game" / "LICENSE")
    (OUT / "game" / "SOURCE.md").write_text(NOTE.format(sha=SHA), encoding="utf-8")

    from PIL import Image
    raw = pathlib.Path("/tmp/cinderwatch-screenshot.jpg")
    fetch("media/screenshot.jpg", raw)
    im = Image.open(raw).convert("RGB")
    # 4:3 arcade card, cropped from the centre of the 16:9 screenshot.
    w, h = im.size
    th = int(w * 3 / 4)
    if th <= h:
        top = (h - th) // 2
        im = im.crop((0, top, w, top + th))
    im = im.resize((480, 360), Image.LANCZOS)
    im.save(COVERS / "cinderwatch.jpg", quality=86, optimize=True)
    raw.unlink()
    print("cover play/covers/cinderwatch.jpg 480x360")


if __name__ == "__main__":
    main()
