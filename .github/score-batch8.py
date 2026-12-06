#!/usr/bin/env python3
"""Write the play-page glue for batch 8.

Every game in this batch draws its own score inside a canvas, so the page cannot
read a number out of the DOM the way the older games allow. Rather than post a
guessed score, the board counts the one thing the page can measure honestly:
minutes spent in the game since the page opened. Each page says so in its own
words, and the label on the card matches ("minutes in the temple", "minutes at
the table").

Run from the repository root before the pages are built:

    python3 .github/score-batch8.py
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'arcade_games' / 'js'

# slug -> (what the number counts, 'Post stay \u00b7', noun on the button)
UNITS = {
    'voxel-musou': ('in the battle', 'Post stay \u00b7', 'm'),
    'cube-range': ('on the range', 'Post stay \u00b7', 'm'),
    'orb-island': ('on the island', 'Post stay \u00b7', 'm'),
    'gem-shift': ('on the board', 'Post stay \u00b7', 'm'),
    'paddle-duel': ('at the table', 'Post stay \u00b7', 'm'),
    'classic-pool': ('at the table', 'Post stay \u00b7', 'm'),
    'asteroid-field': ('in the field', 'Post stay \u00b7', 'm'),
    'crate-climber': ('on the climb', 'Post stay \u00b7', 'm'),
    'brick-storm': ('at the wall', 'Post stay \u00b7', 'm'),
    'tap-tap-tap': ('tapping', 'Post run \u00b7', 'm'),
}

TEMPLATE = '''/* {title} - play page glue.
 *
 * The game runs from /play/{slug}/game/ in the stage frame and brings its own
 * menus, HUD and controls, so this page carries only the shared rating and the
 * shared board.
 *
 * {why}
 */
(function () {{
  'use strict';
  var SLUG = '{slug}';
  var KEY = 'mdn:' + SLUG + ':best';
  var frame = document.querySelector('.pstage iframe');
  if (!frame) return;

  var scoreEl = document.getElementById('score');
  var altEl = document.getElementById('kills');
  var best = 0;
  var started = Date.now();

  try {{ best = parseInt(localStorage.getItem(KEY), 10) || 0; }} catch (e) {{ best = 0; }}

  function read() {{
    return Math.floor((Date.now() - started) / 60000);
  }}

  function alt() {{ return '{unit}'; }}

  function name() {{
    try {{ return localStorage.getItem('mdn:name') || ''; }} catch (e) {{ return ''; }}
  }}

  var bar = document.querySelector('.pbar .pactions');
  var btn = null;
  if (bar) {{
    btn = document.createElement('button');
    btn.type = 'button';
    btn.style.cssText = 'font:inherit;font-size:12.5px;font-weight:650;border:1px solid rgba(255,255,255,.22);' +
      'background:rgba(255,255,255,.08);color:#eef1f9;border-radius:999px;padding:7px 13px;cursor:pointer;' +
      'margin-inline-end:8px;white-space:nowrap';
    bar.insertBefore(btn, bar.firstChild);
  }}
  var posted = false;
  var narrow = window.matchMedia('(max-width:560px)').matches;
  var label = narrow ? 'Post \u00b7 ' : '{label}';

  function paint() {{
    var n = Math.max(0, Math.round(read()));
    if (n > best) {{
      best = n;
      try {{ localStorage.setItem(KEY, String(best)); }} catch (e) {{}}
    }}
    if (scoreEl) scoreEl.textContent = String(best);
    if (altEl) altEl.textContent = alt();
    if (!btn || posted) return;
    btn.disabled = best === 0;
    btn.style.opacity = best === 0 ? '.55' : '1';
    btn.textContent = best === 0 ? (narrow ? 'Play' : 'Play to earn points') : label + best + '{suffix}';
  }}
  paint();
  setInterval(paint, 1500);

  if (btn) {{
    btn.addEventListener('click', function () {{
      if (!best || btn.disabled) return;
      var who = name() || 'Walker';
      btn.disabled = true;
      btn.textContent = 'Posting\\u2026';
      var mdn = window.MDN;
      if (!mdn || typeof mdn.postScore !== 'function') {{
        btn.textContent = 'Saved on this device';
        posted = true;
        return;
      }}
      mdn.postScore(SLUG, best, who).then(function (r) {{
        btn.textContent = r && r.shared ? 'Posted \u00b7 #' + r.rank : 'Saved on this device';
        posted = true;
        var board = document.querySelector('[data-scores="' + SLUG + '"]');
        if (board && board._mdnReload && r && r.scores) board._mdnReload(r.scores);
      }}).catch(function () {{
        btn.textContent = 'Saved on this device';
        posted = true;
      }});
    }});
  }}
}})();
'''

TITLES = {
    'voxel-musou': 'Voxel Musou', 'cube-range': 'Cube Range',
    'orb-island': 'Orb Island', 'gem-shift': 'Gem Shift',
    'paddle-duel': 'Paddle Duel', 'classic-pool': 'Classic Pool',
    'asteroid-field': 'Asteroid Field', 'crate-climber': 'Crate Climber',
    'brick-storm': 'Brick Storm', 'tap-tap-tap': 'Tap Tap Tap',
}

WHY = ('The game draws its score into its own canvas, so this page cannot read it back. '
       'The board counts minutes in the game since the page opened instead \u2014 a length '
       'of stay, labelled as one.')


def main():
    for slug, (unit, label, suffix) in UNITS.items():
        text = TEMPLATE.format(
            slug=slug, title=TITLES[slug], unit=unit,
            label=label, suffix=suffix, why=WHY)
        (OUT / (slug + '.js')).write_text(text, encoding='utf-8')
        print('wrote js/%s.js' % slug)


if __name__ == '__main__':
    main()
