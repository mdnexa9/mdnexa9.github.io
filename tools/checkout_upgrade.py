#!/usr/bin/env python3
"""Upgrade every Gumroad buy link on the static site so one click reaches checkout.

Why: the 16 Nov - 17 Dec 2026 Gumroad funnel showed 122 product views and
44 checkout opens with 0 sales.  Several pages sent the buyer to the Gumroad
product page (one more click) instead of checkout, free products ignored
?wanted=true, and discount codes (LAUNCH20 / ECHO20 / FIRST10) were only
written in the page text, never in the link: Gumroad's checkout has no code
field, so the buyer could not enter them.

What it does, for every nexa1.gumroad.com/l/<slug> URL (attributes and JS):
  * paid products: adds wanted=true (straight to checkout) and, when the link
    has no code yet, adds code=LAUNCH20 (20% off, no end date).  ECHO20 and
    FIRST10 links already in the HTML/JS keep their code; their own scripts
    still switch ECHO and Play Rejection List to the better code while live.
  * free products (launch-audit, play-rejections-sample): rewrites to
    gumroad.com/checkout?product=<permalink>&quantity=1&price=0 because
    ?wanted=true does not open checkout for $0 products.
  * play-graphics is pay-what-you-want: the product page is where the buyer
    picks the price, so the link is left alone.
  * storefront and affiliate links are left alone.

Run: python3 tools/checkout_upgrade.py [--check]
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "node_modules", ".product-source", "site", "build", "shots", ".toolchain"}

PAID = {
    "echo", "game-kit", "landing-kit", "launch-copy-pack", "nexa-dodge",
    "play-launch-kit", "play-rejections", "press-kit", "trailer-kit",
    "level-liar", "tiny-planet", "echo-survivors", "echo-cosmos",
    "echo-universe-bundle", "arcade-bundle",
}
FREE = {
    "launch-audit": "futpcc",
    "play-rejections-sample": "ifniny",
}
PWYW = {"play-graphics"}

URL_RE = re.compile(r"https://nexa1\.gumroad\.com/l/([a-z0-9-]+)((?:/[A-Za-z0-9_-]+)?)(\?[^\"'<>\s\\]*)?")


def in_script(text: str, pos: int) -> str:
    """Return 'html', 'js' or 'jsonld' for the position."""
    before = text[:pos]
    start = before.rfind("<script")
    if start > before.rfind("</script>"):
        tag = before[start:before.find(">", start) + 1]
        return "jsonld" if "ld+json" in tag else "js"
    return "html"


def parse_query(q: str):
    if not q:
        return [], "&"
    sep = "&amp;" if "&amp;" in q else "&"
    raw = q[1:].replace("&amp;", "&")
    parts = []
    for piece in raw.split("&"):
        if not piece:
            continue
        if "=" in piece:
            k, v = piece.split("=", 1)
            parts.append((k, v))
        else:
            parts.append((piece, None))
    return parts, sep


def build(sep: str, parts) -> str:
    out = []
    for k, v in parts:
        out.append(k if v is None else f"{k}={v}")
    return sep.join(out)


def upgrade(text: str):
    changes = []

    def repl(m: re.Match) -> str:
        slug, path_code, query = m.group(1), m.group(2) or "", m.group(3) or ""
        ctx = in_script(text, m.start())
        if ctx == "jsonld":
            return m.group(0)
        sep = "&" if ctx == "js" else "&amp;"
        parts, _ = parse_query(query)

        if slug in FREE:
            utm = [(k, v) for k, v in parts if k.startswith("utm_")]
            perm = FREE[slug]
            new_parts = [("product", perm), ("quantity", "1"), ("price", "0")] + utm
            new_url = "https://gumroad.com/checkout?" + build(sep, new_parts)
            changes.append(("free", slug, m.group(0), new_url))
            return new_url

        if slug in PWYW or slug not in PAID:
            return m.group(0)

        has_code = bool(path_code) or any(k == "code" for k, _ in parts)
        has_wanted = any(k == "wanted" for k, _ in parts)
        if not has_wanted:
            parts.append(("wanted", "true"))
        if not has_code:
            parts.append(("code", "LAUNCH20"))
        if not has_wanted or not has_code:
            new_url = f"https://nexa1.gumroad.com/l/{slug}{path_code}?{build(sep, parts)}"
            changes.append(("paid", slug, m.group(0), new_url))
            return new_url
        return m.group(0)

    new_text = URL_RE.sub(repl, text)
    return new_text, changes


def main():
    check = "--check" in sys.argv
    files = []
    for p in sorted(ROOT.rglob("*.html")):
        rel = p.relative_to(ROOT)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        try:
            t = p.read_text(encoding="utf-8")
        except Exception:
            continue
        if "nexa1.gumroad.com" not in t:
            continue
        new_t, changes = upgrade(t)
        if changes:
            files.append((rel, len(changes), changes[0][3][:110]))
            if not check:
                p.write_text(new_t, encoding="utf-8")
    total = sum(n for _, n, _ in files)
    print(f"{'would change' if check else 'changed'} {total} links in {len(files)} files")
    for rel, n, sample in files[:80]:
        print(f"  {rel}: {n}  e.g. {sample}")


if __name__ == "__main__":
    main()
