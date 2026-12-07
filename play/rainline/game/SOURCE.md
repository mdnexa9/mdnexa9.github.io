# Rainline - source note

- Upstream: https://github.com/marginsystems/rainline
- Author: Marginsystems (https://rainline.openwebarcade.com)
- Commit served here: 164d57d590302eea469e9246fbc7eee54de42117
- Licence: MIT for the code and the files made for the game (see LICENSE);
  the models, textures, sounds and fonts keep the licences listed in ASSETS.md
  (CC0 1.0, CC BY 4.0, SIL OFL 1.1), and those credits are kept here.
- Built with: node 22, `npm ci`, `vite build --mode portal`

## What we changed

Nothing in the game. We ran the author's own portal build, the one they make
for game portals, which already writes relative asset paths and leaves the
site's landing page out.

The private `public/local/` folder the author uses for sounds licensed from
Splice is not in the repository and is not served here: the game runs fully
offline and makes no request outside this folder.

The credits stay where the author put them: ASSETS.md in this folder lists every
shipped file with its source, its changes and its licence, and the licence texts
are beside it.
