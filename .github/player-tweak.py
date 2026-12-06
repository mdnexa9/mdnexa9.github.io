#!/usr/bin/env python3
"""Small, idempotent edits to play/player.js.

A game with no end screen never shows the game-over card that carries the
post-a-run form, so the bar has to offer the number on screen itself.
"""
import pathlib

p = pathlib.Path('play/player.js')
s = p.read_text(encoding='utf-8')
orig = s

old_guard = """    // Games that never end have no game-over card, so a run is posted by hand.
    if (!document.querySelector('[data-submit-score]')) {
      setInterval(paint, 4000);
    }
  }"""
new_guard = """    // A game with no end screen never shows its game-over card, so the strip
    // keeps itself up to date and offers the number on screen for posting.
    setInterval(paint, 4000);
  }

  // Some pages (the framed ones) already put their own post button in the bar.
  function hasOwnPostButton(bar) {
    var btns = bar.querySelectorAll('button');
    for (var i = 0; i < btns.length; i++) {
      if (btns[i].closest && btns[i].closest('.mdn-who')) continue;
      if (/post/i.test(btns[i].textContent || '')) return true;
    }
    return false;
  }"""
if old_guard in s:
    s = s.replace(old_guard, new_guard)

if '      var runBtn = postButton();' in s:
    s = s.replace('      var runBtn = postButton();',
                  '      var runBtn = hasOwnPostButton(bar) ? null : postButton();')

css = "    '.mdn-pad .gap{background:none}'"
tight = ("    '@media(max-width:560px){.mdn-who{font-size:11.5px;gap:5px;"
         "margin-inline-end:4px}.mdn-post{padding:5px 9px!important;"
         "font-size:11.5px!important}}'")
if css in s and tight not in s:
    s = s.replace(css, css + ',\n' + tight)

if s != orig:
    p.write_text(s, encoding='utf-8')
    print('player.js patched')
else:
    print('player.js already current')
