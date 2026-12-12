import pathlib

p = pathlib.Path(".github/scripts/arcade_covers.py")
s = p.read_text(encoding="utf-8")

new = '''def capture(page, url, raw):
    resp = page.goto(url, wait_until="commit", timeout=45000)
    if resp is not None and resp.status >= 400:
        raise RuntimeError("http %d" % resp.status)
    page.wait_for_timeout(4000)
    page.add_style_tag(content=HIDE_GATE)
    try:
        page.wait_for_selector(".pload.off", timeout=20000)
    except Exception:
        pass
    page.wait_for_timeout(800)
    box = stage_box(page)
    cx, cy = box["x"] + box["w"] / 2, box["y"] + box["h"] / 2
    frames = [grab(page)]
    for i in range(8):
        if i % 2 == 0:
            page.mouse.click(cx, cy)
            page.wait_for_timeout(400)
            try:
                page.locator(".pstage canvas").first.click(force=True, timeout=2000)
            except Exception:
                pass
            page.wait_for_timeout(300)
        fx, fy = PLAY_PATH[i % len(PLAY_PATH)]
        page.mouse.move(box["x"] + box["w"] * fx, box["y"] + box["h"] * fy, steps=12)
        key = PLAY_KEYS[i % len(PLAY_KEYS)]
        page.keyboard.down(key)
        page.wait_for_timeout(200)
        page.keyboard.up(key)
        page.wait_for_timeout(450)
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
