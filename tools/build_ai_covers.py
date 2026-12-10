#!/usr/bin/env python3
"""Install the painted arcade icons from qa/art/ into play/covers/.

Each file in qa/art is named after what it replaces:
  <slug>.jpg        -> play/covers/<slug>.jpg  (512x512 game icon)
  genre-<name>.jpg  -> play/covers/<name>-games.jpg (or tower-defence) 360x360

The art is ours (made for this site), so it carries no third-party logo,
character or trade dress. Run from the repo root:

    python3 tools/build_ai_covers.py
"""
import json
import pathlib

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
ART = ROOT.parent / "qa" / "art"
COVERS = ROOT / "play" / "covers"

GENRES = {
    "idle": "idle-games",
    "strategy": "strategy-games",
    "card": "card-games",
    "rpg": "rpg-games",
    "tower": "tower-defence-games",
    "puzzle": "puzzle-games",
    "tycoon": "tycoon-games",
    "shooting": "shooting-games",
}


def square(path, side):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    edge = min(w, h)
    im = im.crop(((w - edge) // 2, (h - edge) // 2, (w + edge) // 2, (h + edge) // 2))
    return im.resize((side, side), Image.LANCZOS)


def main():
    done = []
    for src in sorted(ART.glob("*.jpg")):
        stem = src.stem
        if stem.startswith("genre-"):
            key = stem.split("-", 1)[1]
            name = GENRES.get(key)
            if not name:
                continue
            out = COVERS / f"{name}.jpg"
            square(src, 360).save(out, "JPEG", quality=88, optimize=True, progressive=True)
        else:
            out = COVERS / f"{stem}.jpg"
            square(src, 512).save(out, "JPEG", quality=90, optimize=True, progressive=True)
        done.append(out.name)
    manifest = COVERS / "manifest.json"
    if manifest.exists():
        data = json.loads(manifest.read_text(encoding="utf-8"))
        data.setdefault("painted", [])
        data["painted"] = sorted(set(data["painted"]) | {d.rsplit(".", 1)[0] for d in done})
        manifest.write_text(json.dumps(data, indent=1), encoding="utf-8")
    print(f"{len(done)} covers written: {', '.join(done)}")


if __name__ == "__main__":
    main()
