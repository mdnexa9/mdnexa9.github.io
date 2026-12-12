#!/usr/bin/env python3
"""Build every arcade cover.

MODE=old-design  recapture only the games that still have the old cover
MODE=all         recapture every game
MODE=art         rebuild the six games with no usable game screen from their
                 own artwork, cut above and below the old big title
MODE=weak        recapture only the games whose cover shows a start screen or
                 an end screen: start the game and keep the frame that moves
"""
import base64
import io
import json
import os
import pathlib
import re
import statistics
import sys
import time

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageStat

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # art mode needs Pillow only
    sync_playwright = None

ROOT = pathlib.Path(__file__).resolve().parents[2]
GAMES = json.loads((ROOT / "play" / "games.json").read_text(encoding="utf-8"))
OUT = ROOT / "play" / "covers"
OUT.mkdir(parents=True, exist_ok=True)
SITE = "https://mdnexa.online"
SIDE = 512
MODE = os.environ.get("MODE", "old-design")
ART_DIR = pathlib.Path(os.environ.get("ART_DIR", ""))

# Games with no usable game screen: their page is blank, a 404 or a paused frame.
# highway-404 and prism-reaper keep their art as it is: it holds no title.
KEEP = {"slay-the-web", "dark-room", "wordpluck", "space-company", "city-builder",
        "hextris", "invaders", "six-and-seven", "highway-404", "prism-reaper"}

# Covers that caught a start screen, an instruction card or an end screen.
WEAK = {"tropical-island", "tiny-world", "slice-rush", "astray", "kilnheart", "minipunk"}

# Rows of the old artwork that hold no big title, top and bottom.
CROPS = {
    "dark-room": (305, 470),
    "hextris": (180, 330),
    "invaders": (222, 360),
    "six-and-seven": (0, 118),
    "slay-the-web": (312, 470),
    "underrun": (315, 470),
}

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

# Pointer path and keys that wake a game that waits for input.
PLAY_PATH = [(0.32, 0.60), (0.68, 0.42), (0.50, 0.70), (0.36, 0.36), (0.64, 0.58)]
PLAY_KEYS = ["ArrowLeft", "ArrowRight", "ArrowUp", "KeyW", "KeyA", "KeyD"]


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
    ImageDraw.Draw(chip).rounded_rectangle(box, radius=12, fill=(6, 6, 14, 205))
    im = Image.alpha_composite(im.convert("RGBA"), chip).convert("RGB")
    ImageDraw.Draw(im).text((26 + 14, 70 + 7), text, font=f, fill=(244, 242, 255))
    return im


def polish(im):
    im = ImageEnhance.Color(im).enhance(1.14)
    im = ImageEnhance.Contrast(im).enhance(1.06)
    return im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=90, threshold=2))


def badge(dst, title):
    """Put the name chip on a cover that keeps its old artwork."""
    if not dst.exists():
        return
    im = Image.open(dst).convert("RGB").resize((SIDE, SIDE), Image.LANCZOS)
    strip = im.crop((0, 0, SIDE, 190))
    im.paste(Image.blend(strip, Image.new("RGB", (SIDE, 190), (4, 4, 12)), 0.45), (0, 0))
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


def stage_box(page):
    return page.evaluate(
        "() => { const e = document.querySelector('.pstage,.stage') || document.body;"
        " const q = e.getBoundingClientRect();"
        " return {x:q.x, y:q.y, w:q.width, h:q.height}; }")


def grab(page):
    """One frame through CDP: page.screenshot waits for a still frame, and a
    running game never gives one."""
    box = stage_box(page)
    cdp = page.context.new_cdp_session(page)
    try:
        shot = cdp.send("Page.captureScreenshot", {
            "format": "png", "fromSurface": True,
            "clip": {"x": max(0, box["x"]), "y": max(0, box["y"]),
                     "width": max(1, box["w"]), "height": max(1, box["h"]), "scale": 1}})
    finally:
        cdp.detach()
    return base64.b64decode(shot["data"])


def motion(a, b):
    """How much the picture changed between two frames."""
    la = Image.open(io.BytesIO(a)).convert("L").resize((80, 80))
    lb = Image.open(io.BytesIO(b)).convert("L").resize((80, 80))
    return ImageStat.Stat(ImageChops.difference(la, lb)).mean[0]


def pick_frame(frames):
    """The first frame is the start screen: a game in play looks least like it.
    The last frame wins when it already looks like play, so a fading menu does
    not end up on the cover."""
    if len(frames) < 3:
        raise RuntimeError("no frame")
    ref = Image.open(io.BytesIO(frames[0])).convert("L").resize((80, 80))

    def score(shot):
        cur = Image.open(io.BytesIO(shot)).convert("L").resize((80, 80))
        return ImageStat.Stat(ImageChops.difference(ref, cur)).mean[0]

    best, best_score = None, -1.0
    for shot in frames[2:]:
        got = score(shot)
        if got > best_score:
            best, best_score = shot, got
    last = score(frames[-1])
    if last >= 8:
        return frames[-1], last
    if best_score < 6:
        raise RuntimeError("game did not start %.1f" % best_score)
    return best, best_score


def start_game(page, box):
    """Press the start button inside the frame, else click the canvas in a grid:
    a canvas game draws its own start and retry buttons."""
    target = page.frame_locator(".pstage iframe")
    pressed = False
    for sel in ("#startBtn", "#playBtn", "#againBtn", "text=Explore",
                "text=Start exploring", "text=PLAY", "text=TRY AGAIN",
                "text=CLICK TO START"):
        try:
            target.locator(sel).first.click(timeout=900)
            print("   started with", sel)
            pressed = True
            break
        except Exception:
            continue
    if not pressed:
        for fy in (0.5, 0.62, 0.72, 0.4):
            for fx in (0.5, 0.3, 0.7):
                page.mouse.click(box["x"] + box["w"] * fx, box["y"] + box["h"] * fy)
                page.wait_for_timeout(240)
    page.wait_for_timeout(1600)
    return pressed


def capture(page, url, raw):
    resp = page.goto(url, wait_until="commit", timeout=45000)
    if resp is not None and resp.status >= 400:
        raise RuntimeError("http %d" % resp.status)
    page.wait_for_timeout(4500)
    page.add_style_tag(content=HIDE_GATE)
    try:
        page.wait_for_selector(".pstage", timeout=20000)
    except Exception:
        pass
    page.wait_for_timeout(2500)
    box = stage_box(page)
    frames = [grab(page)]
    start_game(page, box)
    for i in range(6):
        fx, fy = PLAY_PATH[i % len(PLAY_PATH)]
        page.mouse.move(box["x"] + box["w"] * fx, box["y"] + box["h"] * fy, steps=12)
        key = PLAY_KEYS[i % len(PLAY_KEYS)]
        page.keyboard.down(key)
        page.wait_for_timeout(220)
        page.keyboard.up(key)
        page.wait_for_timeout(480)
        frames.append(grab(page))
    shot, score = pick_frame(frames)
    print("   looks like play %.1f" % score)
    raw.write_bytes(shot)


def accent_of(slug):
    """The card colour of a game, taken from the catalog page."""
    page = ROOT / "play" / "index.html"
    if not page.exists():
        return (123, 140, 248)
    html = page.read_text(encoding="utf-8", errors="ignore")
    i = html.find("covers/%s.jpg" % slug)
    found = re.findall(r"--c:(#[0-9a-fA-F]{6})", html[max(0, i - 1200):max(i, 0)])
    if not found:
        return (123, 140, 248)
    h = found[-1][1:]
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def accent_tile(rgb):
    """Fallback cover for art that is almost all black."""
    im = Image.new("RGB", (SIDE, SIDE), (8, 9, 17))
    glow = Image.new("RGB", (SIDE, SIDE), rgb)
    mask = Image.new("L", (SIDE, SIDE), 0)
    ImageDraw.Draw(mask).ellipse((-140, 20, 652, 700), fill=150)
    im = Image.composite(glow, im, mask.filter(ImageFilter.GaussianBlur(120)))
    return Image.blend(im, Image.new("RGB", (SIDE, SIDE)), 0.35)


def art_mode():
    done = []
    for slug, (y0, y1) in CROPS.items():
        src = ART_DIR / (slug + ".jpg")
        if not src.exists():
            print("missing", src)
            continue
        art = Image.open(src).convert("RGB")
        side = min(y1 - y0, art.width)
        cx, cy = art.width // 2, (y0 + y1) // 2
        piece = art.crop((cx - side // 2, cy - side // 2, cx + side // 2, cy + side // 2))
        if ImageStat.Stat(piece.convert("L")).mean[0] < 10:
            print(slug, "art is black, using its card colour")
            piece = accent_tile(accent_of(slug))
        tmp = OUT / (slug + ".raw.png")
        piece.save(tmp)
        title = next(g["title"] for g in GAMES if g["slug"] == slug)
        cover(tmp, OUT / (slug + ".jpg"), title)
        tmp.unlink(missing_ok=True)
        done.append(slug)
    print("art covers", len(done), done)


def old_style_slugs():
    mf = OUT / "manifest.json"
    if not mf.exists():
        return set()
    return set(json.loads(mf.read_text(encoding="utf-8")).get("kept", []))


def capture_mode():
    weak = MODE == "weak"
    new_style = MODE != "all"
    wanted = (WEAK if weak else old_style_slugs()) if new_style else None
    todo = []
    for g in GAMES:
        slug = g["slug"]
        if wanted is not None and slug not in wanted:
            continue
        dst = OUT / (slug + ".jpg")
        if slug in KEEP:
            continue
        if not new_style and not weak and dst.exists() and dst.stat().st_size > 4000 and not looks_blank(dst):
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
            ctx = browser.new_context(viewport={"width": 1280, "height": 820}, device_scale_factor=1)
            page = ctx.new_page()
            page.set_default_timeout(15000)
            for slug, title, url in todo:
                raw = OUT / (slug + ".raw.png")
                dst = OUT / (slug + ".jpg")
                t0 = time.time()
                try:
                    capture(page, url, raw)
                    size = raw.stat().st_size if raw.exists() else 0
                    if size < 6000 or looks_blank(raw):
                        raise RuntimeError("blank capture %dB" % size)
                    cover(raw, dst, title)
                    ok.append(slug)
                    print("ok   %-30s %5.1fs" % (slug, time.time() - t0))
                except Exception as e:
                    kept.append(slug)
                    print("keep %-30s %s" % (slug, str(e).splitlines()[0][:80]))
                finally:
                    raw.unlink(missing_ok=True)
            browser.close()

    if new_style and not weak:
        for slug in sorted(KEEP | set(kept)):
            title = next(g["title"] for g in GAMES if g["slug"] == slug)
            badge(OUT / (slug + ".jpg"), title)

        mf = OUT / "manifest.json"
        prev = set()
        if mf.exists():
            prev = set(json.loads(mf.read_text(encoding="utf-8")).get("screenshots", []))
        mf.write_text(json.dumps({"screenshots": sorted(prev | set(ok)),
                                  "kept": kept, "total": len(GAMES)}, indent=1), encoding="utf-8")
    print("captured %d, kept %d" % (len(ok), len(kept)))


if __name__ == "__main__":
    if MODE == "art":
        art_mode()
    else:
        capture_mode()
    sys.exit(0)
