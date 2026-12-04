# Renames the browser game from "Neon Dodge" to "Nexa Dodge" everywhere it is
# shown as text. The URL stays /play/dodge/ so the six portal submissions and
# every link already sent keep working. Idempotent.
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXTS = {".html", ".js", ".txt", ".json", ".py", ".md", ".xml"}
PAIRS = [
    ("Neon Dodge", "Nexa Dodge"),
    ("Neon dodge", "Nexa Dodge"),
    ("neon dodge", "nexa dodge"),
]

changed = []
total = 0
for path in sorted(ROOT.rglob("*")):
    if not path.is_file() or ".git" in path.parts or path.suffix.lower() not in EXTS:
        continue
    text = path.read_text(encoding="utf-8", errors="ignore")
    new = text
    hits = 0
    for old, rep in PAIRS:
        hits += new.count(old)
        new = new.replace(old, rep)
    if new != text:
        path.write_text(new, encoding="utf-8")
        changed.append((str(path.relative_to(ROOT)), hits))
        total += hits

print("renamed", total, "in", len(changed), "files")
for p, n in changed:
    print(" ", n, p)
