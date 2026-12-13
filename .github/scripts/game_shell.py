#!/usr/bin/env python3
"""Make the imported games fill the frame: no stretch, no debug chrome."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]

TOWER = """<style>
/* arcade-shell-2 */
html,body{margin:0;height:100%;overflow:hidden;background:#04040c}
#tower{position:fixed;inset:0;width:100vw;height:100vh;margin:0;border:0}
#canvas{width:100%;height:100%;object-fit:contain;display:block}
#instructions{display:none!important}
body>div:not(#tower){display:none!important}
</style>
</head>"""

WATCH = """<style>
/* arcade-shell-2 */
html,body{margin:0;height:100%;overflow:hidden;background:#0d2a3a}
#wrapper{width:100vw;height:100vh;display:flex;align-items:center;justify-content:center;margin:0}
#td-wrapper{padding:0;background:none;text-align:center}
h1,#td-loading,#about{display:none!important}
#td-board canvas{max-width:100vw;max-height:100vh;width:auto;height:auto;border:0}
</style>
</head>"""

BIRD = """<style>
/* arcade-shell-2 */
html,body{margin:0;height:100%;overflow:hidden;background:#0099cc}
#screen{position:fixed;inset:0;width:100vw;height:100vh;margin:0}
#screen canvas{margin:auto;max-width:100%;max-height:100%}
</style>
</head>"""

BLOCKS = {
    "play/tower-ascent/game/index.html": TOWER,
    "play/watchtower/game/index.html": WATCH,
    "play/clumsy-bird/game/index.html": BIRD,
}

for path, block in BLOCKS.items():
    p = ROOT / path
    if not p.exists():
        print("missing", path)
        continue
    s = p.read_text(encoding="utf-8", errors="ignore")
    if "arcade-shell-2" in s:
        print("skip", path)
        continue
    if "</head>" not in s:
        print("no head", path)
        continue
    p.write_text(s.replace("</head>", block, 1), encoding="utf-8")
    print("patched", path)
