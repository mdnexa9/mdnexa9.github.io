#!/usr/bin/env python3
"""Two idempotent fixes to play/player.js around the phone pad.

1. Wait for the game frame before asking whether it has its own controls.
2. A game can draw its pad a moment later; look again and step aside.
"""
import pathlib

p = pathlib.Path('play/player.js')
s = p.read_text(encoding='utf-8')
changed = False

old = ("    var ownPad = false;\n"
       "    try {\n"
       "      ownPad = !!(frame.contentDocument && frame.contentDocument.querySelector(\n"
       "        'button[aria-label=\"up\"], button[aria-label=\"ArrowUp\"], button[aria-label=\"Space\"]'));\n"
       "    } catch (e) { ownPad = false; }\n"
       "    if (ownPad) return;")

new = ("    var doc0 = null;\n"
       "    try { doc0 = frame.contentDocument; } catch (e) { doc0 = null; }\n"
       "    if (!doc0 || !doc0.body) {\n"
       "      // The frame is still loading: run again once it is there.\n"
       "      frame.addEventListener('load', touchPad, { once: true });\n"
       "      return;\n"
       "    }\n"
       "    var ownPad = false;\n"
       "    try {\n"
       "      ownPad = !!doc0.querySelector(\n"
       "        'button[aria-label=\"up\"], button[aria-label=\"ArrowUp\"], button[aria-label=\"Space\"]');\n"
       "    } catch (e) { ownPad = false; }\n"
       "    if (ownPad) return;")

if old in s:
    s = s.replace(old, new)
    changed = True
    print('guard waits for the frame')

anchor = ("    toggle.addEventListener('click', function () { pad.hidden = false; toggle.hidden = true; });\n"
          "    document.body.appendChild(toggle);\n"
          "    document.body.appendChild(pad);")
cleanup = anchor + """

    // Some games build their pad a beat after load: step aside if one appears.
    setTimeout(function () {
      var d = null;
      try { d = frame.contentDocument; } catch (e) { d = null; }
      if (d && d.querySelector('button[aria-label="up"], button[aria-label="ArrowUp"]')) {
        if (toggle.parentNode) toggle.parentNode.removeChild(toggle);
        if (pad.parentNode) pad.parentNode.removeChild(pad);
      }
    }, 2500);"""

if anchor in s and 'step aside if one appears' not in s:
    s = s.replace(anchor, cleanup)
    changed = True
    print('late self-check added')

if changed:
    p.write_text(s, encoding='utf-8')
else:
    print('player.js already current')
