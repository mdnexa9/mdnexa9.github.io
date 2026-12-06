#!/usr/bin/env python3
"""One idempotent fix to play/player.js.

The arcade's on-screen pad is skipped for a game that ships its own, but on a
cold load the frame is still empty when the check runs and the pad was added on
top of the game's own keys. Wait for the frame, then decide.
"""
import pathlib

p = pathlib.Path('play/player.js')
s = p.read_text(encoding='utf-8')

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
    p.write_text(s, encoding='utf-8')
    print('player.js: pad now waits for the frame')
else:
    print('player.js: no match (already applied?)')
