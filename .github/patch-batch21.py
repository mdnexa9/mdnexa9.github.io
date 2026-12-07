#!/usr/bin/env python3
"""Wire batch 21 (Gloam) into the arcade builders and the catalog.

Idempotent. Two edits, both additive:

  1. arcade_games/build_all.py learns about batch21.
  2. tools/build_catalog.py learns the "stealth" genre, so the index has a chip
     for it and cards get a colour instead of raising a KeyError.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def patch_build_all():
    p = ROOT / 'arcade_games' / 'build_all.py'
    s = p.read_text(encoding='utf-8')
    before = s
    if 'import batch21' not in s:
        if 'import batch20  # noqa: E402' in s:
            s = s.replace('import batch20  # noqa: E402',
                          'import batch20  # noqa: E402\nimport batch21  # noqa: E402', 1)
        else:
            s = s.replace('import build  # noqa: E402',
                          'import batch21  # noqa: E402\nimport build  # noqa: E402', 1)
    if 'batch21.apply(build)' not in s:
        if 'batch20.apply(build)' in s:
            s = s.replace('batch20.apply(build)',
                          'batch20.apply(build)\nbatch21.apply(build)', 1)
        else:
            s = s.replace('play_size.apply(build)',
                          'batch21.apply(build)\nplay_size.apply(build)', 1)
    if s != before:
        p.write_text(s, encoding='utf-8')
        return True
    return False


def patch_catalog():
    p = ROOT / 'tools' / 'build_catalog.py'
    s = p.read_text(encoding='utf-8')
    before = s
    if '"stealth"' not in s:
        s = s.replace('("rhythm", "Rhythm & music"),',
                      '("rhythm", "Rhythm & music"),\n        ("stealth", "Stealth & tactics"),', 1)
        s = s.replace('"rhythm": "#ff6fb5",',
                      '"rhythm": "#ff6fb5", "stealth": "#7ef0c0",', 1)
    if s != before:
        p.write_text(s, encoding='utf-8')
        return True
    return False


def main():
    changed = []
    if patch_build_all():
        changed.append('arcade_games/build_all.py')
    if patch_catalog():
        changed.append('tools/build_catalog.py')
    print('patched: ' + ', '.join(changed) if changed else 'already patched')


if __name__ == '__main__':
    main()
