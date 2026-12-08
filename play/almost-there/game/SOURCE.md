# Almost There - source note

- Upstream: https://github.com/baysaI/almost-there
- Author: Mehmet Baysal (https://baysaI.github.io/almost-there/)
- Commit served here: d5c675e9c4a8e9f85345603f5248620559551c27
- Licence: MIT (see LICENSE), which covers the game and the files inside it.
- Built with: node 22 and the author's own `scripts/make-offline.mjs`

## What we changed

Nothing in the game. The author's offline build downloads the two things the
page used to load from other sites and puts them beside it:

- three.js r128 (MIT) -> vendor/three.min.js
- VT323, Reenie Beanie, Caveat and Cormorant Garamond (Google Fonts, SIL OFL /
  Apache 2.0) -> vendor/fonts.css and vendor/fonts/*.woff2

It then rewrites the page to load those local copies, so the game makes no
request outside this folder. The inline fallback the original page keeps for a
failed CDN is left as the author wrote it; it is never reached, because three.js
is already defined by the local script above it.

## The card

play/covers/almost-there.jpg is drawn for this site, not taken from the game: the
title in the game's own font (VT323, SIL OFL), on the same near-black, with the
diagonal rain the title screen is covered in.

## Credits, as the game itself lists them

Story, design and direction: Mehmet Baysal. Engine: three.js. Fonts: VT323,
Reenie Beanie, Caveat, Cormorant Garamond. Voices and sound: ElevenLabs. The
studio's own credits screen is inside the game.
