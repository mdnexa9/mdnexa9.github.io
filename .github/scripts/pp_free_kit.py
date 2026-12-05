#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Free downloads that live on our own domain, not on a preview host.

Two jobs:

1. Build `downloads/play-upload-kit.zip` - the images Play Console asks for, at
   the exact sizes, as empty templates you can drop your art into. Generated with
   Pillow so the sizes can never drift from the text file inside the zip.
2. Keep the free page honest: its PDF was pointing at a temporary preview host
   that will die. The PDF is copied into `downloads/` once, and the page points
   at our own copy from then on.

Run from the repo root: python3 .github/scripts/pp_free_kit.py
Idempotent: the zip is rebuilt only when its bytes would change (fixed zip
 timestamps), and a failed fetch never deletes a file that is already committed.
"""
import hashlib
import io
import os
import re
import urllib.request
import zipfile

from PIL import Image, ImageDraw

OUT = "downloads"
KIT = os.path.join(OUT, "play-upload-kit.zip")
PDF = os.path.join(OUT, "launch-copy-pack-free.pdf")
PDF_REMOTE = ("https://md-nexa-media-1i6jj1-preview.freebuff.site"
              "/free/launch-copy-pack-free.pdf")
FREE_PAGE = "free/index.html"

INK = (11, 15, 26, 255)
MARK = (255, 255, 255, 255)
GRID = (94, 231, 255, 90)


def plate(size, safe=None, transparent=False):
    """A template: solid plate, a centred mark, optional adaptive safe-zone box."""
    w, h = size if isinstance(size, tuple) else (size, size)
    bg = (0, 0, 0, 0) if transparent else INK
    im = Image.new("RGBA", (w, h), bg)
    d = ImageDraw.Draw(im)
    cx, cy = w / 2, h / 2
    r = min(w, h) * 0.19
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=MARK)
    r2 = r * 0.42
    d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=(0, 0, 0, 0))
    if safe:
        canvas, zone = safe
        half = zone * (w / canvas) / 2
        d.rectangle([cx - half, cy - half, cx + half, cy + half],
                    outline=GRID, width=max(1, w // 256))
    return im


def readme():
    return """PLAY UPLOAD KIT - MD Nexa (free, no email)

Everything here is a TEMPLATE at the size Play Console actually asks for.
Drop your art into the file, keep the canvas size, export as written below.

REQUIRED ON EVERY LISTING
  store/icon-512.png         512 x 512      32-bit PNG, alpha allowed, max 1024 KB
  store/feature-1024x500.png 1024 x 500     JPEG or 24-bit PNG, NO alpha
  screenshots/               320-3840 px    2 to 8 files, JPEG or 24-bit PNG, no alpha

LAUNCHER ICONS (res/mipmap-*)
  mipmap-mdpi/ic_launcher.png      48 x 48
  mipmap-hdpi/ic_launcher.png      72 x 72
  mipmap-xhdpi/ic_launcher.png     96 x 96
  mipmap-xxhdpi/ic_launcher.png   144 x 144
  mipmap-xxxhdpi/ic_launcher.png  192 x 192

ADAPTIVE ICON (API 26+)
  adaptive/foreground-432.png  108dp canvas; keep art inside the middle 72dp
                               (the cyan box is the 72dp safe zone)
  adaptive/background-432.png  solid or gradient plate

WEB / PWA
  web/apple-touch-icon-180.png   180 x 180, flattened (iOS ignores transparency)
  web/icon-192.png               192 x 192
  web/icon-512.png               512 x 512
  web/maskable-512.png           512 x 512, art inside the middle 80%

WHAT GETS REJECTED
  - alpha on the feature graphic or a screenshot
  - a 1024 store icon (the store icon is 512)
  - rounded corners or a drop shadow drawn into the 512 (Play masks it again)
  - a screenshot ratio Play has to crop

Sizes change. The upload field in Play Console is the authority, not this file.
Checked 5 December 2026. MIT - mdnexa.online
"""


def sizes_txt():
    return """width height file
512 512 store/icon-512.png
1024 500 store/feature-1024x500.png
48 48 mipmap-mdpi/ic_launcher.png
72 72 mipmap-hdpi/ic_launcher.png
96 96 mipmap-xhdpi/ic_launcher.png
144 144 mipmap-xxhdpi/ic_launcher.png
192 192 mipmap-xxxhdpi/ic_launcher.png
432 432 adaptive/foreground-432.png
432 432 adaptive/background-432.png
180 180 web/apple-touch-icon-180.png
192 192 web/icon-192.png
512 512 web/icon-512.png
512 512 web/maskable-512.png
"""


def build_zip():
    files = []

    def add(im, name, alpha):
        buf = io.BytesIO()
        (im if alpha else im.convert("RGB")).save(buf, "PNG")
        files.append((name, buf.getvalue()))

    add(plate(512), "store/icon-512.png", True)
    add(plate((1024, 500)), "store/feature-1024x500.png", False)
    for folder, size in (("mipmap-mdpi", 48), ("mipmap-hdpi", 72), ("mipmap-xhdpi", 96),
                         ("mipmap-xxhdpi", 144), ("mipmap-xxxhdpi", 192)):
        add(plate(size), "%s/ic_launcher.png" % folder, True)
    add(plate(432, safe=(108, 72), transparent=True), "adaptive/foreground-432.png", True)
    add(plate(432), "adaptive/background-432.png", True)
    add(plate(180), "web/apple-touch-icon-180.png", False)
    add(plate(192), "web/icon-192.png", True)
    add(plate(512), "web/icon-512.png", True)
    add(plate(512), "web/maskable-512.png", True)

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        def put(name, data):
            # Fixed timestamps: the same input must produce the same bytes, or
            # every build commits a zip that differs only in its clock.
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 5, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data)

        for name, data in files:
            put(name, data)
        put("screenshots/PUT-SCREENSHOTS-HERE.txt",
            "Phone screenshots go here: 2 to 8 files, every side between 320 and 3840 px.\n"
            "JPEG or 24-bit PNG, no alpha, 8 MB each at most.\n")
        put("README.txt", readme())
        put("sizes.txt", sizes_txt())
        put("LICENSE.txt", "MIT. Templates and text: MD Nexa, 2026. mdnexa.online\n")
    return buf.getvalue()


def save_if_changed(path, data):
    if os.path.exists(path):
        with open(path, "rb") as fh:
            if fh.read() == data:
                return False
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data)
    return True


def fetch_pdf():
    """Copy the launch-copy PDF onto our domain once. Never delete a good copy."""
    if os.path.exists(PDF) and os.path.getsize(PDF) > 2000:
        return False
    headers = {
        "User-Agent": ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                       "(KHTML, like Gecko) Chrome/126 Safari/537.36"),
        "Referer": "https://mdnexa.online/free/",
    }
    try:
        req = urllib.request.Request(PDF_REMOTE, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as r:
            data = r.read()
    except Exception as exc:  # the preview host is temporary; the build must not die
        print("pdf fetch skipped:", exc)
        return False
    if not data.startswith(b"%PDF"):
        print("pdf fetch returned something that is not a PDF")
        return False
    os.makedirs(os.path.dirname(PDF), exist_ok=True)
    with open(PDF, "wb") as fh:
        fh.write(data)
    print("pdf saved:", len(data), "bytes")
    return True


CARD = """
  <div class="kit">
    <span class="kicker">Free · no email · ZIP</span>
    <h2 style="margin:20px 0 10px">Play Upload Kit — every image, at the right size</h2>
    <p class="lede">The 512 store icon, the 1024×500 feature graphic, five launcher mipmaps, the 108dp
    adaptive icon with its 72dp safe zone, and the four web icons — as empty templates at the exact
    pixel sizes, with the rejection list inside. Drop your art in, keep the canvas, export.</p>
    <div class="row">
      <a class="btn" href="/downloads/play-upload-kit.zip" download>Download the kit (ZIP, 13 templates)</a>
      <a class="btn ghost" href="/tools/app-assets/">Or generate them from one image</a>
    </div>
    <p class="small">Sizes change. The upload field in Play Console is the authority — this kit is the
    checklist we run, checked 5 December 2026.</p>
  </div>
"""


def patch_free_page():
    if not os.path.exists(FREE_PAGE):
        return
    with open(FREE_PAGE, encoding="utf-8") as fh:
        text = fh.read()
    out = text.replace(PDF_REMOTE, "/downloads/launch-copy-pack-free.pdf")
    out = out.replace("ZIP, 13 files", "ZIP, 13 templates")
    # The page pings a preview host that no longer answers; a dead beacon is just
    # a failed request in every visitor's console.
    out = re.sub(r'<script>\s*\(function\(\)\{.*?freebuff\.site.*?</script>\n?', '', out, flags=re.S)
    if "/downloads/play-upload-kit.zip" not in out:
        anchor = ('  <p class="small">The same text is below, so you can read it without '
                  'downloading anything.</p>\n')
        if anchor in out:
            out = out.replace(anchor, anchor + CARD, 1)
    if out == text:
        return
    with open(FREE_PAGE, "w", encoding="utf-8") as fh:
        fh.write(out)
    print("page updated:", FREE_PAGE)


def main():
    data = build_zip()
    if save_if_changed(KIT, data):
        print("kit written: %d bytes, sha %s" % (len(data), hashlib.sha256(data).hexdigest()[:12]))
    else:
        print("kit unchanged: %d bytes" % len(data))
    fetch_pdf()
    patch_free_page()


if __name__ == "__main__":
    main()
