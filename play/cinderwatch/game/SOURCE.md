# Cinderwatch - source note

- Upstream: https://github.com/kevintngo/cinderwatch
- Author: kevintngo (https://github.com/kevintngo)
- Commit served here: 6640b81286df8b1fd2e5a745b48211c4a9323f83
- Licence: MIT (see LICENSE in this folder)
- File served: index.html, the author's own build (`python3 tools/build.py` in
  the upstream repository joins src/*.js and inlines three.js from vendor/).

## What we changed

Nothing. The game is a single self-contained HTML file: all models, textures
and sounds are generated in code, and it makes no network requests, so it is
served here exactly as its author built it. The arcade cover is cropped from
the author's own `media/screenshot.jpg`.

The upstream repository's `src/`, `tools/`, `vendor/` and `media/` folders are
not needed at runtime and are not copied here; they stay available upstream at
the commit above.
