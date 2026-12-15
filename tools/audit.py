#!/usr/bin/env python3
"""Check that the arcade is internally consistent.

`play/games.json` is the list every page is built from, so a game that is on
disk but not in the list (or the other way round) is invisible on the site.
This script compares the list, the folders, the covers, the Arabic names and
the sitemap, and prints one FAIL line per problem.

    python3 tools/audit.py            # report
    python3 tools/audit.py --strict   # exit 1 on any FAIL
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAY = ROOT / "play"
AR = ROOT / "ar" / "play"
BASE = "https://mdnexa.online"
sys.path.insert(0, str(ROOT / "arcade_games"))
from genres import CATS  # noqa: E402

fails = []
notes = []


def fail(msg):
    fails.append(msg)


def main():
    rows = json.loads((PLAY / "games.json").read_text(encoding="utf-8"))
    slugs = [r["slug"] for r in rows]
    dups = {s for s in slugs if slugs.count(s) > 1}
    if dups:
        fail("duplicate slugs in games.json: " + ", ".join(sorted(dups)))

    for r in rows:
        slug = r["slug"]
        if not r.get("title"):
            fail(f"{slug}: no title")
        if not r.get("blurb"):
            fail(f"{slug}: no blurb")
        if not isinstance(r.get("score"), (int, float)) or not 3.0 <= r["score"] <= 5.0:
            fail(f"{slug}: score out of range ({r.get('score')})")
        if r.get("category") not in CATS:
            fail(f"{slug}: unknown category {r.get('category')}")
        if not (PLAY / slug / "index.html").exists():
            fail(f"{slug}: no /play/{slug}/ page")
        if not (PLAY / slug / "play" / "index.html").exists():
            fail(f"{slug}: no /play/{slug}/play/ page")
        if not (PLAY / "covers" / f"{slug}.jpg").exists():
            fail(f"{slug}: no cover")
        if (PLAY / slug / "game").is_dir() and not (PLAY / slug / "game" / "index.html").exists():
            fail(f"{slug}: game folder without index.html")
        if not r.get("own") and not (PLAY / slug / "game" / "LICENSE.txt").exists():
            fail(f"{slug}: licensed game without LICENSE.txt")

    for d in sorted(p.name for p in PLAY.iterdir() if p.is_dir()):
        if d in {"covers", "launch-kit", "leaderboard"} or d.endswith("-games"):
            continue
        if d not in slugs:
            fail(f"folder play/{d}/ is not in games.json")

    try:
        from i18n_ar import GAMES as AR_NAMES
    except Exception as exc:  # noqa: BLE001
        fail(f"i18n_ar not readable: {exc}")
        AR_NAMES = {}
    for slug in slugs:
        if slug not in AR_NAMES:
            fail(f"{slug}: no Arabic name")
        elif not (AR / slug / "index.html").exists():
            fail(f"{slug}: no /ar/play/{slug}/ page")

    sm = (ROOT / "sitemap-games.xml").read_text(encoding="utf-8")
    locs = set(re.findall(r"<loc>([^<]+)</loc>", sm))
    for slug in slugs:
        for url in (f"{BASE}/play/{slug}/", f"{BASE}/ar/play/{slug}/"):
            if url not in locs:
                fail(f"{slug}: missing from sitemap-games.xml ({url})")
    for cat, (slug, _en, _ar) in CATS.items():
        n = sum(1 for r in rows if r["category"] == cat)
        if n >= 3:
            if f"{BASE}/play/{slug}/" not in locs:
                fail(f"genre {slug}: missing from sitemap-games.xml")
            hub = (PLAY / slug / "index.html")
            if hub.exists():
                html = hub.read_text(encoding="utf-8")
                shown = len(re.findall(r'class="card"', html))
                if shown != n:
                    fail(f"genre {slug}: hub shows {shown} cards, games.json has {n}")
                if "noindex" in html and n >= 3:
                    fail(f"genre {slug}: noindex but has {n} games")

    notes.append(f"{len(rows)} games, {len(locs)} sitemap urls")
    for line in notes:
        print("NOTE", line)
    for line in fails:
        print("FAIL", line)
    print("RESULT", "ok" if not fails else f"{len(fails)} problems")
    if fails and "--strict" in sys.argv:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
