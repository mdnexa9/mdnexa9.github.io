#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A second free download, generated rather than copied.

The Launch Audit lives on Gumroad and itch; our own domain had nothing to hand a
visitor who is about to wrap a web game for Play. This writes a single printable
HTML file at `/downloads/play-submission-checklist.html` — the twelve things that
actually stop a submission, in the order Play Console asks for them — and puts a
card for it on the free page.

Self-contained on purpose: no fonts, no scripts, no network. It prints to two
pages, works with the wifi off, and carries one link back.

Run from the repo root: python3 .github/scripts/pp_free_more.py
Idempotent: the file is rewritten only when its bytes change, the card is added
once.
"""
import os
import re

OUT = "downloads/play-submission-checklist.html"
FREE_PAGE = "free/index.html"

STEPS = [
    ("A WebView is not a website", "Play's minimum-functionality policy rejects apps that only load a URL. Before you submit, the game has to run from files inside the APK, keep working offline, and have no address bar, no pinch-zoom and no browser chrome at all."),
    ("Load from assets, not from file://", "On API 30+ `file://` URLs are blocked inside WebView. Use `WebViewAssetLoader` with an `https://appassets.androidplatform.net/` base, or serve from `assets/` through it — otherwise your game loads a white screen and nothing in the log explains why."),
    ("Turn off the parts of the browser", "`setSupportZoom(false)`, `setBuiltInZoomControls(false)`, `setDisplayZoomControls(false)`, and a viewport meta with `user-scalable=no`. Without these, a two-finger tap zooms the canvas and the game looks broken on every phone."),
    ("Intercept the back button", "`OnBackPressedCallback` should pause or confirm-exit the game, never close the app mid-run. Google's reviewers press back first."),
    ("Unlock audio on the first touch", "Mobile WebView blocks `AudioContext` until a user gesture. Create or `resume()` the context on the first `touchstart`, or the game ships silent and nobody reports it."),
    ("Keep the screen awake", "`FLAG_KEEP_SCREEN_ON` on the window. A reaction game that dims after thirty seconds is a one-star review, not a bug report."),
    ("Lock the orientation you designed for", "Declare `android:screenOrientation` in the manifest and match it to the canvas. If the game supports both, handle `onConfigurationChanged` instead of letting the activity recreate."),
    ("Respect the cutout and the gesture bar", "`layoutInDisplayCutoutMode = shortEdges` plus padding for the navigation bar, or the bottom row of the game sits under the home indicator and cannot be tapped."),
    ("Pause when focus is lost", "Override `onPause`/`onResume` and stop the render loop. A game that keeps running in the background eats battery and gets flagged in Android vitals."),
    ("Make progress survive a kill", "`localStorage` inside WebView is wiped when the app data is cleared, and lost if `domStorageEnabled` is false. Turn it on, and keep anything that matters in native storage as well."),
    ("Ship your own WebView version decision", "The system WebView updates itself on most devices, but not all. Test on the oldest Android version you declare, and raise `minSdk` rather than shipping a canvas that draws nothing on old WebViews."),
    ("Finish the listing before the build", "512×512 icon, 1024×500 feature graphic, at least two screenshots, a privacy policy URL, a data-safety form, and `app-ads.txt` on the website listed in your developer contact — that last one is what stops AdMob paying you."),
]

WHY = """Three of these twelve cost me a rejected build. The list is not advice from a
course; it is the order in which Play Console asks, and the ones it never tells you
about until a reviewer opens the app."""


def page():
    def fmt(s):
        # Backticks in the source text become real inline code, not literal ticks.
        return re.sub(r'`([^`]+)`', r'<code>\1</code>', s)

    rows = "\n".join(
        '<li><b>%d. %s</b><p>%s</p></li>' % (i + 1, fmt(t), fmt(d)) for i, (t, d) in enumerate(STEPS)
    )
    return """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Wrapping a web game for Google Play — the 12 checks before you submit</title>
<meta name="description" content="The twelve things that stop a WebView game from being published on Google Play, in the order Play Console asks for them. One printable file, free, no email.">
<link rel="canonical" href="https://mdnexa.online/downloads/play-submission-checklist.html">
<style>
  :root{color-scheme:light dark;--ink:#0d1220;--muted:#5b6478;--line:#dfe3ec;--accent:#0b6f8f}
  *{box-sizing:border-box}
  body{margin:0;background:#fff;color:var(--ink);font:16px/1.62 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
  .wrap{max-width:760px;margin:0 auto;padding:46px 22px 64px}
  .kicker{display:inline-block;font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);font-weight:700;border:1px solid var(--line);border-radius:999px;padding:6px 12px}
  h1{font-size:clamp(27px,5vw,38px);line-height:1.14;letter-spacing:-.02em;margin:20px 0 12px}
  .lede{color:var(--muted);font-size:17px;margin:0 0 8px}
  .why{color:var(--muted);font-size:14px;border-left:3px solid var(--line);padding-left:14px;margin:22px 0 30px}
  ol{list-style:none;counter-reset:s;margin:0;padding:0}
  ol li{padding:15px 0;border-top:1px solid var(--line)}
  ol li b{display:block;font-size:16.5px;margin-bottom:5px}
  ol li p{margin:0;color:#39404f;font-size:14.5px}
  code{background:#f2f4f8;padding:1px 5px;border-radius:4px;font-size:13px}
  .foot{margin-top:34px;padding-top:18px;border-top:1px solid var(--line);font-size:14px;color:var(--muted)}
  .foot a{color:var(--accent)}
  @media print{
    .wrap{max-width:none;padding:0}
    .kicker{border:0;padding:0}
    ol li{break-inside:avoid;padding:9px 0}
    .foot{margin-top:18px}
  }
  @media (prefers-color-scheme:dark){
    body{background:#0b0f18;color:#e9ecf7}
    ol li p{color:#b8c0d2}
    code{background:#151b28}
    ol li,.foot{border-color:#232b3c}
    .kicker{color:#5ee7ff}
  }
</style>
</head>
<body>
<div class="wrap">
  <span class="kicker">Free · no email · printable</span>
  <h1>Wrapping a web game for Google Play: the twelve checks before you submit</h1>
  <p class="lede">What stops a WebView build from being published, in the order Play Console asks for it — from the asset loader to the file that decides whether AdMob ever pays you.</p>
  <p class="why">%s</p>
  <ol>
%s
  </ol>
  <p class="foot">Kept honest by using it: these are the settings in our own releases. The game source we sell, and the free plays:
  <a href="https://mdnexa.online/products/game-kit/">mdnexa.online/products/game-kit</a> · <a href="https://mdnexa.online/play/dodge/">play/dodge</a>.<br>
  MD Nexa, 5 December 2026. Print this page, keep it next to the release build.</p>
</div>
</body>
</html>
""" % (WHY.replace("\n", " "), rows)


CARD = """
  <div class="kit">
    <span class="kicker">Free · no email · printable</span>
    <h2 style="margin:20px 0 10px">The twelve checks before a Play submission</h2>
    <p class="lede">A WebView is not a website: the asset loader that stops a white screen, the zoom settings that stop a broken canvas,
    the audio unlock, the cutout padding, and the <code>app-ads.txt</code> that decides whether AdMob pays you. One printable file, works offline.</p>
    <div class="row">
      <a class="btn" href="/downloads/play-submission-checklist.html" download>Open the checklist</a>
      <a class="btn ghost" href="/products/game-kit/">The game source we wrap</a>
    </div>
  </div>
"""


def main():
    html = page()
    old = None
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as fh:
            old = fh.read()
    if old != html:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        with open(OUT, "w", encoding="utf-8") as fh:
            fh.write(html)
        print("checklist written: %d bytes" % len(html))
    else:
        print("checklist unchanged")

    if not os.path.exists(FREE_PAGE):
        return 0
    with open(FREE_PAGE, encoding="utf-8") as fh:
        text = fh.read()
    if "/downloads/play-submission-checklist.html" in text:
        print("card already on the free page")
        return 0
    anchor = text.rfind("</div>\n")
    if anchor == -1:
        print("free page shape changed — leaving it alone")
        return 1
    with open(FREE_PAGE, "w", encoding="utf-8") as fh:
        fh.write(text[:anchor] + CARD + text[anchor:])
    print("card added to the free page")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
