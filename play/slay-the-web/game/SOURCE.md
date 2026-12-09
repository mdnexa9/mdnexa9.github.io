# Slay the Web

- Upstream: https://github.com/oskarrough/slaytheweb
- Author: Oskar Rough and contributors
- Licence: AGPL-3.0-or-later

## What is served here

The project's own static build (Astro), version 0.25.0, copied into this folder
as it came out of `npm run build`. The changes are these:

- absolute paths inside the build were pointed at `/play/slay-the-web/game/`
  so the game finds its own images, fonts and pages from this site;
- the two heliotrope font files are served from `fonts/` instead of the
  project's asset host;
- source maps and the service worker file were removed, and the analytics and
  error-reporting scripts the build adds were left out.

The game code itself is unchanged. `LICENSE` holds the full AGPL-3.0 text and
`upstream-src/` holds the project's source tree that this build was made from.
The AGPL asks for the corresponding source: it is in that folder, and the
upstream repository is public at the link above.
