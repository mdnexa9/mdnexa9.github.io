#!/usr/bin/env python3
"""Capture an in-game screenshot for every arcade game and build its cover."""
import json
import os
import pathlib
import statistics
import sys
import time

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[2]
GAMES = json.loads((ROOT / "play" / "games.json").read_text(encoding="utf-8"))
OUT = ROOT / "play" / "covers"
OUT.mkdir(parents=True, exist_ok=True)
SITE = "https://mdnexa.online"
SIDE = 512
FORCE = os.environ.get("FORCE") == "1"
# NEW_STYLE: recapture only the games still on the old cover design, then give
# the rest the same name chip so every tile looks the same.
NEW_STYLE = os.environ.get("NEW_STYLE") == "1"

# These captured a blank page or a 404; their art is kept, with the new chip.
KEEP = {"slay-the-web", "dark-room", "wordpluck", "space-company", "city-builder", "hextris"}

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]

LAUNCH_ARGS = [
    "--use-gl=angle",
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
    "--autoplay-policy=no-user-gesture-required",
    "--disable-dev-shm-usage",
    "--mute-audio",
]

HIDE_GATE = "#prot{display:none!important}"


def font_at(size):
    for path in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def looks_blank(path):
    try:
        with Image.open(path) as im:
            px = list(im.convert("L").resize((64, 64)).getdata())
        return statistics.pstdev(px) < 8
    except Exception:
        return True


def label(im, title):
    """Small name chip in the top-left, inside the safe area of a square tile."""
    draw = ImageDraw.Draw(im)
    text = " ".join(title.replace("&amp;", "&").split()).upper()
    size = 26
    f = font_at(size)
    while size > 14 and draw.textlength(text, font=f) > SIDE - 100:
        size -= 1
        f = font_at(size)
    tw = int(draw.textlength(text, font=f))
    box = (26, 70, 26 + tw + 28, 70 + size + 18)
    chip = Image.new("RGBA", (SIDE, SIDE), (0, 0, 0, 0))
    ImageDraw.Draw(chip).rounded_rectangle(box, radius=12, fill=(6, 6, 14, 200))
    im = Image.alpha_composite(im.convert("RGBA"), chip).convert("RGB")
    ImageDraw.Draw(im).text((26 + 14, 70 + 7), text, font=f, fill=(244, 242, 255))
    return im


def polish(im):
    im = ImageEnhance.Color(im).enhance(1.14)
    im = ImageEnhance.Contrast(im).enhance(1.06)
    return im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=90, threshold=2))


def badge(dst, title):
    """Chip on an existing square cover, for games we cannot screenshot."""
    if not dst.exists():
        return
    im = Image.open(dst).convert("RGB").resize((SIDE, SIDE), Image.LANCZOS)
    strip_h = 190
    strip = im.crop((0, 0, SIDE, strip_h))
    scrim = Image.new("RGB", (SIDE, strip_h), (4, 4, 12))
    im.paste(Image.blend(strip, scrim, 0.45), (0, 0))
    foot = im.crop((0, SIDE - 130, SIDE, SIDE))
    im.paste(Image.blend(foot, Image.new("RGB", (SIDE, 130), (4, 4, 12)), 0.55), (0, SIDE - 130))
    label(im, title).save(dst, "JPEG", quality=90, optimize=True, progressive=True)


def cover(raw, dst, title):
    shot = Image.open(raw).convert("RGB")
    w, h = shot.size
    side = min(w, h)
    left, top = (w - side) // 2, int((h - side) * 0.42)
    crop = shot.crop((left, top, left + side, top + side)).resize((SIDE, SIDE), Image.LANCZOS)

    if 0.9 <= w / h <= 1.15:
        im = polish(crop)
    else:
        im = ImageEnhance.Brightness(crop.filter(ImageFilter.GaussianBlur(24))).enhance(0.42)
        inner_w = int(SIDE * 0.80)
        inner_h = int(inner_w * h / w)
        if inner_h > SIDE * 0.60:
            inner_h = int(SIDE * 0.60)
            inner_w = int(inner_h * w / h)
        fg = polish(shot.resize((inner_w, inner_h), Image.LANCZOS))
        mask = Image.new("L", (inner_w, inner_h), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, inner_w - 1, inner_h - 1), radius=16, fill=255)
        x, y = (SIDE - inner_w) // 2, (SIDE - inner_h) // 2 + 34
        shadow = Image.new("RGBA", (SIDE, SIDE), (0, 0, 0, 0))
        ImageDraw.Draw(shadow).rounded_rectangle(
            (x - 6, y + 6, x + inner_w + 6, y + inner_h + 14), radius=20, fill=(0, 0, 0, 170))
        im = Image.alpha_composite(im.convert("RGBA"), shadow.filter(ImageFilter.GaussianBlur(14))).convert("RGB")
        im.paste(fg, (x, y), mask)
        ImageDraw.Draw(im).rounded_rectangle((x, y, x + inner_w - 1, y + inner_h - 1),
                                             radius=16, outline=(255, 255, 255), width=2)

    mask = Image.new("L", (SIDE, SIDE), 0)
    ImageDraw.Draw(mask).ellipse((-SIDE * 0.25, -SIDE * 0.25, SIDE * 1.25, SIDE * 1.25), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(90))
    im = Image.composite(im, Image.blend(im, Image.new("RGB", (SIDE, SIDE)), 0.38), mask)
    label(im, title).save(dst, "JPEG", quality=90, optimize=True, progressive=True)


def capture(page, url, raw):
    resp = page.goto(url, wait_until="domcontentloaded", timeout=45000)
    if resp is not None and resp.status >= 400:
        raise RuntimeError("http %d" % resp.status)
    page.wait_for_timeout(4500)
    page.add_style_tag(content=HIDE_GATE)
    page.wait_for_timeout(800)
    try:
        page.mouse.click(640, 420)
        page.wait_for_timeout(900)
        page.keyboard.press("Space")
    except Exception:
        pass
    page.wait_for_timeout(2600)
    box = page.evaluate(
        "() => { const e = document.querySelector('.pstage,.stage') || document.body;"
        " const q = e.getBoundingClientRect();"
        " return {x:q.x, y:q.y, w:q.width, h:q.height}; }")
    page.screenshot(path=str(raw), clip={"x": max(0, box["x"]), "y": max(0, box["y"]),
                                        "width": box["w"], "height": box["h"]})


def old_style_slugs():
    """Games still on the old cover design, from the last capture manifest."""
    mf = OUT / "manifest.json"
    if not mf.exists():
        return set()
    data = json.loads(mf.read_text(encoding="utf-8"))
    return set(data.get("kept", []))


def main():
    wanted = None
    if NEW_STYLE:
        wanted = old_style_slugs()
        print("old design:", len(wanted))

    todo = []
    for g in GAMES:
        slug = g["slug"]
        if wanted is not None and slug not in wanted:
            continue
        dst = OUT / (slug + ".jpg")
        if slug in KEEP:
            continue
        if not NEW_STYLE and not FORCE and dst.exists() and dst.stat().st_size > 4000 and not looks_blank(dst):
            continue
        url = g["url"]
        if url.startswith("/"):
            url = SITE + url.rstrip("/") + "/play/"
        todo.append((slug, g["title"], url))
    print("to capture:", len(todo))

    ok, kept = [], []
    if todo:
        with sync_playwright() as p:
            browser = p.chromium.launch(args=LAUNCH_ARGS)
            ctx = browser.new_context(viewport={"width": 1280, "height": 820}, device_scale_factor=1,
                                      user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                                                 "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
            page = ctx.new_page()
            page.set_default_timeout(15000)
            for i, (slug, title, url) in enumerate(todo, 1):
                raw = OUT / (slug + ".raw.png")
                dst = OUT / (slug + ".jpg")
                t0 = time.time()
                try:
                    capture(page, url, raw)
                    if not raw.exists() or raw.stat().st_size < 6000 or looks_blank(raw):
                        raise RuntimeError("blank capture")
                    cover(raw, dst, title)
                    ok.append(slug)
                    print("%3d/%d ok   %-32s %5.1fs %6dB" % (i, len(todo), slug, time.time() - t0,
                                                             dst.stat().st_size), flush=True)
                except Exception as e:
                    kept.append(slug)
                    print("%3d/%d keep %-32s %s" % (i, len(todo), slug, str(e).splitlines()[0][:70]), flush=True)
                finally:
                    raw.unlink(missing_ok=True)
            browser.close()

    # Every tile must carry the same chip: the kept art and the six we skip.
    if NEW_STYLE:
        for slug in sorted(set(KEEP) | set(kept)):
            title = next(g["title"] for g in GAMES if g["slug"] == slug)
            badge(OUT / (slug + ".jpg"), title)

    prev = []
    mf = OUT / "manifest.json"
    if mf.exists():
        prev = json.loads(mf.read_text(encoding="utf-8")).get("screenshots", [])
    shots = sorted(set(prev) | set(ok)) if NEW_STYLE else ok
    (OUT / "manifest.json").write_text(json.dumps(
        {"screenshots": shots, "kept": kept, "total": len(GAMES)}, indent=1), encoding="utf-8")
    print("captured %d, kept %d, new style total %d" % (len(ok), len(kept), len(shots)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
