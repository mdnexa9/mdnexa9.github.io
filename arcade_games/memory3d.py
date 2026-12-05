#!/usr/bin/env python3
"""Memory Grid 3D: the rebuilt game behind play/memory-grid/.

build_all.py renders this file after games.py, so the eight-card portrait game
becomes the sixteen-card 3D vault without touching the batch files that hold
its neighbours. The board CSS travels with the game here; the code that plays
it is js/memory-grid.js.
"""

CSS = """

.pstage.vault{background:radial-gradient(120% 90% at 50% -10%,#2a1d5e 0%,#140f30 45%,#07040f 100%)}
.vault-wrap{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;perspective:900px;overflow:hidden}
.vault-glow{position:absolute;width:76%;aspect-ratio:1;border-radius:50%;background:radial-gradient(circle,color-mix(in srgb,var(--a) 30%,transparent),transparent 66%);filter:blur(34px);pointer-events:none}
.vault-floor{position:absolute;left:-25%;right:-25%;bottom:-32%;height:78%;pointer-events:none;opacity:.5;
 background-image:linear-gradient(rgba(124,112,255,.3) 1px,transparent 1px),linear-gradient(90deg,rgba(124,112,255,.3) 1px,transparent 1px);
 background-size:46px 46px;transform:rotateX(74deg);transform-origin:50% 100%;
 -webkit-mask-image:linear-gradient(180deg,#000,transparent 76%);mask-image:linear-gradient(180deg,#000,transparent 76%)}
.mgrid3{position:relative;display:grid;grid-template-columns:repeat(4,1fr);grid-template-rows:repeat(4,1fr);
 gap:clamp(6px,2.1vmin,12px);width:min(86%,560px);aspect-ratio:1;transform-style:preserve-3d;
 transform:rotateX(var(--tx,13deg)) rotateY(var(--ty,0deg));transition:transform .35s ease-out;touch-action:manipulation}
.mcard3{position:relative;border:0;padding:0;background:none;cursor:pointer;perspective:800px;transform-style:preserve-3d;
 border-radius:16px;-webkit-tap-highlight-color:transparent;transition:transform .25s ease-out}
.mcard3:hover{transform:translateZ(16px)}
.mcard3:focus-visible{outline:2px solid var(--a);outline-offset:3px;border-radius:16px}
.mcard3 .in{position:absolute;inset:0;border-radius:16px;transform-style:preserve-3d;
 transition:transform .5s cubic-bezier(.25,1.35,.4,1)}
.mcard3.open .in,.mcard3.done .in{transform:rotateY(180deg)}
.mcard3 .face{position:absolute;inset:0;display:grid;place-items:center;border-radius:16px;overflow:hidden;
 backface-visibility:hidden;-webkit-backface-visibility:hidden}
.mcard3 .back{background:linear-gradient(155deg,#241d54,#120c2c 70%);border:1px solid #352b6b;
 box-shadow:inset 0 1px 0 rgba(255,255,255,.08),0 12px 26px -14px #000}
.mcard3 .back::before{content:"";width:42%;aspect-ratio:1;border-radius:9px;transform:rotate(45deg);
 background:linear-gradient(135deg,var(--a),var(--b));opacity:.8;
 box-shadow:0 0 26px color-mix(in srgb,var(--a) 55%,transparent)}
.mcard3 .back::after{content:"";position:absolute;inset:5px;border-radius:12px;border:1px solid rgba(255,255,255,.07)}
.mcard3 .front{transform:rotateY(180deg);
 background:linear-gradient(165deg,color-mix(in srgb,var(--g) 28%,#171033),#0d0820 78%);
 border:1px solid color-mix(in srgb,var(--g) 52%,transparent);
 box-shadow:0 0 22px -6px var(--g),inset 0 0 26px -16px var(--g)}
.mcard3 .front b{font-size:clamp(18px,4.4vmin,36px);line-height:1;color:var(--g);
 text-shadow:0 0 18px color-mix(in srgb,var(--g) 75%,transparent)}
.mcard3:hover .back::before{opacity:1}
.mcard3 .back{background-image:linear-gradient(155deg,#241d54,#120c2c 70%),linear-gradient(115deg,rgba(255,255,255,.10),transparent 42%);background-blend-mode:screen}
.mcard3.done{cursor:default}
.mcard3.done .front{opacity:.62;box-shadow:none;border-color:color-mix(in srgb,var(--g) 26%,transparent)}
.mcard3.wrong .in{animation:mshake .4s}
@keyframes mshake{0%,100%{transform:rotateY(180deg) translateX(0)}25%{transform:rotateY(180deg) translateX(-5px)}75%{transform:rotateY(180deg) translateX(5px)}}
.mspark{position:absolute;left:50%;top:50%;width:6px;height:6px;margin:-3px 0 0 -3px;border-radius:50%;
 background:var(--g);pointer-events:none;animation:mspark .55s ease-out forwards}
@keyframes mspark{to{transform:translate(var(--dx),var(--dy)) scale(.15);opacity:0}}
@media(prefers-reduced-motion:reduce){.mgrid3{transform:none}.mcard3 .in{transition:none}}
"""

GAME = {
     'slug': 'memory-grid', 'title': 'Memory Grid 3D',
     'genre': ['Puzzle', 'Memory'], 'accent': '#7b6bff', 'accent2': '#38e8ff',
     'ratio': '1/1',
     'kicker': 'Puzzle · 3D memory',
     'meta_title': 'Memory Grid 3D — free 3D memory matching game in your browser | MD Nexa',
     'desc': 'Memory Grid 3D is a free 3D memory matching game by MD Nexa: sixteen neon cards float in a vault in real perspective, eight pairs to find. Clear the board in as few moves and as little time as you can, and beat your best score. No install, no account, works on phone, tablet and laptop.',
     'og_title': 'Memory Grid 3D — sixteen neon cards, eight pairs',
     'og_desc': 'Flip two cards at a time in a glowing 3D vault. Fewer moves and less time means a higher score.',
     'h1': 'Memory Grid 3D',
     'tagline': 'Sixteen neon cards floating in a vault: remember every face, clear the board, and shave a move off your best.',
     'meta': ['1 player', 'Touch, mouse &amp; keyboard', '3D board'],
     'hero': 'Sixteen cards stand in a four-by-four grid inside a dark vault, and the whole board tips toward your pointer so every card has real depth. Flip two at a time: a matching pair locks open with a burst of colour, a miss turns both cards back after a beat. Moves, seconds and your longest streak all feed the score, so the game is memory first and speed second — and the board is a fresh shuffle every round, which makes it a fair race against your own best.',
     'stage_class': ' dom vault',
     'stage': '    <style>' + CSS + '</style>\n    <div class="vault-wrap" id="vwrap">\n      <div class="vault-glow" aria-hidden="true"></div>\n      <div class="vault-floor" aria-hidden="true"></div>\n      <div id="board" class="mgrid3" role="grid" aria-label="Memory cards"></div>\n    </div>',
     'ov_title': 'Vault cleared', 'ov_note': 'points', 'again': 'Play again',
     'hint': 'Tap two cards to find a pair · the board is a 4×4 grid',
     'hud': [('Moves', 'score'), ('Time', 'time'), ('Best', 'best')],
     'howto_label': 'How to play',
     'howto': [
         '<b>Flip:</b> tap or click a card, or move the focus with the arrow keys and press Enter. Two cards are open at a time.',
         '<b>Match:</b> a pair stays face up with a burst of colour. A miss shakes both cards and turns them back after a moment.',
         '<b>Score:</b> the round ends when all eight pairs are found. Every move, every second and your longest streak decide the points.',
     ],
     'tips_label': 'Tips that actually help',
     'tips': [
         'Say the shape out loud when you flip it — it is the cheapest memory trick there is, and every pair has a colour as well as a shape.',
         'Start in a corner and work across: a fixed order stops you re-checking the same card.',
         'When you find a pair, use the free second flip to explore a card you have not seen yet.',
         'Chase the streak: each pair found without a miss is worth extra points at the end, so a calm first minute pays better than guessing.',
     ],
     'faq': [
         ('Is Memory Grid 3D free?', 'Yes — free, no account, no install. It runs in the browser on phone, tablet and laptop, and the board fits the screen you are on.'),
         ('Is the 3D board just decoration?', 'It is real perspective: the grid tips toward your pointer or finger, and the cards turn in depth. The game itself is a fair four-by-four memory grid, and the tilt is switched off for touch screens and reduced-motion settings.'),
         ('How is the score calculated?', 'You start at 1000 points; each move costs 14, each second costs 4, and your longest run of pairs without a miss adds 15 per pair. The floor is 80, so a fast, clean round scores highest.'),
         ('Does it keep my best score?', 'Yes. The best score is stored on your own device, so it survives a reload without an account.'),
     ],
     'footer': 'Memory Grid 3D is our own code, made in-house. No third-party assets.',
     'links': [('/play/tic-tac-tactics/', 'Tic Tac Tactics'), ('/play/kalima/', 'Kalima'),
               ('/play/slice-rush/', 'Slice Rush'), ('/play/neon-stack/', 'Neon Stack'),
               ('/play/2048/', '2048'), ('/play/neon-snake/', 'Neon Snake')]
}


def apply(build):
    """Swap the memory-grid entry, copy and all, into the build."""
    for game in build.GAMES:
        if game['slug'] == 'memory-grid':
            game.update(GAME)
            return
