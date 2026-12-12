import pathlib

p = pathlib.Path(".github/scripts/arcade_covers.py")
s = p.read_text(encoding="utf-8")

s = s.replace('"tinyworld"', '"tiny-world"', 1)
s = s.replace('PLAY_KEYS = ["Space", "Enter", "ArrowLeft", "ArrowRight", "KeyW", "KeyD"]',
              'PLAY_KEYS = ["ArrowLeft", "ArrowRight", "ArrowUp", "KeyW", "KeyA", "KeyD"]', 1)

new = '''def pick_frame(frames):
    """The first frame is the start screen. A game in play looks least like it.
    A page that never starts stays close to it, and the cover is then kept."""
    if len(frames) < 3:
        raise RuntimeError("no frame")
    ref = Image.open(io.BytesIO(frames[0])).convert("L").resize((80, 80))
    best, best_score = None, -1.0
    for shot in frames[2:]:
        cur = Image.open(io.BytesIO(shot)).convert("L").resize((80, 80))
        score = ImageStat.Stat(ImageChops.difference(ref, cur)).mean[0]
        if score > best_score:
            best, best_score = shot, score
    if best_score < 6:
        raise RuntimeError("game did not start %.1f" % best_score)
    return best, best_score


def capture(page, url, raw):
    resp = page.goto(url, wait_until="commit", timeout=45000)
    if resp is not None and resp.status >= 400:
        raise RuntimeError("http %d" % resp.status)
    page.wait_for_timeout(5200)
    page.add_style_tag(content=HIDE_GATE)
    page.wait_for_timeout(700)
    box = stage_box(page)
    cx, cy = box["x"] + box["w"] / 2, box["y"] + box["h"] / 2
    frames = [grab(page)]
    page.mouse.click(cx, cy)
    page.wait_for_timeout(1300)
    page.mouse.click(cx, cy)
    page.wait_for_timeout(700)
    for i in range(6):
        fx, fy = PLAY_PATH[i % len(PLAY_PATH)]
        page.mouse.move(box["x"] + box["w"] * fx, box["y"] + box["h"] * fy, steps=12)
        key = PLAY_KEYS[i % len(PLAY_KEYS)]
        page.keyboard.down(key)
        page.wait_for_timeout(200)
        page.keyboard.up(key)
        page.wait_for_timeout(500)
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
