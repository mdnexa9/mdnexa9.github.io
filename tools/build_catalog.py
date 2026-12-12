#!/usr/bin/env python3
"""Rebuild the arcade index (play/index.html) and play/games.json.

The arcade is our own games only: the open-source third-party cards were retired.
The page template lives in tools/index_template.py.

    python3 tools/build_catalog.py
"""
import html
import json
import pathlib
import sys

from index_template import TEMPLATE

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "arcade_games"))
from genres import CATS as GENRE_CATS  # noqa: E402
PLAY = ROOT / "play"
BASE = "https://mdnexa.online"
# Games retired from the arcade (see arcade_games/retire.py). They are dropped
# here as well so play/games.json — which the index and the Arabic build read —
# never lists a game that has no page any more.
RETIRED = {'pacman', 'flappy', 'doodle-jump', 'dino-run', 'skifree'}

CATS = [("action", "Action & reflex"), ("shooter", "Shooters"), ("platformer", "Platformers"),
        ("racing", "Racing"), ("horror", "Horror"), ("puzzle", "Puzzles"),
        ("strategy", "Strategy & simulation"),
        ("match3", "Match-3"),
        ("rhythm", "Rhythm & music"),
        ("stealth", "Stealth & tactics"),
        ("rpg", "RPG & roguelike"), ("cards", "Cards & board"), ("idle", "Idle & clicker"),
        ("trivia", "Trivia & quiz"),
        ("tower", "Tower defence"),
        ("territory", "Territory"),
        ("merge", "Merge"),
        ("runner", "Runners"),
        ("tycoon", "Tycoons"),
        ("sports", "Sports"), ("learn", "Learning & quizzes")]
COLORS = {"action": "#4ed5ff", "shooter": "#ff5fd2", "platformer": "#ff8a4c", "racing": "#ffb454",
          "horror": "#ff4d6d",
          "puzzle": "#b79bff", "strategy": "#5be3c5", "rhythm": "#ff6fb5", "stealth": "#7ef0c0", "rpg": "#a98bff", "cards": "#7b8cf8",
          "idle": "#8ef0c0", "match3": "#c2f56b",
          "trivia": "#f0c26a",
          "tower": "#8ef0c0",
          "territory": "#4ef0c0",
          "merge": "#ffdd7a",
          "runner": "#ffb35e",
          "tycoon": "#ff9ad0",
          "sports": "#ffd166", "learn": "#8fb8ff"}


# Words people type when they mean this game: the classic it copies, the usual
# misspelling, or another name for the same thing. "tetris" or "solitare" must
# land on a game, not on an empty page.
ALIASES = {
    "block-out": "tetris tetromino tetrises falling blocks block drop stacker",
    "blockrain": "tetris tetromino falling blocks block drop line clear",
    "solitaire": "solitare solitair patience klondike cards deck",
    "mahjong-solitaire": "mahjong solitare solitair tiles mah-jong",
    "snakes": "snake neon worm nibbles",
    "voxelcraft": "minecraft voxel block world sandbox crafting",
    "classic-pool": "pool billiards 8 ball eight ball snooker",
    "chess": "chessboard chess board checkers",
    "draughts": "checkers draughts dama",
    "2048": "2048 tiles merge numbers threes double",
    "wordpluck": "wordle words spelling letters anagram",
    "kalima": "arabic word game kalima letters",
    "bubble-shooter": "bubble shooter bubbles puzzle bobble",
    "brick-breaker": "breakout arkanoid brick breaker paddle ball",
    "asteroid-field": "asteroids space shooter vector",
    "invaders": "space invaders arcade shooter",
    "doom": "doom fps shooter",
    "doom-clone": "doom fps shooter raycast",
    "sokoban": "sokoban box push crates puzzle",
    "hextris": "hexagon tetris hextris blocks",
    "shapez": "factory conveyor automation shapez",
    "bitburner": "hacking coding idle hacker",
    "openttd": "transport tycoon trains transport openttd",
    "unciv": "civilization civ strategy turn based",
}


def card(g):
    c = COLORS[g["category"]]
    cat_label = dict(CATS)[g["category"]]
    title = html.escape(g["title"])
    name = html.escape((g["title"] + " " + cat_label + " " + g["blurb"] + " "
                        + ALIASES.get(g["slug"], "")).lower(), quote=True)
    plain = html.escape(g["title"], quote=True)
    return f'''<article class="card" style="--c:{c}" data-name="{name}" data-title="{plain}" data-cat="{g['category']}" data-score="{g['score']}">
<a class="cover" href="{g['url']}" aria-label="Play {title}">
<img src="/play/covers/{g['slug']}.jpg" alt="Screenshot of {title}" loading="lazy" decoding="async" width="480" height="360" onerror="this.closest('.cover').classList.add('noimg')">
<span class="ph" aria-hidden="true">{html.escape(g['title'][:1].upper())}</span>
<span class="badge">{html.escape(g["license"] if g["license"] != "MD Nexa" else "MD Nexa")}</span>
<span class="pill">★ {g['score']:.1f}</span>
<span class="playbtn">▶ Play</span>
</a>
<div class="body">
<p class="meta"><span class="kind">{cat_label}</span><span class="rate">★ {g['score']:.1f}</span></p>
<h3><a href="{g['url']}">{title}</a></h3>
<p class="d">{html.escape(g['blurb'])}</p>
</div>
</article>'''


def main():
    rows = json.loads((PLAY / "games.json").read_text(encoding="utf-8"))
    own = [g for g in rows if g["slug"] not in RETIRED]
    cats = [(k, label) for k, label in CATS if any(g["category"] == k for g in own)]
    chip_counts = {k: len([g for g in own if g["category"] == k]) for k, _ in cats}
    total = len(own)
    chips = "".join(
        f'<button class="chip" data-cat="{k}" type="button">{label}<b>{chip_counts[k]}</b></button>'
        for k, label in cats)
    # Genre hubs: real landing pages for "free puzzle games" style searches,
    # linked from here so crawlers reach them from the catalogue as well.
    genre_row = "".join(
        f'<a href="/play/{GENRE_CATS[k][0]}/">{label} <b>{chip_counts[k]}</b></a>'
        for k, label in cats if k in GENRE_CATS)
    spot = "\n".join(
        f'''<a class="spot" href="{g['url']}" style="--c:{COLORS[g['category']]}">
<span class="sn">{i + 1}</span>
<span class="sp"><img src="/play/covers/{g['slug']}.jpg" alt="" loading="lazy" decoding="async" width="240" height="180" onerror="this.style.display='none'"></span>
<span class="st"><b>{html.escape(g['title'])}</b><em>{dict(CATS)[g['category']]} · ★ {g['score']:.1f}</em></span>
</a>''' for i, g in enumerate(sorted(own, key=lambda g: -g["score"])[:6]))
    sections = []
    for k, label in cats:
        # Strongest first: the best-rated game in a genre sits at the front of
        # its row instead of wherever it happened to be imported.
        group = sorted((g for g in own if g["category"] == k), key=lambda g: -g["score"])
        sections.append(
            f'<section class="group" data-cat="{k}">\n'
            f'<div class="group-head"><h2><a href="/play/{GENRE_CATS[k][0]}/">{label}</a></h2><span>{len(group)} game{"s" if len(group) != 1 else ""}</span></div>\n'
            '<div class="grid">\n' + "\n".join(card(g) for g in group) + "\n</div>\n</section>")
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": "MD Nexa Arcade",
          "numberOfItems": total,
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": g["title"],
                               "url": BASE + g["url"]} for i, g in enumerate(own)]}
    # The counters sit after the first row of games, not in the hero: on a phone
    # the first Play button then lands in the first screen, not a screen and a
    # half down.
    stats = (f'<div class="stats">\n'
             f'<div class="stat"><b>{total}</b><span>games</span></div>\n'
             f'<div class="stat"><b>{len(cats)}</b><span>genres</span></div>\n'
             f'<div class="stat"><b>0</b><span>installs</span></div>\n'
             f'<div class="stat"><b>1</b><span>tap to play</span></div>\n'
             f'</div>')
    body_sections = sections[0] + "\n\n" + stats + "\n\n" + "\n\n".join(sections[1:])
    page = TEMPLATE.format(total=total, cat_count=len(cats), chips=chips,
                           genres=genre_row,
                           sections=body_sections, spot=spot,
                           ld=json.dumps(ld, ensure_ascii=False, separators=(",", ":")))
    (PLAY / "index.html").write_text(page, encoding="utf-8")
    (PLAY / "games.json").write_text(json.dumps(own, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("games:", total, "genres:", len(cats), "bytes:", len(page))
    for k, _ in cats:
        print("  ", k, chip_counts[k])


if __name__ == "__main__":
    main()
