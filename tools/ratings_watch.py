#!/usr/bin/env python3
"""Show how close each game is to its first real rating.

The arcade shows a game's star rating only after enough votes. This tool reads
the public ratings API and lists the games with the most votes, so we know
which page to send players to (or which game to feature) to get a full row of
stars sooner.

    python3 tools/ratings_watch.py            # top games by votes
    python3 tools/ratings_watch.py 10         # show 10 rows (default 15)
    python3 tools/ratings_watch.py --json     # machine-readable output

The API is https://md-nexa-arcade-hub-cyd50b.freebuff.site/api/ratings?slugs=a,b
Pass ?slugs=... to ask for specific games; the response is {slug: {rating, count}}.
"""
import json
import pathlib
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
API = "https://md-nexa-arcade-hub-cyd50b.freebuff.site/api/ratings?slugs="
UA = "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Mobile Safari/537.36"
TARGET = 5  # votes before a star row shows everywhere


def live_slugs():
    rows = json.loads((ROOT / "play" / "games.json").read_text(encoding="utf-8"))
    return [g["slug"] for g in rows]


def fetch(slugs):
    req = urllib.request.Request(API + ",".join(slugs), headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def main(argv):
    limit = 15
    as_json = False
    for a in argv:
        if a == "--json":
            as_json = True
        elif a.isdigit():
            limit = int(a)
    slugs = live_slugs()
    data = fetch(slugs).get("ratings", {})
    rows = []
    for sl in slugs:
        v = data.get(sl) or {}
        count = int(v.get("count") or 0)
        rating = float(v.get("avg") or 0)
        rows.append({"slug": sl, "count": count, "rating": round(rating, 2),
                     "left": max(0, TARGET - count)})
    rows.sort(key=lambda r: (r["left"], -r["rating"], r["slug"]))
    if as_json:
        print(json.dumps({"target": TARGET, "rated_games": sum(1 for r in rows if r["count"]),
                          "total_votes": sum(r["count"] for r in rows), "rows": rows}, ensure_ascii=False))
        return
    rated = [r for r in rows if r["count"]]
    print("Games with votes: %d / %d. Total votes: %d. Target per game: %d." % (
        len(rated), len(rows), sum(r["count"] for r in rows), TARGET))
    print()
    print("%-28s %5s %6s %5s" % ("game", "votes", "stars", "need"))
    for r in rows[:limit]:
        if not r["count"]:
            break
        print("%-28s %5d %6.2f %5d" % (r["slug"], r["count"], r["rating"], r["left"]))
    zero = sum(1 for r in rows if not r["count"])
    print()
    if rated:
        pick = rated[0]
        print("Closest to a full star row: %s (%d/%d votes). Feature or link it to finish the row." % (
            pick["slug"], pick["count"], TARGET))
    print("Games with no votes yet: %d" % zero)


if __name__ == "__main__":
    main(sys.argv[1:])
