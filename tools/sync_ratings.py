#!/usr/bin/env python3
"""Keep AggregateRating in game pages in sync with real player votes.

For every game in play/games.json the script reads the live ratings API.
When a game has at least MIN_VOTES votes (default 5), its AggregateRating is
written into the VideoGame JSON-LD of the English and Arabic game pages.
When a game has fewer votes, any existing AggregateRating is removed.

Pages are written only when their content changes, so the script is safe to
run on a schedule (see .github/workflows/ratings-sync.yml).

Usage:
    python3 tools/sync_ratings.py            # update pages in place
    python3 tools/sync_ratings.py --dry-run  # report only, write nothing
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = os.environ.get("RATING_API", "https://md-nexa-arcade-hub-cyd50b.freebuff.site")
MIN_VOTES = int(os.environ.get("RATINGS_MIN_VOTES", "5"))
UA = "Mozilla/5.0 (compatible; MDNexaRatingsSync/1.0; +https://mdnexa.online/)"

LD_BLOCK = re.compile(r'(<script type="application/ld\+json">\s*)(\{.*?\})(\s*</script>)', re.S)
OLD_AGG = re.compile(r',\s*"aggregateRating"\s*:\s*\{[^{}]*\}')


def fetch_ratings(slugs, api, tries=3):
    """Return {slug: {avg, count}} or None when the API cannot be reached."""
    url = api.rstrip("/") + "/api/ratings?slugs=" + urllib.parse.quote(",".join(slugs))
    err = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.load(resp)
            return data.get("ratings") or {}
        except Exception as exc:  # network error, bad JSON, HTTP error
            err = exc
            time.sleep(2 + 2 * attempt)
    print("WARN: ratings API unavailable (%s); no changes made" % err)
    return None


def rating_json(avg, count):
    value = round(float(avg), 1)
    if value <= 0:
        return None
    return ('{"@type": "AggregateRating", "ratingValue": %.1f, "ratingCount": %d, '
            '"bestRating": 5, "worstRating": 1}' % (value, count))


def sync_block(body, rating):
    """Add, replace or remove aggregateRating in one VideoGame JSON body."""
    new = OLD_AGG.sub("", body).rstrip()
    if new.endswith("}"):
        new = new[:-1].rstrip()
    if rating:
        new = new + ', "aggregateRating": ' + rating
    new = new + "}"
    try:
        parsed = json.loads(new)
    except ValueError:
        return None
    has = parsed.get("aggregateRating")
    if rating and not isinstance(has, dict):
        return None
    if not rating and has is not None:
        return None
    return new


def sync_page(path, rating, write=True):
    """Update all VideoGame JSON-LD blocks of a page. Return True when changed."""
    text = path.read_text(encoding="utf-8")
    changed = [False]

    def repl(m):
        try:
            obj = json.loads(m.group(2))
        except ValueError:
            return m.group(0)
        if not isinstance(obj, dict) or obj.get("@type") != "VideoGame":
            return m.group(0)
        new = sync_block(m.group(2), rating)
        if new is None or new == m.group(2):
            return m.group(0)
        changed[0] = True
        return m.group(1) + new + m.group(3)

    out = LD_BLOCK.sub(repl, text)
    if changed[0] and write:
        path.write_text(out, encoding="utf-8")
    return changed[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(ROOT), help="site root (default: repo root)")
    ap.add_argument("--min", type=int, default=MIN_VOTES, help="minimum votes to show a rating")
    ap.add_argument("--api", default=API, help="ratings API base URL")
    ap.add_argument("--dry-run", action="store_true", help="do not write files")
    args = ap.parse_args()

    root = Path(args.root)
    games = json.loads((root / "play" / "games.json").read_text(encoding="utf-8"))
    slugs = [g["slug"] for g in games if g.get("slug")]
    ratings = fetch_ratings(slugs, args.api)
    if ratings is None:
        return 0

    eligible, changed_pages, skipped = [], [], []
    for slug in slugs:
        r = ratings.get(slug) or {}
        try:
            count = int(r.get("count") or 0)
            avg = float(r.get("avg") or 0)
        except (TypeError, ValueError):
            count, avg = 0, 0.0
        rating = rating_json(avg, count) if count >= args.min else None
        if rating:
            eligible.append("%s (%d votes, %.1f)" % (slug, count, avg))
        for rel in ("play/%s/index.html" % slug, "ar/play/%s/index.html" % slug):
            page = root / rel
            if not page.is_file():
                continue
            if sync_page(page, rating, write=not args.dry_run):
                changed_pages.append(rel)

    print("games checked: %d | minimum votes: %d | rated games: %d" % (len(slugs), args.min, len(eligible)))
    for line in eligible:
        print("  rated: " + line)
    for rel in changed_pages:
        print("  %s: %s" % ("would update" if args.dry_run else "updated", rel))
    print("pages %s: %d" % ("to update" if args.dry_run else "updated", len(changed_pages)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
