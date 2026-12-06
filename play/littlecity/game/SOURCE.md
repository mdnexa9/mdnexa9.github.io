# Little City - source note

- Upstream: https://github.com/yaoderek/littlecity
- Author: Derek Yao (https://github.com/yaoderek), with Nano-AI
- Commit served here: 8f376b15d0e38d6b4e91ebae531a599166c9592a
- Licence: MIT (see LICENSE in this folder)
- Built with: node 22, `npm ci`, `vite build --base=/play/littlecity/game/`

## What we changed

We built the author's sources and kept the output the game needs at runtime.
Two things are different from the author's own deploy:

- The analytics key is empty. The game reads `VITE_POSTHOG_KEY` at build time
  and, with no key, never imports its PostHog client at all, so this copy sends
  no events anywhere.
- `index.html` has its canonical and preview tags rewritten by the build, and
  the links to the upstream `/about/` and `/guide/` pages are removed from the
  hidden page description, because those pages are not part of the game. The
  in-game guide, which is built from the game's own data and pictures, is kept.

The game is otherwise the author's build, unmodified. Nothing is loaded from
another site: the buildings are drawn in code, and the guide pictures and the
piano pieces are served from this folder.
