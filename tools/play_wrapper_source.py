#!/usr/bin/env python3
"""Add a 'Source $7' pill to the top bar of the /play/<slug>/play/ wrappers.

These are the pages most players open (shared links and the Play now button).
Idempotent: wrappers that already carry data-src-pill are skipped.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

GAMES = {
    "level-liar": "7",
    "tiny-planet": "7",
    "echo-survivors": "7",
    "echo-cosmos": "9",
    "echo": "19",
    "rubber-grab": "7",
    "ink-road": "7",
    "merge-lab": "0.99",
    "flip-rush": "7",
    "echo-blocks": "9",
    "one-shot": "7",
    "loop": "7",
}

CSS = ('<style id="src-pill-css">'
       '.srcpill{display:inline-flex;align-items:center;height:38px;padding:0 13px;border-radius:11px;'
       'border:1px solid var(--a);color:var(--a);background:rgba(6,5,17,.6);font-weight:800;font-size:12.5px;'
       'white-space:nowrap;text-decoration:none;letter-spacing:.01em}'
       '.srcpill:hover{background:var(--a);color:#050311}'
       '@media(max-width:420px){.srcpill{padding:0 9px;font-size:11.5px}}'
       '</style>')


def gumroad(slug):
    return ("https://nexa1.gumroad.com/l/%s?utm_source=mdnexa&utm_medium=play&utm_campaign=%s"
            "&utm_content=%s-wrapper&wanted=true&code=LAUNCH20" % (slug, slug, slug))


def patch(path, slug, price):
    html = path.read_text(encoding="utf-8")
    if "data-src-pill" in html:
        return "skip"
    if "</head>" not in html or '<div class="pactions">' not in html:
        return "SKIP: anchor missing"
    html = html.replace("</head>", CSS + "</head>", 1)
    pill = ('<a class="srcpill" data-src-pill href="%s" title="Get the source code of this game">Source $%s</a>\n    '
            % (gumroad(slug), price))
    html = html.replace('<div class="pactions">', '<div class="pactions">\n    ' + pill, 1)
    path.write_text(html, encoding="utf-8")
    return "patched"


def main():
    for slug, price in GAMES.items():
        p = ROOT / "play" / slug / "play" / "index.html"
        print(slug, patch(p, slug, price) if p.exists() else "missing")


if __name__ == "__main__":
    sys.exit(main())
