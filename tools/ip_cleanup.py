#!/usr/bin/env python3
"""Keep trademarked names and art out of the arcade.

A code licence (MIT, Apache) covers the source. It does not cover a
commercial name, a character or the artwork of a game that somebody else
owns. Pac-Man, Flappy Bird, Doodle Jump, SkiFree and the Chrome offline
dinosaur are all in that second group: the scripts we host are free, but the
names, the sprites and the sounds are not ours to publish.

So this script does three things, once:

  1. drops those five games from play/games.json, so the catalogue, the
     Arabic build, the genre hubs and the game sitemap stop listing them;
  2. deletes their folders (pages, game files, covers) from the repository;
  3. leaves a small noindex page at every old address that points at the
     catalogue, so an indexed URL or an old link does not land on a 404.

It also rewrites the few English blurbs that leant on somebody else's
trademark ("Tetris", "DOOM", "SimCity") into neutral words.

Run it once, then the builders:

    python3 tools/ip_cleanup.py
    python3 tools/build_catalog.py
    python3 tools/build_arabic.py
    python3 tools/build_genres.py
    python3 tools/build_games_sitemap.py
"""
import json
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAY = ROOT / "play"
AR = ROOT / "ar" / "play"

RETIRED = ("pacman", "flappy", "doodle-jump", "dino-run", "skifree")

# slug -> (new title, new blurb). Names and words that belong to another
# publisher are replaced; the game and its code stay.
REWORD = {
    "doom": (
        "Freedoom",
        "The free, open-source shooter we host here: Freedoom's own levels and art on a GPL source port, "
        "at full speed in the browser. One marine, one shotgun, and a base full of demons.",
    ),
    "doom-clone": (
        "Hell Corridor",
        "A real first-person shooter in thirteen kilobytes: corridors, doors, imps and a shotgun, "
        "from the 13 kB game jam that started the trend.",
    ),
    "invaders": (
        "Alien Waves",
        "A single-file space shooter: waves of aliens that speed up as you thin them out, "
        "an eroding shield and a high score kept on your device.",
    ),
    "bubble-shooter": (
        "Bubble Pop",
        "Aim, bank off the walls and match three or more bubbles before the board reaches your launcher. "
        "Touch and mouse.",
    ),
    "blockrain": (
        "Blockrain",
        "An open-source falling-block puzzle we host here with a clean score panel and a speed curve: "
        "seven shapes, ten columns, and four rows at once worth the wait.",
    ),
    "block-out": (
        "Block Out",
        "An open-source 3D block puzzle we host here: polycubes into a 7x7x12 well, three axes of rotation, "
        "and layers that clear when you build them whole.",
    ),
    "micropolis": (
        "MicropolisJS",
        "The open-source city simulator EA released in 2009, rebuilt in JavaScript: zone land, lay roads, "
        "set the tax rate and keep the budget alive while the city grows or catches fire.",
    ),
}

AUTHOR = {
    "doom": "Freedoom Project and the Chocolate Doom team, browser build by danborden1",
}

STUB = """<!doctype html>
<html lang="{lang}"{dir}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="robots" content="noindex,follow">
<link rel="canonical" href="https://mdnexa.online{home}">
<meta http-equiv="refresh" content="0; url={home}">
<style>body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#05060f;color:#eef1f9;
font:16px/1.7 -apple-system,BlinkMacSystemFont,'Segoe UI',Tahoma,Arial,sans-serif;text-align:center;padding:24px}}
a{{color:#4ed5ff}}</style>
</head>
<body>
<p>{body} <a href="{home}">{link}</a></p>
</body>
</html>
"""


def main():
    rows = json.loads((PLAY / "games.json").read_text(encoding="utf-8"))
    kept = []
    for g in rows:
        if g["slug"] in RETIRED:
            continue
        new = REWORD.get(g["slug"])
        if new:
            g["title"], g["blurb"] = new
        if g["slug"] in AUTHOR:
            g["author"] = AUTHOR[g["slug"]]
        kept.append(g)
    (PLAY / "games.json").write_text(json.dumps(kept, ensure_ascii=False, indent=1) + "\n",
                                     encoding="utf-8")

    for slug in RETIRED:
        for folder in (PLAY / slug, AR / slug):
            if folder.exists():
                shutil.rmtree(folder)
                print("removed folder", folder.relative_to(ROOT))
        cover = PLAY / "covers" / (slug + ".jpg")
        if cover.exists():
            cover.unlink()
            print("removed cover", cover.relative_to(ROOT))
        (PLAY / slug).mkdir(parents=True, exist_ok=True)
        (PLAY / slug / "index.html").write_text(STUB.format(
            lang="en", dir="",
            title="This game has been removed — MD Nexa Arcade",
            home="/play/",
            body="This game was retired. The rest of the arcade is here:",
            link="all games"), encoding="utf-8")
        (AR / slug).mkdir(parents=True, exist_ok=True)
        (AR / slug / "index.html").write_text(STUB.format(
            lang="ar", dir=' dir="rtl"',
            title="أُزيلت هذه اللعبة — أركيد MD Nexa",
            home="/ar/play/",
            body="أُزيلت هذه اللعبة. بقية الألعاب هنا:",
            link="كل الألعاب"), encoding="utf-8")

    print("games:", len(rows), "->", len(kept), "| retired:", ", ".join(RETIRED))


if __name__ == "__main__":
    main()
