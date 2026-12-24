#!/usr/bin/env python3
"""Bring the Arabic landing pages up to the shared script set.

The English pages are handled by tools/upgrade_pages.py. The Arabic landing
pages (/ar/play/<slug>/) carry the same shared scripts, so this pass:

  * stamps every shared /play/<name>.js link with ?v=JS_V;
  * adds /play/arcade-quests.js and /play/arcade-plus.js when missing
    (the player hub, quests + shop, embed modal and badge cards).

Idempotent. Run after the generators.

    python3 tools/upgrade_ar_pages.py
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from arcade_index_css import JS_V  # noqa: E402

PLAY = ROOT / "play"
AR = ROOT / "ar" / "play"
SHARED = ("api", "points", "ratings", "reviews", "player", "arcade-pwa",
          "arcade-events", "arcade-home", "bridge", "play-shell", "share-score",
          "hosted-auto", "arcade-quests", "arcade-plus", "arcade-game-hooks")
VER_RE = re.compile(r"(/play/(?:" + "|".join(re.escape(n) for n in SHARED) + r")\.js)(?:\?v=\d+)?(?=[\"'])")
NEED = ("arcade-quests", "arcade-plus")


def stamp(h: str) -> str:
    return VER_RE.sub(lambda m: m.group(1) + "?v=" + JS_V, h)


def has(h: str, name: str) -> bool:
    return re.search(r"/play/" + re.escape(name) + r"\.js", h) is not None


def main() -> None:
    rows = json.loads((PLAY / "games.json").read_text(encoding="utf-8"))
    changed = 0
    for g in rows:
        p = AR / g["slug"] / "index.html"
        if not p.exists():
            continue
        old = p.read_text(encoding="utf-8")
        new = stamp(old)
        tags = ""
        for n in NEED:
            if not has(new, n):
                tags += f'<script src="/play/{n}.js?v={JS_V}" defer></script>'
        if tags:
            if "</body>" in new:
                new = new.replace("</body>", tags + "</body>", 1)
            else:
                new = new + tags
        if new != old:
            p.write_text(new, encoding="utf-8")
            changed += 1
    print(f"upgrade_ar_pages: {len(rows)} games, changed {changed}, JS_V {JS_V}")


if __name__ == "__main__":
    main()
