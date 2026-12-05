"""Play-screen metrics for the arcade games.

The play page used to cap the stage at 420px, so on a desktop the game filled
about a third of the screen. The stage is portrait (the games draw 720x1180),
so it is sized from the viewport height: as tall as the screen allows, never
wider than the phone width. build_all.py appends this to build.CSS so every
page picks it up.
"""

CSS = """
.pshell{--sw:min(calc(100vw - 22px),calc((100dvh - 194px) * .6102));gap:10px;padding:8px}
.phud{width:var(--sw)}
.pstage{width:var(--sw);aspect-ratio:720/1180;max-height:none}
.phint{max-width:var(--sw);line-height:1.5}
@media (min-width:900px){.pshell{--sw:min(calc(100vw - 64px),calc((100dvh - 176px) * .6102))}}
"""


def apply(build):
    build.CSS += CSS
