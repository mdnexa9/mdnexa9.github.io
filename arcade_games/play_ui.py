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
        '\n.pshell{--sw:min(calc(100vw - 18px),calc((100dvh - 118px) * %.4f))}'
        '\n.pstage{aspect-ratio:%s;max-height:calc(100dvh - 118px)}'
        '\n.prail{display:none}'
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

        ratio = game.get('ratio')
        if ratio:
            rw, rh = (float(v) for v in ratio.split('/'))
            if rw > rh:
                html = html.replace('<body class="playbody"',
                                    '<body class="playbody wide"', 1)
            html = html.replace('</style>', stage_css(ratio) + '\n</style>', 1)

        html = html.replace('<div class="pactions">', RESTART_BUTTON, 1)
        html = html.replace('</body>', RESTART_JS + '</body>', 1)
        page.write_text(html, encoding='utf-8')
