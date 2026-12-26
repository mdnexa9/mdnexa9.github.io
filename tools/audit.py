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
        if r.get("own"):
            if r.get("license") != "MD Nexa" or r.get("author") != "MD Nexa":
                fail(f"{slug}: own game must be licensed and authored as MD Nexa")
        else:
            if r.get("license") in (None, "", "MD Nexa"):
                fail(f"{slug}: hosted game still has no real licence")
            if r.get("author") in (None, "", "MD Nexa"):
                fail(f"{slug}: hosted game still has no real author")
            if not (r.get("repo") or ""):
                fail(f"{slug}: hosted game without a source link")
            game = PLAY / slug / "game"
            lic_files = [f for f in game.iterdir()
                         if f.is_file() and f.name.upper().startswith(("LICEN", "COPY"))] if game.is_dir() else []
            if not lic_files:
                fail(f"{slug}: hosted game without a licence file")

    def stub(d):
        p = PLAY / d
        files = [f.name for f in p.iterdir()] if p.is_dir() else []
        if files != ["index.html"] and sorted(files) != ["index.html", "play"]:
            return False
        return "noindex" in (p / "index.html").read_text(encoding="utf-8", errors="ignore")

    try:
        sys.path.insert(0, str(ROOT / "tools"))
        from retired_page import INDEXABLE as _RETIRED_INDEXABLE
    except Exception:  # noqa: BLE001
        _RETIRED_INDEXABLE = set()
    for d in sorted(p.name for p in PLAY.iterdir() if p.is_dir()):
        if d in {"covers", "launch-kit", "leaderboard", "me", "daily"} or d.endswith("-games"):
            continue
        if d in _RETIRED_INDEXABLE or d in {"offline-games", "games-like-minecraft", "games-like-2048", "games-like-super-mario",
              "games-like-temple-run", "games-like-candy-crush",
              "games-like-subway-surfers", "games-like-tetris", "games-like-crossy-road",
              "games-like-drift-hunters", "games-like-solitaire", "games-like-simcity", "games-like-doom"}:
            continue
        if d not in slugs and not stub(d):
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

    # Every kept page must link only to games that still exist.
    import sys as _sys
    from genres import CATS as _CATS
    genre_slugs = {v[0] for v in _CATS.values()}
    static = {"leaderboard", "launch-kit", "covers", "me", "daily", "offline-games",
              "games-like-minecraft", "games-like-2048", "games-like-super-mario",
              "games-like-temple-run", "games-like-candy-crush",
              "games-like-subway-surfers", "games-like-tetris", "games-like-crossy-road",
              "games-like-drift-hunters", "games-like-solitaire", "games-like-simcity", "games-like-doom"}
    allowed = set(slugs) | genre_slugs | static
    pages = [ROOT / "index.html", ROOT / "ar" / "index.html",
             PLAY / "index.html", AR / "index.html"]
    pages += [PLAY / s / "index.html" for s in slugs] + [PLAY / s / "play" / "index.html" for s in slugs]
    pages += [AR / s / "index.html" for s in slugs]
    pages += [PLAY / g / "index.html" for g in genre_slugs if (PLAY / g / "index.html").exists()]
    pages += [AR / g / "index.html" for g in genre_slugs if (AR / g / "index.html").exists()]
    link_re = re.compile(r'(?:href|src)="(?:https://mdnexa\.online)?(?:/ar)?/play/([a-z0-9-]+)/')
    bad_links = {}
    for p in pages:
        if not p.exists():
            continue
        if p.parent.name in slugs and p.parent.parent.name == "play" and not p.name == "index.html":
            continue
        for m in link_re.finditer(p.read_text(encoding="utf-8", errors="ignore")):
            s = m.group(1)
            if s not in allowed:
                bad_links.setdefault(s, set()).add(str(p.relative_to(ROOT)))
    for s, where in sorted(bad_links.items()):
        fail(f"link to missing game {s} in {len(where)} page(s), e.g. {sorted(where)[0]}")

    notes.append(f"{len(rows)} games ({sum(1 for r in rows if r.get('own'))} own, "
                 f"{sum(1 for r in rows if not r.get('own'))} hosted), {len(locs)} sitemap urls")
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
