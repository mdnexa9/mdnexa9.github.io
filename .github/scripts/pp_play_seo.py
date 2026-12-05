#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Share image and search copy for the two play pages.

Both pages still pointed og:image at play/covers/<game>.jpg, which is a 480x480
placeholder, so a shared link showed the wrong picture. They also never say what
"unblocked" means for a game that runs in a tab, which is how the portals that
list them pull search traffic.

Run from the repo root: python3 .github/scripts/pp_play_seo.py
Idempotent.
"""
import os
import sys

SHARE = "https://mdnexa.online/assets/og-image.jpg"

UNBLOCKED = """  <div class="card">
    <h2>Neon Dodge unblocked — what that word means here</h2>
    <p class="rate">There is nothing to install, no account and no plugin: the game is one HTML file drawing on a
    canvas, so if the page loads, the game runs. Whether a school or work network lets <b>mdnexa.online</b> through is
    decided by that network's own filter — we cannot get around it and we do not try. If the page is blocked where you
    are, the same build is framed on
    <a href="https://slowden.com/games/neon-dodge/" target="_blank" rel="noopener">SlowDen</a> and listed on
    <a href="https://lowtimegames.com/games/neon-dodge/" target="_blank" rel="noopener">Low Time Games</a> and
    <a href="https://antgames.ai/community/neon-dodge/" target="_blank" rel="noopener">Ant Games</a>; the full list is
    on <a href="/where/">our where page</a>.</p>
  </div>

"""

AKA = ('<span style="display:block;font-size:13px;font-weight:500;color:#98a3bf;'
       'letter-spacing:.01em;margin-top:8px">also published as Nexa Dodge</span>')


def write(path, text):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            if fh.read() == text:
                return False
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return True


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def dodge(text):
    # 1. share image: the .jpg is a 480x480 placeholder, so use the site card
    text = text.replace("https://mdnexa.online/play/covers/dodge.jpg", SHARE)
    # 2. the name we sell under, next to the name people search for
    text = text.replace("<title>Neon Dodge — free dodge-the-blocks browser game | MD Nexa</title>",
                        "<title>Neon Dodge (Nexa Dodge) — free dodge-the-blocks browser game | MD Nexa</title>")
    if "also published as Nexa Dodge" not in text:
        text = text.replace("<h1>Neon Dodge</h1>", "<h1>Neon Dodge" + AKA + "</h1>")
        text = text.replace("and it keeps working offline.\">",
                            "and it keeps working offline. Also published as Nexa Dodge.\">")
    # 3. the honest answer to the query the portals rank for
    if "Neon Dodge unblocked — what that word means here" not in text and '<div class="faq">' in text:
        text = text.replace('  <div class="faq">', UNBLOCKED + '  <div class="faq">', 1)
    return text


def puzzle(text):
    return text.replace("https://mdnexa.online/play/covers/2048.jpg", SHARE)


def main():
    changed = []
    for path, fn in [("play/dodge/index.html", dodge), ("play/2048/index.html", puzzle)]:
        text = read(path)
        new = fn(text)
        if write(path, new):
            changed.append(path)
    print("updated:", len(changed), "files")
    for c in changed:
        print("  ", c)


if __name__ == "__main__":
    sys.exit(main())
