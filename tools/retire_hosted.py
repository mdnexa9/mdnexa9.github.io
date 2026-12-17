#!/usr/bin/env python3
"""Retire hosted (third-party) games from the arcade.

Every own game we add replaces one hosted game on the shelf, until the arcade
is 100% our own code. This script does the removal everywhere at once:

  1. drops the slugs from play/games.json;
  2. deletes play/<slug>/, ar/play/<slug>/ and the cover image;
  3. leaves a small noindex redirect at the old English and Arabic addresses;
  4. removes the Arabic copy for those slugs from arcade_games/i18n_ar.py;
  5. removes them from urls.txt, indexnow-payload.json and sitemap.xml;
  6. points related-game cards in the pages that stay at a kept game.

Run it, then rebuild:

    python3 tools/retire_hosted.py openttd unciv bitburner tower-game
    python3 tools/build_catalog.py
    python3 tools/build_hosted.py     # from arcade_games/
    python3 tools/build_arabic.py
    python3 tools/build_genres.py
    python3 tools/build_games_sitemap.py
    python3 tools/add_home_rows.py
"""
import json
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAY = ROOT / "play"
AR = ROOT / "ar" / "play"
I18N = ROOT / "arcade_games" / "i18n_ar.py"

STUB = """<!doctype html>
<html lang="{lang}"{dir}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="robots" content="noindex,follow">
<link rel="canonical" href="https://mdnexa.online{home}">
<meta http-equiv="refresh" content="0; url={home}">
<style>body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#05060f;color:#eef1f9;
font:16px/1.7 -apple-system,BlinkMacSystemFont,'Segoe UI',Tahoma,Arial,sans-serif;text-align:center;padding:24px}}
a{{color:#4ed5ff}}</style>
</head>
<body>
<p>{body} <a href="{home}">{link}</a></p>
</body>
</html>
"""


def strip_i18n(slugs):
    text = I18N.read_text(encoding="utf-8")
    for slug in slugs:
        pattern = re.compile(r"\n    '%s': \(\n.*?\n        '[^\n]*'\)," % re.escape(slug), re.S)
        text, n = pattern.subn("", text, count=1)
        print("i18n_ar:", slug, "removed" if n else "not found")
    I18N.write_text(text, encoding="utf-8")


def main(slugs):
    rows = json.loads((PLAY / "games.json").read_text(encoding="utf-8"))
    drop = [g for g in rows if g["slug"] in slugs]
    missing = set(slugs) - {g["slug"] for g in drop}
    if missing:
        raise SystemExit("not in games.json: " + ", ".join(sorted(missing)))
    kept = [g for g in rows if g["slug"] not in slugs]
    (PLAY / "games.json").write_text(json.dumps(kept, ensure_ascii=False, indent=1) + "\n",
                                     encoding="utf-8")

    for slug in slugs:
        for folder in (PLAY / slug, AR / slug):
            if folder.exists():
                shutil.rmtree(folder)
        cover = PLAY / "covers" / (slug + ".jpg")
        if cover.exists():
            cover.unlink()
        for p in (PLAY / slug, PLAY / slug / "play"):
            p.mkdir(parents=True, exist_ok=True)
            (p / "index.html").write_text(STUB.format(
                lang="en", dir="", title="This game has been removed — MD Nexa Arcade",
                home="/play/", body="This game was retired. The rest of the arcade is here:",
                link="all games"), encoding="utf-8")
        (AR / slug).mkdir(parents=True, exist_ok=True)
        (AR / slug / "index.html").write_text(STUB.format(
            lang="ar", dir=' dir="rtl"', title="أُزيلت هذه اللعبة — أركيد MD Nexa",
            home="/ar/play/", body="أُزيلت هذه اللعبة. بقية الألعاب هنا:",
            link="كل الألعاب"), encoding="utf-8")
        manifest = PLAY / "covers" / "manifest.json"
        if manifest.exists():
            data = json.loads(manifest.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                data.pop(slug, None)
                data.pop(slug + ".jpg", None)
            elif isinstance(data, list):
                data = [x for x in data if not (isinstance(x, str) and slug in x)
                        and not (isinstance(x, dict) and x.get("slug") == slug)]
            manifest.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n",
                                encoding="utf-8")

    strip_i18n(slugs)
    print("games:", len(rows), "->", len(kept), "| own",
          sum(1 for g in kept if g.get("own")), "| hosted",
          sum(1 for g in kept if not g.get("own")))

    by_cat = {}
    for g in kept:
        by_cat.setdefault(g["category"], []).append(g)
    for v in by_cat.values():
        v.sort(key=lambda g: (not g.get("own"), -g["score"]))
    title_en = {g["slug"]: g["title"] for g in kept}
    cat_of = {g["slug"]: g["category"] for g in drop}

    def pick(slug, page_slug, n=0):
        cands = [g["slug"] for g in by_cat.get(cat_of.get(slug), []) if g["slug"] != page_slug]
        if not cands:
            cands = [g["slug"] for g in kept if g["slug"] != page_slug]
        return cands[n % len(cands)]

    anchor_re = re.compile(
        r'<a\b[^>]*href="(?:https://mdnexa\.online)?(/ar)?/play/([a-z0-9-]+)/"[^>]*>.*?</a>', re.S)
    changed = pages = 0
    for folder in (PLAY, AR):
        for p in folder.rglob("*.html"):
            parts = p.relative_to(ROOT).parts
            if p.name == "index.html" and len(parts) >= 2 and parts[-2] in slugs:
                continue
            if "game" in parts:
                continue
            t = p.read_text(encoding="utf-8", errors="ignore")
            if not any(f"play/{s}/" in t for s in slugs):
                continue
            page_slug = p.parent.name

            def sub(m):
                nonlocal changed
                ar, slug = m.group(1), m.group(2)
                if slug not in cat_of:
                    return m.group(0)
                new = pick(slug, page_slug)
                a = m.group(0).replace(f"/play/{slug}/", f"/play/{new}/")
                a = a.replace(f"covers/{slug}.jpg", f"covers/{new}.jpg")
                name = title_en.get(new, new)
                a = re.sub(r'alt="[^"]*"', 'alt="' + name.replace('"', "&quot;") + '"', a)
                spans = list(re.finditer(r"<span[^>]*>([^<]*)</span>", a))
                if spans:
                    last = spans[-1]
                    a = a[:last.start(1)] + name + a[last.end(1):]
                changed += 1
                return a

            nt = anchor_re.sub(sub, t)
            if nt != t:
                p.write_text(nt, encoding="utf-8")
                pages += 1
    print("related cards rewritten:", changed, "in", pages, "pages")

    pat = re.compile(r"/play/(?:%s)/" % "|".join(re.escape(s) for s in slugs))
    p = ROOT / "urls.txt"
    if p.exists():
        lines = p.read_text(encoding="utf-8").splitlines()
        out = [l for l in lines if not pat.search(l)]
        p.write_text("\n".join(out) + "\n", encoding="utf-8")
        print("urls.txt", len(lines), "->", len(out))
    p = ROOT / "indexnow-payload.json"
    if p.exists():
        data = json.loads(p.read_text(encoding="utf-8"))
        key = "urlList" if "urlList" in data else next(
            (k for k, v in data.items() if isinstance(v, list)), None)
        if key:
            before = len(data[key])
            data[key] = [u for u in data[key] if not pat.search(u)]
            p.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print("indexnow-payload.json", before, "->", len(data[key]))
    p = ROOT / "sitemap.xml"
    if p.exists():
        t = p.read_text(encoding="utf-8")
        blocks = re.findall(r"  <url>.*?</url>\n", t, re.S)
        out = [b for b in blocks if not pat.search(b)]
        if len(out) != len(blocks):
            head = t[:t.find("  <url>")]
            p.write_text(head + "".join(out) + "</urlset>\n", encoding="utf-8")
            print("sitemap.xml", len(blocks), "->", len(out), "urls")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("usage: retire_hosted.py <slug> [<slug> ...]")
    main(sys.argv[1:])
