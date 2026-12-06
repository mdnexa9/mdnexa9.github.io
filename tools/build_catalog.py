#!/usr/bin/env python3
"""Rebuild the arcade index (play/index.html) and play/games.json.

Our own games are listed here, in one table; every other card comes from the
open-source entries already in play/games.json. A game that has an own version
is never listed twice, and the imported game it replaced is dropped by slug.

Run locally or in GitHub Actions (see .github/workflows/arcade-catalog.yml):

    python3 tools/build_catalog.py
"""
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAY = ROOT / "play"
BASE = "https://mdnexa.online"

# (title, slug, category, score, blurb) — our own games, newest first.
OWN = [
    ("Sunforge", "sunforge", "rpg", 4.7,
     "An open-source isometric action RPG we build and host here: pick a class, descend through procedural depths and fight elite packs and bosses."),
    ("Ring Battle", "ring-battle", "shooter", 4.6,
     "A 10v10 team shooter we host here: recharging shields, a jetpack, a coil gun and a scoped sniper, first to fifty kills against bots that fight back."),
    ("Voidsea Odyssey", "voidsea", "strategy", 4.6,
     "An open-source space game we build and host here: fly between planets, mine the belts, land on alien worlds and dive the oceans under them."),
    ("Tropical Island", "tropical-island", "action", 4.5,
     "A third-person island we build and host here: palms, lagoons, a volcano and seven shells that open a cave and a treasure."),
    ("HexGL", "hexgl", "racing", 4.6,
     "The anti-gravity racer the web has measured itself against, served from here: a sky track, boost pads and a lap time worth chasing."),
    ("Skyline Flight", "skyline", "racing", 4.4,
     "An open-source flight simulator we build and host here: ten gates through a mountain pass, a real flight model, and runway 27 at the end."),
    ("Aircraft War", "air-war", "shooter", 4.4,
     "A 5v5 air-combat game we host here: choose both squadrons, launch, and fly one aircraft inside a battle that runs itself."),
    ("Lumen Isles", "lumen-isles", "action", 4.5,
     "A floating-island world at dusk we host here: gather twenty lost wisps across the islands and wake the sky."),
    ("Luminous Lake", "luminous-lake", "strategy", 4.3,
     "A cinematic mountain lake we build and host here: physical water, a boat, fish underneath, and the weather and light under your hand."),
    ("Tower Game", "tower-game", "puzzle", 4.4,
     "A one-tap tower builder we now host here: land each floor clean, chain the perfects, and keep the tower standing with three hearts."),
    ("Kilnheart", "kilnheart", "action", 4.7,
     "An open-source clay action RPG we host here: smash the husks with a mallet, pick an "
     "upgrade between zones and go deeper towards the Kilnwright."),
    ("Sky Isles", "sky-isles", "action", 4.6,
     "An open-source 3D sky world we build and host here: nine floating islands, "
     "rope bridges and a five-chime puzzle that opens a portal to the star isle."),
    ("TinyWorld", "tiny-world", "action", 4.5,
     "An open-source 3D island world we build and host here: walk three islands, "
     "use the landmarks, and collect what is hidden along the way."),
    ("Neon Vortex", "neon-vortex", "action", 4.8,
     "Our 3D tunnel runner: spin around the inside of a neon tube, thread the "
     "gaps, catch orbs and keep the speed climbing."),
    ("Neon Dodge", "dodge", "action", 4.0,
     "Our reflex game: drag or use the arrow keys and stay clear of blocks that keep speeding up."),
    ("2048", "2048", "puzzle", 4.5,
     "Our build of the sliding-tile classic. Works offline and keeps your best score on your device."),
    ("Pipeworks 3D", "hexapipes", "puzzle", 4.6,
     "A hex pipe network on a 3D board: turn the tiles until every amber outlet is fed from the power core, before the clock drains."),
    ("Memory Grid 3D", "memory-grid", "puzzle", 4.7,
     "Sixteen neon cards in a 3D vault: find the eight pairs, keep the streak alive, and clear the board in as few moves as you can."),
    ("Neon Runner", "neon-runner", "platformer", 4.7,
     "A rooftop run over a neon city in perspective: jump, double jump, and keep off the spikes and drones."),
    ("Hole City", "hole-city", "action", 4.7,
     "You are the hole. Swallow the street until the buildings fit, and do it before the clock runs out."),
    ("Neon Snake", "neon-snake", "action", 4.6,
     "Our snake on a neon grid: eat the orbs, grow longer and faster, and do not hit the walls or your own tail."),
    ("Night Circuit", "night-circuit", "racing", 4.6,
     "Three laps of a night road that climbs, drops and turns — thread the traffic and drift the corners."),
    ("Sky Hop", "sky-hop", "action", 4.5,
     "A paper glider over a sunset city: tap to lift, thread the towers, and ride the thermals."),
    ("Slice Rush", "slice-rush", "action", 4.5,
     "Swipe through flying fruit, chain combos, and keep the blade away from the bombs."),
    ("Turbo Drift", "turbo-drift", "racing", 4.5,
     "Weave through traffic on a winding neon highway, bank nitro for the boost, and survive the pace."),
    ("Gravity Well", "gravity-well", "puzzle", 4.5,
     "Slingshot the orb, let the planet bend its path, and reach the portal before your tries run out."),
    ("Brick Breaker", "brick-breaker", "action", 4.4,
     "A paddle, a ball and a wall of neon. Power-ups change the game; combos keep the score climbing."),
    ("Neon Stack", "neon-stack", "puzzle", 4.4,
     "One tap drops a sliding block. Land it clean, keep the tower thin, chase perfect hits."),
    ("Kalima", "kalima", "puzzle", 4.4,
     "حرف واحد في كل مرة، ست محاولات، وكلمات عربية من الحياة اليومية — لعبة كلمات عربية من صنعنا."),
    ("Void Patrol", "void-patrol", "shooter", 4.4,
     "Drag to fly, let the ship fire by itself, and hold the line as the waves get meaner."),
    ("Tic Tac Tactics", "tic-tac-tactics", "strategy", 4.3,
     "Nine squares, three difficulties, and an AI on hard that has never lost a game of tic-tac-toe."),
    ("Pulse Fighter", "pulse-fighter", "action", 4.3,
     "Punch, kick and block against a rival who telegraphs every attack — and break his guard with a heavy."),
    ("Neon Bowling", "neon-bowling", "sports", 4.2,
     "Drag up to set the angle and power, roll the ball into the pocket, and let the pins do the rest."),
    ("Outrun Racer", "outrun-racer", "racing", 4.5,
     "An open-source 3D road racer we host here: hills, curves and traffic, with the fastest lap"
     " turned into points so the only thing worth beating is yourself."),
    ("Astray", "astray", "action", 4.5,
     "An open-source first-person hedge maze we host here: push a ball to the exit through corners"
     " that all look the same, with no map and no mercy."),
    ("Block Out", "block-out", "puzzle", 4.4,
     "An open-source 3D tetris we host here: polycubes into a 7x7x12 well, three axes of rotation,"
     " and layers that clear when you build them whole."),
    ("Voxelcraft", "voxelcraft", "strategy", 4.6,
     "An open-source voxel sandbox we host here: a world that generates as you walk, mining,"
     " crafting and a night that sends mobs after you."),
    ("Dino Run", "dino-run", "action", 4.5,
     "The Chrome offline dinosaur, hosted here as a full game: jump the cacti, duck the"
     " pterodactyls, and run until the desert wins."),
    ("Delta Strike", "delta-strike", "shooter", 4.4,
     "An open-source C64-style shoot-em-up we host here: alien formations that move as one body,"
     " three lives and a soundtrack doing the heavy lifting."),
    ("Gauntlet", "gauntlet", "rpg", 4.4,
     "An open-source dungeon crawler we host here: four classes, generators that spawn until you"
     " break them, keys, potions and food that runs out."),
    ("Tower Climb", "tower-climb", "platformer", 4.3,
     "An open-source platformer we host here where the tower turns as you climb, so the floor is"
     " never quite where you left it."),
    ("Snakes", "snakes", "action", 4.3,
     "An open-source arcade snake we host here: eat, grow, turn, and keep the tail off the walls"
     " and off itself."),
    ("Blockrain", "blockrain", "puzzle", 4.4,
     "An open-source Tetris we host here with a clean score panel and a speed curve: seven shapes,"
     " ten columns, and four rows at once worth the wait."),
    ("Voxel Musou", "voxel-musou", "action", 4.6,
     "An open-source 3D voxel crowd battle we host here: one spear hero against three hundred soldiers, combos that build while you keep hitting, and a battlefield that keeps feeding you enemies."),
    ("Cube Range", "cube-range", "shooter", 4.5,
     "An open-source 3D first-person range we host here: capsule physics, a collision world you can climb and cubes you can pick up and throw."),
    ("Orb Island", "orb-island", "action", 4.4,
     "An open-source 3D island we host here: roll a ball over a hilly terrain, jump the ridges and collect the orbs, with real shadows, fog and a forest in one page."),
    ("Gem Shift", "gem-shift", "puzzle", 4.4,
     "An open-source match-3 we host here: swap neighbouring gems, line up three, and let the cascade carry the board into a chain you did not plan."),
    ("Paddle Duel", "paddle-duel", "sports", 4.4,
     "An open-source two-paddle arcade game we host here: one ball, a computer opponent with a real AI, two players on one keyboard and a demo you can watch."),
    ("Classic Pool", "classic-pool", "sports", 4.5,
     "An open-source eight-ball table we host here: real cue physics, spin you can put on the ball, and a computer opponent that clears a table if you leave it one."),
    ("Asteroid Field", "asteroid-field", "shooter", 4.4,
     "An open-source vector arcade game we host here: turn, thrust and fire at rocks that split into faster ones, with momentum that does not forgive a panic."),
    ("Crate Climber", "crate-climber", "platformer", 4.3,
     "A destructible-terrain platformer we host here: a generated level of crates and dirt you can smash, ladders to climb, and a route you make yourself."),
    ("Brick Storm", "brick-storm", "action", 4.4,
     "An open-source brick breaker we host here: a paddle that follows the mouse or a finger, a wall arranged to reward a plan, and particles on every hit."),
    ("Tap Tap Tap", "tap-tap-tap", "action", 4.3,
     "A one-finger reflex game we host here, built for a phone: hit the shapes as they appear, keep the pace, and do not chase a target you already missed."),
]

# Imported games an own build has replaced. They are removed from the index and
# from games.json, so nobody is sent to an older page for a game we now make.
REPLACED = [
    "memory-match", "hexapipes", "2048-by-gabriele-cirulli",
    # retired in batch 6: one imported card for every game we now host,
    # plus the imported GPL cards the licence rule does not allow us to keep
    "tower-game", "tic-tac-toe", "hangman", "quick-click", "8-puzzle",
    # retired in batch 7: the GPL and AGPL cards the licence rule does not allow,
    # plus one duplicate fifteen-puzzle card
    "tessel", "abalassembly", "blastar", "kessler-cascade", "achtung-die-kurve",
    "space-huggers", "clumsy-bird", "hypersomnia", "emoji-minesweeper", "fifteen-puzzle",
    # retired in batch 8: one imported card for every game we now host
    "cube-composer", "jewels-back", "15-puzzle", "pixel", "block-drop", "linjat", "metronomicon", "pelican-ride", "typer", "trivia",
]

CATS = [
    ("action", "Action & reflex"),
    ("shooter", "Shooters"),
    ("platformer", "Platformers"),
    ("racing", "Racing"),
    ("puzzle", "Puzzles"),
    ("strategy", "Strategy & simulation"),
    ("rpg", "RPG & roguelike"),
    ("cards", "Cards & board"),
    ("idle", "Idle & clicker"),
    ("sports", "Sports"),
    ("learn", "Learning & quizzes"),
]
COLORS = {
    "action": "#4ed5ff", "shooter": "#ff5fd2", "platformer": "#ff8a4c", "racing": "#ffb454",
    "puzzle": "#b79bff", "strategy": "#5be3c5", "rpg": "#a98bff", "cards": "#7b8cf8",
    "idle": "#8ef0c0", "sports": "#ffd166", "learn": "#8fb8ff",
}


def stars(score):
    full = int(score)
    half = 1 if score - full >= 0.5 else 0
    return "\u2605" * full + ("\u00bd" if half and full < 5 else "") + "\u2606" * (5 - full - (1 if half and full < 5 else 0))


def card(g):
    c = COLORS[g["category"]]
    cat_label = dict(CATS)[g["category"]]
    badge = "MD Nexa" if g["own"] else "Open source"
    target = "" if g["own"] else ' target="_blank" rel="noopener noreferrer"'
    arrow = "Play \u2192" if g["own"] else "Play \u2197"
    src = ('<a class="src" href="%s"%s>source</a>' % (g["repo"], target)) if g["repo"] else '<span class="src">our code</span>'
    name = html.escape((g["title"] + " " + cat_label + " " + g["blurb"] + " " + g["license"]).lower(), quote=True)
    return f'''<article class="card" style="--c:{c}" data-name="{name}" data-cat="{g['category']}" data-score="{g['score']}">
<div class="cover">
<img src="/play/covers/{g['slug']}.jpg" alt="Screenshot of {html.escape(g['title'])}" loading="lazy" decoding="async" width="480" height="480" onerror="this.closest('.cover').classList.add('noimg')">
<span class="badge{' os' if not g['own'] else ''}">{badge}</span>
<span class="ph" aria-hidden="true">{html.escape(g['title'][:1].upper())}</span>
</div>
<div class="body">
<p class="meta"><span class="kind">{cat_label}</span><span class="lic">{'Our code' if g['own'] else html.escape(g['license'])}</span></p>
<h3><a href="{g['url']}"{target}>{html.escape(g['title'])}</a></h3>
<p class="d">{html.escape(g['blurb'])}</p>
<div class="foot"><span class="stars" aria-label="MD Nexa score {g['score']} out of 5">{stars(g['score'])}<b>{g['score']:.1f}</b></span>{src}<a class="play" href="{g['url']}"{target}>{arrow}</a></div>
<div class="rate" data-rate="{g['slug']}" data-no-label="1" aria-label="Rate {html.escape(g['title'])} from 1 to 5"></div>
</div>
</article>'''


def main():
    previous = json.loads((PLAY / "games.json").read_text(encoding="utf-8"))
    own_slugs = {row[1] for row in OWN}

    own = [dict(title=t, slug=s, url="/play/%s/" % s, license="MD Nexa",
                license_full="Our own code", repo="", author="MD Nexa",
                category=c, score=sc, blurb=b, own=True) for t, s, c, sc, b in OWN]

    external = [g for g in previous
                if not g.get("own")
                and g["slug"] not in own_slugs
                and g["slug"] not in REPLACED
                and g["title"].lower() not in {o["title"].lower() for o in own}]
    games = own + external

    by_cat = {k: [g for g in external if g["category"] == k] for k, _ in CATS}
    chip_counts = {k: len([g for g in games if g["category"] == k]) for k, _ in CATS}
    total = len(games)
    osr = [g for g in games if not g["own"]]
    chips = "".join(
        f'<button class="chip" data-cat="{k}">{label} <b>{chip_counts[k]}</b></button>' for k, label in CATS)
    sections = [
        '<section class="group" id="g-own">\n<div class="group-head"><h2>Built by MD Nexa</h2>'
        '<span>Our own code \u00b7 plays on this site</span></div>\n<div class="grid">\n'
        + "\n".join(card(g) for g in own) + "\n</div>\n</section>"]
    for k, label in CATS:
        if not by_cat[k]:
            continue
        sections.append(
            f'<section class="group" data-cat="{k}">\n<div class="group-head"><h2>{label}</h2>'
            f'<span>{len(by_cat[k])} games</span></div>\n<div class="grid">\n'
            + "\n".join(card(g) for g in by_cat[k]) + "\n</div>\n</section>")

    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": "MD Nexa Arcade",
          "numberOfItems": total,
          "itemListElement": [
              {"@type": "ListItem", "position": i + 1, "name": g["title"],
               "url": g["url"] if not g["own"] else BASE + g["url"]}
              for i, g in enumerate(games)]}
    page = TEMPLATE.format(
        total=total, open_count=len(osr), cat_count=len(CATS), own=len(own),
        chips=chips, sections="\n\n".join(sections),
        ld=json.dumps(ld, ensure_ascii=False, separators=(",", ":")),
    )
    PLAY.mkdir(exist_ok=True)
    (PLAY / "index.html").write_text(page, encoding="utf-8")
    (PLAY / "games.json").write_text(json.dumps(games, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("games:", total, "own:", len(own), "open source:", len(osr))


TEMPLATE = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Arcade — {total} free browser games, open source and ours | MD Nexa</title>
<meta name="description" content="{total} free browser games in one place: {open_count} open-source games by other developers, each with its licence and its source, plus our own. Filter by genre, search, no install, no account.">
<link rel="canonical" href="https://mdnexa.online/play/">
<link rel="alternate" hreflang="en" href="https://mdnexa.online/play/">
<link rel="manifest" href="/site.webmanifest">
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="any">
<meta name="theme-color" content="#05060c">
<meta property="og:type" content="website">
<meta property="og:title" content="The open-source arcade — {total} free browser games">
<meta property="og:description" content="{open_count} open-source browser games from their own authors, sorted by genre. Free, no install, no account.">
<meta property="og:url" content="https://mdnexa.online/play/">
<meta property="og:image" content="https://mdnexa.online/assets/og-image.jpg">
<style>
:root{{--ink:#05060c;--panel:#0a0d18;--panel2:#0d1120;--line:#1b2236;--text:#eef1f9;--muted:#98a3bf;--grad:linear-gradient(96deg,#4ed5ff,#7b8cf8 55%,#9e6df7)}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--ink);color:var(--text);font:16px/1.65 -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;-webkit-font-smoothing:antialiased}}
a{{color:inherit;text-decoration:none}}
.wrap{{max-width:1120px;margin:0 auto;padding:36px 22px 64px}}
.crumbs{{display:flex;gap:14px;flex-wrap:wrap;font-size:13.5px;color:#8b96b4;margin:0 0 30px}}
.crumbs a{{color:#9fb0ff}}
.eyebrow{{display:inline-flex;align-items:center;gap:10px;font-size:12px;letter-spacing:.18em;text-transform:uppercase;color:#8b96b4;margin:0 0 16px}}
.eyebrow i{{width:26px;height:1px;background:var(--grad);display:inline-block}}
h1{{font-size:clamp(32px,5.2vw,52px);line-height:1.05;letter-spacing:-.03em;margin:0 0 14px;font-weight:750}}
.lead{{color:var(--muted);margin:0;max-width:66ch;font-size:16.5px}}
.lead b{{color:#dfe6f8;font-weight:650}}
.tools{{position:sticky;top:0;z-index:5;margin:26px -22px 0;padding:14px 22px;background:linear-gradient(to bottom,rgba(5,6,12,.96),rgba(5,6,12,.9));backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}}
.search{{display:flex;align-items:center;gap:14px}}
.search input{{flex:1;min-width:0;background:var(--panel);border:1px solid var(--line);color:var(--text);border-radius:14px;padding:13px 17px;font:inherit;font-size:15px}}
.search input::placeholder{{color:#7c87a4}}
.search input:focus{{outline:none;border-color:#3d4d78}}
.count{{color:#7c87a4;font-size:12.5px;white-space:nowrap;letter-spacing:.06em;text-transform:uppercase}}
.chips{{display:flex;gap:8px;overflow-x:auto;padding:12px 0 2px;scrollbar-width:none}}
.chips::-webkit-scrollbar{{display:none}}
.chip{{flex:0 0 auto;font:inherit;font-size:13px;color:#c3cde4;background:var(--panel);border:1px solid var(--line);border-radius:999px;padding:8px 14px;cursor:pointer;white-space:nowrap}}
.chip b{{color:#7c87a4;font-weight:600;margin-inline-start:4px}}
.chip:hover{{border-color:#33405e;color:#fff}}
.chip[aria-pressed="true"]{{background:#eef1f9;color:#05060c;border-color:#eef1f9}}
.chip[aria-pressed="true"] b{{color:#4a536b}}
.group{{margin:34px 0 0}}
.group[hidden]{{display:none}}
.group-head{{display:flex;align-items:baseline;justify-content:space-between;gap:14px;border-bottom:1px solid var(--line);padding-bottom:11px;margin:0 0 18px}}
.group-head h2{{margin:0;font-size:12.5px;letter-spacing:.16em;text-transform:uppercase;color:#9aa6c4;font-weight:700}}
.group-head span{{color:#6f7a96;font-size:12.5px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(232px,1fr));gap:16px}}
.card{{--c:#7b8cf8;display:flex;flex-direction:column;background:var(--panel);border:1px solid var(--line);border-radius:18px;overflow:hidden;transition:border-color .16s,transform .16s,box-shadow .16s}}
.card:hover{{border-color:var(--c);transform:translateY(-2px);box-shadow:0 20px 44px -28px var(--c)}}
.card[hidden]{{display:none}}
.cover{{position:relative;aspect-ratio:1/1;background:linear-gradient(150deg,color-mix(in srgb,var(--c) 26%,#080b14),#080b14 72%);border-bottom:1px solid var(--line);overflow:hidden}}
.cover img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block;transition:transform .45s ease}}
.card:hover .cover img{{transform:scale(1.04)}}
.cover .ph{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:56px;font-weight:800;color:rgba(238,241,249,.16);letter-spacing:-.04em}}
.cover img{{z-index:1}}
.cover.noimg img{{display:none}}
.badge{{position:absolute;z-index:2;top:10px;inset-inline-start:10px;font-size:9.5px;letter-spacing:.15em;text-transform:uppercase;padding:5px 9px;border-radius:999px;background:rgba(5,6,12,.78);border:1px solid var(--line);color:#dfe6f8}}
.badge.os{{color:#8ef0c0;border-color:rgba(142,240,192,.34)}}
.body{{padding:14px 15px 15px;display:flex;flex-direction:column;gap:7px;flex:1}}
.meta{{display:flex;align-items:center;gap:10px;margin:0;font-size:10.5px;letter-spacing:.09em;text-transform:uppercase;color:#7c87a4}}
.kind{{color:var(--c);font-weight:650}}
.lic{{margin-inline-start:auto;text-transform:none;letter-spacing:.02em;font-size:11px;color:#93a0bd;border:1px solid var(--line);border-radius:999px;padding:2px 8px;white-space:nowrap}}
.card h3{{margin:0;font-size:16.5px;letter-spacing:-.01em;line-height:1.3}}
.card h3 a:hover{{color:var(--c)}}
.d{{margin:0;color:var(--muted);font-size:13px;line-height:1.5}}
.foot{{margin-top:auto;padding-top:10px;display:flex;align-items:center;gap:8px;border-top:1px solid rgba(27,34,54,.75);font-size:12px}}
.stars{{color:#ffd166;font-size:12px;letter-spacing:1.5px;white-space:nowrap}}
.stars b{{color:#cfd8ee;font-size:12px;letter-spacing:0;font-weight:650;margin-inline-start:4px}}
.src{{color:#7c87a4;text-decoration:underline;text-decoration-color:#2b3450}}
.src:hover{{color:#cfd8ee}}
.play{{margin-inline-start:auto;font-weight:650;color:var(--c);white-space:nowrap}}
.empty{{color:var(--muted);font-size:15px;margin:26px 0 0}}
.note{{margin:42px 0 0;padding:18px 20px;border:1px solid var(--line);border-radius:16px;background:var(--panel2);color:#93a0bd;font-size:13.6px;line-height:1.7}}
.note b{{color:#dfe6f8;font-weight:650}}
.note a{{color:#9fb0ff;text-decoration:underline;text-decoration-color:#33405e}}
footer{{margin-top:34px;color:#6b7183;font-size:13px;border-top:1px solid var(--line);padding-top:18px;line-height:1.9}}
footer a{{color:#9fb0ff}}
@media(max-width:1000px){{.grid{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
@media(max-width:620px){{.grid{{grid-template-columns:1fr}}.wrap{{padding:26px 18px 52px}}.tools{{margin-inline:-18px;padding-inline:18px}}}}
</style>
<script type="application/ld+json">{ld}</script>
<script>(function(){{try{{var u="https://md-nexa-media-1i6jj1-preview.freebuff.site/api/hit",b=JSON.stringify({{p:location.pathname,r:document.referrer}});if(navigator.sendBeacon){{navigator.sendBeacon(u,new Blob([b],{{type:"text/plain"}}))}}else{{fetch(u,{{method:"POST",body:b,keepalive:true,headers:{{"content-type":"text/plain"}}}})}}}}catch(e){{}}}})();</script>
</head>
<body>
<main class="wrap">
<p class="crumbs"><a href="/">MD Nexa</a><span>·</span><a href="/products/">All products</a><span>·</span><span>Arcade</span></p>

<header>
<p class="eyebrow"><i></i>Browser games</p>
<h1>The open-source arcade.</h1>
<p class="lead"><b>{total} games</b>, free, in the tab: {open_count} open-source games written by other developers and {own} of ours. Every open-source card opens on the page its author publishes, shows its licence, and links to its source — credit and control stay with the people who made it. Pick a genre or search; nothing to install, no account.</p>
</header>

<div class="tools">
<div class="search"><input id="q" type="search" placeholder="Search {total} games — puzzle, racing, idle, roguelike, Go…" aria-label="Search the arcade"><span class="count" id="count">{total} games</span></div>
<div class="chips" id="chips" role="group" aria-label="Filter by genre">
<button class="chip" data-cat="all" aria-pressed="true">All <b>{total}</b></button>
{chips}
</div>
</div>

{sections}

<p class="empty" id="empty" hidden>Nothing matches that — try a shorter word, or “All”.</p>

<p class="note"><b>How the arcade works, and why it is legal.</b> Our own games are served from this site. Every other card is a link, not a copy: pressing play opens the author’s own page, so you always get their latest build, their credit and their licence — MIT, Apache, GPL, AGPL, MPL, BSD or public domain, as shown on the card. The small screenshots are thumbnails of those same pages, kept here so the index loads fast, and each card links to the project’s source code. We leave out games that can only be downloaded, and anything that reuses another company’s characters or worlds. If a game goes offline, or you are an author and would like a card removed, write to us and we will take it down the same day.</p>

<footer>
  Made by <a href="/">MD Nexa</a> · all our apps on <a href="/products/">one page</a> · the source of our own games, plus three more, is the <a href="https://nexa1.gumroad.com/l/game-kit">Game Kit</a>. Free apps on <a href="https://play.google.com/store/apps/developer?id=MD+Nexa">Google Play</a>.
</footer>
</main>
<script>(function(){{
var q=document.getElementById('q'),cards=[].slice.call(document.querySelectorAll('.card')),groups=[].slice.call(document.querySelectorAll('.group')),empty=document.getElementById('empty'),count=document.getElementById('count'),chips=[].slice.call(document.querySelectorAll('.chip')),cat='all';
function render(){{
  var t=q.value.trim().toLowerCase(),n=0;
  cards.forEach(function(el){{
    var okCat = cat==='all' || el.getAttribute('data-cat')===cat;
    var okText = !t || el.getAttribute('data-name').indexOf(t)>-1;
    var ok = okCat && okText;
    el.hidden=!ok; if(ok)n++;
  }});
  groups.forEach(function(g){{ g.hidden = g.querySelectorAll('.card:not([hidden])').length===0; }});
  empty.hidden=n>0; count.textContent=n+(n===1?' game':' games');
}}
q.addEventListener('input',render);
chips.forEach(function(c){{c.addEventListener('click',function(){{
  cat=c.getAttribute('data-cat');
  chips.forEach(function(x){{x.setAttribute('aria-pressed', x===c ? 'true':'false');}});
  render();
  window.scrollTo({{top:0,behavior:'smooth'}});
}});}});
render();
}})();</script>
</body>
</html>
'''

if __name__ == "__main__":
    main()
