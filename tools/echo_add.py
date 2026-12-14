#!/usr/bin/env python3
"""Add ECHO to the arcade and retire Night Circuit.

ECHO is our own game, so the run does four things:

  * writes the catalogue row, the English landing copy and the Arabic copy;
  * drops Night Circuit from the catalogue and deletes its pages and cover;
  * rebuilds the catalogue, the Arabic arcade, the genre hubs, the sitemap and
    the home rows from those files;
  * removes the last links to Night Circuit from every built page.

    python3 tools/echo_add.py
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
PLAY = ROOT / "play"
AR = ROOT / "ar" / "play"
RETIRE = "night-circuit"

ROW = {
    "title": "ECHO",
    "slug": "echo",
    "url": "/play/echo/",
    "license": "MD Nexa",
    "license_full": "Our own code",
    "repo": "",
    "author": "MD Nexa",
    "category": "horror",
    "score": 4.8,
    "blurb": ("A first-person horror maze in the dark: ping the walls to see them, shoot the "
              "creatures, and stay quiet, because every sound tells them where you are."),
    "own": True,
}

ENTRY = {
    "slug": "echo",
    "ld_genre": ["Horror", "Stealth", "Shooter"],
    "title": "ECHO",
    "meta_title": "ECHO - free 3D sonar horror game in the browser | MD Nexa",
    "desc": ("ECHO is a free first-person horror game in a pitch-black maze. You only see what "
             "your sonar ping reveals, but every ping and every shot tells the monsters where you "
             "are. Clear the lair, open the exit, escape deeper. Desktop and phone, no install."),
    "og_title": "ECHO - ping to see, shoot to kill, do not be heard",
    "og_desc": "A 3D horror maze that answers your echo. Made by MD Nexa, free in the browser.",
    "kicker": "Horror - first person - keyboard, mouse or touch",
    "tagline": ("The dark is not empty. Send out one ping, look at what comes back, and remember "
                "that the creatures heard it too."),
    "about": ("ECHO is a first-person horror game played almost entirely in the dark. The maze gives "
              "you no light at all: a sonar ping runs down the corridors and lights the walls for a "
              "moment, then the black comes back. Everything you know about the level arrives that "
              "way, in pieces, and every ping is a loud noise that the creatures in the lair can "
              "hear.\n\n"
              "Each lair has its own shape and its own palette: an abandoned pool, a hospital ward, a "
              "chapel. Kill everything inside it and the exit opens; walk through and the next depth "
              "is harder, with more creatures and, every third level, a boss with horns and five "
              "eyes. You have three lives, a green crate gives one back, and a thrown decoy pulls the "
              "hunt away from you when a corridor is full. The game is our own code: the walls are "
              "cast by hand on a canvas, the creatures are drawn in place, and the voices come from "
              "the browser audio engine, so nothing loads from another server."),
    "meta": ["Horror", "1 player", "3D sonar", "Keyboard or touch"],
    "accent": "#39e6ff",
    "accent2": "#1b1030",
    "controls": ("WASD to move, mouse to look, Space or click to ping, Q to shoot, F or right click "
                 "to throw a decoy, Shift to sneak"),
    "own_tag": "Made by MD Nexa",
    "author": "MD Nexa",
    "license": "MD Nexa",
    "repo": "https://mdnexa.online/play/echo/",
    "category": "horror",
    "score": 4.8,
    "blurb": ("A first-person horror maze in the dark: ping the walls to see them, shoot the "
              "creatures, and stay quiet."),
    "howto": [
        "<b>Ping first.</b> Space or a click sends a sonar ping down the corridors. The walls light up for a second or two, then fade. Use that picture to pick your line.",
        "<b>Shoot what you see.</b> Q fires. The shot kills a hunter and hurts a boss, but the bang carries further than the ping, so shoot once and move.",
        "<b>Sneak when close.</b> Shift makes you slow and quiet. A creature that has not heard you will walk past a still player.",
        "<b>Clear the lair.</b> The exit stays sealed until the last creature is dead. Every third depth adds a boss: five shots, and it does not stop hunting.",
    ],
    "tips": [
        "Ping, then walk the picture you got. A second ping in the same spot costs nothing new and tells the lair exactly where you are.",
        "Walls come back to black after about three seconds. Learn the turn before you reach it, not after.",
        "A thrown decoy (F or right click) lands a few steps ahead and rings there: the hunt turns to the sound, not to you.",
        "Green crates give a life back, up to three. Take them while the corridor is still quiet.",
        "The deeper you go, the more the walls move. A corridor that was open on your last visit can be a dead end now.",
    ],
    "faq": [
        ["Is ECHO free?",
         "Yes. It is our own game, it runs in the browser, and there is no account, no install and no paid level."],
        ["How do I see anything in ECHO?",
         "You do not, except through the sonar. A ping lights the walls within its ring for a moment and then they fade. The creatures show only as eyes until a ping passes over them."],
        ["Does it work on a phone?",
         "Yes. Play it in landscape: the left thumb moves, the right thumb looks, and the buttons at the bottom right send a ping, shoot, or throw a decoy."],
        ["How many levels are there?",
         "As many as you can survive. Each depth is a new maze with more creatures, a boss every third depth, and walls that open as you go deeper. Your best depth is kept in this browser."],
    ],
    "own": True,
    "related": [["/play/night-ward/", "Night Ward"],
                ["/play/almost-there/", "Almost There"],
                ["/play/doom-clone/", "Hell Corridor"],
                ["/play/horror-games/", "Horror games"]],
}

AR_NAME = "إيكو"
AR_BLURB = ("لعبة رعب بالمنظور الأول في متاهة معتمة تمامًا: النبضة الصوتية تكشف الجدران لثانية، "
            "وكل نبضة وكل طلقة تخبر المخلوقات بمكانك. اقتلهم جميعًا ليُفتح المخرج، ثم اهرب أعمق.")
AR_HOW = ("WASD للحركة، والفأرة للنظر، والمسافة أو النقر للنبضة، وQ للتصويب والقتل، وF أو زر "
          "الفأرة الأيمن لرمي طُعم صوتي، وShift للتسلل؛ على الهاتف حرّك بإبهامك الأيسر وانظر "
          "بالأيمن.")


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def game_file():
    """The game itself, kept as one compressed file so it travels in one piece."""
    g = PLAY / "echo" / "game" / "index.html"
    payload = ROOT / "tools" / "echo_game.b64"
    if g.exists() and g.stat().st_size > 20000:
        print("game: present")
        return
    import base64
    import gzip
    data = gzip.decompress(base64.b64decode(payload.read_text(encoding="ascii").strip()))
    g.parent.mkdir(parents=True, exist_ok=True)
    g.write_bytes(data)
    print("game: written", len(data), "bytes")


def horror_copy():
    """The horror hub used to describe one game. It has three now."""
    p = ROOT / "arcade_games" / "genres.py"
    s = p.read_text(encoding="utf-8")
    intro = ('    "horror": (\n'
             '        "Three horror games, and each answers fear a different way: Night Ward puts you in a dark hospital "\n'
             '        "wing with four fuses, a lift that needs all of them and something walking the corridors; Almost "\n'
             '        "There keeps the pressure on; and ECHO takes your eyes away completely, so one sonar ping is all "\n'
             '        "you get before the creatures hear you. Headphones, lights off, and no expectation of finishing "\n'
             '        "on the first try.",\n'
             '        "\u062b\u0644\u0627\u062b \u0623\u0644\u0639\u0627\u0628 \u0631\u0639\u0628\u060c \u0648\u0644\u0643\u0644 \u0648\u0627\u062d\u062f\u0629 \u062c\u0648\u0627\u0628\u0647\u0627 \u0639\u0644\u0649 \u0627\u0644\u062e\u0648\u0641: \u00ab\u062c\u0646\u0627\u062d \u0627\u0644\u0644\u064a\u0644\u00bb \u064a\u0636\u0639\u0643 \u0641\u064a \u062c\u0646\u0627\u062d \u0645\u0633\u062a\u0634\u0641\u0649 \u0645\u0638\u0644\u0645 \u0645\u0639 \u0623\u0631\u0628\u0639\u0629 "\n'
             '        "\u0645\u0635\u0627\u0647\u0631\u060c \u0648\u0645\u0635\u0639\u062f \u0644\u0627 \u064a\u0639\u0645\u0644 \u0625\u0644\u0627 \u0628\u0647\u0627 \u062c\u0645\u064a\u0639\u064b\u0627\u060c \u0648\u0634\u064a\u0621 \u064a\u0645\u0634\u064a \u0641\u064a \u0627\u0644\u0645\u0645\u0631\u0627\u062a\u060c \u0648\u00ab\u0639\u0644\u0649 \u0648\u0634\u0643\u00bb \u062a\u064f\u0628\u0642\u064a \u0627\u0644\u0636\u063a\u0637 \u0645\u0631\u062a\u0641\u0639\u064b\u0627\u060c "\n'
             '        "\u0648\u00ab\u0625\u064a\u0643\u0648\u00bb \u064a\u0633\u0644\u0628\u0643 \u0639\u064a\u0646\u064a\u0643 \u062a\u0645\u0627\u0645\u064b\u0627 \u0641\u0644\u0627 \u062a\u0631\u0649 \u0625\u0644\u0627 \u0628\u0646\u0628\u0636\u0629 \u0635\u0648\u062a\u064a\u0629 \u0648\u0627\u062d\u062f\u0629 \u0642\u0628\u0644 \u0623\u0646 \u062a\u0633\u0645\u0639\u0643 \u0627\u0644\u0645\u062e\u0644\u0648\u0642\u0627\u062a. \u0633\u0645\u0627\u0639\u0627\u062a\u060c "\n'
             '        "\u0648\u0625\u0637\u0641\u0627\u0621 \u0627\u0644\u0623\u0646\u0648\u0627\u0631\u060c \u0648\u0628\u0644\u0627 \u062a\u0648\u0642\u0639 \u0623\u0646 \u062a\u0646\u062c\u0648 \u0645\u0646 \u0623\u0648\u0644 \u0645\u062d\u0627\u0648\u0644\u0629."),\n')
    a = s.find('    "horror": (\n        "One horror')
    if a > 0:
        b = s.find('    "rhythm": (', a)
        if b > a:
            s = s[:a] + intro + s[b:]
    en = ('    "horror": ("Which horror game should I start with?",\n'
          '               "Almost There is the gentlest of the three. Night Ward is a slow crawl through a hospital wing, and ECHO takes the light away completely, so try it after the other two."),\n')
    ar = ('    "horror": ("\u0628\u0623\u064a \u0644\u0639\u0628\u0629 \u0631\u0639\u0628 \u0623\u0628\u062f\u0623\u061f",\n'
          '               "\u00ab\u0639\u0644\u0649 \u0648\u0634\u0643\u00bb \u0627\u0644\u0623\u0644\u0637\u0641 \u0628\u064a\u0646 \u0627\u0644\u062b\u0644\u0627\u062b. \u00ab\u062c\u0646\u0627\u062d \u0627\u0644\u0644\u064a\u0644\u00bb \u0632\u062d\u0641 \u0628\u0637\u064a\u0621 \u0641\u064a \u062c\u0646\u0627\u062d \u0645\u0633\u062a\u0634\u0641\u0649\u060c \u0648\u00ab\u0625\u064a\u0643\u0648\u00bb \u064a\u0646\u0632\u0639 \u0627\u0644\u0636\u0648\u0621 \u0643\u0644\u0647\u060c \u0641\u0627\u0628\u062f\u0623\u0647 \u0628\u0639\u062f\u0647\u0645\u0627."),\n')
    for marker, block in (('    "horror": ("Is Night Ward jumpscare-heavy?', en),
                          ('    "horror": ("\u0647\u0644 \u062c\u0646\u0627\u062d', ar)):
        i = s.find(marker)
        if i > 0:
            j = s.find('    "rhythm": (', i)
            if j > i:
                s = s[:i] + block + s[j:]
    p.write_text(s, encoding="utf-8")
    print("genres.py: horror copy for three games")


COVER = PLAY / "covers" / "echo.jpg"
ART_URL = ("https://www.codebuff.com/api/v1/generate-image/"
           "b161035e-ab0c-44e2-bad7-f7663d7db170.jpg")


def cover():
    """The tile: the game picture alone, 512 by 512, no printed title."""
    from PIL import Image, ImageEnhance, ImageDraw
    if COVER.exists() and COVER.stat().st_size > 8000:
        print("cover: kept")
        return
    try:
        import urllib.request
        req = urllib.request.Request(ART_URL, headers={"User-Agent": "mdnexa-covers/1.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
        import io
        im = Image.open(io.BytesIO(data)).convert("RGB")
        im = im.resize((512, 512), Image.LANCZOS)
        im = ImageEnhance.Contrast(im).enhance(1.06)
        print("cover: downloaded")
    except Exception as e:
        print("cover: download failed, drawing one (%s)" % str(e).splitlines()[0][:80])
        im = Image.new("RGB", (512, 512), (4, 12, 18))
        d = ImageDraw.Draw(im)
        for i in range(24):
            r = 30 + i * 26
            d.ellipse([256 - r, 256 - r, 256 + r, 256 + r], outline=(20, 90 + i, 120 + i), width=1)
        for x in range(0, 512, 32):
            d.line([(x, 0), (256 + (x - 256) * 3, 512)], fill=(12, 60, 80))
        d.ellipse([236, 196, 276, 236], fill=(200, 210, 220))
        for ex, ey in ((228, 210), (284, 210), (256, 246)):
            d.ellipse([ex - 7, ey - 7, ex + 7, ey + 7], fill=(255, 50, 50))
    COVER.parent.mkdir(parents=True, exist_ok=True)
    im.save(COVER, "JPEG", quality=88, optimize=True)
    print("cover:", COVER.stat().st_size, "bytes")


game_file()

# ---------------------------------------------------------------- catalogue
rows = [r for r in json.loads((PLAY / "games.json").read_text(encoding="utf-8"))
        if r["slug"] not in (RETIRE, "echo")]
rows.append(ROW)
write_json(PLAY / "games.json", rows)
print("games.json:", len(rows), "games")

extra = [g for g in json.loads((ROOT / "arcade_games" / "hosted_extra.json").read_text(encoding="utf-8"))
         if g["slug"] != "echo"]
extra.append(ENTRY)
write_json(ROOT / "arcade_games" / "hosted_extra.json", extra)
print("hosted_extra.json:", len(extra), "entries")

# ---------------------------------------------------------------- arabic copy
ap = ROOT / "arcade_games" / "i18n_ar.py"
ar = ap.read_text(encoding="utf-8")
nl = "\r\n" if "\r\n" in ar else "\n"
ar = re.sub(r"\n    '" + RETIRE + r"': \(.*?\),(?=\n)", "", ar, flags=re.S)
if "'echo': (" not in ar:
    block = ("    'echo': (" + nl +
             "        '%s'," % AR_NAME + nl +
             "        '%s'," % AR_BLURB + nl +
             "        '%s')," % AR_HOW + nl)
    ar = ar.replace("GAMES = {" + nl, "GAMES = {" + nl + block.replace("\n", nl), 1)
ap.write_text(ar, encoding="utf-8")
print("i18n_ar.py: echo in, night-circuit out")

# ---------------------------------------------------------------- retire list
for name in ("build_catalog.py", "build_games_sitemap.py"):
    p = ROOT / "tools" / name
    s = p.read_text(encoding="utf-8")
    if RETIRE not in s:
        s = re.sub(r"RETIRED = \{([^}]*)\}", lambda m: "RETIRED = {%s, '%s'}" % (m.group(1).rstrip(), RETIRE), s, count=1)
        p.write_text(s, encoding="utf-8")
        print("retired:", name)

# ---------------------------------------------------------------- own-game copy
bp = ROOT / "arcade_games" / "build_hosted.py"
s = bp.read_text(encoding="utf-8")
if "horror-games" not in s:
    s = s.replace("    'tower': ('tower-defence-games', 'Tower defence games'),\n",
                  "    'tower': ('tower-defence-games', 'Tower defence games'),\n"
                  "    'horror': ('horror-games', 'Horror games'),\n", 1)
if "who = (" not in s:
    s = s.replace(
        "def landing(g):\n    url = '%s/play/%s/' % (BASE, g['slug'])",
        "def landing(g):\n"
        "    url = '%s/play/%s/' % (BASE, g['slug'])\n"
        "    if g.get('own'):\n"
        "        who = ('%s is our own code: every wall, creature and sound in it is made at MD Nexa '\n"
        "               'and served from this site. There is no engine to load and no third-party '\n"
        "               'asset, so nothing comes from another server when you play.' % g['title'])\n"
        "        lic = 'MD Nexa - our own code'\n"
        "    else:\n"
        "        who = (\"%s is %s's work, published under the %s licence. We build it from that \"\n"
        "               'source and serve every file from this site; the licence text and the source '\n"
        "               'link are in <code>play/%s/game/</code>. Nothing is loaded from another '\n"
        "               'server when you play.' % (g['title'], g['author'], g['license'], g['slug']))\n"
        "        lic = '%s - <a href=\"%s\">source</a>' % (g['license'], g['repo'])", 1)
s = re.sub(r"<p>\{g\['title'\]\} is \{g\['author'\]\}'s work,.*?</p>", "<p>{who}</p>", s, flags=re.S)
s = s.replace("{g['license']} - <a href=\"{g['repo']}\">source</a>", "{lic}")
s = re.sub(r"\{g\['title'\]\} is \{g\['author'\]\}'s open-source game,[^\n]*",
           "{g['title']} is {g['author']}, served from this site.", s)
bp.write_text(s, encoding="utf-8")
print("build_hosted.py: own-game copy in")

horror_copy()
cover()

# ---------------------------------------------------------------- delete files
for p in (PLAY / RETIRE, AR / RETIRE):
    if p.exists():
        shutil.rmtree(p)
for f in (PLAY / "covers" / (RETIRE + ".jpg"), ROOT / "arcade_games" / "js" / (RETIRE + ".js")):
    if f.exists():
        f.unlink()
print("night-circuit files removed")

# ---------------------------------------------------------------- rebuild
for cmd, cwd in (("build_hosted.py", "arcade_games"), ("build_catalog.py", "tools"),
                 ("build_arabic.py", "tools"), ("build_genres.py", "tools"),
                 ("build_games_sitemap.py", "tools"), ("add_home_rows.py", "tools")):
    r = subprocess.run([sys.executable, cmd], cwd=str(ROOT / cwd), capture_output=True, text=True)
    tail = ((r.stdout or r.stderr).strip().splitlines() or [""])[-1][:140]
    print("%-22s %d %s" % (cmd, r.returncode, tail))
    if r.returncode:
        print(r.stdout[-2000:], r.stderr[-2000:])
        sys.exit(r.returncode)

# ---------------------------------------------------------------- last links
LINK = re.compile(r'<a\b[^>]*href="[^"]*' + RETIRE + r'[^"]*"[^>]*>.*?</a>', re.S)
for p in ROOT.rglob("*.html"):
    if "/.git" in str(p):
        continue
    t = p.read_text(encoding="utf-8")
    if RETIRE not in t:
        continue
    n = LINK.sub("", t)
    if n != t:
        p.write_text(n, encoding="utf-8")
        print("links removed:", p.relative_to(ROOT))

# the global sitemap still had the two retired URLs: swap them for the new page
sm = ROOT / "sitemap.xml"
if sm.exists():
    t = sm.read_text(encoding="utf-8")
    if RETIRE in t:
        def swap(m):
            blk = m.group(0).replace(RETIRE, "echo")
            return re.sub(r"<lastmod>[^<]*</lastmod>", "<lastmod>2026-12-13</lastmod>", blk)
        t = re.sub(r"  <url>\s*<loc>[^<]*" + RETIRE + r"[^<]*</loc>.*?</url>\n?", swap, t, flags=re.S)
        if "/play/echo/" not in t:
            t = re.sub(r"(  <url>\s*<loc>https://mdnexa.online/(?:ar/)?play/night-circuit[^<]*</loc>.*?</url>)", swap, t, flags=re.S)
        sm.write_text(t, encoding="utf-8")
        print("sitemap.xml: URL swapped")

# the cover manifest lists every file in play/covers/
cm = PLAY / "covers" / "manifest.json"
if cm.exists():
    man = json.loads(cm.read_text(encoding="utf-8"))
    changed = False
    for k, v in man.items():
        if isinstance(v, list):
            if RETIRE in v:
                v.remove(RETIRE); changed = True
            if "echo" not in v:
                v.append("echo"); changed = True
    if changed:
        if isinstance(man.get("total"), int):
            man["total"] = sum(len(v) for v in man.values() if isinstance(v, list))
        write_json(cm, man)
        print("covers manifest updated")

for name in ("urls.txt", "indexnow-payload.json", "play/games-extra.txt"):
    p = ROOT / name
    if not p.exists():
        continue
    t = p.read_text(encoding="utf-8")
    if RETIRE not in t:
        continue
    if p.suffix == ".json":
        data = json.loads(t)
        if isinstance(data, list):
            data = [x for x in data if RETIRE not in json.dumps(x, ensure_ascii=False)]
            write_json(p, data)
        else:
            p.write_text(re.sub(r"[^\n]*" + RETIRE + r"[^\n]*\n?", "", t), encoding="utf-8")
    else:
        p.write_text("".join(l for l in t.splitlines(True) if RETIRE not in l), encoding="utf-8")
    print("cleaned:", name)

left = []
for pat in ("*.html", "*.json", "*.xml", "*.txt"):
    for p in ROOT.rglob(pat):
        s = str(p)
        if "/.git" in s or "/tools/" in s or "/arcade_games/" in s or "/.github/" in s:
            continue
        if RETIRE in p.read_text(encoding="utf-8", errors="ignore"):
            left.append(str(p.relative_to(ROOT)))
print("still mentions:", " ".join(left) or "none")
