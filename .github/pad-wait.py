#!/usr/bin/env python3
"""One idempotent fix to play/player.js.

The arcade's on-screen pad is skipped for a game that ships its own, but on a
cold load the frame is still empty when the check runs and the pad was added on
top of the game's own keys. Wait for the frame, then decide.
"""
import pathlib

p = pathlib.Path('play/player.js')
s = p.read_text(encoding='utf-8')

old = """    var ownPad = false;
    try { ownPad = !!(frame.contentDocument && frame.contentDocument.querySelector(
      'button[aria-label="up"], button[aria-label="ArrowUp"], button[aria-label="Space"]'));
    } catch (e) { ownPad = false; }
    if (ownPad) return;"""

new = """    var doc0 = null;
    try { doc0 = frame.contentDocument; } catch (e) { doc0 = null; }
    if (!doc0 || !doc0.body) {
      // The frame is still loading: run again once it is there.
      frame.addEventListener('load', touchPad, { once: true });
      return;
    }
    var ownPad = false;
    try {
      ownPad = !!doc0.querySelector(
        'button[aria-label="up"], button[aria-label="ArrowUp"], button[aria-label="Space"]');
    } catch (e) { ownPad = false; }
    if (ownPad) return;"""

if old in s:
    s = s.replace(old, new)
    p.write_text(s, encoding='utf-8')
    print('player.js: pad now waits for the frame')
else:
    print('player.js: nothing to do (already applied or guard missing)')
