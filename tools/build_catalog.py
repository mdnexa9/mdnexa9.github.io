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
RETIRED = {'pacman', 'flappy', 'doodle-jump', 'dino-run', 'skifree', 'night-circuit'}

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
    hosted = not g.get("own")
    author = html.escape(g.get("author") or "")
    lic = html.escape(g.get("license") or "")
    extra = (author + " " + lic) if hosted else ""
    name = html.escape((g["title"] + " " + cat_label + " " + g["blurb"] + " " + extra + " "
                        + ALIASES.get(g["slug"], "")).lower(), quote=True)
    plain = html.escape(g["title"], quote=True)
    byline = (f'\n<p class="byline">by {author} <span aria-hidden="true">·</span> <b>{lic}</b></p>'
              if hosted else "")
    return f'''<article class="card" style="--c:{c}" data-name="{name}" data-title="{plain}" data-cat="{g["category"]}" data-score="{g["score"]}" data-own="{"1" if g.get("own") else "0"}">
<a class="cover" href="{g["url"]}" aria-label="Play {title}">
<img src="/play/covers/{g["slug"]}.jpg" alt="Screenshot of {title}" loading="lazy" decoding="async" width="420" height="420" onerror="this.closest('.cover').classList.add('noimg')">
<span class="ph" aria-hidden="true">{html.escape(g["title"][:1].upper())}</span>
<span class="go" aria-hidden="true">▶</span>
</a>
<h3><a href="{g["url"]}">{title}</a></h3>{byline}
</article>'''


def main():
    rows = json.loads((PLAY / "games.json").read_text(encoding="utf-8"))
    own = [g for g in rows if g["slug"] not in RETIRED]
    ours = [g for g in own if g.get("own")]
    hosted = [g for g in own if not g.get("own")]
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

    def groups_for(items):
        out = []
        for k, label in cats:
            group = sorted((g for g in items if g["category"] == k), key=lambda g: -g["score"])
            if not group:
                continue
            # Strongest first: the best-rated game in a genre sits at the front
            # of its row instead of wherever it happened to be imported.
            out.append(
                f'<section class="group" data-cat="{k}">\n'
                f'<div class="group-head"><h2><a href="/play/{GENRE_CATS[k][0]}/">{label}</a></h2></div>\n'
                '<div class="grid">\n' + "\n".join(card(g) for g in group) + "\n</div>\n</section>")
        return "\n".join(out)

    parts = (
        f'<section class="part" id="our-games">\n'
        f'<div class="part-head"><h2>Our games <span>made by MD Nexa</span></h2>'
        f'<p>{len(ours)} games, our own code: no third-party assets and no licences to track.</p></div>\n'
        + groups_for(ours) + '\n</section>\n\n'
        f'<section class="part" id="hosted-games">\n'
        f'<div class="part-head"><h2>Open-source games we host <span>by their own authors</span></h2>'
        f'<p>{len(hosted)} open-source games, hosted here with the author name and licence under each tile. '
        'They are not our code and they are not for sale.</p></div>\n'
        + groups_for(hosted) + '\n</section>')
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": "MD Nexa Arcade",
          "numberOfItems": total,
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": g["title"],
                               "url": BASE + g["url"]} for i, g in enumerate(own)]}
    # The counters sit after the two sections, not in the hero: on a phone
    # the first Play button then lands in the first screen, not a screen and a
    # half down.
    stats = (f'<div class="stats">\n'
             f'<div class="stat"><b>{len(ours)}</b><span>our games</span></div>\n'
             f'<div class="stat"><b>{len(hosted)}</b><span>hosted games</span></div>\n'
             f'<div class="stat"><b>{len(cats)}</b><span>genres</span></div>\n'
             f'<div class="stat"><b>0</b><span>installs</span></div>\n'
             f'</div>')
    body_sections = parts + "\n\n" + stats
    page = TEMPLATE.format(total=total, cat_count=len(cats), chips=chips,
                           genres=genre_row, own_total=len(ours), hosted_total=len(hosted),
                           sections=body_sections, spot=spot,
                           ld=json.dumps(ld, ensure_ascii=False, separators=(",", ":")))
    (PLAY / "index.html").write_text(page, encoding="utf-8")
    (PLAY / "games.json").write_text(json.dumps(own, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("games:", total, "own:", len(ours), "hosted:", len(hosted), "genres:", len(cats), "bytes:", len(page))
    for k, _ in cats:
        print("  ", k, chip_counts[k])


if __name__ == "__main__":
    main()
