# The Lost Storm - source note

- Upstream: https://github.com/marginsystems/the-lost-storm
- Author: Marginsystems (https://theloststorm.com)
- Commit served here: fb841a39a0a598c10060ffc07099d3c42f62e0ef
- Licence: MIT (see LICENSE in this folder)
- Built with: node 22, `npm ci`, `vite build --mode portal`

## What we changed

Nothing in the game. We ran the author's own portal build, the one they make
for game portals, which already writes relative asset paths and leaves the
site's landing, privacy and terms pages out. We keep that output as it comes,
minus the promo videos under `landing/`, which the game itself never asks for.

The page keeps the author's title-screen credits, the CC BY 4.0 attribution
for the character models and the links to theloststorm.com's guide, privacy
and terms pages, because the licence and the credits ask for them.

Everything the game draws is loaded from this folder: no request goes to
another site.
