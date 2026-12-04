#!/usr/bin/env python3
"""Attach the player-ratings client to the generated arcade page.

play/index.html is produced by arcade_build.py and must never be hand-edited,
so the script tag is added here, idempotently, by the build workflow.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
if not (ROOT / "play").is_dir():
    ROOT = pathlib.Path(__file__).resolve().parent
PAGE = ROOT / "play" / "index.html"
TAG = '<script src="/play/ratings.js" defer></script>'

html = PAGE.read_text(encoding="utf-8")
if TAG in html:
    print("ratings client already attached")
else:
    if "</body>" not in html:
        raise SystemExit("play/index.html has no </body>")
    html = html.replace("</body>", TAG + "\n</body>", 1)
    PAGE.write_text(html, encoding="utf-8")
    print("attached the ratings client")
