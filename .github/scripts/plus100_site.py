#!/usr/bin/env python3
"""Make every published game count read +100 instead of an exact number.

fix_counts.py keeps the number in step with play/games.json. The arcade page
now says +100, and so must the home page, the products page and the articles.
"""
import os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(os.environ.get("REPO_ROOT") or pathlib.Path(__file__).resolve().parents[2])
p = ROOT / "tools" / "fix_counts.py"
s = p.read_text(encoding="utf-8")

if "DISPLAY_COUNT" not in s:
    s = s.replace("def real_count() -> int:",
                  'DISPLAY_COUNT = "+100"\n\n\ndef real_count() -> str:\n    """The number the pages show."""', 1)
    s = s.replace('    return len(json.loads((ROOT / "play" / "games.json").read_text(encoding="utf-8")))',
                  '    return DISPLAY_COUNT', 1)

    # A lookbehind that already sits after "All " allows the plus sign.
    s = s.replace(r'r"(?<=All )\d{2,3}(?= games\b)"', r'r"(?<=All )\+?\d{2,3}(?= games\b)"')
    s = s.replace(r'r"\b\d{2,3}(?= ', r'r"(?<!\+)\b\d{2,3}(?= ')

    # No doubled sign when a page already says +100.
    s = s.replace('            if not args.check:\n                write_text(path, new, crlf)',
                  '            new = new.replace("++100", "+100")\n            if not args.check:\n                write_text(path, new, crlf)')
    p.write_text(s, encoding="utf-8")
    print("fix_counts.py: counts now show", "+100")

# Arabic numerals: "١١٧ لعبة" becomes "+100 لعبة" on the next pass.
for cmd, cwd in (("fix_counts.py", "tools"),):
    r = subprocess.run([sys.executable, cmd], cwd=str(ROOT / cwd), capture_output=True, text=True)
    print(cmd, r.returncode, (r.stdout or r.stderr).strip()[-300:])
    if r.returncode:
        sys.exit(r.returncode)
