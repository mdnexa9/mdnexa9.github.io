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
