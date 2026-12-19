#!/usr/bin/env python3
"""Add a bundle upsell line inside the source panel on the play pages.

Idempotent: pages that already carry data-src-bundle are skipped.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

ARCADE = "https://nexa1.gumroad.com/l/arcade-bundle?utm_source=mdnexa&utm_medium=play&utm_campaign=arcade-bundle&utm_content={slug}-play&wanted=true&code=LAUNCH20"
ECHO_B = "https://nexa1.gumroad.com/l/echo-universe-bundle?utm_source=mdnexa&utm_medium=play&utm_campaign=echo-universe-bundle&utm_content={slug}-play&wanted=true&code=LAUNCH20"

GAMES = {
    "level-liar": "arcade",
    "tiny-planet": "arcade",
    "echo-survivors": "arcade",
    "echo-cosmos": "arcade",
    "echo": "echo",
}

EN_ARCADE = ('<p data-src-bundle style="margin:0 0 12px">Want all four? '
             '<a href="%s" style="color:#38e8ff;font-weight:700;text-decoration:underline;text-underline-offset:3px">'
             'MD Nexa Arcade Bundle — $19</a> for Level Liar, Tiny Planet, ECHO: Survivors and ECHO: Cosmos '
             '(singles $30).</p>')
AR_ARCADE = ('<p data-src-bundle style="margin:0 0 12px">تريد الأربع معاً؟ '
             '<a href="%s" style="color:#38e8ff;font-weight:700;text-decoration:underline;text-underline-offset:3px">'
             'حزمة MD Nexa Arcade — ١٩ دولاراً</a> وتشمل Level Liar وTiny Planet وECHO: Survivors وECHO: Cosmos '
             '(منفردة ٣٠ دولاراً).</p>')
EN_ECHO = ('<p data-src-bundle style="margin:0 0 12px">Want the whole ECHO set? '
           '<a href="%s" style="color:#38e8ff;font-weight:700;text-decoration:underline;text-underline-offset:3px">'
           'ECHO Universe Bundle — $24</a> for ECHO, ECHO: Survivors and ECHO: Cosmos (singles $35).</p>')
AR_ECHO = ('<p data-src-bundle style="margin:0 0 12px">تريد مجموعة ECHO كاملة؟ '
           '<a href="%s" style="color:#38e8ff;font-weight:700;text-decoration:underline;text-underline-offset:3px">'
           'حزمة ECHO Universe — ٢٤ دولاراً</a> وتشمل ECHO وECHO: Survivors وECHO: Cosmos (منفردة ٣٥ دولاراً).</p>')


def patch(path, lang, slug, kind):
    html = path.read_text(encoding="utf-8")
    if "data-src-bundle" in html:
        return "skip"
    if 'id="source"' not in html:
        return "SKIP: no source panel"
    if kind == "echo":
        url = ECHO_B.format(slug=slug)
        block = AR_ECHO if lang == "ar" else EN_ECHO
    else:
        url = ARCADE.format(slug=slug)
        block = AR_ARCADE if lang == "ar" else EN_ARCADE
    i = html.index('id="source"')
    j = html.find('<div class="cta">', i)
    if j == -1:
        return "SKIP: no cta in source panel"
    html = html[:j] + (block % url) + html[j:]
    path.write_text(html, encoding="utf-8")
    return "patched"


def main():
    for slug, kind in GAMES.items():
        for lang, base in (("en", ROOT / "play"), ("ar", ROOT / "ar" / "play")):
            p = base / slug / "index.html"
            print(slug, lang, patch(p, lang, slug, kind) if p.exists() else "missing")


if __name__ == "__main__":
    sys.exit(main())
