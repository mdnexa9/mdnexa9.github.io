#!/usr/bin/env python3
"""Wire batch 19 (Node Nine) into the arcade builders.

Idempotent: running it twice changes nothing the second time. It only touches
the list of batch modules in build_all.py, because Node Nine is a normal game
page and the play-screen work (Arcade button, restart, sizing) is already in
place from batch 17.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def patch_build_all():
    p = ROOT / 'arcade_games' / 'build_all.py'
    s = p.read_text(encoding='utf-8')
    before = s
    if 'import batch19' not in s:
        if 'import batch18  # noqa: E402' in s:
            s = s.replace('import batch18  # noqa: E402',
                          'import batch18  # noqa: E402\nimport batch19  # noqa: E402', 1)
        else:
            s = s.replace('import build  # noqa: E402',
                          'import batch19  # noqa: E402\nimport build  # noqa: E402', 1)
    if 'batch19.apply(build)' not in s:
        if 'batch18.apply(build)' in s:
            s = s.replace('batch18.apply(build)',
                          'batch18.apply(build)\nbatch19.apply(build)', 1)
        else:
            s = s.replace('play_size.apply(build)',
                          'batch19.apply(build)\nplay_size.apply(build)', 1)
    if s != before:
        p.write_text(s, encoding='utf-8')
        return True
    return False


def main():
    changed = []
    if patch_build_all():
        changed.append('arcade_games/build_all.py')
    if changed:
        print('patched: ' + ', '.join(changed))
    else:
        print('already patched')


if __name__ == '__main__':
    main()
