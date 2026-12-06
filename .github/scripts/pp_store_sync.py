#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Keep the catalogue and the /where/ page in step with the stores.

Checked on 6 December 2026 against nexa1.gumroad.com and mdnexa.itch.io:

  Gumroad sells six products — Game Kit $39, Landing Kit $29, Play Launch Kit
  $12, Nexa Dodge $12, Launch Copy Pack $5 and the free Launch Audit — and the
  itch.io Game Kit is now $31.20, the same price the site quotes with LAUNCH20.
  The catalogue still said "three source products", the /where/ page still said
  "two browser games" and listed four storefront items, and the itch.io card
  pointed at the Gumroad audit page and promised downloads itch does not serve.

Every replacement is an exact string, applied once, and reported. Run from the
repo root after pp_build.py:  python3 .github/scripts/pp_store_sync.py
Idempotent: a second run changes nothing and prints "already".
"""
import io
import os
import sys

EDITS = [
    # ---- /where/ ----
    ("where/index.html",
     "the same four free apps, the same two browser games and the same files",
     "the same four free apps, the browser arcade and the same files"),
    ("where/index.html",
     "<span>Checked 5 Dec 2026</span>",
     "<span>Checked 6 Dec 2026</span>"),
    ("where/index.html",
     "Everything in one place: the four free apps, two browser games, the source kits",
     "Everything in one place: the four free apps, the 173-game arcade, the source kits"),
    ("where/index.html",
     "The paid files: Game Kit ($39), Landing Kit ($29), Launch Copy Pack ($5) and the "
     "free Launch Audit. Card or PayPal, instant download, 30-day refund.",
     "The paid files: Game Kit ($39, $31.20 with LAUNCH20), Landing Kit ($29, $23.20), "
     "Play Launch Kit ($12), Nexa Dodge ($12) and the Launch Copy Pack ($5) — plus the "
     "free Launch Audit. Card or PayPal, instant download, 30-day refund."),
    ("where/index.html",
     "The Launch Audit as a free download, and the Game Kit for anyone who keeps a "
     "library on itch.io.",
     "The Launch Audit with all 48 checks, playable in the browser, and the Game Kit at "
     "$31.20 — the same price as the site with LAUNCH20."),

    # ---- the catalogue, English ----
    ("products/index.html",
     "173 browser games in the arcade, 22 of them ours, three source products and a "
     "free audit on Gumroad",
     "173 browser games in the arcade, 22 of them ours, four source products, a copy "
     "pack and a free audit on Gumroad"),
    ("products/index.html",
     "Four free Android apps, two browser games, three source products and a free "
     "audit, in one place.",
     "Four free Android apps, 173 browser games, four source products and a free "
     "audit, in one place."),
    ("products/index.html",
     "The four apps and the two browser games ask for no account",
     "The four apps and the 173 browser games ask for no account"),
    ("products/index.html",
     'data-name="launch audit itch io free pre launch checklist" '
     'href="/products/launch-audit/#itch-io"',
     'data-name="launch audit itch io free pre launch checklist" '
     'href="https://mdnexa.itch.io/the-launch-audit-a-free-pre-launch-checklist"'),
    ("products/index.html",
     "The same 48 checks, served from itch.io — for anyone who prefers to keep their "
     "downloads there. Free, one file, no account needed to read it.",
     "The same 48 checks, playable in the browser on itch.io — for anyone who already "
     "keeps a library there. Free, one file, no account needed."),

    # ---- the catalogue, Arabic ----
    ("ar/products/index.html",
     "أربعة تطبيقات وألعاب مجانية على Google Play، ولعبتان تلعبانها في المتصفح بلا "
     "تنزيل، وثلاثة منتجات كود مصدر وتدقيق مجاني على Gumroad",
     "أربعة تطبيقات وألعاب مجانية على Google Play، و١٧٣ لعبة في المتصفح، وأربعة "
     "منتجات كود مصدر وحزمة كتابة وتدقيق مجاني على Gumroad"),
    ("ar/products/index.html",
     "أربعة تطبيقات مجانية، ولعبتان في المتصفح، وثلاثة منتجات كود، وتدقيق مجاني — "
     "في صفحة واحدة.",
     "أربعة تطبيقات مجانية، و١٧٣ لعبة في المتصفح، وأربعة منتجات كود، وتدقيق مجاني — "
     "في صفحة واحدة."),

    # ---- the Arabic store links to the Arabic page for the $12 kit ----
    ("ar/store/index.html",
     '<a class="btn" href="https://nexa1.gumroad.com/l/play-launch-kit">اشترِ من Gumroad</a>',
     '<a class="btn" href="https://nexa1.gumroad.com/l/play-launch-kit">اشترِ من Gumroad</a>'
     '<a class="btn ghost" href="/ar/play-launch-kit/">تفاصيل الحزمة بالعربية</a>'),

    # ---- older pages that were written with a hyphen instead of the site dash ----
    ("where/index.html",
     "($5) - plus the free Launch Audit",
     "($5) — plus the free Launch Audit"),
    ("where/index.html",
     "$31.20 - the same price as the site with LAUNCH20.",
     "$31.20 — the same price as the site with LAUNCH20."),
]


def main():
    fixed = already = missing = 0
    for path, old, new in EDITS:
        if not os.path.exists(path):
            print("skip (no file): " + path)
            missing += 1
            continue
        s = io.open(path, encoding="utf-8").read()
        if new in s:
            print("already: " + path)
            already += 1
            continue
        if old not in s:
            print("MISS: " + path + " :: " + old[:70].replace("\n", " "))
            missing += 1
            continue
        io.open(path, "w", encoding="utf-8").write(s.replace(old, new, 1))
        print("fixed: " + path + " :: " + old[:50].replace("\n", " "))
        fixed += 1
    print("%d fixed, %d already, %d missing" % (fixed, already, missing))
    return 0


if __name__ == "__main__":
    sys.exit(main())
