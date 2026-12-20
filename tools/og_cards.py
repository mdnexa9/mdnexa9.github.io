#!/usr/bin/env python3
"""Build 1200x630 social share cards for every page and rewrite og/twitter tags.

Fixes the cropped thumbnails on Bluesky, itch, Facebook, X and every other
link preview:
  * one master card from the brand cover found on X (assets/brand-cover.jpg),
    with the N mark found on X / Facebook (assets/brand-mark.jpg);
  * one branded 1200x630 card per game / product cover, so a square 512
    cover is never cropped by a 1.91:1 slot.

Run:  python3 tools/og_cards.py          # build + rewrite tags
      python3 tools/og_cards.py --check  # verify every target exists
"""
import collections
import hashlib
import json
import pathlib
import re
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://mdnexa.online/"
OUT = ROOT / "assets" / "og"
W, H = 1200, 630
FONT_BOLD = ROOT / "play/hextris/game/style/fonts/Exo2-SemiBold.otf"
FONT_REG = ROOT / "play/hextris/game/style/fonts/Exo2-Regular.otf"
MARK = ROOT / "assets" / "brand-mark.jpg"
COVER = ROOT / "assets" / "brand-cover.jpg"
MASTER = ROOT / "assets" / "og-card-v5.jpg"
MASTER_URL = BASE + "assets/og-card-v5.jpg"

SKIP = ("shots/", "build/", "store-listings/", ".product-source/", "site/", "node_modules/", ".git/")
GENERIC = (
    "assets/og-card-v4.jpg", "assets/og-card-v3.png", "assets/og-card-v2.png",
    "assets/og-card.png", "assets/og-image.jpg", "assets/og-cover.jpg",
    "assets/og-card-v5.jpg",
)


def is_site_file(f):
    rel = str(f.relative_to(ROOT)).replace("\\", "/")
    return not rel.startswith(SKIP)


def html_files():
    for f in sorted(ROOT.rglob("*.html")):
        if is_site_file(f):
            yield f


def font(size, bold=True):
    return ImageFont.truetype(str(FONT_BOLD if bold else FONT_REG), size)


def rounded_mask(size, radius):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    return m


def cover_crop(im, w, h):
    s = max(w / im.width, h / im.height)
    im2 = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    x = (im2.width - w) // 2
    y = (im2.height - h) // 2
    return im2.crop((x, y, x + w, y + h))


def gradient_text(canvas, xy, text, fnt, c1, c2):
    bbox = fnt.getbbox(text)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    mask = Image.new("L", (tw + 8, th + 8), 0)
    ImageDraw.Draw(mask).text((4 - bbox[0], 4 - bbox[1]), text, font=fnt, fill=255)
    grad = Image.new("RGB", mask.size)
    gd = ImageDraw.Draw(grad)
    for x in range(mask.size[0]):
        t = x / max(1, mask.size[0])
        gd.line([(x, 0), (x, mask.size[1])], fill=tuple(round(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)))
    canvas.paste(grad, (int(xy[0]) - 4, int(xy[1]) - 4), mask)


def wrap(draw, text, fnt, max_w, max_lines=3):
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
            if len(lines) == max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    if lines and " ".join(lines) != text:
        last = lines[-1]
        while draw.textlength(last + "…", font=fnt) > max_w and len(last) > 1:
            last = last[:-1].strip()
        lines[-1] = last.rstrip(" ,.;:-") + "…"
    return lines


def brand_row(card, x, y, size=64, label="MD NEXA"):
    mark = Image.open(MARK).convert("RGB").resize((size, size), Image.LANCZOS)
    card.paste(mark, (x, y), rounded_mask((size, size), int(size * 0.22)))
    d = ImageDraw.Draw(card)
    f = font(int(size * 0.46))
    cx = x + size + int(size * 0.22)
    ty = y + int(size * 0.27)
    for ch in label:
        d.text((cx, ty), ch, font=f, fill=(244, 247, 255))
        cx += d.textlength(ch, font=f) + int(size * 0.085)


def pill(d, x, y, text, fnt, pad_x=22, pad_y=12, fill=(95, 227, 255), ink=(4, 18, 26)):
    tw = d.textlength(text, font=fnt)
    bb = fnt.getbbox(text)
    h = (bb[3] - bb[1]) + pad_y * 2
    d.rounded_rectangle((x, y, x + tw + pad_x * 2, y + h), radius=h // 2, fill=fill)
    d.text((x + pad_x, y + pad_y - bb[1]), text, font=fnt, fill=ink)
    return h


def make_master():
    bg = Image.open(COVER).convert("RGB")
    card = cover_crop(bg, W, H)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for x in range(W):
        a = int(238 * max(0.0, 1 - x / 780)) + 34
        od.line([(x, 0), (x, H)], fill=(4, 6, 15, min(250, a)))
    for y in range(H):
        od.line([(0, y), (W, y)], fill=(4, 6, 15, int(120 * max(0, (y - 430) / 200))))
    # cover the small address printed at the bottom-left of the source banner
    patch = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(patch).rounded_rectangle((0, 448, 660, H + 60), radius=60, fill=(4, 6, 15, 255))
    ov = Image.alpha_composite(ov, patch.filter(ImageFilter.GaussianBlur(26)))
    card = Image.alpha_composite(card.convert("RGBA"), ov).convert("RGB")
    brand_row(card, 64, 58, 68)
    d = ImageDraw.Draw(card)
    d.text((64, 172), "INDEPENDENT STUDIO  ·  MDNEXA.ONLINE", font=font(21), fill=(127, 227, 255))
    d.text((62, 208), "Apps and games.", font=font(86), fill=(244, 247, 255))
    gradient_text(card, (62, 300), "Yours to keep.", font(86), (95, 227, 255), (192, 132, 255))
    d = ImageDraw.Draw(card)
    d.text((64, 422), "70 browser games  ·  4 free apps  ·  source kits from $5",
           font=font(29, False), fill=(199, 210, 236))
    pill(d, 64, 498, "PLAY FREE  →  mdnexa.online", font(24), fill=(95, 227, 255))
    card.save(MASTER, "JPEG", quality=88, optimize=True, progressive=True)
    print("master card ->", MASTER.relative_to(ROOT))


def clean_title(meta_title, source):
    t = meta_title or pathlib.Path(source).stem.replace("-", " ").title()
    t = re.sub(r"\s*\|\s*MD Nexa.*$", "", t)
    t = re.sub(r"\s+—\s+MD Nexa.*$", "", t)
    if " — " in t:
        t = t.split(" — ")[0].strip()
    elif " - " in t and len(t.split(" - ")[0]) > 2:
        t = t.split(" - ")[0].strip()
    return t.strip()[:70]


def make_card(source_rel, title, dest):
    src = Image.open(ROOT / source_rel).convert("RGB")
    if src.width / src.height > 1.45:
        # Product art is already a 16:9 promo card: keep it whole.
        cover_crop(src, W, H).save(dest, "JPEG", quality=88, optimize=True, progressive=True)
        return
    bg = ImageEnhance.Brightness(cover_crop(src, W, H).filter(ImageFilter.GaussianBlur(30))).enhance(0.34)
    bg = ImageEnhance.Color(bg).enhance(0.85)
    card = bg.convert("RGBA")

    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for x in range(W):
        a = int(225 * max(0.0, 1 - x / 700)) + 45
        od.line([(x, 0), (x, H)], fill=(4, 6, 15, min(245, a)))
    for cx, cy, r, col in ((1100, 40, 330, (158, 109, 247, 70)), (60, 610, 300, (78, 213, 255, 45))):
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
        ov = Image.alpha_composite(ov, glow.filter(ImageFilter.GaussianBlur(90)))
    card = Image.alpha_composite(card, ov)

    bw = bh = 440
    art = src.resize((bw, bh), Image.LANCZOS)
    ax, ay = (W - bw - 62, (H - bh) // 2)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((ax - 6, ay + 8, ax + bw + 6, ay + bh + 22), radius=34, fill=(0, 0, 0, 190))
    card = Image.alpha_composite(card, shadow.filter(ImageFilter.GaussianBlur(26)))
    card.paste(art, (ax, ay), rounded_mask((bw, bh), 28))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle((ax, ay, ax + bw - 1, ay + bh - 1), radius=28, outline=(123, 140, 248, 200), width=3)

    game = source_rel.startswith("play/covers/")
    brand_row(card, 64, 58, 66)
    d = ImageDraw.Draw(card)
    eyebrow = "BROWSER GAME  ·  FREE TO PLAY" if game else "MD NEXA  ·  PRODUCT"
    d.text((64, 164), eyebrow, font=font(20), fill=(127, 227, 255))

    max_w = ax - 64 - 40
    size = 66
    while size > 40:
        f = font(size)
        lines = wrap(d, title, f, max_w, 3)
        if len(lines) <= 2 or size <= 44:
            break
        size -= 4
    y = 204
    for i, ln in enumerate(lines):
        if game and i == len(lines) - 1 and len(lines) > 1:
            gradient_text(card, (64, y), ln, f, (127, 227, 255), (192, 132, 255))
            d = ImageDraw.Draw(card)
        else:
            d.text((64, y), ln, font=f, fill=(244, 247, 255))
        y += int(size * 1.14)

    py = min(max(y + 26, 472), 520)
    if game:
        pill(d, 64, py, "PLAY FREE  →  mdnexa.online", font(23))
    else:
        pill(d, 64, py, "mdnexa.online  →", font(23), fill=(123, 140, 248), ink=(244, 247, 255))
    card.convert("RGB").save(dest, "JPEG", quality=86, optimize=True, progressive=True)


def collect_meta():
    imgs = collections.defaultdict(collections.Counter)
    titles = collections.defaultdict(collections.Counter)
    for f in html_files():
        t = f.read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(r'<meta[^>]+(?:property|name)="(?:og:image|twitter:image)"[^>]+content="([^"]+)"', t):
            imgs[m.group(1)][f] += 1
        for m in re.finditer(r'<meta[^>]+content="([^"]+)"[^>]+(?:property|name)="(?:og:image|twitter:image)"', t):
            imgs[m.group(1)][f] += 1
        ot = (re.search(r'<meta[^>]+(?:property|name)="og:title"[^>]+content="([^"]+)"', t)
              or re.search(r'<meta[^>]+content="([^"]+)"[^>]+(?:property|name)="og:title"', t))
        oi = (re.search(r'<meta[^>]+(?:property|name)="og:image"[^>]+content="([^"]+)"', t)
              or re.search(r'<meta[^>]+content="([^"]+)"[^>]+(?:property|name)="og:image"', t))
        if ot and oi:
            titles[oi.group(1)][ot.group(1)] += 1
    return imgs, titles


def local_of(url):
    if url.startswith(BASE):
        return url[len(BASE):].split("?")[0]
    if url.startswith("/"):
        return url[1:].split("?")[0]
    return None


def main():
    check = "--check" in sys.argv
    OUT.mkdir(parents=True, exist_ok=True)
    sp = OUT / "_sources.json"
    saved = json.loads(sp.read_text()) if sp.is_file() else {}
    imgs, titles = collect_meta()

    # resolve every URL to either master, keep, an existing card, or a new card
    plan = {}
    for url in sorted(imgs):
        rel = local_of(url)
        if rel is None:
            print("EXTERNAL og image:", url)
            continue
        if rel in GENERIC:
            plan[url] = ("master", None, "")
        elif rel.startswith("assets/og/"):
            name = pathlib.Path(rel).stem
            if name in saved:
                plan[url] = ("existing", name, saved[name]["title"])
            else:
                print("UNKNOWN card:", rel)
        elif rel.startswith("assets/covers/og-md-"):
            plan[url] = ("keep", rel, "")
        elif (ROOT / rel).is_file():
            title = clean_title(titles[url].most_common(1)[0][0] if titles[url] else "", rel)
            plan[url] = ("new", rel, title)
        else:
            print("MISSING og source:", rel)

    # deterministic names for new cards, sorted by source path
    new_rels = sorted({v[1] for v in plan.values() if v[0] == "new"})
    taken = {n: v["src"] for n, v in saved.items()}
    name_of = {}
    for rel in new_rels:
        stem = pathlib.Path(rel).stem
        name = stem
        if name in taken and taken[name] != rel:
            name = stem + "-" + hashlib.sha1(rel.encode()).hexdigest()[:5]
        taken[name] = rel
        name_of[rel] = name

    mapping, made = {}, 0
    sources = dict(saved)
    for url, (kind, val, title) in plan.items():
        if kind == "keep":
            mapping[url] = url
            continue
        if kind == "master":
            mapping[url] = MASTER_URL
            continue
        if kind == "new":
            name = name_of[val]
            dest = OUT / (name + ".jpg")
            mapping[url] = BASE + "assets/og/" + name + ".jpg"
            sources[name] = {"src": val, "title": title}
            if not check:
                make_card(val, title, dest)
                made += 1
            print("card", name + ".jpg", "<-", val, "|", title)
            continue
        # existing card
        dest = OUT / (val + ".jpg")
        mapping[url] = BASE + "assets/og/" + val + ".jpg"
        if not check and (not dest.is_file() or "--force" in sys.argv):
            make_card(saved[val]["src"], title, dest)
            made += 1

    if check:
        bad = 0
        for url, new in mapping.items():
            rel = local_of(new)
            if rel and not (ROOT / rel).is_file():
                print("BROKEN og target:", new, "from", url)
                bad += 1
        print("checked", len(mapping), "og image urls | broken targets:", bad)
        return 1 if bad else 0

    sp.write_text(json.dumps(sources, indent=0, sort_keys=True))
    make_master()
    changed = 0
    for f in html_files():
        t = f.read_text(encoding="utf-8", errors="ignore")
        t2 = t
        for old, new in mapping.items():
            if old != new and old in t2:
                t2 = t2.replace(old, new)
        if 'property="og:image"' in t2:
            t2 = re.sub(r'(<meta[^>]+property="og:image:width"[^>]+content=")[^"]*(")', r"\g<1>1200\2", t2)
            t2 = re.sub(r'(<meta[^>]+property="og:image:height"[^>]+content=")[^"]*(")', r"\g<1>630\2", t2)
        if t2 != t:
            f.write_text(t2, encoding="utf-8")
            changed += 1
    print("pages updated:", changed, "| distinct images:", len(mapping), "| cards made:", made)
    return 0


if __name__ == "__main__":
    sys.exit(main())
