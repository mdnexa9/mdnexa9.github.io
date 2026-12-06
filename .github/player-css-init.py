#!/usr/bin/env python3
"""Two fixes to play/player.js, both idempotent.

1. style() is only called from ask() -- the choose-a-name dialog -- so until a
   visitor opened that dialog the fullscreen exit button and the phone control
   pad were created with none of their rules: plain full-width buttons at the
   page bottom. Call style() from the start-up path instead.

2. .mdn-pad sets display:grid, which beats the [hidden] rule from the browser,
   so the pad showed open on every phone visit and covered the game. Hide it
   while the hidden attribute is set.
"""

import io
import re

path = 'play/player.js'
src = io.open(path, encoding='utf-8').read()
before = src

# 1. Start-up path: loading branch (DOMContentLoaded handler).
src = re.sub(
    r"function \(\) \{ strip\(\); frameKeys\(\); touchPad\(\); \}",
    "function () { style(); strip(); frameKeys(); touchPad(); }",
    src,
)
# 1. Start-up path: ready branch.
src = re.sub(
    r"else \{\n(\s+)strip\(\); frameKeys\(\); touchPad\(\);",
    lambda m: "else {\n%sstyle(); strip(); frameKeys(); touchPad();" % m.group(1),
    src,
)

# 2. The pad keeps its rules but is not shown until the toggle is tapped.
if '.mdn-pad[hidden]' not in src:
    out = []
    for line in src.split('\n'):
        out.append(line)
        if line.strip().startswith("'.mdn-pad{position:fixed"):
            out.append("    '.mdn-pad[hidden]{display:none}',")
    src = '\n'.join(out)

if src == before:
    print('player.js already patched; nothing to do')
else:
    io.open(path, 'w', encoding='utf-8').write(src)
    print('player.js patched')

for i, line in enumerate(src.splitlines(), 1):
    if 'style();' in line or '[hidden]' in line:
        print('%d: %s' % (i, line.strip()[:90]))
