#!/usr/bin/env python3
"""Pipeworks 3D: our build of Hexapipes, added behind play/hexapipes/.

The game did not exist in games.py (it was an imported card), so this module
adds a whole entry instead of patching one. build_all.py calls apply() after
the batch files are loaded, which appends the game to the build.

The board is a hex pipe network drawn with SVG and tilted in CSS perspective;
the code that plays it is js/hexapipes.js.
"""

from games import EN

CSS = """

.pstage.pipe{background:radial-gradient(120% 90% at 50% -10%,#17395f 0%,#0b1430 44%,#04060f 100%)}
.pipe-wrap{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;overflow:hidden}
.pipe-wrap::before{content:"";position:absolute;width:78%;aspect-ratio:1;border-radius:50%;pointer-events:none;
 background:radial-gradient(circle,rgba(78,213,255,.20),rgba(123,140,248,.10) 48%,transparent 70%);filter:blur(26px)}
.pipe-floor{position:absolute;left:-30%;right:-30%;bottom:-26%;height:74%;pointer-events:none;opacity:.45;
 background-image:linear-gradient(rgba(78,213,255,.22) 1px,transparent 1px),linear-gradient(90deg,rgba(78,213,255,.22) 1px,transparent 1px);
 background-size:52px 52px;transform:rotateX(76deg);transform-origin:50% 100%;
 -webkit-mask-image:linear-gradient(180deg,#000,transparent 78%);mask-image:linear-gradient(180deg,#000,transparent 78%)}
.hgrid{position:relative;width:96%;aspect-ratio:1;transform:perspective(1300px) rotateX(17deg);transform-style:preserve-3d;touch-action:manipulation}
.htile{position:absolute;padding:0;border:0;background:none;cursor:pointer;-webkit-tap-highlight-color:transparent;
 transition:opacity .2s;will-change:transform}
.htile .spin{position:absolute;inset:0;display:block;transform-origin:50% 50%;
 transition:transform .34s cubic-bezier(.26,1.3,.38,1)}
.htile svg{display:block;width:100%;height:100%;overflow:visible}
.htile .hx{fill:#1a1740;stroke:#3a3172;stroke-width:1.8;
 filter:drop-shadow(0 5px 0 #06050f) drop-shadow(0 12px 14px rgba(0,0,0,.5));transition:fill .15s,stroke .2s}
.htile:hover .hx{fill:#221e52;stroke:#4d4291}
.htile:focus-visible{outline:2px solid #4ed5ff;outline-offset:2px;border-radius:12px}
.htile .p{fill:none;stroke:#6d61c4;stroke-width:10.5;stroke-linecap:round;transition:stroke .22s,filter .22s}
.htile .hub{fill:#6d61c4;transition:fill .22s}
.htile .ring{fill:none;stroke:#ffcf7a;stroke-width:7;opacity:.95;filter:drop-shadow(0 0 6px rgba(255,196,107,.8))}
.htile .core{fill:#7ef0c0;opacity:.95;filter:drop-shadow(0 0 7px #7ef0c0)}
.htile .coreln{fill:none;stroke:#7ef0c0;stroke-width:2.5;opacity:.5}
.htile.sock .hx{fill:#221a3c;stroke:#8a6a2e}
.htile.on .p{stroke:#4ed5ff;filter:drop-shadow(0 0 5px rgba(78,213,255,.85))}
.htile.on .hub{fill:#4ed5ff}
.htile.on .hx{fill:#14284a;stroke:#3a7dab}
.hgrid.done .p{stroke:#7ef0c0;filter:drop-shadow(0 0 7px rgba(126,240,192,.9))}
.hgrid.done .hx{fill:#10322a;stroke:#3d8a6c}
.hgrid.done .hub{fill:#7ef0c0}
.pipe-flash{position:absolute;left:50%;top:16%;transform:translate(-50%,-8px);pointer-events:none;
 font-weight:850;font-size:clamp(20px,3.6vmin,34px);letter-spacing:-.02em;color:#7ef0c0;
 text-shadow:0 0 24px rgba(126,240,192,.65);opacity:0;transition:opacity .25s,transform .35s}
.pipe-flash.show{opacity:1;transform:translate(-50%,0)}
.pipe-flash.good{color:#7ef0c0}
.pipe-flash.go{color:#4ed5ff;text-shadow:0 0 24px rgba(78,213,255,.6)}
@media(prefers-reduced-motion:reduce){.hgrid{transform:none}.htile .spin{transition:none}}
"""

GAME = {
    **EN,
    'slug': 'hexapipes', 'title': 'Pipeworks 3D',
    'genre': ['Puzzle', 'Logic'], 'accent': '#4ed5ff', 'accent2': '#7ef0c0',
    'ratio': '1/1',
    'kicker': 'Puzzle · 3D pipe network',
    'own_tag': 'New · made by MD Nexa',
    'meta_title': 'Pipeworks 3D — free hex pipe puzzle on a 3D board | MD Nexa',
    'desc': ('Pipeworks 3D is a free hex pipe puzzle by MD Nexa: a power core, outlets and a board of '
             'rotating pipes on a tilted 3D grid. Turn the tiles until every outlet is fed before the clock '
             'drains. One tap to turn, a new network every level, no install and no account.'),
    'og_title': 'Pipeworks 3D — turn the pipes, feed every outlet',
    'og_desc': 'A hex pipe network on a 3D board. Turn the tiles, connect the core to every outlet, beat the clock.',
    'h1': 'Pipeworks 3D',
    'tagline': 'A power core, a grid of spinning hex pipes and a handful of outlets: turn every tile the right way before the clock drains.',
    'meta': ['1 player', 'Touch, mouse &amp; keyboard', '3D hex board'],
    'hero': ('Each level lays a fresh network across a hexagonal grid: one glowing power core in the middle, '
             'outlets around the edge, and a pipe on every tile. Every network is generated from a single '
             'connected tree and then spun into random rotations, so a solution always exists and it is never '
             'a guess. Turn tiles one way or the other, watch the live pipes light up cyan as they reach the '
             'core, and feed every outlet before the timer empties. The board is drawn as extruded hexagons on '
             'a tilted plane, so turning a tile reads as a real piece of pipe swinging into place. Levels get '
             'wider, the clock gets tighter, and the score rewards both speed and leftover time.'),
    'stage_class': ' dom pipe',
    'stage': ('    <style>' + CSS + '</style>\n'
              '    <div class="pipe-wrap" id="pwrap">\n'
              '      <div class="pipe-floor" aria-hidden="true"></div>\n'
              '      <div id="grid" class="hgrid" role="group" aria-label="Pipe network"></div>\n'
              '      <div id="flash" class="pipe-flash" aria-hidden="true"></div>\n'
              '    </div>'),
    'ov_title': 'Grid drained', 'ov_note': 'points', 'again': 'Play again',
    'hint': 'Tap a tile to turn it · right-click or Shift-tap turns it back · R restarts',
    'hud': [('Level', 'lvl'), ('Score', 'score'), ('Time', 'time')],
    'howto_label': 'How to play',
    'howto': [
        '<b>Turn:</b> tap or click a tile to spin it clockwise. Right-click, Shift-tap or press and hold to spin it back.',
        '<b>Connect:</b> a pipe lights up cyan once it is joined to the power core. The outlets are the tiles with an amber ring.',
        '<b>Finish:</b> the level clears when every outlet is fed. Feed them all and a new, wider network is laid down.',
        '<b>Clock:</b> every level has its own budget. When it empties the round ends — leftover seconds are worth big points.',
    ],
    'tips_label': 'Tips that actually help',
    'tips': [
        'Work backwards from the outlets, not forwards from the core: an outlet has one pipe, so its neighbour is forced.',
        'Follow the cyan: if a whole branch is dark, nothing down that line is worth turning yet.',
        'Turn the tile you are about to need, not the one you are looking at — the pipe ends have to meet.',
        'Do not chase the board: four corners of a hex network usually meet in the middle, so connect the sides first.',
        'When two outlets share a branch, that branch is the fastest points on the level.',
    ],
    'faq': [
        ('Is Pipeworks 3D free?', 'Yes — free, no account, no install. It runs in the browser on phone, tablet and laptop, and the board scales to the screen you are on.'),
        ('Is every level solvable?', 'Always. Each network is built as one connected tree and then randomly spun, so a solution exists on every level — the puzzle is finding the rotations, never guessing.'),
        ('Is it the same puzzle every time?', 'No. Every level deals a new network and new rotations, so a run is never repeated.'),
        ('Does it work offline?', 'Once the page has loaded the game keeps running without a connection: the board, the pipes and the sound are all generated in the page.'),
    ],
    'footer': 'Pipeworks 3D is our own code, made in-house. No third-party assets.',
    'links': [('/play/memory-grid/', 'Memory Grid 3D'), ('/play/gravity-well/', 'Gravity Well'),
              ('/play/neon-stack/', 'Neon Stack'), ('/play/tic-tac-tactics/', 'Tic Tac Tactics'),
              ('/play/2048/', '2048'), ('/play/kalima/', 'Kalima')],
}


def apply(build):
    """Add the game after the batch files have filled build.GAMES."""
    for game in build.GAMES:
        if game['slug'] == GAME['slug']:
            game.update(GAME)
            return
    build.GAMES.append(dict(GAME))
