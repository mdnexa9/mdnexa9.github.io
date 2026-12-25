#!/usr/bin/env python3
"""The play screen: one stage size for every game, and one restart path.

build.py draws the play page as a portrait phone stage. This module upgrades
the generated pages on the way out, so nothing in the renderer has to change:

  * a game that declares ``ratio`` (e.g. '16/9') gets a stage sized by its own
    aspect ratio and a page-wide class, so on a laptop the game fills the
    window instead of sitting in a narrow column;
  * every play page gets a ↺ restart button in the top bar and a script that
    restarts in place when the game exposes ``window.MDN.restart`` and reloads
    the page otherwise — so a finished game is never a dead end;
  * a few copy/HUD tweaks that belong to a game's new build.

Run through build_all.py, which calls apply() before the renderer and
enhance() after it.
"""

# Copy and HUD changes for a game whose code changed but whose entry lives in
# an older batch file. Keys are plain dict fields from games.py / games_batch*.
TWEAKS = {
    'neon-runner': {
        'ratio': '16/9',
        'tagline': 'A rooftop run over a neon city in perspective: tap to jump, tap again to double jump, and keep off the spikes, the gaps and the drones.',
        'meta': ['1 player', 'One tap', 'Endless city'],
        'hero': 'The runner never stops, so the whole game is timing: tap to jump, hold a little longer to clear a high ledge, and use the second jump when your first one was too early. The roofs climb and dip, the gaps widen with the speed, and the city behind them is drawn in perspective, so the street falls away into the canyon as you run. Neon spikes sit exactly where you would land if you jumped without looking, and hover drones patrol the gaps. Three hearts, and the run only ends when they are gone.',
        'ov_title': 'Run over', 'ov_note': 'distance', 'again': 'Run again',
        'hint': 'Tap to jump · tap again in the air to double jump · hold for a higher jump',
        'hud': [('Distance', 'score'), ('Hearts', 'lives'), ('Best', 'best')],
        'howto': [
            '<b>Jump:</b> tap the screen, click, or press Space. Release early to cut the jump short; hold and you rise higher.',
            '<b>Double jump:</b> one more tap while you are in the air lifts you again — that is how you save a jump you started too early.',
            '<b>Drones:</b> the hover drones in the gaps bob up and down. Time the double jump to pass above or below them.',
            '<b>Stay alive:</b> spikes, drones and long falls cost one of three hearts, and the run ends when they are all gone.',
        ],
        'tips': [
            'Jump late, not early: the roof edge is a safe place to stand and the gap is shorter than it looks at speed.',
            'Keep the double jump in reserve. Most deaths are a single jump that was barely too short.',
            'The coin arc over a gap shows the jump line — take the middle coin and you clear the gap comfortably.',
            'A drone sits high, so the safe line under it is usually also the fast line.',
        ],
        'faq': [
            ('Is Neon Runner free?', 'Yes — free, no account, no install, and it runs in the browser on phone and desktop.'),
            ('Is it the same every run?', 'No. The roofs, gaps, spikes, coins and drones are generated fresh for every run, and the scroll speed rises as you get further.'),
            ('How do I get a high score?', 'Distance is the score: about twenty-six pixels per point, so surviving one more second is worth more than any coin.'),
        ],
    },
    'sky-hop': {
        'ratio': '16/9',
        'tagline': 'A paper glider over a sunset city: tap to lift, slip through the shard towers, ride the thermals and never run out of hearts.',
        'meta': ['1 player', 'One tap', '3 hearts'],
        'hero': 'Tap and the paper glider lifts; let go and gravity takes it back. Thread the gap between the shard towers as a sunset skyline scrolls past, and every fifth gate tightens the gap and speeds the world up. Three hearts buy you three mistakes, the gold coins hanging in each gap are worth a gate of their own, and the warm thermals rising off the street lift you for free if you fly through their centre. It is still one button — no upgrades, no luck, just timing.',
        'ov_title': 'Down', 'ov_note': 'gates cleared', 'again': 'Try again',
        'hint': 'Tap, click or press Space to lift · three hearts · fly into a thermal to climb for free',
        'hud': [('Gates', 'score'), ('Hearts', 'lives'), ('Best', 'best')],
        'howto': [
            '<b>Phone:</b> tap anywhere on the board to lift the glider.',
            '<b>Desktop:</b> click the board or press Space. Enter or R restarts after a crash.',
            'Gravity never stops — you are always either rising from a tap or falling between them.',
            '<b>Hearts:</b> three of them. Clipping a tower costs one heart and nudges you back, and the third one ends the run.',
            '<b>Thermals:</b> the warm spirals rising off the street lift you without a tap — fly through the middle.',
        ],
        'tips': [
            'Small, even taps keep you level. One big tap sends you too high and the next gap is below you.',
            'Aim for the middle of the gap, not its edge: the glider has width.',
            'Watch the next tower while you pass the current one, not after.',
            'Coins hang inside the gap, so the safest line and the richest line are usually the same one.',
            'A thermal is a free climb: ride it up instead of tapping, and keep your hearts for the tight gates.',
        ],
        'faq': [
            ('Is Sky Hop free?', 'Yes. Free, no account, no install, and it plays in any modern browser.'),
            ('Does it work offline?', 'Once the page has loaded the game keeps running without a connection.'),
            ('Why do the gaps get smaller?', 'Every fifth gate tightens the gap slightly and speeds the scroll up, so the score keeps getting harder to extend.'),
            ('What are the hearts for?', 'You start with three. Each tower you clip costs one heart and knocks you back, and the run ends when they are gone.'),
        ],
    },
}

RESTART_JS = """<script>
/* One restart path for every game: the ↺ button in the bar, and the button on
   the game-over card. A game that exposes window.MDN.restart handles it in
   place; any other game reloads the page, so there is never a dead end. */
(function(){
  function again(){
    var m = window.MDN;
    if (m && typeof m.restart === 'function') { m.restart(); return true; }
    location.reload();
    return false;
  }
  var re = document.getElementById('re');
  if (re) re.addEventListener('click', function (e) { e.preventDefault(); again(); });
  var ag = document.getElementById('again');
  if (ag) ag.addEventListener('click', function (e) {
    var m = window.MDN;
    if (m && typeof m.restart === 'function') return;
    e.preventDefault();
    setTimeout(function () { location.reload(); }, 20);
  }, true);
})();
</script>
"""

RESTART_BUTTON = ('<div class="pactions">\n'
                  '    <button id="re" class="ico" type="button" title="Restart" '
                  'aria-label="Restart">↺</button>')

# Fullscreen leaves no browser chrome, so a touch screen has no Esc key: this
# floating ✕ is the only way out, and it is hidden outside fullscreen.
FULLSCREEN_X = ('<button class="pfsx" type="button" aria-label="Exit fullscreen" '
                'title="Exit fullscreen (Esc)">✕</button>')

# A landscape game on a portrait phone is a strip a few hundred pixels tall.
# Rather than pretend it is playable, ask for the rotation and offer a way out.
ROTATE = (
    '<div class="prot" id="prot"><div class="card">'
    '<span class="ic" aria-hidden="true">▭</span>'
    '<b>Turn your phone sideways</b>'
    '<p>This game is played in landscape. Rotate the phone and it fills the screen.'
    '<span lang="ar" dir="rtl">هذه اللعبة تُلعب بالوضع الأفقي. أدر هاتفك لتلعب على الشاشة كاملة.</span></p>'
    '<button type="button" id="prot-go">Play anyway · العب على أي حال</button>'
    '</div></div>'
)

# Games that load a portrait or scrollable page inside the stage and play fine
# upright: they get no "turn the phone sideways" gate on a wide ratio.
PORTRAIT_GAMES = {
    'antimatter-dimensions', 'cayley', 'dark-room', 'hextris',
    'mahjong-solitaire', 'micropolis', 'minipunk', 'shapez', 'solitaire',
    'space-company',
}

# Games whose only controls are the keyboard get the shared on-screen pad on
# touch screens (play/pad.js sends the same key events the game already reads).
TOUCH = {
    'dino-run': 'Space,ArrowUp',
    'brickfall': 'ArrowLeft,ArrowRight',
    'sokoban': 'ArrowUp,ArrowDown,ArrowLeft,ArrowRight',
    'voxelcraft': 'w,a,s,d,Space',
    'cube-range': 'w,a,s,d,Space',
}

PLAY_JS = """<script>
(function(){
  var p=document.getElementById('prot'),g=document.getElementById('prot-go');
  if(p&&g) g.addEventListener('click',function(){ p.classList.add('off'); });
  var x=document.querySelector('.pfsx');
  if(x) x.addEventListener('click',function(){ if(document.fullscreenElement) document.exitFullscreen(); });
})();
</script>
"""

PAD = '<script src="/play/pad.js" data-keys="%s"></script>\n'


def apply(build):
    """Fold the tweaks into the game dicts before the pages are rendered."""
    for game in build.GAMES:
        patch = TWEAKS.get(game['slug'])
        if patch:
            game.update(patch)


def stage_css(ratio):
    """A stage sized by the game's own canvas, never taller than the window."""
    rw, rh = (float(v) for v in ratio.split('/'))
    return (
        '\n.pshell{--sw:min(calc(100vw - 20px),calc((100dvh - 126px) * %.4f))}'
        '\n.pshell .phud,.pshell .phint{width:min(100%%,var(--sw));max-width:var(--sw)}'
        '\n.pstage{aspect-ratio:%s;max-height:calc(100dvh - 126px)}'
        '\n.prail{display:none}'
        '\n.pshell:fullscreen{background:#04030c;padding:0;gap:0}'
        '\n.pshell:fullscreen .phint{display:none}'
        '\n.pshell:fullscreen .pstage{height:calc(100dvh - 74px);width:auto;max-width:100vw}'
        '\n@media(max-width:900px){.pshell{--sw:calc(100vw - 14px)}'
        '.pstage{max-height:none}}'
    ) % (rw / rh, ratio.replace('/', ' / '))


def enhance(build):
    """Rewrite the generated play pages: stage size, restart button, restart JS."""
    for game in build.GAMES:
        page = build.OUT / game['slug'] / 'play' / 'index.html'
        if not page.exists():
            continue
        html = page.read_text(encoding='utf-8')
        if 'id="re"' in html:
            continue

        ratio = game.get('ratio') or '9/16'
        rw, rh = (float(v) for v in ratio.split('/'))
        if rw > rh:
            html = html.replace('<body class="playbody"',
                                '<body class="playbody wide"', 1)
        html = html.replace('</style>', stage_css(ratio) + '\n</style>', 1)

        # Games whose page already has its own portrait stage (the full-bleed
        # imports, isometric worlds and neon-vortex's turned frame) need no
        # "turn the phone sideways" gate: they fill a portrait screen already.
        if rw > rh and '100dvh - 58px' not in html and game['slug'] not in PORTRAIT_GAMES:
            html = html.replace('<div class="pstage', ROTATE + '\n  <div class="pstage', 1)
        html = html.replace('<div class="pshell">',
                            '<div class="pshell">\n  ' + FULLSCREEN_X, 1)
        html = html.replace('<div class="pactions">', RESTART_BUTTON, 1)
        if game['slug'] in TOUCH:
            html = html.replace('</body>', PAD % TOUCH[game['slug']] + '</body>', 1)
        html = html.replace('</body>', PLAY_JS + RESTART_JS + '</body>', 1)
        page.write_text(html, encoding='utf-8')
