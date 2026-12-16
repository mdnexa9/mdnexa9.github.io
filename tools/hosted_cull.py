#!/usr/bin/env python3
"""Remove hosted games that are not good enough, and make the rest honest.

The arcade has two kinds of games:

  * our own games: licence "MD Nexa", author "MD Nexa", own = true;
  * hosted games: open-source games we serve from this site under their own
    licence. They are not ours, so own = false, author is the real author and
    licence is the real licence.

Some hosted copies were filed as "MD Nexa" with no author, and many were too
weak for the shelf. This script does four things, once:

  1. drops the weak hosted games from play/games.json;
  2. deletes their folders, pages and covers, and leaves a small noindex
     redirect at every old address so an indexed URL does not hit a 404;
  3. fills the real licence, author and source for the hosted games we keep
     (read from the CREDITS file when the game has one);
  4. points related-game cards in the pages that stay at a game we keep.

Run it once, then the builders:

    python3 tools/hosted_cull.py
    python3 tools/build_catalog.py
    python3 tools/build_arabic.py
    python3 tools/build_genres.py
    python3 tools/build_games_sitemap.py
    python3 tools/add_home_rows.py
"""
import json
import pathlib
import re
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAY = ROOT / "play"
AR = ROOT / "ar" / "play"

# Hosted games that are very good: they stay, with their real author and licence.
KEEP = {
    "almost-there", "antimatter-dimensions", "baron", "bitburner", "cayley",
    "chess", "cinderwatch", "classic-pool", "dark-room", "doom", "hextris",
    "hexgl", "kart-royale", "kilnheart", "littlecity", "loststorm",
    "mahjong-solitaire", "micropolis", "minipunk", "openttd", "pelican-ride",
    "rainline", "regolith", "ring-battle", "shapez", "shattered-pixel-dungeon",
    "skyline", "slay-the-web", "solitaire", "space-company", "sunforge",
    "tiny-world", "tower-game", "unciv", "voidsea", "voxel-musou", "voxelcraft",
}

# Authors whose CREDITS file has no author line, or where the line carries a
# web address that does not belong in a name.
AUTHOR_FIX = {
    "tiny-world": "TinyWorld contributors (zann06)",
    "pelican-ride": "liyue-aigc",
}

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


def credits(slug):
    """Return (repo, author, licence) from the CREDITS file, or empty strings."""
    p = PLAY / slug / "game" / "CREDITS.txt"
    if not p.exists():
        return "", "", ""
    t = p.read_text(encoding="utf-8", errors="ignore")

    def get(pat):
        m = re.search(pat, t, re.I | re.M)
        return m.group(1).strip() if m else ""

    repo = get(r"^(?:Upstream|Source):\s*(.+)$")
    author = get(r"^Author:\s*(.+)$")
    lic = get(r"^Licen[cs]e:\s*(.+)$").split("(")[0].strip()
    repo = re.sub(r"\s*\((?:commit|branch)[^)]*\)", "", repo).strip()
    if repo and not repo.startswith("http"):
        repo = "https://github.com/" + repo.strip("/")
    return repo, author, lic


def clean_author(a):
    a = re.sub(r"\s*[-\u2014]\s*https?://\S+\s*$", "", a or "").strip()
    return a


def own_guess(g):
    """A game is ours when nothing says otherwise: no source repo and no
    CREDITS file with an outside author."""
    slug = g["slug"]
    cr = PLAY / slug / "game" / "CREDITS.txt"
    return g.get("license") == "MD Nexa" and not g.get("repo") and not cr.exists()


def is_hosted_before_cull(g):
    slug = g["slug"]
    cr = PLAY / slug / "game" / "CREDITS.txt"
    return not (g.get("license") == "MD Nexa" and not g.get("repo") and not cr.exists())


def main():
    rows = json.loads((PLAY / "games.json").read_text(encoding="utf-8"))
    own = [g for g in rows if own_guess(g)]
    hosted = [g for g in rows if g not in own]
    keep = [g for g in hosted if g["slug"] in KEEP]
    drop = [g for g in hosted if g["slug"] not in KEEP]
    missing = KEEP - {g["slug"] for g in keep}
    if missing:
        raise SystemExit("KEEP lists unknown hosted slugs: " + ", ".join(sorted(missing)))

    # 1. metadata: ours stay "MD Nexa"; kept hosted carry their real author.
    for g in own:
        g["own"] = True
        g["license"] = "MD Nexa"
        g["license_full"] = "Our own code"
        g["author"] = "MD Nexa"
        g["repo"] = ""
    for g in keep:
        slug = g["slug"]
        repo, author, lic = credits(slug)
        g["own"] = False
        if lic and lic not in ("MD Nexa",):
            g["license"] = lic
        if g["license"] == "MD Nexa":
            raise SystemExit(f"{slug}: hosted game still has no licence")
        author = AUTHOR_FIX.get(slug) or clean_author(author) or clean_author(g.get("author", ""))
        if not author or author == "MD Nexa":
            raise SystemExit(f"{slug}: hosted game has no author")
        g["author"] = author
        if repo:
            g["repo"] = repo
        lf = g.get("license_full") or ""
        if "—" not in lf and " - " not in lf:
            g["license_full"] = f"{g['license']} — {author}"

    kept = own + keep
    order = {g["slug"]: i for i, g in enumerate(rows)}
    kept.sort(key=lambda g: order[g["slug"]])
    (PLAY / "games.json").write_text(json.dumps(kept, ensure_ascii=False, indent=1) + "\n",
                                     encoding="utf-8")

    # 2. remove dropped hosted games everywhere, and leave a redirect stub.
    dropped = [g["slug"] for g in drop]
    for slug in dropped:
        for folder in (PLAY / slug, AR / slug):
            if folder.exists():
                shutil.rmtree(folder)
        cover = PLAY / "covers" / (slug + ".jpg")
        if cover.exists():
            cover.unlink()
        for p in (PLAY / slug, PLAY / slug / "play"):
            p.mkdir(parents=True, exist_ok=True)
            (p / "index.html").write_text(STUB.format(
                lang="en", dir="",
                title="This game has been removed — MD Nexa Arcade",
                home="/play/",
                body="This game was retired. The rest of the arcade is here:",
                link="all games"), encoding="utf-8")
        (AR / slug).mkdir(parents=True, exist_ok=True)
        (AR / slug / "index.html").write_text(STUB.format(
            lang="ar", dir=' dir="rtl"',
            title="أُزيلت هذه اللعبة — أركيد MD Nexa",
            home="/ar/play/",
            body="أُزيلت هذه اللعبة. بقية الألعاب هنا:",
            link="كل الألعاب"), encoding="utf-8")
    print("games:", len(rows), "->", len(kept), "| own", len(own),
          "| hosted kept", len(keep), "| hosted removed", len(dropped))
    print("removed:", " ".join(dropped))

    # a deleted slug -> a kept game of the same category, our own games first.
    by_cat = {}
    for g in kept:
        by_cat.setdefault(g["category"], []).append(g)
    for v in by_cat.values():
        v.sort(key=lambda g: (not g.get("own"), -g["score"]))
    title_en = {g["slug"]: g["title"] for g in kept}
    title_ar = dict(title_en)
    try:
        import sys
        sys.path.insert(0, str(ROOT / "arcade_games"))
        from i18n_ar import GAMES as AR_NAMES
        for s, v in AR_NAMES.items():
            if s in title_ar:
                title_ar[s] = v[0]
    except Exception as exc:  # noqa: BLE001
        print("i18n_ar not read:", exc)
    cat_of = {g["slug"]: g["category"] for g in drop}
    repl = {s: [g["slug"] for g in by_cat.get(c, [])] for s, c in cat_of.items()}

    def pick(slug, page_slug, n=0):
        cands = [s for s in repl.get(slug, []) if s != page_slug]
        if not cands:
            cands = [g["slug"] for g in kept if g["slug"] != page_slug]
        return cands[n % len(cands)]

    # 3. related cards that point at a removed game now point at a kept one.
    anchor_re = re.compile(
        r'<a\b[^>]*href="(?:https://mdnexa\.online)?(/ar)?/play/([a-z0-9-]+)/"[^>]*>.*?</a>', re.S)
    changed = 0
    pages = 0
    for folder in (PLAY, AR):
        for p in folder.rglob("*.html"):
            rel = p.relative_to(ROOT)
            parts = rel.parts
            # skip the redirect stubs and the removed game folders
            if p.name == "index.html" and len(parts) >= 2 and parts[-2] in dropped:
                continue
            if "game" in parts:
                continue
            t = p.read_text(encoding="utf-8", errors="ignore")
            if not any(f'play/{s}/' in t for s in dropped):
                continue
            page_slug = p.parent.name
            def sub(m):
                nonlocal changed
                ar, slug = m.group(1), m.group(2)
                if slug not in repl:
                    return m.group(0)
                new = pick(slug, page_slug)
                a = m.group(0)
                a = a.replace(f'/play/{slug}/', f'/play/{new}/')
                a = a.replace(f'covers/{slug}.jpg', f'covers/{new}.jpg')
                name = title_ar.get(new, title_en.get(new, new)) if ar else title_en.get(new, new)
                a = re.sub(r'alt="[^"]*"', 'alt="' + name.replace('"', "&quot;") + '"', a)
                spans = list(re.finditer(r'<span[^>]*>([^<]*)</span>', a))
                if spans:
                    last = spans[-1]
                    a = a[:last.start(1)] + name + a[last.end(1):]
                changed += 1
                return a
            nt = anchor_re.sub(sub, t)
            if nt != t:
                p.write_text(nt, encoding="utf-8")
                pages += 1
    print(f"related cards rewritten: {changed} in {pages} pages")

    # 4. plain URL lists and old game lists lose the removed games.
    pat = re.compile(r"/play/(?:%s)/" % "|".join(re.escape(s) for s in dropped))
    for name in ("urls.txt",):
        p = ROOT / name
        if p.exists():
            lines = p.read_text(encoding="utf-8").splitlines()
            out = [l for l in lines if not pat.search(l)]
            p.write_text("\n".join(out) + "\n", encoding="utf-8")
            print(name, len(lines), "->", len(out))
    p = ROOT / "indexnow-payload.json"
    if p.exists():
        data = json.loads(p.read_text(encoding="utf-8"))
        key = "urlList" if "urlList" in data else next((k for k, v in data.items() if isinstance(v, list)), None)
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
    for name in ("play/games.txt", "play/games-extra.txt"):
        p = ROOT / name
        if p.exists():
            lines = p.read_text(encoding="utf-8").splitlines()
            out = []
            for l in lines:
                f = l.split("|")
                url = f[4] if len(f) > 4 else ""
                if any(d in url or url.rstrip("/").endswith("/" + d) for d in dropped):
                    continue
                out.append(l)
            p.write_text("\n".join(out) + "\n", encoding="utf-8")
            print(name, len(lines), "->", len(out))

    # 5. Arabic blurbs of kept hosted games must not say "ours".
    p = ROOT / "arcade_games" / "i18n_ar.py"
    t = p.read_text(encoding="utf-8")
    t = t.replace("'sunforge': ( 'صن فورج', 'لعبة أدوار أكشن بمنظور مائل من صنعنا:",
                  "'sunforge': ( 'صن فورج', 'لعبة أدوار أكشن مفتوحة المصدر بمنظور مائل:")
    p.write_text(t, encoding="utf-8")


if __name__ == "__main__":
    main()
