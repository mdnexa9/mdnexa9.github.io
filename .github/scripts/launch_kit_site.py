#!/usr/bin/env python3
"""Put the Play Launch Kit into the catalogue, both store pages and the sitemap.

Idempotent: every step skips a page that already carries the block, and fails
loudly instead of guessing when an anchor is missing.
"""
import subprocess
import sys

EN = "products/index.html"
AR = "ar/products/index.html"
STORE_EN = "store/index.html"
STORE_AR = "ar/store/index.html"
SITEMAP = "sitemap.xml"

CARD_EN = '''<a class="pitem" data-t="kit" data-name="play launch kit android webview wrapper html5 game google play gumroad" href="/play/launch-kit/">
<div class="thumb soon"><b>KIT</b><span>$19 · play the demo</span></div>
<div class="body"><p class="meta">Kit · Android</p><h3>Play Launch Kit</h3><p>A single-activity Android wrapper that turns a folder of HTML5 files into a Play-ready app, with a demo game you can play right now — offline, no build step.</p><p class="price">$19 <em>one time · commercial licence</em></p></div>
</a>
'''

CARD_AR = '''<a class="pitem" data-t="kit" data-name="حزمة الإطلاق أندرويد webview html5 لعبة جوجل بلاي gumroad" href="/play/launch-kit/">
<div class="thumb soon"><b>حزمة</b><span>١٩ دولاراً · جرّب اللعبة</span></div>
<div class="body"><p class="meta">حزمة · أندرويد</p><h3>حزمة إطلاق اللعبة</h3><p>غلاف أندرويد بنشاط واحد يحوّل مجلد ملفات HTML5 إلى تطبيق جاهز لجوجل بلاي، ومعه لعبة تجريبية تعمل بلا تنزيل وبلا خادم.</p><p class="price">١٩ دولاراً <em>دفعة واحدة · ترخيص تجاري</em></p></div>
</a>
'''

STORE_EN = '''<section class="blk" id="play-launch-kit">
  <div class="wrap">
    <p class="eyebrow"><i></i>New — the Android path</p>
    <div class="prod">
      <div class="shot">
        <div class="storecover">
          <img src="https://public-files.gumroad.com/qq74wn05bh21o0urf6nonh5nl86" width="1280" height="720" loading="lazy" alt="Play Launch Kit cover: a phone running an HTML5 lane game">
        </div>
      </div>
      <div>
        <div class="appname">
          <div>
            <h3>Play Launch Kit</h3>
            <p class="tag">Android wrapper · demo game · v1.0</p>
          </div>
        </div>
        <p>Your game already runs in a browser. This puts it on the phone: one activity, one WebView, one local game, built into the APK itself with no Capacitor, no Node and no server to keep alive. The demo game it ships with is playable on this site before you pay anything.</p>
        <ul class="tags">
          <li>$19 one time</li>
          <li>Android Studio project</li>
          <li>Play the demo first</li>
          <li>Commercial licence</li>
        </ul>
        <div class="buyrow">
          <div class="price"><b>$19</b><span>one time · instant download</span></div>
          <a class="btn" href="https://nexa1.gumroad.com/l/play-launch-kit">Buy on Gumroad</a>
        </div>
        <p class="fineprint">Try it before you pay: <a class="link" href="/play/launch-kit/">play the demo game in your browser</a>, no download and no account. 30-day refund, reply to the receipt and you keep the files.</p>
      </div>
    </div>
  </div>
</section>

'''

STORE_AR = '''<section class="blk" id="play-launch-kit">
  <div class="wrap">
    <p class="eyebrow"><i></i>جديد — طريق أندرويد</p>
    <div class="prod">
      <div class="shot">
        <div class="storecover">
          <img src="https://public-files.gumroad.com/qq74wn05bh21o0urf6nonh5nl86" width="1280" height="720" loading="lazy" alt="غلاف حزمة إطلاق اللعبة: هاتف يشغّل لعبة مسارات HTML5">
        </div>
      </div>
      <div>
        <div class="appname">
          <div>
            <h3>حزمة إطلاق اللعبة</h3>
            <p class="tag">غلاف أندرويد · لعبة تجريبية · الإصدار ١٫٠</p>
          </div>
        </div>
        <p>لعبتك تعمل في المتصفح بالفعل. هذه الحزمة تنقلها إلى الهاتف: نشاط واحد، وشاشة عرض واحدة، ولعبة محلية واحدة تعمل من داخل ملف التطبيق نفسه، بلا Capacitor وبلا Node وبلا خادم تبقيه حياً. واللعبة التجريبية التي تأتي معها تلعبها على هذا الموقع قبل أن تدفع شيئاً.</p>
        <ul class="tags">
          <li>١٩ دولاراً دفعة واحدة</li>
          <li>مشروع أندرويد ستوديو كامل</li>
          <li>جرّب اللعبة أولاً</li>
          <li>ترخيص تجاري</li>
        </ul>
        <div class="buyrow">
          <div class="price"><b>١٩ دولاراً</b><span>دفعة واحدة · تحميل فوري</span></div>
          <a class="btn" href="https://nexa1.gumroad.com/l/play-launch-kit">اشترِ من Gumroad</a>
        </div>
        <p class="fineprint">جرّبها قبل الدفع: <a class="link" href="/play/launch-kit/">العب اللعبة التجريبية في متصفحك</a>، بلا تنزيل وبلا حساب. استرجاع ٣٠ يوماً، ردّ على الإيصال وتحتفظ بالملفات.</p>
      </div>
    </div>
  </div>
</section>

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


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write(path, s):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(s)


def patch_catalogue(path, reps, card):
    s = read(path)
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
    write(path, s)
    print(path + ": catalogue patched")
    return True


def patch_store(path, block):
    s = read(path)
    if 'id="play-launch-kit"' in s:
        print(path + ": store section already there, skipping")
        return False
    anchors = ['<section class="blk" id="launch-audit">', '<section class="blk alt" id="launch-audit">', '</main>']
    for anchor in anchors:
        if anchor in s:
            s = s.replace(anchor, block + anchor, 1)
            write(path, s)
            print(path + ": store section added before " + anchor)
            return True
    sys.exit("FAILED: no anchor in " + path)


def sitemap():
    s = read(SITEMAP)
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
    write(SITEMAP, s)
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
changed |= patch_catalogue(EN, EN_REPS, CARD_EN)
changed |= patch_catalogue(AR, AR_REPS, CARD_AR)
changed |= patch_store(STORE_EN, STORE_EN) if False else patch_store(STORE_EN, STORE_EN_BLOCK)
changed |= patch_store(STORE_AR, STORE_AR_BLOCK)
changed |= sitemap()

if not changed:
    print("nothing changed")
    sys.exit(0)

run("git", "config", "user.name", "mdnexa9")
run("git", "config", "user.email", "mdnexa9@gmail.com")
run("git", "add", "-A")
run("git", "commit", "-m", "Add the Play Launch Kit to both store pages")
for attempt in range(4):
    r = subprocess.run(["git", "push"], capture_output=True, text=True)
    if r.returncode == 0:
        print("pushed")
        sys.exit(0)
    print("push attempt " + str(attempt + 1) + " failed:")
    print(r.stderr.strip())
    subprocess.run(["git", "pull", "--rebase", "--no-edit"], capture_output=True, text=True)
sys.exit("push failed after retries")
