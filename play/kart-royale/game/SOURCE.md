# Kart Royale - source note

- Upstream: https://github.com/ryancampbell/kart-royale
- Author: Ryan Campbell (https://racing.ryancampbell.com)
- Commit served here: 036c0efb025f5ecf8fc31c405e9d818c61e03e21
- Licence: MIT (see LICENSE), which covers the code and the screenshots in the
  upstream repository.

## What we changed

Nothing in the game. The author ships TypeScript and Vite, so we run their own
build at the pinned commit (`npm ci`, `tsc --noEmit`, `vite build --base=./`)
and serve the output. `--base=./` is the only build argument that differs from
`npm run build`, and it is there so the game loads from /play/kart-royale/game/
instead of asking for files at the root of the site.

The complete source tree is in source/ beside this note (src/, public/, the
test harnesses in tools/, the package files, the README and the art bible), so
this page can be rebuilt without going anywhere else. Only the upstream
screenshots in docs/, the .git folder and the source maps are left out.

## The card

play/covers/kart-royale.jpg is a crop of the author's own screenshot
docs/hero-drift.png - a tier-2 drift through the village section - not a
capture of our serving copy.

## Credits

Game, code, shaders, models, textures, liveries and audio: Ryan Campbell.
Runtime libraries: three.js, postprocessing, n8ao and simplex-noise (all MIT),
installed from the pinned package-lock.json and bundled into the served chunk.
There are no third-party image, model, font or sound files: there is not a
single art asset in the project.
