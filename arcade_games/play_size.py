#!/usr/bin/env python3
"""Stage sizing for every game: the board always fits the window.

build.py draws a portrait phone stage and play_ui sizes it by each game's own
aspect ratio. This module replaces that rule with one limited by the width and
the height of the window at once, so the last row of a board is never cut off
on a short laptop window or a portrait phone, and the hint is dropped on
landscape phones where vertical space is scarce.
"""


def stage_css(ratio):
    rw, rh = (float(v) for v in ratio.split('/'))
    r = rw / rh
    return (
        '\n.pshell{--chrome:176px;'
        '--sw:min(calc(100vw - 24px),calc((100dvh - var(--chrome)) * R4))}'
        '\n.pshell .phud,.pshell .phint{width:min(100%,var(--sw));max-width:var(--sw)}'
        '\n.pstage{width:var(--sw);aspect-ratio:RATIO;max-height:calc(100dvh - var(--chrome));'
        'max-width:calc(100vw - 24px)}'
        '\n.prail{display:none}'
        '\n.pshell:fullscreen{background:#04030c;padding:0;gap:0}'
        '\n.pshell:fullscreen .phint{display:none}'
        '\n.pshell:fullscreen .pstage{height:calc(100dvh - 74px);width:auto;max-width:100vw;'
        'max-height:none}'
        '\n@media(min-width:1100px){.pshell{--chrome:150px;'
        '--sw:min(calc(100vw - 650px),calc((100dvh - var(--chrome)) * R4))}}'
        '\n@media(max-height:560px){.pshell{--chrome:112px}'
        '.pshell .phint{display:none}.phud b{font-size:18px}}'
        '\n@media(max-width:560px){.pbar{padding:8px 10px;gap:7px}'
        '.ptitle{font-size:13px;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}'
        '.ptitle s{display:none}.pbrand{width:34px;padding:0;justify-content:center}'
        '.pbrand b{display:none}'
        '.pactions{gap:6px}.ico,.pback:not(.pexit){width:34px;height:34px;font-size:15px}'
        '.pexit{width:auto;height:34px;padding:0 10px;gap:5px;font-size:11.5px}}'
    ).replace('R4', '%.4f' % r).replace('RATIO', ratio.replace('/', ' / '))


def apply(build):
    """Install this sizing rule in play_ui, which enhance() calls per game."""
    import play_ui
    play_ui.stage_css = stage_css
