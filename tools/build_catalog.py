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

from arcade_index_css import COVER_V, CSS_V, FONT_EN, HERO_COVERS, INDEX_CSS, JS_V
from index_template import TEMPLATE
from minify_html import minify, take_style

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "arcade_games"))
from genres import CATS as GENRE_CATS  # noqa: E402
PLAY = ROOT / "play"
BASE = "https://mdnexa.online"
# Games retired from the arcade (see arcade_games/retire.py). They are dropped
# here as well so play/games.json — which the index and the Arabic build read —
# never lists a game that has no page any more.
RETIRED = {'pacman', 'flappy', 'doodle-jump', 'dino-run', 'skifree', 'night-circuit',
           'prism-reaper', 'beatline', 'gloam', 'rampart', 'inklands',
           'vellum', 'memory-grid', 'orbit-hook', 'slay-the-web', 'sky-isles'}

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
    "tiny-planet": "tiny planet planet runner sphere 3d tiny planet",
    "level-liar": "level devil trap troll liar fake floor 100 rooms trap",
    "echo-survivors": "echo survivors survival neon arena shooter auto fire swarm",
    "echo-cosmos": "echo cosmos planet merge suika drop jar sun",
    "rubber-grab": "rubber grab stretchy arm elastic hand grab key 100 rooms",
    "ink-road": "ink road draw line physics ball puzzle draw the way home",
    "merge-lab": "merge lab drop merge evolve suika merge blobs bowl",
    "echo-blocks": "echo blocks neon block puzzle tetris 8x8 80 levels blocks",
    "md-corpses": "md corpses corpses climb vertical one finger jump bones well",
    "md-darkflow": "md darkflow darkflow sihem siham sahm arrows arrow escape neon puzzle 100 levels",
    "flip-rush": "flip rush fliprush gravity flip runner endless one tap ceiling floor zip",
    "one-shot": "one shot oneshot ricochet shooter archer forest monsters bounce arrow puzzle",
    "loop": "loop temple echo puzzle 3d rune plates stone doors traps",
    "bolt-master": "md bolt master boltmaster bolt sort nuts screws colour color puzzle",
}


def play_url(g):
    return f"/play/{g['slug']}/play/"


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
    play = play_url(g)
    slug = g["slug"]
    byline = (f'<p class="byline" title="by {author} · {lic}"><span class="ba">by {author}</span><b class="bl">{lic}</b></p>'
              if hosted else "")
    own = '<span class="own">MD Nexa</span>' if g.get("own") else ""
    return f'''<article class="card" style="--c:{c}" data-slug="{slug}" data-score="{g["score"]:.1f}" data-fav="0" data-name="{name}" data-cat="{g["category"]}" data-own="{"1" if g.get("own") else "0"}">
<a class="cover" href="{play}" aria-label="Play {title}" data-play="{slug}">
<img src="/play/covers/{slug}.webp?v={COVER_V}" alt="Cover of {title}" loading="lazy" decoding="async" width="512" height="512" onerror="if(this.src.endsWith('.jpg'))this.remove();else this.src=this.src.replace('.webp','.jpg')">
{own}<span class="score">★ {g["score"]:.1f}</span><span class="go" aria-hidden="true">▶</span>
</a>
<div class="body"><p class="kind">{cat_label}</p><h3><a href="{play}">{title}</a></h3>{byline}<p class="d">{html.escape(g["blurb"])}</p>
<div class="card-foot"><a class="about" href="{g["url"]}">Details</a><button class="fav" type="button" data-favbtn="{slug}" aria-pressed="false" aria-label="Save {plain} to My list" title="Save to My list">♥</button></div></div>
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
    ranked = sorted(own, key=lambda g: -g["score"])
    champs = "\n".join(
        f'''<a class="champ c{i + 1}" href="{play_url(g)}" style="--c:{COLORS[g['category']]}" data-slug="{g['slug']}" data-base="{g['score']:.1f}" data-play="{g['slug']}">
<span class="art"><img src="/play/covers/{g['slug']}.webp?v={COVER_V}" alt="" loading="lazy" decoding="async" width="512" height="512" onerror="if(this.src.endsWith('.jpg'))this.remove();else this.src=this.src.replace('.webp','.jpg')"><span class="medal">{i + 1}</span></span>
<span class="info"><span class="kind">{dict(CATS)[g['category']]} · <span class="ed">MD Nexa ★ {g['score']:.1f}</span><span class="pl"></span></span><b>{html.escape(g['title'])}</b><em>{html.escape(g['blurb'])}</em><span class="play">Play now ▶</span></span></a>'''
        for i, g in enumerate(ranked[:3]))
    challs = "\n".join(
        f'''<a class="chall" href="{play_url(g)}" style="--c:{COLORS[g['category']]}" data-slug="{g['slug']}" data-base="{g['score']:.1f}" data-play="{g['slug']}">
<span class="art"><img src="/play/covers/{g['slug']}.webp?v={COVER_V}" alt="" loading="lazy" decoding="async" width="256" height="256" onerror="if(this.src.endsWith('.jpg'))this.remove();else this.src=this.src.replace('.webp','.jpg')"><span class="rank">{i + 4}</span></span>
<span class="meta"><b>{html.escape(g['title'])}</b><em>{dict(CATS)[g['category']]} · <span class="ed">MD Nexa ★ {g['score']:.1f}</span><span class="pl"></span></em></span></a>'''
        for i, g in enumerate(ranked[3:10]))
    spot = f'<div class="champs">{champs}</div>\n<div class="challengers">{challs}</div>'
    data = [{"s": g["slug"], "t": g["title"], "c": dict(CATS)[g["category"]], "b": g["blurb"],
             "r": round(float(g["score"]), 1), "o": 1 if g.get("own") else 0,
             "u": play_url(g), "v": COLORS[g["category"]],
             "i": f"/play/covers/{g['slug']}.webp?v={COVER_V}"} for g in ranked]
    screens = {g["slug"]: g for g in own}
    hero_slugs = [s for s in HERO_COVERS if s in screens] or [g["slug"] for g in sorted(own, key=lambda g: -g["score"])[:6]]
    hero_stack = "".join(
        f'<span class="hs"><img src="/play/covers/{s}.webp?v={COVER_V}" alt="" width="160" height="160" decoding="async" onerror="if(this.src.endsWith(\'.jpg\'))this.remove();else this.src=this.src.replace(\'.webp\',\'.jpg\')"></span>'
        for s in hero_slugs[:6])

    def grid_for(items):
        group = sorted(items, key=lambda g: -g["score"])
        return '<div class="grid">\n' + "\n".join(card(g) for g in group) + "\n</div>"

    parts = (
        f'<section class="part" id="our-games">\n'
        f'<div class="part-head"><h2>Our games <span>made by MD Nexa</span></h2>'
        f'<p>{len(ours)} games, our own code.</p></div>\n'
        + grid_for(ours) + '\n</section>\n\n'
        f'<section class="part" id="hosted-games">\n'
        f'<div class="part-head"><h2>Open-source games we host <span>by their own authors</span></h2>'
        f'<p>{len(hosted)} open-source games, each with its author and licence.</p></div>\n'
        + grid_for(hosted) + '\n</section>')
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": "MD Nexa Arcade",
          "numberOfItems": total,
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": g["title"],
                               "url": BASE + g["url"]} for i, g in enumerate(own)]}
    body_sections = parts
    page = TEMPLATE.format(total=total, cat_count=len(cats), chips=chips,
                           genres=genre_row, own_total=len(ours), hosted_total=len(hosted),
                           sections=body_sections, spot=spot, hero_stack=hero_stack,
                           css=INDEX_CSS.replace("__FONT__", FONT_EN), css_v=CSS_V, js_v=JS_V,
                           data=json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"),
                           ld=json.dumps(ld, ensure_ascii=False, separators=(",", ":")))
    page, css = take_style(page, '/assets/play-index.css?v=' + CSS_V)
    if css:
        (ROOT / 'assets' / 'play-index.css').write_text(css, encoding='utf-8')
    page = minify(page)
    (PLAY / "index.html").write_text(page, encoding="utf-8")
    (PLAY / "games.json").write_text(json.dumps(own, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("games:", total, "own:", len(ours), "hosted:", len(hosted), "genres:", len(cats), "bytes:", len(page))
    for k, _ in cats:
        print("  ", k, chip_counts[k])


if __name__ == "__main__":
    main()
