# Removes the retired GoatCounter tag from every page.
#
# The site now counts page views with its own beacon (injected by
# counter.yml). GoatCounter stayed behind on the two play pages, which
# meant double counting and a third-party script on pages where the
# privacy policy says there is none. Idempotent.
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
TAG = re.compile(r'<script[^>]*goatcounter[^>]*>\s*</script>', re.I)

changed = []
for path in sorted(ROOT.rglob("*.html")):
    if ".git" in path.parts:
        continue
    html = path.read_text(encoding="utf-8")
    if "goatcounter" not in html:
        continue
    new = TAG.sub("", html)
    new = re.sub(r'\n?[^\n<]*goatcounter[^\n]*\n', "\n", new) if "goatcounter" in new else new
    if new != html:
        path.write_text(new, encoding="utf-8")
        changed.append(str(path.relative_to(ROOT)))

print("cleaned", len(changed))
for p in changed:
    print(" ", p)
