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
    """A start screen stands still, a game in play moves: keep the first frame
    that follows the biggest change. Fall back to the last frame."""
    if not frames:
        raise RuntimeError("no frame")
    best, best_motion = len(frames) - 1, 0.0
    for i in range(len(frames) - 1):
        m = motion(frames[i], frames[i + 1])
        if m > best_motion:
            best, best_motion = i + 1, m
    return frames[best], best_motion


def capture(page, url, raw):
    resp = page.goto(url, wait_until="commit", timeout=45000)
    if resp is not None and resp.status >= 400:
        raise RuntimeError("http %d" % resp.status)
    page.wait_for_timeout(5200)
    page.add_style_tag(content=HIDE_GATE)
    page.wait_for_timeout(700)
    frames = []
    try:
        box = stage_box(page)
        page.mouse.click(box["x"] + box["w"] / 2, box["y"] + box["h"] / 2)
        page.wait_for_timeout(1600)
        page.keyboard.press("Space")
        page.wait_for_timeout(600)
        page.keyboard.press("Enter")
        page.wait_for_timeout(900)
        for i in range(5):
            fx, fy = PLAY_PATH[i % len(PLAY_PATH)]
            page.mouse.move(box["x"] + box["w"] * fx, box["y"] + box["h"] * fy, steps=10)
            page.keyboard.press(PLAY_KEYS[i % len(PLAY_KEYS)])
            page.wait_for_timeout(700)
            frames.append(grab(page))
    except Exception:
        if not frames:
            frames = [grab(page)]
    shot, moved = pick_frame(frames)
    print("   motion %.2f" % moved)
    raw.write_bytes(shot)


