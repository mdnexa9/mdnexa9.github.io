#!/usr/bin/env python3
"""Import Baron (batch 11) into play/baron/.

Baron is a TypeScript game built with Vite and three.js. The world is generated
from a seed and the plane is built in code, so there are no model or texture
files to fetch: the build is the whole game.

Two things this script does that the author's own deploy does not:

- It builds with the arcade's base path (`/play/baron/game/`), so every asset is
  requested under this folder.
- It leaves the service worker out. The author's worker registers at `/sw.js`
  and precaches `/`, which is right for a site of its own and wrong for a game
  served from a folder; with it, the registration would 404 and the precache
  would claim the arcade's front page. The registration is commented out of the
  source copy before the build, and `sw.js` is not copied.

Run from the repository root (needs node 22 or newer and the lockfile):

    python3 .github/import-baron.py
"""
import os
import pathlib
import shutil
import subprocess
import sys
import tarfile

SHA = "6446159fea6cce3a685321d9499040d4e6f0e8ff"
BASE = "/play/baron/game/"
OUT = pathlib.Path("play/baron")
COVERS = pathlib.Path("play/covers")
TARBALL = "https://codeload.github.com/dai-studio/ex-baron/tar.gz/" + SHA
SRC = pathlib.Path("/tmp/baron-src")
DIST = pathlib.Path("/tmp/baron-dist")

# The page, its bundle and the icons and manifest the head asks for. The share
# picture, the host config and the service worker are not part of the game.
KEEP = ["index.html", "assets", "favicon.ico", "favicon.svg", "apple-touch-icon.png",
        "icon-192.png", "icon-512.png", "icon-maskable-512.png", "manifest.webmanifest"]

NOTE = """# Baron - source note

- Upstream: https://github.com/dai-studio/ex-baron
- Author: DAI Studio (https://dai.studio)
- Commit served here: {sha}
- Licence: BSD 2-Clause (see LICENSE in this folder; the copyright notice is kept)
- Built with: node 22, `npm ci`, `vite build --base={base}`

## What we changed

- The game is built with the arcade's base path so it is served from this
  folder, and the production build is otherwise the author's own.
- The service worker is left out. Its registration points at `/sw.js` and its
  precache list at `/`, which belong to a site at the root of a domain; served
  from a folder it would fail to register and would try to cache the arcade's
  front page. `register()` returns before that code in the source copy this
  build was made from, and `sw.js` is not copied here.
- `index.html` keeps the author's "Built with DAI Studio" badge and its link,
  as the BSD licence's attribution asks.

Everything else, the world, the planes, the sound, is generated in code and
nothing is loaded from another site.
"""


def run(cmd, cwd=None, env=None):
    print("+", " ".join(str(c) for c in cmd))
    subprocess.run(cmd, cwd=cwd, env=env, check=True)


def fetch_sources():
    if SRC.exists():
        shutil.rmtree(SRC)
    tar = pathlib.Path("/tmp/baron.tar.gz")
    run(["curl", "-fsSL", "--retry", "3", "-o", str(tar), TARBALL])
    SRC.mkdir(parents=True)
    with tarfile.open(tar) as tf:
        tf.extractall(SRC)
    tar.unlink()
    return next(SRC.iterdir())


def patch_service_worker(root):
    pwa = root / "src" / "core" / "pwa.ts"
    text = pwa.read_text(encoding="utf-8")
    old = "  register() {\n    if (!import.meta.env.PROD || !('serviceWorker' in navigator)) return;"
    new = ("  register() {\n"
           "    // Served from the arcade's /play/baron/game/, where a service worker would\n"
           "    // claim the wrong scope and precache the site root, so this copy has none.\n"
           "    return;\n"
           "    if (!import.meta.env.PROD || !('serviceWorker' in navigator)) return;")
    if old in text:
        pwa.write_text(text.replace(old, new), encoding="utf-8")
        print("service worker registration disabled")
    else:
        print("service worker registration not found (already patched?)")


def build(root):
    run(["npm", "ci", "--no-audit", "--no-fund"], cwd=root)
    if DIST.exists():
        shutil.rmtree(DIST)
    env = dict(os.environ)
    env["CI"] = "1"
    # tsc is not run: the build is vite's, and the one unreachable line the
    # service-worker patch leaves behind is deliberate.
    run(["npx", "vite", "build", "--base=" + BASE, "--outDir", str(DIST)], cwd=root, env=env)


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
    print("game  play/baron/game  %d files, %.1f MB" % (files, total / 1e6))


def cover():
    from PIL import Image
    raw = pathlib.Path("/tmp/baron-flight.jpg")
    run(["curl", "-fsSL", "--retry", "3", "-o", str(raw),
         "https://raw.githubusercontent.com/dai-studio/ex-baron/%s/docs/flight.jpg" % SHA])
    im = Image.open(raw).convert("RGB")
    w, h = im.size
    # 4:3 arcade card, cropped from the middle of the author's screenshot.
    if w / h > 4 / 3:
        tw, th = int(h * 4 / 3), h
    else:
        tw, th = w, int(w * 3 / 4)
    left, top = (w - tw) // 2, (h - th) // 2
    im = im.crop((left, top, left + tw, top + th)).resize((480, 360), Image.LANCZOS)
    im.save(COVERS / "baron.jpg", quality=86, optimize=True)
    raw.unlink()
    print("cover play/covers/baron.jpg 480x360")


def main():
    COVERS.mkdir(parents=True, exist_ok=True)
    root = fetch_sources()
    patch_service_worker(root)
    build(root)
    copy_dist()
    run(["curl", "-fsSL", "--retry", "3", "-o", str(OUT / "game" / "LICENSE"),
         "https://raw.githubusercontent.com/dai-studio/ex-baron/%s/LICENSE" % SHA])
    (OUT / "game" / "SOURCE.md").write_text(NOTE.format(sha=SHA, base=BASE), encoding="utf-8")
    cover()
    print("done")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        print("failed:", exc, file=sys.stderr)
        raise
