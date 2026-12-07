#!/usr/bin/env python3
"""Wire batch 20 (Beatline) into the arcade builders and the catalog.

Idempotent. Two edits, both additive:

  1. arcade_games/build_all.py learns about batch20.
  2. tools/build_catalog.py learns the "rhythm" genre, so the index has a chip
     for it and cards get a colour instead of raising a KeyError.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def patch_build_all():
    p = ROOT / 'arcade_games' / 'build_all.py'
    s = p.read_text(encoding='utf-8')
    before = s
    if 'import batch20' not in s:
        if 'import batch19  # noqa: E402' in s:
            s = s.replace('import batch19  # noqa: E402',
                          'import batch19  # noqa: E402\nimport batch20  # noqa: E402', 1)
        elif 'import batch18  # noqa: E402' in s:
            s = s.replace('import batch18  # noqa: E402',
                          'import batch18  # noqa: E402\nimport batch20  # noqa: E402', 1)
        else:
            s = s.replace('import build  # noqa: E402',
                          'import batch20  # noqa: E402\nimport build  # noqa: E402', 1)
    if 'batch20.apply(build)' not in s:
        if 'batch19.apply(build)' in s:
            s = s.replace('batch19.apply(build)',
                          'batch19.apply(build)\nbatch20.apply(build)', 1)
        else:
            s = s.replace('play_size.apply(build)',
                          'batch20.apply(build)\nplay_size.apply(build)', 1)
    if s != before:
        p.write_text(s, encoding='utf-8')
        return True
    return False


def patch_catalog():
    p = ROOT / 'tools' / 'build_catalog.py'
    s = p.read_text(encoding='utf-8')
    before = s
    if '"rhythm"' not in s:
        s = s.replace('("strategy", "Strategy & simulation"),',
                      '("strategy", "Strategy & simulation"),\n        ("rhythm", "Rhythm & music"),', 1)
        s = s.replace('"strategy": "#5be3c5",',
                      '"strategy": "#5be3c5", "rhythm": "#ff6fb5",', 1)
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
