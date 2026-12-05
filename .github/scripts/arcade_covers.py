#!/usr/bin/env python3
"""Capture one real screenshot per arcade game and store it in play/covers/.

Runs inside GitHub Actions (see .github/workflows/arcade-covers.yml): it reads
play/games.json, opens each author's page in headless Chromium, waits for the
game to draw, and saves a square 480x480 JPEG under play/covers/<slug>.jpg so
the arcade never has to hotlink an image from another site.

Idempotent: existing covers bigger than 4 kB are skipped, so a re-run only
fills in what is missing or failed last time.
"""
import hashlib, json, pathlib, statistics, sys, time

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[2]
FONT_EN = ROOT / "fonts" / "NotoSans-Bold.ttf"
FALLBACK_FONT = pathlib.Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
ACCENTS = [("#4ed5ff", "#ff4d9d"), ("#ffd166", "#ff7a3d"), ("#39ff88", "#00b3ff"),
           ("#a78bfa", "#f472b6"), ("#38e8ff", "#7b8cf8"), ("#ffb347", "#ff5f6d")]
GAMES = json.loads((ROOT / "play" / "games.json").read_text())
OUT = ROOT / "play" / "covers"
OUT.mkdir(parents=True, exist_ok=True)
SITE = "https://mdnexa.online"

LAUNCH_ARGS = [
    "--use-gl=angle",
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
    "--autoplay-policy=no-user-gesture-required",
    "--disable-dev-shm-usage",
    "--mute-audio",
]


def looks_blank(path: pathlib.Path) -> bool:
    """A captured GitHub Pages 404 is a near-uniform white/grey page."""
    try:
        with Image.open(path) as im:
            px = list(im.convert("L").resize((64, 64)).getdata())
        return statistics.mean(px) > 225 and statistics.pstdev(px) < 20
    except Exception:
        return True


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def poster(slug: str, title: str, dst: pathlib.Path) -> None:
    """Fallback art: a typed neon poster, so no card is ever blank."""
    a1, a2 = ACCENTS[int(hashlib.md5(slug.encode()).hexdigest(), 16) % len(ACCENTS)]
    a1, a2 = hex_rgb(a1), hex_rgb(a2)
    s = 480
    base = Image.new("RGB", (s, s))
    d = ImageDraw.Draw(base)
    for y in range(s):
        t = y / (s - 1)
        d.line([(0, y), (s, y)], fill=lerp(lerp(a1, (10, 8, 26), 0.84), lerp(a2, (5, 4, 12), 0.9), t))
    for i in range(5):
        x = -s * 0.2 + i * s * 0.3
        d.polygon([(x, 0), (x + s * 0.09, 0), (x + s * 0.09 + s * 0.5, s), (x + s * 0.5, s)],
                  fill=lerp(a1, (10, 8, 26), 0.82))
    d.line([(0, s * 0.62), (s, s * 0.62)], fill=a1, width=3)
    words = title.upper().split()
    lines = [" ".join(words[:1])] + ([" ".join(words[1:])] if len(words) > 1 else [])

    def font_at(size):
        candidates = [str(FONT_EN), str(FALLBACK_FONT), "DejaVuSans-Bold.ttf",
                      "LiberationSans-Bold.ttf"]
        try:
            candidates += sorted(str(p) for p in pathlib.Path("/usr/share/fonts").rglob("*.ttf"))
        except Exception:
            pass
        for candidate in candidates:
            try:
                return ImageFont.truetype(candidate, size)
            except Exception:
                pass
        return ImageFont.load_default()

    # Fit the type to the poster width instead of guessing a size.
    size = 110
    font = font_at(size)
    while size > 24 and max(d.textlength(line, font=font) for line in lines) > s * 0.86:
        size -= 4
        font = font_at(size)
    y = s * 0.38 - (len(lines) - 1) * size * 0.55
    for line in lines:
        w = d.textlength(line, font=font)
        d.text(((s - w) / 2, y), line, font=font, fill=tuple(min(255, c + 120) for c in a1))
        y += size * 1.04
    dst.parent.mkdir(parents=True, exist_ok=True)
    base.save(dst, "JPEG", quality=86, optimize=True)


def crop_square(src: pathlib.Path, dst: pathlib.Path, size: int = 480) -> None:
    with Image.open(src) as im:
        im = im.convert("RGB")
        w, h = im.size
        side = min(w, h)
        im = im.crop(((w - side) // 2, (h - side) // 2, (w + side) // 2, (h + side) // 2))
        im = im.resize((size, size), Image.LANCZOS)
        im.save(dst, "JPEG", quality=78, optimize=True, progressive=True)


def capture(page, url: str, dst: pathlib.Path, own: bool = False) -> None:
    tmp = dst.with_suffix(".raw.png")
    resp = page.goto(url, wait_until="domcontentloaded", timeout=45000)
    if resp is not None and resp.status >= 400:
        raise RuntimeError("http %d" % resp.status)
    if page.locator("text=File not found").count():
        # GitHub Pages 404: never save that white page as a game cover.
        raise RuntimeError("page not found")
    if page.locator("canvas, #board, .pstage").count() == 0:
        # Pages deploys take a minute; give a fresh page a second chance.
        page.wait_for_timeout(20000)
        page.reload(wait_until="domcontentloaded", timeout=45000)
    page.wait_for_timeout(4000)
    # many games need one interaction before they animate
    try:
        page.mouse.click(640, 400)
        page.wait_for_timeout(900)
        page.keyboard.press("Space")
    except Exception:
        pass
    page.wait_for_timeout(2600)
    shot = False
    if own:
        # our play page: shoot the stage itself, so the cover is the game
        try:
            stage = page.locator(".pstage")
            stage.wait_for(state="visible", timeout=4000)
            page.wait_for_timeout(800)
            stage.screenshot(path=str(tmp))
            shot = True
        except Exception:
            shot = False
    if not shot:
        page.screenshot(path=str(tmp))
    crop_square(tmp, dst)
    tmp.unlink(missing_ok=True)


def main() -> int:
    todo = []
    for g in GAMES:
        dst = OUT / (g["slug"] + ".jpg")
        # Existing covers are kept: our own are hand-made key art and the
        # third-party ones are already captured. A blank capture (a saved 404
        # page) does not count as a cover and is replaced.
        if dst.exists() and dst.stat().st_size > 4000 and not looks_blank(dst):
            continue
        url = g["url"]
        own = url.startswith("/")
        if own:
            # play/<slug>/ is the game page now; the game itself is one level down
            url = SITE + url.rstrip("/") + "/play/"
        todo.append((g["slug"], url, dst, own))
    # Our own pages live on this site: capture them first, so a cover run that
    # starts while a fresh deploy is still propagating does not starve them.
    todo.sort(key=lambda t: 0 if t[3] else 1)
    print("to capture:", len(todo))
    if not todo:
        return 0

    ok, failed, painted = [], [], []
    with sync_playwright() as p:
        browser = p.chromium.launch(args=LAUNCH_ARGS)
        ctx = browser.new_context(viewport={"width": 1280, "height": 800}, device_scale_factor=1,
                                  user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                                             "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
        for i, (slug, url, dst, _own) in enumerate(todo, 1):
            page = ctx.new_page()
            page.set_default_timeout(12000)
            t0 = time.time()
            try:
                try:
                    capture(page, url, dst, _own)
                except Exception:
                    capture(page, url, dst, _own)
                if dst.exists() and dst.stat().st_size > 4000 and not looks_blank(dst):
                    ok.append(slug)
                    print("%3d/%d ok   %-34s %5.1fs %6dB" % (i, len(todo), slug, time.time() - t0, dst.stat().st_size))
                else:
                    raise RuntimeError("blank capture")
            except Exception as e:
                # No usable screenshot: draw a poster so the card still has art.
                try:
                    poster(slug, next(g["title"] for g in GAMES if g["slug"] == slug), dst)
                    painted.append(slug)
                    print("%3d/%d art  %-34s %s" % (i, len(todo), slug, str(e).splitlines()[0][:80]))
                except Exception as e2:
                    failed.append(slug)
                    print("%3d/%d FAIL %-34s %s" % (i, len(todo), slug, str(e2).splitlines()[0][:100]))
            finally:
                page.close()
        browser.close()

    (OUT / "manifest.json").write_text(json.dumps(
        {"captured": ok, "posters": painted, "failed": failed, "total": len(GAMES)}, indent=1), encoding="utf-8")
    print("captured %d, posters %d, failed %d" % (len(ok), len(painted), len(failed)))
    return 0 if (ok or painted) else 1


if __name__ == "__main__":
    sys.exit(main())
