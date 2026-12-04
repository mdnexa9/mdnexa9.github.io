#!/usr/bin/env python3
"""One-shot: put the Play Launch Kit into both catalogue pages and the sitemap.

Idempotent. Fails loudly instead of guessing if an anchor is missing, so a
half-patched page can never be pushed.
"""
import subprocess
import sys

EN = "products/index.html"
AR = "ar/products/index.html"
SITEMAP = "sitemap.xml"

CARD_EN = '''<a class="pitem" data-t="kit" data-name="play launch kit android webview wrapper html5 game google play nexafair gumroad" href="/play/launch-kit/">
<div class="thumb soon"><b>KIT</b><span>$19 · play the demo</span></div>
<div class="body"><p class="meta">Kit · Android</p><h3>Play Launch Kit</h3><p>A single-activity Android wrapper that turns a folder of HTML5 files into a Play-ready app, with a demo game you can play right now — offline, no build step.</p><p class="price">$19 <em>one time · commercial licence</em></p></div>
</a>
'''

CARD_AR = '''<a class="pitem" data-t="kit" data-name="حزمة الإطلاق أندرويد webview html5 لعبة جوجل بلاي gumroad" href="/play/launch-kit/">
<div class="thumb soon"><b>حزمة</b><span>١٩ دولاراً · جرّب اللعبة</span></div>
<div class="body"><p class="meta">حزمة · أندرويد</p><h3>حزمة إطلاق اللعبة</h3><p>غلاف أندرويد بنشاط واحد يحوّل مجلد ملفات HTML5 إلى تطبيق جاهز لجوجل بلاي، ومعه لعبة تجريبية تعمل بلا تنزيل وبلا خادم.</p><p class="price">١٩ دولاراً <em>دفعة واحدة · ترخيص تجاري</em></p></div>
</a>
'''

EN_REPS = [
    ("<span>12 products</span>", "<span>13 products</span>"),
    ("All 12<", "All 13<"),
    ("three source products and a free audit", "four source products and a free audit"),
]

AR_REPS = [
    ("<span>١٢ منتجاً</span>", "<span>١٣ منتجاً</span>"),
    ("الكل ١٢<", "الكل ١٣<"),
    ("وثلاثة منتجات كود مصدر", "وأربعة منتجات كود مصدر"),
]

GRID_END = '</div>\n<p class="empty-state"'


def patch(path, reps, card):
    with open(path, encoding="utf-8") as fh:
        s = fh.read()
    if "/play/launch-kit/" in s:
        print(path + ": card already there, skipping")
        return False
    for old, new in reps:
        if old not in s:
            sys.exit("FAILED: anchor not found in " + path + ": " + old)
        s = s.replace(old, new, 1)
    if GRID_END not in s:
        sys.exit("FAILED: grid end not found in " + path)
    s = s.replace(GRID_END, card + GRID_END, 1)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(s)
    print(path + ": patched")
    return True


def sitemap():
    with open(SITEMAP, encoding="utf-8") as fh:
        s = fh.read()
    add = []
    if "play/launch-kit" not in s:
        add.append("<url><loc>https://mdnexa.online/play/launch-kit/</loc><lastmod>2026-12-04</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>")
    if "articles/browser-game-portals" not in s:
        add.append("<url><loc>https://mdnexa.online/articles/browser-game-portals/</loc><lastmod>2026-12-03</lastmod><changefreq>monthly</changefreq><priority>0.7</priority></url>")
    if not add:
        print("sitemap: nothing to add")
        return False
    if "</urlset>" not in s:
        sys.exit("FAILED: no </urlset> in sitemap.xml")
    s = s.replace("</urlset>", "\n".join(add) + "\n</urlset>", 1)
    with open(SITEMAP, "w", encoding="utf-8") as fh:
        fh.write(s)
    print("sitemap: " + str(len(add)) + " url(s) added")
    return True


def run(*args):
    r = subprocess.run(args, capture_output=True, text=True)
    print("$", " ".join(args), "->", r.returncode)
    if r.stdout.strip():
        print(r.stdout.strip())
    if r.returncode != 0:
        print(r.stderr.strip())
        sys.exit("command failed: " + " ".join(args))
    return r


changed = False
changed |= patch(EN, EN_REPS, CARD_EN)
changed |= patch(AR, AR_REPS, CARD_AR)
changed |= sitemap()

if not changed:
    print("nothing changed")
    sys.exit(0)

run("git", "config", "user.name", "mdnexa9")
run("git", "config", "user.email", "mdnexa9@gmail.com")
run("git", "add", "-A")
run("git", "commit", "-m", "Add Play Launch Kit to both catalogues and the sitemap")
for attempt in range(4):
    r = subprocess.run(["git", "push"], capture_output=True, text=True)
    if r.returncode == 0:
        print("pushed")
        sys.exit(0)
    print("push attempt " + str(attempt + 1) + " failed:")
    print(r.stderr.strip())
    subprocess.run(["git", "pull", "--rebase", "--no-edit"], capture_output=True, text=True)
sys.exit("push failed after retries")
