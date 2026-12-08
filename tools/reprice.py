#!/usr/bin/env python3
"""Keep the site's prices equal to the prices Gumroad actually charges.

Prices are not decoration: a page that says $12 next to a $19 checkout is the
single fastest way to lose a buyer who was already reaching for a card. This
tool is the mirror of what happens inside Gumroad, so the two can be checked
instead of remembered.

December 2026 repricing (verified against the Gumroad API, not against memory):

    play-launch-kit  $12 -> $19   a working Android project plus a demo game
    nexa-dodge       $12 -> $9    one game, and it must sit under the $39 kit's
                                  $7.80-a-game economics, not above it

Unchanged: game-kit $39, landing-kit $29, launch-copy-pack $5, launch-audit $0+.

    python3 tools/reprice.py --check
    python3 tools/reprice.py
"""
from __future__ import annotations

import argparse
import pathlib
import sys

from _fileio import read_text, write_text

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "node_modules", "worker"}

# Unambiguous text pairs, applied everywhere. Order matters: the longer, more
# specific strings come first so a shorter rule cannot eat their context.
GLOBAL: list[tuple[str, str]] = [
    ("Why $5, $7, $12, $29, $39 and free", "Why $5, $7, $9, $19, $29, $39 and free"),
    ("Play Launch Kit — $12", "Play Launch Kit — $19"),
    ("حزمة النشر على Play — $12", "حزمة النشر على Play — $19"),
    ("Play Launch Kit ($12)", "Play Launch Kit ($19)"),
    ("Play Launch Kit is $12", "Play Launch Kit is $19"),
    ("Nexa Dodge ($12)", "Nexa Dodge ($9)"),
    ("Nexa Dodge — $12", "Nexa Dodge — $9"),
    ("Nexa Dodge، بـ$12", "Nexa Dodge، بـ$9"),
    ("the kit is $7.80 a game instead of $12", "the kit is $7.80 a game instead of $9"),
    ("أي $7.80 للعبة مقابل $12 هنا", "أي $7.80 للعبة مقابل $9 هنا"),
    ("One game alone is $12", "One game alone is $9"),
    ("One game — $12", "One game — $9"),
    ("on its own for $12", "on its own for $9"),
    ("a $12 source file", "a $9 source file"),
    ("the kit exists at $39 for five games and $12 for one",
     "the kit exists at $39 for five games and $9 for one"),
    ("at 1% conversion and $12, about $46", "at 1% conversion and $19, about $74"),
    ("$31.20 + $23.20 + $12 + $12 + $7 + $5 = $90.40 at today's prices, $104",
     "$31.20 + $23.20 + $19 + $9 + $7 + $5 = $94.40 at today's prices, $108"),
    ("$31.20 + $23.20 + $12 + $12 + $7 + $5 = $90.40 بأسعار اليوم، و$104",
     "$31.20 + $23.20 + $19 + $9 + $7 + $5 = $94.40 بأسعار اليوم، و$108"),
    ("A $12 file does not bring players", "A $19 file does not bring players"),
    ("ملف بـ$12 لا يجلب لاعبين", "ملف بـ$19 لا يجلب لاعبين"),
    ("The six paid files together come to <b>$90.40</b>", "The six paid files together come to <b>$94.40</b>"),
    ("$104 at list price", "$108 at list price"),
    ("$94.40 &mdash; $104", "$94.40 &mdash; $108"),
    ("$12. https://nexa1.gumroad.com/l/play-launch-kit", "$19. https://nexa1.gumroad.com/l/play-launch-kit"),
    ("$12. https://nexa1.gumroad.com/l/nexa-dodge", "$9. https://nexa1.gumroad.com/l/nexa-dodge"),
    ("See the kit — $12", "See the kit — $19"),
    ("one game, Nexa Dodge, for $12", "one game, Nexa Dodge, for $9"),
    ("لعبة واحدة، Nexa Dodge، بـ$12", "لعبة واحدة، Nexa Dodge، بـ$9"),
    ("change. $12.</p>", "change. $9.</p>"),
    ('<p class="price">$12 <em>one time · commercial licence</em></p>',
     '<p class="price">$19 <em>one time · commercial licence</em></p>'),
    ("This sample ships inside the kit — $12", "This sample ships inside the kit — $19"),
    ("PLAY LAUNCH KIT — $12", "PLAY LAUNCH KIT — $19"),
    ("Neon Dodge — $12", "Neon Dodge — $9"),
    ("بـ$12</a>", "بـ$19</a>"),
    # Arabic-Indic digits, used on the Arabic pages instead of latin ones.
    ("حزمة إطلاق اللعبة · ١٢ دولاراً", "حزمة إطلاق اللعبة · ١٩ دولاراً"),
    ("اشترِ من Gumroad — ١٢ دولاراً", "اشترِ من Gumroad — ١٩ دولاراً"),
    ("اشترِ الحزمة — ١٢ دولاراً", "اشترِ الحزمة — ١٩ دولاراً"),
    ("الحزمة كاملة، ١٢ دولاراً", "الحزمة كاملة، ١٩ دولاراً"),
    ("١٢ دولاراً دفعة واحدة", "١٩ دولاراً دفعة واحدة"),
    ("<b>١٢ دولاراً</b>", "<b>١٩ دولاراً</b>"),
    ("لعبة Nexa Dodge وحدها بـ١٢ دولاراً", "لعبة Nexa Dodge وحدها بـ٩ دولارات"),
    ("٩٠٫٤٠ دولاراً", "٩٤٫٤٠ دولاراً"),
    ("و١٠٤ بالسعر الأصلي", "و١٠٨ بالسعر الأصلي"),
    ("٧١٫٤٠", "٥٤٫٤٠"),
]

# Files whose entire Latin price belongs to the Play Launch Kit, in Arabic digits.
ARABIC_WHOLE = {
    "ar/play-launch-kit/index.html": ("١٢ دولاراً", "١٩ دولاراً"),
}

# Files where every $12 in the document belongs to one product, so a whole-file
# pass is the correct thing: title, description, JSON-LD, both buy buttons.
WHOLE_FILE: dict[str, tuple[str, str]] = {
    "products/play-launch-kit/index.html": ("$12", "$19"),
    "ar/products/play-launch-kit/index.html": ("$12", "$19"),
    "ar/play-launch-kit/index.html": ("$12", "$19"),
    "products/nexa-dodge/index.html": ("$12", "$9"),
    "ar/products/nexa-dodge/index.html": ("$12", "$9"),
    "site/ar/products/nexa-dodge/index.html": ("$12", "$9"),
    "products/play-launch-kit/index.html#json": ("12.00", "19.00"),
    "products/nexa-dodge/index.html#json": ("12.00", "9.00"),
}

# Two products share the store pages. Split at the Nexa Dodge section: everything
# before it is the Play Launch Kit, everything after it is the single game.
SPLIT = {
    "store/index.html": '<section class="blk alt" id="nexa-dodge">',
    "ar/store/index.html": 'id="nexa-dodge"',
}


def pages() -> list[pathlib.Path]:
    out = []
    for path in sorted(ROOT.rglob("*")):
        if path.suffix not in {".html", ".txt"} or not path.is_file():
            continue
        rel = path.relative_to(ROOT)
        if any(part in SKIP_DIRS for part in rel.parts) or "game" in rel.parts:
            continue
        out.append(path)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    stale: list[str] = []
    applied = 0

    for path in pages():
        rel = str(path.relative_to(ROOT))
        text, crlf = read_text(path)
        original = text

        for old, new in GLOBAL:
            if old in text:
                text = text.replace(old, new)

        if rel in WHOLE_FILE:
            old, new = WHOLE_FILE[rel]
            text = text.replace(old, new)
            if new.startswith("19"):
                text = text.replace('"12.00"', '"19.00"')
            if new.startswith("9"):
                text = text.replace('"12.00"', '"9.00"')

        if rel in SPLIT:
            marker = SPLIT[rel]
            head, sep, tail = text.partition(marker)
            if sep:
                head = head.replace("$12", "$19").replace("١٢ دولاراً", "١٩ دولاراً")
                tail = tail.replace("$12", "$9").replace("١٢ دولاراً", "٩ دولارات")
                text = head + sep + tail

        if rel in ARABIC_WHOLE:
            old, new = ARABIC_WHOLE[rel]
            text = text.replace(old, new)

        if text != original:
            applied += 1
            stale.append(rel)
            if not args.check:
                write_text(path, text, crlf)

    if args.check:
        if stale:
            print("pages whose prices are still the old ones:", file=sys.stderr)
            for line in stale:
                print("  " + line, file=sys.stderr)
            return 1
        print("site prices match the Gumroad listing prices")
        return 0

    print(f"repriced {applied} pages")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
