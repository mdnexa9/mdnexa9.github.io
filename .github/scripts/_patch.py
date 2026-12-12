import pathlib

p = pathlib.Path(".github/scripts/arcade_covers.py")
s = p.read_text(encoding="utf-8")

new = '''def start_game(page, box):
    """Press the start button of the game inside its frame. A canvas game has no
    button: click the canvas, then the middle of the stage."""
    target = page.frame_locator(".pstage iframe")
    for sel in ("#startBtn", "#playBtn", "#againBtn", "text=Explore",
                "text=Start exploring", "text=PLAY", "text=Play",
                "text=TRY AGAIN", "text=Try again", "text=CLICK TO START",
                "text=Start", "text=START"):
        try:
            target.locator(sel).first.click(timeout=1200)
            page.wait_for_timeout(800)
            print("   started with", sel)
            return True
        except Exception:
            continue
    try:
        target.locator("canvas").first.click(force=True, timeout=2000)
    except Exception:
        pass
    page.mouse.click(box["x"] + box["w"] / 2, box["y"] + box["h"] / 2)
    page.wait_for_timeout(800)
    return False


def capture(page, url, raw):
    resp = page.goto(url, wait_until="commit", timeout=45000)
    if resp is not None and resp.status >= 400:
        raise RuntimeError("http %d" % resp.status)
    page.wait_for_timeout(4500)
    page.add_style_tag(content=HIDE_GATE)
    try:
        page.wait_for_selector(".pstage iframe", timeout=20000)
    except Exception:
        pass
    page.wait_for_timeout(2500)
    box = stage_box(page)
    frames = [grab(page)]
    start_game(page, box)
    if not frames or True:
        pass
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

a = s.index("def capture(page, url, raw):")
b = s.index("def accent_of(slug):")
s = s[:a] + new + "\n\n" + s[b:]

compile(s, str(p), "exec")
p.write_text(s, encoding="utf-8")
print("patched", len(s), "bytes")
