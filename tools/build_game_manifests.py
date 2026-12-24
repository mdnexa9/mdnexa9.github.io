#!/usr/bin/env python3
"""Per-game web app manifests (PWA) for the arcade.

Each game gets /play/<slug>/manifest.webmanifest so it can be installed on its
own from its play page (start_url = that game's play page), and every play page
links its own manifest instead of the arcade-wide one.

    python3 tools/build_game_manifests.py
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAY = ROOT / "play"


def short_title(title: str) -> str:
    title = title.strip()
    return title if len(title) <= 14 else title[:13].rstrip(" :-") + "…"


def main() -> None:
    rows = json.loads((PLAY / "games.json").read_text(encoding="utf-8"))
    written = linked = 0
    for g in rows:
        slug = g["slug"]
        title = g["title"]
        blurb = (g.get("blurb") or "").strip()
        if len(blurb) > 150:
            blurb = blurb[:147].rstrip() + "…"
        manifest = {
            "name": f"{title} — MD Nexa Arcade",
            "short_name": short_title(title),
            "description": blurb or f"Play {title} free in your browser on MD Nexa Arcade.",
            "lang": "en",
            "dir": "ltr",
            "id": f"/play/{slug}/",
            "start_url": f"/play/{slug}/play/",
            "scope": f"/play/{slug}/",
            "display": "standalone",
            "orientation": "any",
            "background_color": "#05060c",
            "theme_color": "#05060c",
            "categories": ["games", "entertainment"],
            "icons": [
                {"src": "/assets/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
                {"src": "/assets/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
                {"src": "/assets/icon-512-rounded.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
            ],
        }
        out = PLAY / slug / "manifest.webmanifest"
        out.write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        written += 1
        pp = PLAY / slug / "play" / "index.html"
        if pp.exists():
            html = pp.read_text(encoding="utf-8")
            new = html.replace(
                '<link rel="manifest" href="/site.webmanifest">',
                f'<link rel="manifest" href="/play/{slug}/manifest.webmanifest">',
            )
            if new != html:
                pp.write_text(new, encoding="utf-8")
                linked += 1
    print(f"manifests: {written} written, {linked} play pages linked")


if __name__ == "__main__":
    main()
