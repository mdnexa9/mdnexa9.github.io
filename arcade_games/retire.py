#!/usr/bin/env python3
"""Remove a game from the arcade everywhere it is listed.

Retiring a game is one decision but four files: the renderer's game list, the
generated pages, play/games.json (which the index and the Arabic build read)
and play/games.txt (which the older arcade_build.py rebuilds the JSON from).

A slug listed here is dropped from build.GAMES before anything renders, its
folder is removed from play/, and tools/build_catalog.py skips it when it
writes play/games.json. Nothing is archived: the game stays in git history.

Nothing is retired at the moment: Almost There came back once its bundled
vendor folder (three.min.js and fonts) was restored with the game, so the page
no longer reaches for files that are not in the repository.
"""
import pathlib
import shutil

RETIRED = {'q1k3', 'pacman', 'flappy', 'doodle-jump', 'dino-run', 'skifree',
            'prism-reaper', 'beatline', 'gloam', 'rampart', 'inklands',
            'vellum', 'memory-grid', 'orbit-hook', 'slay-the-web'}


def apply(build):
    build.GAMES = [g for g in build.GAMES if g['slug'] not in RETIRED]


def enhance(build):
    for slug in RETIRED:
        folder = build.OUT / slug
        if folder.exists():
            shutil.rmtree(folder)
            print('retired: %s (folder removed)' % slug)
