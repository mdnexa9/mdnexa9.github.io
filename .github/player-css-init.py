#!/usr/bin/env python3
"""Make player.js inject its stylesheet at start-up.

The stylesheet lives in the CSS constant and is applied by style(), which was
only called from ask() -- the choose-a-name dialog. Until a visitor opened that
dialog, the fullscreen exit button and the phone control pad were built with no
rules attached, so they appeared as plain full-width buttons at the page bottom.

Calling style() from the init path fixes it for every game. Idempotent.
"""

import io
import re

path = 'play/player.js'
src = io.open(path, encoding='utf-8').read()

before = src

# Loading branch: DOMContentLoaded handler.
src = re.sub(
    r"function \(\) \{ strip\(\); frameKeys\(\); touchPad\(\); \}",
    "function () { style(); strip(); frameKeys(); touchPad(); }",
    src,
)

# Ready branch: the same three calls, indented.
src = re.sub(
    r"else \{\n(\s+)strip\(\); frameKeys\(\); touchPad\(\);",
    lambda m: "else {\n%sstyle(); strip(); frameKeys(); touchPad();" % m.group(1),
    src,
)

if src == before:
    print('player.js already calls style() at start-up; nothing to do')
else:
    io.open(path, 'w', encoding='utf-8').write(src)
    print('player.js patched')

for i, line in enumerate(src.splitlines(), 1):
    if 'style();' in line:
        print('%d: %s' % (i, line.strip()))
