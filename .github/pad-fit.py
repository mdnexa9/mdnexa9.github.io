#!/usr/bin/env python3
"""Two phone fixes, both idempotent.

1. play/player.js: do not add the arcade pad to a game that already brings its
   own on-screen controls (Gauntlet and the other imported titles do).
2. play/*/game/tap-keys.js: the pad was wider than a phone. Make it wrap, cap it
   at the screen width and shrink the keys on narrow screens.
"""
import pathlib

# --- 1. the arcade pad ------------------------------------------------
p = pathlib.Path('play/player.js')
s = p.read_text(encoding='utf-8')
orig = s

anchor = "    var frame = document.querySelector('.pstage iframe');\n" \
         "    if (!frame || document.querySelector('.mdn-pad-btn') || document.querySelector('.mdn-pad')) return;"
guard = anchor + """
    // A game that already ships its own pad keeps it: one set of controls.
    var ownPad = false;
    try {
      ownPad = !!(frame.contentDocument && frame.contentDocument.querySelector(
        'button[aria-label="up"], button[aria-label="ArrowUp"], button[aria-label="Space"]'));
    } catch (e) { ownPad = false; }
    if (ownPad) return;"""

if anchor in s and 'keeps it: one set of controls' not in s:
    s = s.replace(anchor, guard)

if s != orig:
    p.write_text(s, encoding='utf-8')
    print('player.js: own-pad guard added')
else:
    print('player.js: unchanged')

# --- 2. the imported pad ----------------------------------------------
CSS = """
/* Phone fit: the pad must never be wider than the screen. */
@media (max-width: 460px) {
  div[style*="z-index:99999"] { padding: 6px 8px calc(8px + env(safe-area-inset-bottom)) !important; }
  div[style*="z-index:99999"] > div:last-child { flex-wrap: wrap; justify-content: flex-end; gap: 6px !important; }
  div[style*="z-index:99999"] button { width: 46px !important; height: 46px !important; font-size: 17px !important; }
  div[style*="z-index:99999"] button[aria-label="Space"] { width: 58px !important; }
}
"""

count = 0
for f in sorted(pathlib.Path('play').glob('*/game/tap-keys.js')):
    t = f.read_text(encoding='utf-8')
    if 'Phone fit: the pad must never be wider' in t:
        continue
    t = t.replace(
        "  var style = document.createElement('style');\n",
        "  var style = document.createElement('style');\n" + CSS +
        "  var fit = document.createElement('style');\n  fit.textContent = '';\n"
    )
    # the block above only fits when the file has the style hook; append otherwise
    if 'Phone fit: the pad must never be wider' not in t:
        t = t.rstrip()
        assert t.endswith('})();'), f'{f} has an unexpected ending'
        t = t[: -len('})();')] + CSS + '\n})();\n'
    f.write_text(t, encoding='utf-8')
    count += 1
    print('patched', f)

print('tap-keys files patched:', count)
