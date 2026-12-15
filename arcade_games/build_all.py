#!/usr/bin/env python3
"""Entry point: render a page for every game in games.py.

build.py is the renderer (markup, JSON-LD, widget slots); games.py is the
copy and configuration. Keeping them apart means adding a game touches only
games.py and js/<slug>.js.

memory3d.py and hexapipes3d.py change the game list after the batch files are
loaded (one replaces an entry, one adds a game that was never ours before), and
play_size.py replaces the stage sizing rule, so a rebuilt game and a layout fix
do not need edits inside the files that hold the other games.

Run:  python3 arcade_games/build_all.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import batch6  # noqa: E402
import batch7  # noqa: E402
import batch8  # noqa: E402
import batch9  # noqa: E402
import batch10  # noqa: E402
import batch11  # noqa: E402
import batch12  # noqa: E402
import batch13  # noqa: E402
import batch14  # noqa: E402
import batch15  # noqa: E402
import batch16  # noqa: E402
import batch17  # noqa: E402
import batch18  # noqa: E402
import batch19  # noqa: E402
import batch20  # noqa: E402
import batch21  # noqa: E402
import batch24  # noqa: E402
import batch25  # noqa: E402
import batch26  # noqa: E402
import batch27  # noqa: E402
import batch28  # noqa: E402
import batch29  # noqa: E402
import batch30  # noqa: E402
import batch31  # noqa: E402
import batch32  # noqa: E402
import batch23  # noqa: E402
import batch22  # noqa: E402
import build  # noqa: E402
import games  # noqa: E402
import games_batch2  # noqa: E402
import games_batch3  # noqa: E402
import games_batch4  # noqa: E402
import games_batch5  # noqa: E402
import hexapipes3d  # noqa: E402
import kilnheart  # noqa: E402
import memory3d  # noqa: E402
import no_scores  # noqa: E402
import pelican3d  # noqa: E402
import play_layout  # noqa: E402
import play_size  # noqa: E402
import play_ui  # noqa: E402
import retire  # noqa: E402
import skyisles  # noqa: E402
import tinyworld  # noqa: E402
import vortex3d  # noqa: E402

build.GAMES = (games.GAMES + games_batch2.GAMES + games_batch3.GAMES
               + games_batch4.GAMES + games_batch5.GAMES)
play_layout.apply(build)
play_ui.apply(build)
memory3d.apply(build)
hexapipes3d.apply(build)
pelican3d.apply(build)
vortex3d.apply(build)
tinyworld.apply(build)
skyisles.apply(build)
kilnheart.apply(build)
batch6.apply(build)
batch7.apply(build)
batch8.apply(build)
batch9.apply(build)
batch10.apply(build)
batch11.apply(build)
batch12.apply(build)
batch13.apply(build)
batch14.apply(build)
batch15.apply(build)
batch16.apply(build)
batch17.apply(build)
batch18.apply(build)
batch19.apply(build)
batch20.apply(build)
batch21.apply(build)
batch24.apply(build)
batch25.apply(build)
batch26.apply(build)
batch27.apply(build)
batch28.apply(build)
batch29.apply(build)
batch30.apply(build)
batch31.apply(build)
batch32.apply(build)
batch23.apply(build)
batch22.apply(build)
play_size.apply(build)
retire.apply(build)
# Only games still listed in play/games.json get pages: a hosted game that
# tools/hosted_cull.py removed must not come back on the next build.
import json as _json  # noqa: E402
_arcade = _json.loads((build.SITE / 'play' / 'games.json').read_text(encoding='utf-8'))
_live = {g['slug'] for g in _arcade}
build.GAMES = [g for g in build.GAMES if g['slug'] in _live]

# The genre of each game lives in play/games.json (written by the catalog
# build); copying it onto the game dicts lets the landing pages link to their
# genre hub without every batch file carrying the category twice.
import json as _json  # noqa: E402
_cat = {g['slug']: g['category'] for g in
        _json.loads((build.SITE / 'play' / 'games.json').read_text(encoding='utf-8'))}
for _g in build.GAMES:
    if _g['slug'] in _cat:
        _g['category'] = _cat[_g['slug']]

if __name__ == '__main__':
    build.main()
    retire.enhance(build)
    no_scores.apply(build)
    play_layout.enhance(build)
    play_ui.enhance(build)
