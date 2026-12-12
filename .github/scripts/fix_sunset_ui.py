#!/usr/bin/env python3
"""Take the upstream debug panel off Sunset Drive and let the road fill the frame."""
import os, pathlib

ROOT = pathlib.Path(os.environ.get("REPO_ROOT") or pathlib.Path(__file__).resolve().parents[2])
p = ROOT / "play" / "sunset-drive" / "game" / "index.html"
s = p.read_text(encoding="utf-8")
MARK = "/* arcade-shell */"
if MARK not in s:
    css = ("<style>\n/* arcade-shell */\n"
           "#controls,#instructions{display:none!important}\n"
           "html,body{margin:0;height:100%;background:#0a0a14;overflow:hidden}\n"
           "body{display:flex;align-items:center;justify-content:center}\n"
           "#racer{width:100%!important;max-width:100%!important;margin:0!important;box-shadow:none!important}\n"
           "#racer canvas{width:100%!important;height:auto!important;max-height:100vh;display:block}\n"
           "#racer .hud{font-size:11px}\n"
           "</style>\n</head>")
    s = s.replace("</head>", css, 1)
    s = s.replace("<title>Javascript Racer - v4 (final)</title>", "<title>Sunset Drive</title>", 1)
    p.write_text(s, encoding="utf-8")
    print("debug panel hidden")
else:
    print("already done")
