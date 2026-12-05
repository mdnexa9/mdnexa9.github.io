#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Put the free work on the homepage.

The homepage linked /products/, /play/, /store/ and /where/, but not the free
browser tool, the free checklist or any of the writing — the three things most
likely to earn a first visit from a search. This adds one block built from the
classes the page already uses.

Run from the repo root: python3 .github/scripts/pp_home_free.py
Idempotent (the block carries a marker).
"""
import sys

MARK = 'id="free-stuff"'

BLOCK = """<section class="bento-blk" id="free-stuff"><div class="wrap"><div class="bento">
<div class="pane">
<p class="eyebrow"><i></i>Free</p>
<h2 class="sec">Free, and useful before you buy anything</h2>
<p class="sec">Two of these exist because we needed them: one makes the Play icon sizes, the other is the list that stops a launch embarrassing you. The third is what we learned doing it.</p>
<div class="pgrid">
<a class="pitem" href="/tools/app-assets/">
<div class="thumb wide"><img src="/assets/covers/app-asset-forge.svg" alt="App Asset Forge — one image, every Google Play size" loading="lazy"></div>
<div class="body"><p class="meta">Browser tool · no upload</p><h3>App Asset Forge</h3><p>One square image in, every Google Play size out: the store icon, the five launcher mipmaps, the 1024×500 feature graphic and the web icons, in one ZIP.</p><p class="price">Free <em>nothing leaves the tab</em></p></div>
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
</div></div></div></section>
"""


def main():
    path = "index.html"
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if MARK in text:
        print("already there")
        return 0
    cut = text.rfind("<footer")
    if cut == -1:
        print("no footer found — leaving the page alone")
        return 1
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text[:cut] + BLOCK + text[cut:])
    print("homepage block added")
    return 0


if __name__ == "__main__":
    sys.exit(main())
