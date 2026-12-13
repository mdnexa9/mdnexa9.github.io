#!/usr/bin/env python3
"""Add Instagram, Facebook, YouTube and Mastodon to every footer social row.

Idempotent: a file that already has the Mastodon link is skipped.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

LINKS = [
    ("https://www.instagram.com/mdnexa.studio/", "Instagram"),
    ("https://www.facebook.com/p/MD-Nexa-61596090351733", "Facebook"),
    ("https://www.youtube.com/@mdnexa.studio", "YouTube"),
    ("https://mastodon.social/@mdnexa", "Mastodon"),
]

ANCHORS = "".join(
    ' <a rel="me" style="margin:0 14px 0 0" href="%s">%s</a>' % (url, name)
    for url, name in LINKS
)

SAMeas_NEW = ', "https://www.instagram.com/mdnexa.studio/", "https://www.facebook.com/p/MD-Nexa-61596090351733", "https://www.youtube.com/@mdnexa.studio", "https://mastodon.social/@mdnexa"'


def main() -> int:
    rows = 0
    schemas = 0
    files = 0
    for path in ROOT.rglob("*.html"):
        posix = path.as_posix()
        if "/.git/" in posix or "/node_modules/" in posix or "/play/" in posix:
            continue
        text = path.read_text(encoding="utf-8", errors="surrogateescape")
        if "mastodon.social/@mdnexa" in text:
            continue
        new = text
        if "itch.io</a>" in new:
            new = new.replace(
                'itch.io</a>',
                'itch.io</a>' + ANCHORS,
            )
            rows += new.count("mastodon.social/@mdnexa") - text.count("mastodon.social/@mdnexa")
        # JSON-LD sameAs lists that already name the Instagram profile.
        marker = '"sameAs": ["https://www.facebook.com/p/MD-Nexa-61596090351733"'
        if marker in new and 'mastodon.social/@mdnexa' not in new:
            new = new.replace(
                '"https://www.instagram.com/mdnexa.studio/"]',
                '"https://www.instagram.com/mdnexa.studio/", "https://mastodon.social/@mdnexa"]',
            )
            schemas += 1
        # Home Organisation graph.
        if '"https://mdnexa.hashnode.dev/"]' in new:
            new = new.replace(
                '"https://mdnexa.hashnode.dev/"]',
                '"https://mdnexa.hashnode.dev/"' + SAMeas_NEW + "]",
            )
            schemas += 1
        if new != text:
            path.write_text(new, encoding="utf-8", errors="surrogateescape")
            files += 1
    print("files=%d anchors_added=%d schema_lists=%d" % (files, rows, schemas))
    return 0


if __name__ == "__main__":
    sys.exit(main())
