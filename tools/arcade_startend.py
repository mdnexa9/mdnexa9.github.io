#!/usr/bin/env python3
"""Add the start/end card script to the play stage pages of MD Nexa own games.

The cards live in play/arcade-startend.js and work inside the play wrapper
only: nothing inside play/<slug>/game/ is ever touched. The tool is
idempotent, so it can be run again after any rebuild.

  python3 tools/arcade_startend.py          patch the stage pages in place
  python3 tools/arcade_startend.py --check  report pages that still need it
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAG = '<script src="/play/arcade-startend.js?v=1" defer></script>'
MIN_V = 17
BUMPED = ("arcade-events.js", "share-score.js", "arcade-plus.js")


def patch(html: str) -> str:
    if "arcade-startend.js" not in html:
        m = re.search(r'[ \t]*<script src="/play/arcade-events\.js[^"]*"[^>]*></script>\r?\n?', html)
        if m:
            html = html[: m.start()] + TAG + "\n" + html[m.start():]
        else:
            html = html.replace("</body>", TAG + "\n</body>", 1)

    def bump(m):
        return m.group(1) + (str(MIN_V) if int(m.group(2)) < MIN_V else m.group(2))

    html = re.sub(r"((?:arcade-events|share-score|arcade-plus)\.js\?v=)(\d+)", bump, html)
    return html


def main() -> int:
    check = "--check" in sys.argv
    games = json.loads((ROOT / "play" / "games.json").read_text(encoding="utf-8"))
    own = [g["slug"] for g in games if g.get("own")]
    changed, no_tag, missing = [], [], []
    for slug in own:
        page = ROOT / "play" / slug / "play" / "index.html"
        if not page.exists():
            missing.append(slug)
            continue
        html = page.read_text(encoding="utf-8")
        new = patch(html)
        if "arcade-startend.js" not in new:
            no_tag.append(slug)
        if new != html:
            changed.append(slug)
            if not check:
                page.write_text(new, encoding="utf-8")
    print("own games: %d | changed: %d | without tag: %d | missing stage page: %d"
          % (len(own), len(changed), len(no_tag), len(missing)))
    for s in no_tag[:10]:
        print("  no tag:", s)
    if check:
        return 1 if (changed or no_tag or missing) else 0
    return 1 if (no_tag or missing) else 0


if __name__ == "__main__":
    sys.exit(main())
