#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Two small brand fixes that the search result depends on.

1. Every page that links /assets/icon-192.png also links the 48px and 96px
   PNGs, which is the size Google reads for the favicon in a result.
2. The homepage gets Organization + WebSite structured data (name, url, logo,
   sameAs). Without it Google has nothing tying the site to the studio name.

Run from the repo root: python3 .github/scripts/pp_brand.py
Idempotent.
"""
import os
import sys

ANCHOR = '<link rel="icon" type="image/png" sizes="192x192" href="/assets/icon-192.png">'
ICON_LINKS = ('<link rel="icon" type="image/png" sizes="48x48" href="/assets/icon-48.png">'
              '<link rel="icon" type="image/png" sizes="96x96" href="/assets/icon-96.png">')

SCHEMA = (
    '<script type="application/ld+json">{"@context":"https://schema.org","@graph":['
    '{"@type":"Organization","@id":"https://mdnexa.online/#org","name":"MD Nexa",'
    '"alternateName":"MDNexa","url":"https://mdnexa.online/",'
    '"logo":{"@type":"ImageObject","url":"https://mdnexa.online/assets/icon-512.png","width":512,"height":512},'
    '"image":"https://mdnexa.online/assets/og-image.jpg","email":"mdnexa9@gmail.com",'
    '"description":"Independent software studio: free apps and browser games, plus the source kits behind them.",'
    '"sameAs":["https://play.google.com/store/apps/developer?id=MD+Nexa","https://nexa1.gumroad.com",'
    '"https://mdnexa.itch.io","https://lowtimegames.com/games/neon-dodge/",'
    '"https://antgames.ai/community/neon-dodge/","https://slowden.com/games/neon-dodge/",'
    '"https://gamehub.ignlab.net/g/neon-dodge"]},'
    '{"@type":"WebSite","@id":"https://mdnexa.online/#site","url":"https://mdnexa.online/","name":"MD Nexa",'
    '"inLanguage":"en","publisher":{"@id":"https://mdnexa.online/#org"}}]}</script>')


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def main():
    changed = []
    for root, dirs, files in os.walk("."):
        dirs[:] = [d for d in dirs if d not in {".git", "node_modules"} and not d.startswith("_")]
        for name in files:
            if not name.endswith(".html"):
                continue
            path = os.path.join(root, name).replace(os.sep, "/")
            text = read(path)
            new = text
            if ANCHOR in new and "icon-96.png" not in new:
                new = new.replace(ANCHOR, ICON_LINKS + ANCHOR)
            if path.lstrip("./") == "index.html" and "mdnexa.online/#org" not in new:
                new = new.replace("</head>", SCHEMA + "</head>", 1)
            if new != text:
                write(path, new)
                changed.append(path)
    print("updated:", len(changed))
    for c in changed:
        print("  ", c)


if __name__ == "__main__":
    sys.exit(main())
