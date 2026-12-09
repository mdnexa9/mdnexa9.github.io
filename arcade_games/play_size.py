#!/usr/bin/env python3
"""Stage sizing for every game: the board always fits the window.

build.py draws a portrait phone stage. This module sizes it by each game's own
aspect ratio and by the window, with three rules:

  * on a desktop the stage uses the free height next to the rails, so the last
    row is never cut off on a short laptop window;
  * in fullscreen the page bar, HUD and hint disappear and the stage fills the
    whole screen (letterboxed by the game's own ratio, never cropped);
  * on a phone the stage is limited by width *and* height, so a landscape game
    no longer overflows the screen when the phone is turned sideways.
"""


def stage_css(ratio):
    rw, rh = (float(v) for v in ratio.split('/'))
    r = rw / rh
    wide = r > 1.02
    css = '''
.pshell{--chrome:150px;--sw:min(calc(100vw - 24px),calc((100dvh - var(--chrome)) * R4))}
.pshell .phud,.pshell .phint{width:min(100%,var(--sw));max-width:var(--sw)}
.pstage{width:var(--sw);aspect-ratio:RATIO;max-height:calc(100dvh - var(--chrome));max-width:calc(100vw - 24px)}
.prail{display:none}
.pshell:fullscreen{background:#000;padding:0;gap:0;overflow:hidden}
.pshell:fullscreen .pbar,.pshell:fullscreen .phud,.pshell:fullscreen .phint,.pshell:fullscreen .prail{display:none}
.pshell:fullscreen .pstage{width:min(100vw,calc(100dvh * R4));height:min(100dvh,calc(100vw / R4));aspect-ratio:auto;max-width:none;max-height:none;border-radius:0;box-shadow:none;margin:0}
.pshell:fullscreen .pfsx{display:inline-flex}
.pfsx{display:none;position:fixed;top:12px;inset-inline-end:12px;z-index:70;width:40px;height:40px;align-items:center;justify-content:center;border-radius:50%;border:1px solid rgba(255,255,255,.22);background:rgba(8,7,20,.72);color:#eef1f9;font:700 16px/1 system-ui,sans-serif;cursor:pointer;backdrop-filter:blur(6px)}
.pfsx:hover{background:rgba(20,18,40,.9);border-color:rgba(255,255,255,.4)}
@media(min-width:1100px){.pshell{--chrome:150px;--sw:min(calc(100vw - 650px),calc((100dvh - var(--chrome)) * R4))}}
@media(max-height:820px){.pshell{--chrome:104px}.pshell .phint{display:none}}
@media(max-height:560px){.pshell{--chrome:84px}.pshell .phud{display:none}}
@media(max-width:900px){
 .pshell{--chrome:56px;--sw:min(calc(100vw - 10px),calc((100dvh - var(--chrome)) * R4));padding:0;gap:6px}
 .pshell .phint{display:none}
 .pstage{width:var(--sw);max-width:calc(100vw - 10px);max-height:calc(100dvh - var(--chrome))}
 .phud{width:min(100% - 10px,var(--sw))}
}
@media(max-width:560px){.pbar{padding:7px 9px;gap:6px}
.ptitle{font-size:13px;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.ptitle s{display:none}.pbrand{width:34px;padding:0;justify-content:center}
.pbrand b{display:none}
.pactions{gap:6px}.ico,.pback:not(.pexit){width:34px;height:34px;font-size:15px}
.pexit{width:auto;height:34px;padding:0 10px;gap:5px;font-size:11.5px}
.pactions>button:not(.ico){display:none}}
'''
    if wide:
        css += '''
.prot{display:none}
@media(max-width:900px) and (orientation:portrait){
 .prot{display:flex;position:fixed;inset:0;z-index:60;align-items:center;justify-content:center;padding:24px;background:rgba(3,3,11,.97);backdrop-filter:blur(4px)}
 .prot .card{max-width:330px;text-align:center;display:flex;flex-direction:column;gap:10px;align-items:center}
 .prot .ic{font-size:44px;line-height:1;transform:rotate(90deg);color:#9fb0ff}
 .prot b{font-size:17px}
 .prot p{margin:0;font-size:13.5px;line-height:1.55;color:#a9b6d6}
 .prot p span{display:block;direction:rtl;margin-top:6px;color:#c6cdea}
 .prot button{margin-top:6px;border:1px solid rgba(255,255,255,.2);background:rgba(255,255,255,.08);color:#eef1f9;border-radius:999px;padding:10px 18px;font:inherit;font-size:13.5px;cursor:pointer}
}
.prot.off{display:none!important}
'''
    return css.replace('R4', '%.4f' % r).replace('RATIO', ratio.replace('/', ' / '))


def apply(build):
    """Install this sizing rule in play_ui, which enhance() calls per game."""
    import play_ui
    play_ui.stage_css = stage_css
