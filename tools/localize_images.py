#!/usr/bin/env python3
"""Download every external <img> used by the site and host it locally.

The images are saved byte-for-byte (same content, same format) under
assets/mirror/ and the HTML/CSS references are swapped to the local path.
Run again safely: already-local references are untouched.
"""
import hashlib
import pathlib
import re
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP = ("shots/", "build/", ".git/", "store-listings/", ".product-source/", "assets/mirror/")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
EXT = {"image/png": ".png", "image/jpeg": ".jpg", "image/jpg": ".jpg", "image/webp": ".webp", "image/gif": ".gif", "image/svg+xml": ".svg"}


def is_processed(p):
    s = str(p.relative_to(ROOT)).replace("\\", "/")
    return s.startswith(SKIP)


def files():
    for ext in ("*.html", "*.css"):
        for f in ROOT.rglob(ext):
            if not is_processed(f):
                yield f


def main():
    urls = set()
    for f in files():
        t = f.read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(r'<img\b[^>]*?\bsrc="(https://[^"]+)"', t):
            if "mdnexa.online" not in m.group(1):
                urls.add(m.group(1))
    print(len(urls), "external image urls")
    dest = ROOT / "assets" / "mirror"
    dest.mkdir(parents=True, exist_ok=True)
    mapping = {}
    for u in sorted(urls):
        req = urllib.request.Request(u, headers={"User-Agent": UA})
        r = urllib.request.urlopen(req, timeout=30)
        data = r.read()
        ct = (r.headers.get("content-type") or "").split(";")[0].strip().lower()
        ext = EXT.get(ct) or (pathlib.Path(u.split("?")[0]).suffix or ".png")
        name = "img-" + hashlib.sha1(data).hexdigest()[:10] + ext
        (dest / name).write_bytes(data)
        mapping[u] = "/assets/mirror/" + name
    changed = 0
    for f in files():
        t = f.read_text(encoding="utf-8", errors="ignore")
        t2 = t
        for u, local in mapping.items():
            if u in t2:
                t2 = t2.replace(u, local)
        if t2 != t:
            f.write_text(t2, encoding="utf-8")
            changed += 1
    print("files updated:", changed, "| mirror files:", len(mapping))
    return 0


if __name__ == "__main__":
    sys.exit(main())
