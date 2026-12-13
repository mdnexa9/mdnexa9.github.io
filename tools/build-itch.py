#!/usr/bin/env python3
"""Build a standalone copy of the dodge game for itch.io.

The arcade page needs the site (ratings, score board, analytics). The itch
build must run from a zip with no other files, so it keeps only the canvas,
the style block and game.js, and sends every link to mdnexa.online.
"""
import pathlib
import re
import shutil
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "play" / "dodge"
OUT = ROOT / "build" / "itch" / "dodge"

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Neon Dodge — a free dodge-the-blocks browser game</title>
<meta name="description" content="Neon Dodge is a free HTML5 reflex game: slide a glowing chevron and dodge the falling blocks as the speed ramps up. No install, no account.">
<meta name="theme-color" content="#05060c">
{style}
</head>
<body>
<div class="app">
  <div class="hud"><div>Score<b id="score">0</b></div><div style="text-align:right">Best<b id="best">0</b></div></div>
  <div class="stage">
    <canvas id="c" aria-label="Neon dodge game"></canvas>
    <div id="ov" class="ov hide">
      <h2>Hit</h2>
      <div class="big" id="ovScore">0</div>
      <p>blocks dodged</p>
      <div class="row"><button id="again">Try again</button></div>
    </div>
  </div>
  <p class="hint">Drag left and right, or use the arrow keys</p>
</div>

<main class="about">
  <h1>Neon Dodge</h1>
  <p>A reflex game in one canvas. Steer the chevron along the bottom while coloured
  blocks fall towards you. Survive, and the game keeps speeding up: your score is how
  long you last.</p>
  <h2>How to play</h2>
  <ul>
    <li><b>Phone:</b> drag a finger left and right on the board.</li>
    <li><b>Desktop:</b> hold the arrow keys (or A and D), or move the mouse across the board.</li>
    <li><b>Restart:</b> press Enter or tap "Try again". Your best score stays on the device.</li>
  </ul>
  <div class="card">
    <h2>More from MD Nexa</h2>
    <p class="rate">Built by <a href="https://mdnexa.online/?utm_source=itch">MD Nexa</a>.
    The same game ships as an Android app called
    <a href="https://mdnexa.online/products/nexa-dodge/?utm_source=itch&amp;utm_medium=game&amp;utm_campaign=neon-dodge">Nexa Dodge</a>,
    and the other free browser games are on
    <a href="https://mdnexa.online/play/?utm_source=itch">the arcade page</a>.</p>
  </div>
  <footer>
    <a href="https://mdnexa.online/?utm_source=itch">mdnexa.online</a>
  </footer>
</main>

<script src="game.js"></script>
</body>
</html>
"""


def main() -> int:
    html = (SRC / "index.html").read_text(encoding="utf-8")
    m = re.search(r"<style>.*?</style>", html, re.S)
    if not m:
        print("no style block found", file=sys.stderr)
        return 1
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index.html").write_text(PAGE.replace("{style}", m.group(0)), encoding="utf-8")
    shutil.copyfile(SRC / "game.js", OUT / "game.js")

    zip_path = OUT.parent / "neon-dodge.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for name in ("index.html", "game.js"):
            z.write(OUT / name, name)
    print(f"wrote {OUT/'index.html'} and {zip_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
