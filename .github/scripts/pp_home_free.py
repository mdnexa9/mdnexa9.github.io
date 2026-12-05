#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Put the free work on the homepage — and say where else we sell.

The homepage linked /products/, /play/, /store/ and /where/, but not the free
browser tool, the free checklist or any of the writing — the three things most
likely to earn a first visit from a search. The Play Upload Kit is now a real
ZIP on our own domain, so it is the fourth card: a card that hands you a file is
worth more than one that hands you a page.

Under the grid sits one quiet line naming the marketplaces. Not badges: a written
line is trusted more and cannot look like a forgotten campaign.

Run from the repo root: python3 .github/scripts/pp_home_free.py
Idempotent: it replaces its own block.
"""
import sys

MARK = 'id="free-stuff"'

STYLE = """<style id="free-stuff-css">
#free-stuff .pitem{display:flex;flex-direction:column;text-decoration:none;color:inherit;border-radius:16px;overflow:hidden;background:var(--panel2)}
#free-stuff .pitem:hover,#free-stuff .pitem:focus-visible{text-decoration:none;border-color:#2d3a63}
#free-stuff .thumb.wide{aspect-ratio:16/10;overflow:hidden;background:#0a0e1a}
#free-stuff .thumb img{width:100%;height:100%;object-fit:cover;display:block}
#free-stuff .body{padding:15px 16px 17px;display:flex;flex-direction:column;gap:7px}
#free-stuff h3{margin:0;font-size:16.5px;color:var(--text)}
#free-stuff .meta{margin:0;font-size:11.5px;letter-spacing:.12em;text-transform:uppercase}
#free-stuff .body p{margin:0;font-size:13.6px;line-height:1.55;color:var(--muted)}
#free-stuff .price{font-size:13.5px;color:var(--text)}
#free-stuff .price em{font-size:12px;color:var(--muted);font-style:normal}
#free-stuff .also{margin:26px 0 0;padding-top:18px;border-top:1px solid var(--line,#1d2537);display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 16px;font-size:13.5px;color:var(--muted)}
#free-stuff .also b{font-weight:600;letter-spacing:.1em;text-transform:uppercase;font-size:11px;color:var(--muted)}
#free-stuff .also a{color:var(--text);text-decoration:none;border-bottom:1px solid #2d3a63}
#free-stuff .also a:hover{border-bottom-color:#5ee7ff;color:#5ee7ff}
</style>
"""

BLOCK = STYLE + """<section class="bento-blk" id="free-stuff"><div class="wrap"><div class="bento">
<div class="pane">
<p class="eyebrow"><i></i>Free</p>
<h2 class="sec">Free, and useful before you buy anything</h2>
<p class="sec">Three of these exist because we needed them: the tool that makes the Play icon sizes, the templates for every size Play asks for, and the list that stops a launch embarrassing you. The fourth is what we learned doing it.</p>
<div class="pgrid">
<a class="pitem" href="/tools/app-assets/">
<div class="thumb wide"><img src="/assets/covers/app-asset-forge.svg" alt="App Asset Forge — one image, every Google Play size" loading="lazy"></div>
<div class="body"><p class="meta">Browser tool · no upload</p><h3>App Asset Forge</h3><p>One square image in, every Google Play size out: the store icon, the five launcher mipmaps, the 1024×500 feature graphic and the web icons, in one ZIP.</p><p class="price">Free <em>nothing leaves the tab</em></p></div>
</a>
<a class="pitem" href="/downloads/play-upload-kit.zip" download>
<div class="thumb wide"><img src="/assets/covers/app-asset-forge.svg" alt="Play Upload Kit — empty templates at the exact pixel sizes" loading="lazy"></div>
<div class="body"><p class="meta">ZIP · 13 templates</p><h3>Play Upload Kit</h3><p>The same sizes as empty files you can drop art into: 512 store icon, 1024×500 graphic, five mipmaps, the 108dp adaptive icon with its safe zone, and the web icons.</p><p class="price">Free <em>direct download, no email</em></p></div>
</a>
<a class="pitem" href="/products/launch-audit/">
<div class="thumb wide"><img src="https://public-files.gumroad.com/d57eh889ciiym5xj1zlmg9xkqo4v" alt="The Launch Audit — 48 pre-launch checks" loading="lazy"></div>
<div class="body"><p class="meta">Checklist · PDF</p><h3>The Launch Audit</h3><p>Forty-eight checks to run before you press publish, each with the prompt that fixes the one it catches.</p><p class="price">Free <em>no email needed</em></p></div>
</a>
<a class="pitem" href="/articles/">
<div class="thumb wide"><img src="/assets/covers/portals-guide.svg" alt="MD Nexa field notes" loading="lazy"></div>
<div class="body"><p class="meta">Writing</p><h3>Field notes</h3><p>What we learned shipping: the exact Play icon sizes, what browser-game portals actually ask for, and what three weeks of twenty-three views taught us.</p><p class="price">Free <em>no signup</em></p></div>
</a>
</div>
<p class="also"><b>Also on</b>
<a href="https://nexa1.gumroad.com" rel="noopener">Gumroad</a>
<a href="https://mdnexa.itch.io" rel="noopener">itch.io</a>
<a href="https://play.google.com/store/apps/developer?id=MD+Nexa" rel="noopener">Google Play</a>
<a href="/where/">eight game portals</a>
</p>
</div></div></div></section>
"""


def main():
    path = "index.html"
    with open(path, encoding="utf-8") as fh:
        text = fh.read()

    if MARK in text:
        start = text.find('<style id="free-stuff-css">')
        if start == -1:
            start = text.find('<section class="bento-blk" id="free-stuff">')
        end = text.find("</section>", start)
        if start == -1 or end == -1:
            print("marker found but the block could not be replaced")
            return 1
        new = text[:start] + BLOCK.rstrip("\n") + text[end + len("</section>"):]
    else:
        cut = text.rfind("<footer")
        if cut == -1:
            print("no footer found — leaving the page alone")
            return 1
        new = text[:cut] + BLOCK.rstrip("\n") + "\n\n" + text[cut:]

    if new == text:
        print("already correct")
        return 0
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(new)
    print("homepage block written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
