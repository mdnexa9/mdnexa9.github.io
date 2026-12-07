#!/usr/bin/env python3
"""Remove a game from the arcade everywhere it is listed.

Retiring a game is one decision but four files: the renderer's game list, the
generated pages, play/games.json (which the index and the Arabic build read)
and play/games.txt (which the older arcade_build.py rebuilds the JSON from).

A slug listed here is dropped from build.GAMES before anything renders, its
folder is removed from play/, and tools/build_catalog.py skips it when it
writes play/games.json. Nothing is archived: the game stays in git history.

Why almost-there went: its page loads web/vendor/three.min.js and
web/vendor/fonts.css, and neither file has been in the repository for a long
time, so the background renderer died and the story could not be played.
"""
import pathlib
import shutil

RETIRED = {'almost-there'}


def apply(build):
    build.GAMES = [g for g in build.GAMES if g['slug'] not in RETIRED]


def enhance(build):
    for slug in RETIRED:
        folder = build.OUT / slug
        if folder.exists():
            shutil.rmtree(folder)
            print('retired: %s (folder removed)' % slug)
