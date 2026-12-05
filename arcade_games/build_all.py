#!/usr/bin/env python3
"""Entry point: render a page for every game in games.py.

build.py is the renderer (markup, JSON-LD, widget slots); games.py is the
copy and configuration. Keeping them apart means adding a game touches only
games.py and js/<slug>.js.

Run:  python3 arcade_games/build_all.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import build  # noqa: E402
import games  # noqa: E402
import games_batch2  # noqa: E402
import games_batch3  # noqa: E402
import games_batch4  # noqa: E402
import games_batch5  # noqa: E402
import play_layout  # noqa: E402
import play_ui  # noqa: E402

build.GAMES = (games.GAMES + games_batch2.GAMES + games_batch3.GAMES
               + games_batch4.GAMES + games_batch5.GAMES)
play_layout.apply(build)
play_ui.apply(build)

if __name__ == '__main__':
    build.main()
    play_layout.enhance(build)
    play_ui.enhance(build)
