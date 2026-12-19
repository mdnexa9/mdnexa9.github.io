#!/usr/bin/env python3
"""Stamp sw.js with today's cache version so each publish clears old caches.

Run after every build and before publish:

    python3 tools/stamp_sw.py
"""
import datetime
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SW = ROOT / "sw.js"


def main():
    text = SW.read_text(encoding="utf-8")
    day = datetime.date.today().isoformat()
    new = re.sub(r"var VERSION = '[^']+';", "var VERSION = 'mdn-arcade-%s';" % day, text, count=1)
    if new == text:
        print("sw.js: version already mdn-arcade-%s" % day)
        return 0
    SW.write_text(new, encoding="utf-8")
    print("sw.js: version -> mdn-arcade-%s" % day)
    return 0


if __name__ == "__main__":
    sys.exit(main())
