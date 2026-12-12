#!/usr/bin/env python3
"""Add game 1 of five: Sunset Drive (jakesgordon/javascript-racer, MIT).

Downloads the upstream source at run time, copies the runnable files into
play/sunset-drive/game/, writes the catalogue row, the English page entry,
the Arabic entry, and rebuilds the pages. Nothing is fetched at play time.
"""
import io, json, os, pathlib, shutil, subprocess, sys, tarfile, urllib.request

ROOT = pathlib.Path(os.environ.get("REPO_ROOT") or pathlib.Path(__file__).resolve().parents[2])
SLUG, REPO, BRANCH = "sunset-drive", "jakesgordon/javascript-racer", "master"
TMP = pathlib.Path("/tmp/g1")

# ---- 1. upstream files ----
if TMP.exists():
    shutil.rmtree(TMP)
TMP.mkdir(parents=True)
with urllib.request.urlopen("https://codeload.github.com/%s/tar.gz/refs/heads/%s" % (REPO, BRANCH), timeout=300) as r:
    blob = r.read()
with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as t:
    t.extractall(TMP)
src = next(TMP.iterdir())

dst = ROOT / "play" / SLUG / "game"
if dst.exists():
    shutil.rmtree(dst)
dst.mkdir(parents=True)
shutil.copy(src / "v4.final.html", dst / "index.html")
for f in ("common.css", "common.js", "stats.js"):
    shutil.copy(src / f, dst / f)
shutil.copytree(src / "images", dst / "images")
(dst / "music").mkdir()
shutil.copy(src / "music" / "racer.mp3", dst / "music" / "racer.mp3")
shutil.copy(src / "LICENSE", dst / "LICENSE.txt")
(dst / "SOURCE.md").write_text(
    "# Sunset Drive\n\nUpstream: https://github.com/%s (Jake Gordon and contributors)\n\n"
    "Licence: MIT. The full text is in LICENSE.txt next to this file.\n\n"
    "Nothing loads from another site at run time: the play page frames this folder.\n\n"
    "Change from upstream: the page is renamed index.html and only the mp3 track is\n"
    "kept, because the ogg of the same track doubles the download.\n" % REPO, encoding="utf-8")
print("files copied")

# ---- 2. catalogue row ----
p = ROOT / "play" / "games.json"
rows = [r for r in json.loads(p.read_text(encoding="utf-8")) if r["slug"] != SLUG]
rows.append({
    "title": "Sunset Drive", "slug": SLUG, "url": "/play/%s/" % SLUG,
    "license": "MIT", "license_full": "MIT - Jake Gordon and contributors",
    "repo": "https://github.com/%s" % REPO, "author": "Jake Gordon and contributors",
    "category": "racing", "score": 4.5,
    "blurb": ("A pseudo-3D road that never ends: three lanes, hills, curves and a pale sun over the "
              "sea. Open source, MIT licensed, served from this site."),
    "own": False})
p.write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("games.json:", len(rows))

# ---- 3. English page entry ----
ENTRY = '''    {
        'slug': 'sunset-drive',
        'ld_genre': ['Racing', 'Driving'],
        'title': 'Sunset Drive',
        'meta_title': 'Sunset Drive - free endless road racer in the browser | MD Nexa',
        'desc': ('Sunset Drive is a free open-source road racer: an endless coast road, three lanes, '
                 'hills and curves, and a clock that keeps taking. Pass the traffic, keep your speed up '
                 'and beat your own best run. No install, no account.'),
        'og_title': 'Sunset Drive - one road, one sun, one long way home',
        'og_desc': 'The open-source pseudo-3D racer, served from this site. Pick a lane and hold the throttle.',
        'kicker': 'Racing - endless road - keyboard, touch or pad',
        'tagline': ('The road rolls under you, the hills come and go, and the traffic is slower than you '
                    'are. The only question is how long you can keep the speed.'),
        'about': ('Sunset Drive is a pseudo-3D racer drawn with plain JavaScript: the road is a strip '
                  'that bends and rises, the trees and poles slide past to sell the speed, and every car '
                  'you pass is one simple sprite at a different distance. There is no track to load and '
                  'no level to unlock, only one coast road with hills, curves and traffic, and a timer '
                  'that never stops asking for more.\\n\\n'
                  'Jake Gordon wrote the game as a study of the old arcade racers and published the code '
                  'under the MIT licence. We build it from that source and serve every file from this '
                  'site, so nothing comes from another server when you play.'),
        'meta': ['Racing', '1 player', 'Endless road', 'Keyboard or touch'],
        'accent': '#ff8a5c',
        'accent2': '#2b1a4a',
        'controls': 'Arrow keys or A and D to steer, Up to speed up, touch pad on a phone',
        'own_tag': 'Open source - MIT',
        'howto': [
            '<b>Stay in a lane.</b> The arrow keys or A and D move you across the road. Short taps work better than long presses at speed.',
            '<b>Pass, do not bump.</b> Every car you touch costs speed and time. Look far up the road and move early.',
            '<b>Keep the throttle down.</b> Speed is the score. The timer punishes a slow run, so a clean fast line beats a careful crawl.',
            '<b>Read the hills.</b> On a crest the road hides what comes next. Ease off the steering and let the road straighten.',
        ],
        'tips': [
            'Traffic sits in the same three lanes. If the middle is blocked, the outside lane is usually clear one car later.',
            'A curve is easier at speed than a wobble: pick your lane before the bend and hold it.',
            'A long fast stretch gives time back. A clean minute beats three risky passes.',
            'On a phone the game draws a touch pad under the screen, so you do not need a keyboard.',
        ],
        'faq': [
            ('How do I play Sunset Drive?',
             'Steer with the arrow keys or A and D, hold Up to go faster, and pass the traffic without touching it. The timer only stops when you do. A phone gets an on-screen pad.'),
            ('Who created Sunset Drive?',
             'Jake Gordon wrote the original and published it under the MIT licence. This page runs that source from this site, with the licence text in play/sunset-drive/game/.'),
            ('Is it free, and is there a catch?',
             'It is free with no catch: no account, no ads inside the game, no download and no paid track. The MIT licence lets this site host it as long as the copyright notice stays with the code.'),
            ('Does my progress save?',
             'The game keeps its own best run in this browser. Nothing is sent to us, and clearing site data clears the score.'),
        ],
        'author': 'Jake Gordon and contributors',
        'license': 'MIT',
        'repo': 'https://github.com/jakesgordon/javascript-racer',
        'category': 'racing',
        'score': 4.5,
        'blurb': 'A pseudo-3D road that never ends: three lanes, hills, curves and a pale sun over the sea.',
    },
'''

bp = ROOT / "arcade_games" / "build_hosted.py"
s = bp.read_text(encoding="utf-8")
if "sunset-drive" not in s:
    s = s.rstrip()
    assert s.endswith("main()")
    head, tail = s.rsplit("if __name__ == '__main__':", 1)
    s = (head.rstrip() + "\n\nEXTRA = [" + ENTRY + "]\n\nGAMES.extend(EXTRA)\n"
         "RELATED['sunset-drive'] = [('/play/night-circuit/', 'Night Circuit'), ('/play/rainline/', 'Rainline')]\n\n"
         "if __name__ == '__main__':" + tail)
if "'racing': ('racing-games'" not in s:
    s = s.replace("    'tycoon': ('tycoon-games', 'Tycoon games'),\n}",
                  "    'tycoon': ('tycoon-games', 'Tycoon games'),\n"
                  "    'racing': ('racing-games', 'Racing games'),\n"
                  "    'platform': ('platform-games', 'Platform games'),\n"
                  "    'runner': ('runner-games', 'Runner games'),\n}", 1)
if "class=\"facts\"" not in s:
    s = s.replace('<h2 style="margin-top:22px">How to play</h2>',
                  '<h2 style="margin-top:22px">How to play {g[\'title\']}?</h2>', 1)
    s = s.replace("""      <ul>
        {howto}
      </ul>
    </section>""",
                  """      <ul>
        {howto}
      </ul>
      <h2 style="margin-top:22px">Who created {g['title']}?</h2>
      <p>{g['title']} is {g['author']}'s work, published under the {g['license']} licence. We build it
      from that source and serve every file from this site; the licence text and the source link are in
      <code>play/{g['slug']}/game/</code>. Nothing is loaded from another server when you play.</p>
      <table class="facts" style="width:100%;border-collapse:collapse;margin-top:14px;font-size:13.5px">
        <tr><th style="text-align:start;padding:6px 10px;color:#8d8ab0">Controls</th><td style="padding:6px 10px">{g.get('controls') or g['kicker']}</td></tr>
        <tr><th style="text-align:start;padding:6px 10px;color:#8d8ab0">Devices</th><td style="padding:6px 10px">Phone, tablet and desktop</td></tr>
        <tr><th style="text-align:start;padding:6px 10px;color:#8d8ab0">Genre</th><td style="padding:6px 10px">{CAT[g['category']][1]}</td></tr>
        <tr><th style="text-align:start;padding:6px 10px;color:#8d8ab0">Made by</th><td style="padding:6px 10px">{g['author']}</td></tr>
        <tr><th style="text-align:start;padding:6px 10px;color:#8d8ab0">Licence</th><td style="padding:6px 10px">{g['license']} - <a href="{g['repo']}">source</a></td></tr>
      </table>
    </section>""", 1)
    s = s.replace("    <h2>Questions</h2>", "    <h2>Questions about {g['title']}</h2>", 1)
    s = s.replace("<span class=\"tag\">{g['own_tag']}</span>",
                  "<span class=\"tag\">{g.get('own_tag') or g['license'] + ' licensed'}</span>")
    s = s.replace("<s>{g['own_tag']}</s>", "<s>{g.get('own_tag') or g['license'] + ' licensed'}</s>")
    s = s.replace("{g['controls']}", "{g.get('controls') or g['kicker']}")
bp.write_text(s, encoding="utf-8")
print("page builder patched")

# ---- 4. Arabic entry ----
ap = ROOT / "arcade_games" / "i18n_ar.py"
ar = open(ap, encoding="utf-8", newline="").read()
if "'sunset-drive'" not in ar:
    nl = "\r\n" if "\r\n" in ar else "\n"
    block = (
        "    'sunset-drive': (\n"
        "        'درايف الغروب',\n"
        "        'سباق طريق لا ينتهي بمنظور شبه ثلاثي الأبعاد: ثلاثة مسارات، تلال ومنحنيات، وشمس باهتة فوق البحر. "
        "مرّ بالسيارات بأقصى سرعة قبل أن ينفد الوقت. مفتوحة المصدر برخصة MIT ومستضافة هنا.',\n"
        "        'الأسهم أو A و D للتوجيه، وUp للسرعة؛ على الهاتف استخدم لوحة اللمس أسفل الشاشة.'),\n")
    ar = ar.replace("GAMES = {" + nl, "GAMES = {" + nl + block.replace("\n", nl), 1)
    with open(ap, "w", encoding="utf-8", newline="") as f:
        f.write(ar)
    print("arabic entry added")

for cmd, cwd in (("build_hosted.py", "arcade_games"), ("build_arabic.py", "tools"), ("build_catalog.py", "tools")):
    r = subprocess.run([sys.executable, cmd], cwd=str(ROOT / cwd), capture_output=True, text=True)
    print(cmd, r.returncode, ((r.stderr or r.stdout).strip().splitlines() or [""])[-1][:120])
    if r.returncode:
        sys.exit(r.returncode)
