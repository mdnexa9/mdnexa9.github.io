#!/usr/bin/env python3
"""Bring the English game pages up to the shared script set.

Run after the page generators (arcade_games/build.py, build_hosted.py) and the
two index builders. The pass is idempotent, so running it twice changes
nothing:

  * every shared /play/<name>.js link gets ?v=JS_V (cache refresh);
  * each landing page gets data-base (the MD Nexa score from games.json) on
    its rate box, a "Player reviews & comments" panel and any shared script
    it was missing (dodge and 2048 used to miss api/points/pwa/events);
  * each play page gets /play/play-shell.js (load watchdog) when the game runs
    in an iframe, plus any shared script it was missing.

    python3 tools/upgrade_pages.py
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from arcade_index_css import JS_V  # noqa: E402

PLAY = ROOT / "play"
SHARED = ("api", "points", "ratings", "reviews", "player", "arcade-pwa",
          "arcade-events", "arcade-home", "bridge", "play-shell", "share-score",
          "hosted-auto", "arcade-quests", "arcade-plus", "arcade-game-hooks")
VER_RE = re.compile(r"(/play/(?:" + "|".join(re.escape(n) for n in SHARED) + r")\.js)(?:\?v=\d+)?(?=[\"'])")


def version(h: str) -> str:
    return VER_RE.sub(lambda m: m.group(1) + "?v=" + JS_V, h)


def has(h: str, name: str) -> bool:
    return re.search(r"/play/" + re.escape(name) + r"\.js", h) is not None


def add_head(h: str, name: str) -> str:
    tag = f'<script src="/play/{name}.js?v={JS_V}"></script>\n'
    return h.replace("</head>", tag + "</head>", 1)


def add_end(h: str, names) -> str:
    tags = "".join(f'<script src="/play/{n}.js?v={JS_V}" defer></script>\n' for n in names)
    return h.replace("</body>", tags + "</body>", 1)


def landing(h: str, slug: str, score: float) -> str:
    h = version(h)
    # MD Nexa score next to the player stars
    pat = re.compile(r'(<div[^>]*class="rate"[^>]*data-rate="' + re.escape(slug) + r'"[^>]*?)(\s*>)')
    m = pat.search(h)
    if m and "data-base" not in m.group(0):
        h = h[:m.start()] + m.group(1) + f' data-base="{score:.1f}"' + m.group(2) + h[m.end():]
    if not has(h, "api"):
        h = add_head(h, "api")
    missing = [n for n in ("points", "ratings", "player", "reviews", "arcade-pwa", "arcade-events",
                           "share-score", "arcade-quests", "arcade-plus") if not has(h, n)]
    if missing:
        h = add_end(h, missing)
    if "data-reviews" not in h and "</main>" in h:
        block = (f'<section class="panel" id="reviews"><h2>Player reviews &amp; comments</h2>'
                 f'<div data-reviews="{slug}"></div></section>\n')
        h = h.replace("</main>", block + "</main>", 1)
    return h


def play(h: str, hosted: bool = False, slug: str = "") -> str:
    h = version(h)
    if not has(h, "api"):
        h = add_head(h, "api")
    if slug:
        h = h.replace('<link rel="manifest" href="/site.webmanifest">',
                      f'<link rel="manifest" href="/play/{slug}/manifest.webmanifest">')
    missing = [n for n in ("points", "ratings", "arcade-pwa", "arcade-events", "share-score",
                           "arcade-quests", "arcade-plus", "arcade-game-hooks") if not has(h, n)]
    if "<iframe" in h and not has(h, "play-shell"):
        missing.append("play-shell")
    if "<iframe" in h and hosted and not has(h, "hosted-auto"):
        missing.append("hosted-auto")
    if missing:
        h = add_end(h, missing)
    return h


def main() -> None:
    rows = json.loads((PLAY / "games.json").read_text(encoding="utf-8"))
    changed_l = changed_p = 0
    for g in rows:
        slug, score = g["slug"], float(g.get("score") or 0)
        lp = PLAY / slug / "index.html"
        if lp.exists():
            old = lp.read_text(encoding="utf-8")
            new = landing(old, slug, score)
            if new != old:
                lp.write_text(new, encoding="utf-8")
                changed_l += 1
        pp = PLAY / slug / "play" / "index.html"
        if pp.exists():
            old = pp.read_text(encoding="utf-8")
            new = play(old, not g.get("own", True), slug)
            if new != old:
                pp.write_text(new, encoding="utf-8")
                changed_p += 1
    print(f"upgrade_pages: {len(rows)} games, landing changed {changed_l}, play changed {changed_p}, JS_V {JS_V}")


if __name__ == "__main__":
    main()
