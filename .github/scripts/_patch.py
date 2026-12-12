import pathlib

p = pathlib.Path(".github/scripts/arcade_covers.py")
s = p.read_text(encoding="utf-8")

new = '''def pick_frame(frames):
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
'''

a = s.index("def pick_frame(frames):")
b = s.index("def accent_of(slug):")
s = s[:a] + new + "\n\n" + s[b:]

compile(s, str(p), "exec")
p.write_text(s, encoding="utf-8")
print("patched", len(s), "bytes")
