#!/usr/bin/env python3
"""Send the buy buttons straight to the Gumroad checkout.

On a phone the Gumroad product page opens with the shop header and the
"subscribe" box, and the buy button sits below the fold. The site already
sold the product, so the button now opens the checkout itself with
`wanted=true`. Other parameters (code, utm) are kept, and the script is
idempotent.

It skips play/ on purpose: the arcade pages are not edited from here.
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
TARGETS = [
    "index.html",
    "store/index.html",
    "products/nexa-dodge/index.html",
    "products/play-launch-kit/index.html",
    "products/play-rejections/index.html",
    "products/closed-test-kit/index.html",
    "ar/store/index.html",
    "ar/products/nexa-dodge/index.html",
    "ar/play-launch-kit/index.html",
    "ar/products/play-rejections/index.html",
]
LINK = re.compile(r'href="(https://nexa1\.gumroad\.com/l/[^"]+)"')


def fix(url: str) -> str:
    base, _, query = url.partition("?")
    if "wanted=" in query:
        return url
    query = "wanted=true" + ("&" + query if query else "")
    return base + "?" + query


def main() -> int:
    changed = 0
    for name in TARGETS:
        path = ROOT / name
        if not path.exists():
            print("missing:", name)
            continue
        text = path.read_text(encoding="utf-8")
        new = LINK.sub(lambda m: 'href="' + fix(m.group(1)) + '"', text)
        if new != text:
            path.write_text(new, encoding="utf-8")
            changed += 1
            print("updated", name)
    print(f"{changed} files changed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
