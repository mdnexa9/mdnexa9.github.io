#!/usr/bin/env python3
"""Publish a static snapshot of shared ratings and reviews for search and AI.

The live widgets load from the Arcade Hub Worker, but crawlers and AI answer
engines read the HTML. This script pulls the public snapshot from the Hub
(/api/export), saves it to play/reviews-data.json, and writes into every game
page (English and Arabic):

  * schema.org aggregateRating and review entries inside the VideoGame JSON-LD
  * a small visible rating line under the star widget
  * the latest reviews as server-rendered HTML inside the reviews panel

The JavaScript widgets still replace these blocks with live data on load, so
the page shows the same facts to people and to crawlers.

Run after the page builders, because they rewrite the landing pages:

    python3 tools/sync_reviews.py              # fetch live data, then write
    python3 tools/sync_reviews.py --offline    # reuse play/reviews-data.json
"""
import html
import json
import pathlib
import re
import sys
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAY = ROOT / "play"
AR = ROOT / "ar" / "play"
SNAP = PLAY / "reviews-data.json"
HUB = "https://md-nexa-arcade-hub-cyd50b.freebuff.site"


def fetch():
    req = urllib.request.Request(
        HUB + "/api/export",
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; MDNexaReviewsSync/1.0)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        data = json.loads(r.read().decode("utf-8"))
    if not data.get("ok"):
        raise RuntimeError("hub export not ok")
    return data


def load(offline):
    if not offline:
        try:
            data = fetch()
            SNAP.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            return data
        except Exception as exc:  # noqa: BLE001
            if not SNAP.exists():
                raise SystemExit("live export failed and no saved snapshot: %s" % exc)
            print("hub unreachable (%s); using saved snapshot" % exc)
    if not SNAP.exists():
        raise SystemExit("no snapshot at %s; run once online" % SNAP)
    return json.loads(SNAP.read_text(encoding="utf-8"))


def esc(v):
    return html.escape(str(v or ""), quote=True)


def iso_date(ms):
    try:
        t = time.gmtime((ms or 0) / 1000)
        return "%04d-%02d-%02d" % (t.tm_year, t.tm_mon, t.tm_mday)
    except Exception:  # noqa: BLE001
        return ""


def stars_text(n):
    n = max(0, min(5, int(n or 0)))
    return "★" * n + "☆" * (5 - n)


def patch_jsonld(text, agg, reviews):
    """Add aggregateRating and review to every VideoGame object in the page."""
    def fix_obj(obj):
        if not isinstance(obj, dict):
            return False
        types = obj.get("@type")
        types = types if isinstance(types, list) else [types]
        changed = False
        if "VideoGame" in types:
            obj.pop("aggregateRating", None)
            obj.pop("review", None)
            if agg:
                obj["aggregateRating"] = {
                    "@type": "AggregateRating",
                    "ratingValue": agg["avg"],
                    "ratingCount": agg["count"],
                    "bestRating": 5,
                    "worstRating": 1,
                }
            if reviews:
                obj["review"] = [{
                    "@type": "Review",
                    "author": {"@type": "Person", "name": r["name"] or "Player"},
                    "datePublished": iso_date(r.get("at")),
                    "reviewBody": r["text"],
                    "reviewRating": {
                        "@type": "Rating",
                        "ratingValue": int(r["stars"]),
                        "bestRating": 5,
                        "worstRating": 1,
                    },
                } for r in reviews[:5]]
            changed = True
        if isinstance(obj.get("@graph"), list):
            for sub in obj["@graph"]:
                changed = fix_obj(sub) or changed
        return changed

    def sub(m):
        raw = m.group(1)
        try:
            data = json.loads(raw)
        except Exception:  # noqa: BLE001
            return m.group(0)
        items = data if isinstance(data, list) else [data]
        changed = False
        for it in items:
            changed = fix_obj(it) or changed
        if not changed:
            return m.group(0)
        return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"

    return re.sub(r'<script type="application/ld\+json">(.*?)</script>', sub, text, flags=re.S)


def static_block(slug, agg, reviews, ar):
    parts = ['<div class="rv-static" data-static-reviews="' + esc(slug) + '">']
    if agg:
        if ar:
            parts.append('<p style="margin:0 0 8px;color:#b6b1d6">★ %.1f من 5 · %d تقييم</p>' % (agg["avg"], agg["count"]))
        else:
            parts.append('<p style="margin:0 0 8px;color:#b6b1d6">★ %.1f / 5 · %d rating%s</p>' % (
                agg["avg"], agg["count"], "" if agg["count"] == 1 else "s"))
    for r in reviews[:5]:
        parts.append(
            '<div class="rv-item" style="border:1px solid #1e1c3d;border-radius:13px;background:rgba(9,8,22,.6);padding:10px 13px;margin:0 0 8px">'
            '<b style="color:#fff">%s</b> <span style="color:#ffd166">%s</span> '
            '<span style="color:#6f6b96;font-size:11.5px">%s</span>'
            '<p style="margin:4px 0 0;color:#b6b1d6">%s</p></div>'
            % (esc(r["name"] or ("لاعب" if ar else "Player")), stars_text(r["stars"]),
               esc(iso_date(r.get("at"))), esc(r["text"]))
        )
    parts.append("</div>")
    return "".join(parts)


def patch_visible(text, slug, agg, reviews, ar):
    # rating line under the star widget
    text = re.sub(r'\s*<p class="rate-static"[^>]*>.*?</p>', "", text, flags=re.S)
    if agg:
        pat = re.compile(r'(<div[^>]*class="rate"[^>]*data-rate="' + re.escape(slug) + r'"[^>]*>\s*</div>)')
        if ar:
            line = '<p class="rate-static" style="margin:8px 0 0;font-size:12px;color:#8791ad">★ %.1f من 5 · %d تقييم من اللاعبين</p>' % (
                agg["avg"], agg["count"])
        else:
            line = '<p class="rate-static" style="margin:8px 0 0;font-size:12px;color:#8791ad">Rated ★ %.1f / 5 by %d player%s</p>' % (
                agg["avg"], agg["count"], "" if agg["count"] == 1 else "s")
        text = pat.sub(lambda m: m.group(1) + line, text, count=1)

    # server-rendered list next to the reviews panel, marked so it can be
    # replaced on every run; the widget removes it when it boots
    text = re.sub(r'<!--sr:' + re.escape(slug) + r':start-->.*?<!--sr:' + re.escape(slug) + r':end-->', "", text, flags=re.S)
    # clear any earlier server-rendered block left inside the container
    text = re.sub(r'(<div[^>]*data-reviews="' + re.escape(slug) + r'"[^>]*>).*?(</div>\s*</section>)', r'\1\2', text, flags=re.S)
    if agg or reviews:
        body = static_block(slug, agg, reviews, ar)
        pat = re.compile(r'(<div[^>]*data-reviews="' + re.escape(slug) + r'"[^>]*>\s*</div>)')
        text = pat.sub(lambda m: m.group(1) + "<!--sr:" + slug + ":start-->" + body + "<!--sr:" + slug + ":end-->", text, count=1)
    return text


def main():
    offline = "--offline" in sys.argv
    data = load(offline)
    rows = json.loads((PLAY / "games.json").read_text(encoding="utf-8"))
    ratings = data.get("ratings") or {}
    by_slug = {}
    for r in data.get("reviews") or []:
        if r and r.get("slug") and r.get("text") and r.get("stars"):
            by_slug.setdefault(r["slug"], []).append(r)
    for v in by_slug.values():
        v.sort(key=lambda r: -(r.get("at") or 0))

    pages = rated = reviewed = 0
    for g in rows:
        slug = g["slug"]
        rs = by_slug.get(slug, [])
        rating = ratings.get(slug) or {}
        count = int(rating.get("count") or 0)
        avg = float(rating.get("avg") or 0)
        if not count and rs:
            count = len(rs)
            avg = sum(float(r["stars"]) for r in rs) / count
        agg = {"avg": round(avg, 1), "count": count} if count and avg else None
        if agg:
            rated += 1
        if rs:
            reviewed += 1
        for path, ar in ((PLAY / slug / "index.html", False), (AR / slug / "index.html", True)):
            if not path.exists():
                continue
            old = path.read_text(encoding="utf-8")
            new = patch_jsonld(old, agg, rs)
            new = patch_visible(new, slug, agg, rs, ar)
            if new != old:
                path.write_text(new, encoding="utf-8")
                pages += 1
    print("reviews sync: %d games, %d rated, %d with reviews, %d pages updated, snapshot %d reviews" % (
        len(rows), rated, reviewed, pages, len(data.get("reviews") or [])))


if __name__ == "__main__":
    main()
