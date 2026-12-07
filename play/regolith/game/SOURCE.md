# REGOLITH - source note

- Upstream: https://github.com/winchxyz/moon-rover
- Author: winch (https://winchxyz.github.io/moon-rover/)
- Commit served here: f5f25ba6bf7477c612b408b265c9275a4fd1200d
- Licence: MIT (see LICENSE), which covers the game, the vendored three.js and
  the screenshots in the upstream repository.

## What we changed

Nothing in the game. The author ships it as static ES modules with no build
step and no asset files, so index.html, src/, assets/ and vendor/ are copied
exactly as they are at the pinned commit.

The only files left behind are the ones the page never asks for: docs/ (the
screenshots in the upstream README), server.js (a 40-line local static server),
CLAUDE.md and package.json (which only describes that server).

## The card

play/covers/regolith.jpg is a crop of the author's own screenshot
docs/hero.jpg - the rover on the floor of Anaxagoras with its wheel ruts
running back to the horizon - not a capture of our serving copy.

## Credits

Game, code, shaders, textures and audio: winch. Engine: three.js r160 (MIT),
vendored by the author. No third-party fonts, models or sound files: every
texture is drawn in code and every sound is synthesised.
