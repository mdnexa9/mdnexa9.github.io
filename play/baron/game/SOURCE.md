# Baron - source note

- Upstream: https://github.com/dai-studio/ex-baron
- Author: DAI Studio (https://dai.studio)
- Commit served here: 6446159fea6cce3a685321d9499040d4e6f0e8ff
- Licence: BSD 2-Clause (see LICENSE in this folder; the copyright notice is kept)
- Built with: node 22, `npm ci`, `vite build --base=/play/baron/game/`

## What we changed

- The game is built with the arcade's base path so it is served from this
  folder, and the production build is otherwise the author's own.
- The service worker is left out. Its registration points at `/sw.js` and its
  precache list at `/`, which belong to a site at the root of a domain; served
  from a folder it would fail to register and would try to cache the arcade's
  front page. `register()` returns before that code in the source copy this
  build was made from, and `sw.js` is not copied here.
- `index.html` keeps the author's "Built with DAI Studio" badge and its link,
  as the BSD licence's attribution asks.

Everything else, the world, the planes, the sound, is generated in code and
nothing is loaded from another site.
