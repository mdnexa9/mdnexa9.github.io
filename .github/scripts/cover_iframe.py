#!/usr/bin/env python3
"""Last attempt at the eight covers that keep their old artwork.

No Space key (it pauses some games). Two clicks at different spots, then a
long wait, so a start screen has been left before the frame is taken.
"""
import base64
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import arcade_covers as ac  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

SLUGS = ["slay-the-web", "dark-room", "underrun", "hextris", "invaders",
         "six-and-seven", "highway-404", "prism-reaper"]
TITLES = {g["slug"]: g["title"] for g in ac.GAMES}

BOX_JS = """() => {
  const f = document.querySelector('iframe.bx-frame');
  const e = f || document.querySelector('.pstage,.stage') || document.body;
  const q = e.getBoundingClientRect();
  return {x: q.x, y: q.y, w: q.width, h: q.height};
}"""


def shoot(page, slug, raw, wait_ms):
    page.goto("%s/play/%s/play/" % (ac.SITE, slug), wait_until="commit", timeout=45000)
    page.wait_for_timeout(wait_ms)
    page.add_style_tag(content=ac.HIDE_GATE)
    for fx, fy in ((0.5, 0.5), (0.5, 0.62)):
        box = page.evaluate(BOX_JS)
        page.mouse.click(box["x"] + box["w"] * fx, box["y"] + box["h"] * fy)
        page.wait_for_timeout(2500)
    page.wait_for_timeout(6000)
    box = page.evaluate(BOX_JS)
    cdp = page.context.new_cdp_session(page)
    data = cdp.send("Page.captureScreenshot", {
        "format": "png", "fromSurface": True,
        "clip": {"x": max(0, box["x"]), "y": max(0, box["y"]),
                 "width": max(1, box["w"]), "height": max(1, box["h"]), "scale": 1}})
    raw.write_bytes(base64.b64decode(data["data"]))
    cdp.detach()


def main():
    report = []
    with sync_playwright() as p:
        browser = p.chromium.launch(args=ac.LAUNCH_ARGS)
        ctx = browser.new_context(viewport={"width": 1280, "height": 820}, device_scale_factor=1)
        page = ctx.new_page()
        page.set_default_timeout(15000)
        for slug in SLUGS:
            raw = ac.OUT / (slug + ".raw.png")
            dst = ac.OUT / (slug + ".jpg")
            last = ""
            for attempt in range(2):
                try:
                    shoot(page, slug, raw, 7000 + attempt * 6000)
                    size = raw.stat().st_size if raw.exists() else 0
                    if size < 6000 or ac.looks_blank(raw):
                        raise RuntimeError("blank capture %dB" % size)
                    ac.cover(raw, dst, TITLES[slug])
                    report.append("ok   %-20s try%d %6dB" % (slug, attempt + 1, dst.stat().st_size))
                    break
                except Exception as e:
                    last = str(e).splitlines()[0][:90]
                    report.append("try%d %-20s %s" % (attempt + 1, slug, last))
                finally:
                    raw.unlink(missing_ok=True)
            else:
                report.append("keep %-20s %s" % (slug, last))
        browser.close()
    (ac.OUT / "last-run.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))


if __name__ == "__main__":
    main()
