#!/usr/bin/env python3
"""Scale the Clumsy Bird canvas to the whole window."""
import pathlib

p = pathlib.Path(__file__).resolve().parents[2] / "play" / "clumsy-bird" / "game" / "index.html"
s = p.read_text(encoding="utf-8", errors="ignore")
if "arcade-fit" in s:
    print("skip")
else:
    block = ("<style>\n/* arcade-fit */\n"
             "#screen{position:fixed!important;inset:0!important;width:100vw!important;"
             "height:100vh!important;margin:0!important}\n"
             "#screen canvas{width:100vw!important;height:100vh!important;"
             "object-fit:contain!important;display:block!important;margin:0!important;"
             "max-width:none!important;max-height:none!important}\n"
             "</style>\n</head>")
    assert "</head>" in s
    p.write_text(s.replace("</head>", block, 1), encoding="utf-8")
    print("patched")
