#!/usr/bin/env python3
"""Stop the hosted games from sending players away from mdnexa.online.

Two passes over every hosted game entry page:

  * rewrite an <a href="http..."> that points off-site to "#";
  * inject /play/_seal.js, which removes icon-only links and hides the
    upstream shop / social promo boxes that games draw from JavaScript.

Only pages are touched (index.html in play/<slug>/game/). Asset links, fonts
and scripts from a CDN keep working. Idempotent: run it as often as you like.

    python3 tools/seal_outbound.py
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAY = ROOT / "play"
TAG = '<script src="/play/_seal.js" defer></script>'
EXTERNAL = re.compile(r"https?://|^//", re.I)


def seal_page(path):
    text = path.read_text(encoding="utf-8", errors="surrogateescape")
    original = text

    def fix(match):
        tag = match.group(0)
        href = re.search(r'(?<![-\w])href\s*=\s*(["\'])(.*?)\1', tag, re.I | re.S)
        if not href or not EXTERNAL.search(href.group(2)) or "mdnexa.online" in href.group(2):
            return tag
        tag = re.sub(r'(?<![-\w])href\s*=\s*(["\'])(.*?)\1', 'href="#"', tag, count=1, flags=re.I | re.S)
        tag = re.sub(r'\s+target\s*=\s*(["\']).*?\1', '', tag, flags=re.I | re.S)
        return tag

    text = re.sub(r"<a\b[^>]*>", fix, text, flags=re.I | re.S)

    if "_seal.js" not in text:
        if re.search(r"</body\s*>", text, re.I):
            text = re.sub(r"</body\s*>", TAG + "</body>", text, count=1, flags=re.I)
        elif re.search(r"</html\s*>", text, re.I):
            text = re.sub(r"</html\s*>", TAG + "</html>", text, count=1, flags=re.I)
        else:
            text = text + TAG

    if text != original:
        path.write_text(text, encoding="utf-8", errors="surrogateescape")
        return True
    return False


def main():
    pages = []
    for game_dir in sorted(PLAY.glob("*/game")):
        entry = game_dir / "index.html"
        if entry.exists():
            pages.append(entry)
        else:
            pages.extend(sorted(game_dir.glob("*.html"))[:3])
    changed = [p.relative_to(ROOT) for p in pages if seal_page(p)]
    print(f"{len(pages)} game entry pages, {len(changed)} changed")
    for p in changed:
        print("  sealed", p)


if __name__ == "__main__":
    main()
