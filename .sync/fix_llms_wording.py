#!/usr/bin/env python3
import pathlib, sys

p = pathlib.Path('llms.txt')
s = p.read_text(encoding='utf-8')
old = 'Each English page links to its Arabic twin and back.'
new = 'Every Arabic page links to its English twin, and each English product page links to the Arabic catalogue.'
if s.count(old) != 1:
    sys.exit(f'FAIL llms.txt: expected 1, found {s.count(old)}')
p.write_text(s.replace(old, new), encoding='utf-8')
print('ok  llms.txt')
