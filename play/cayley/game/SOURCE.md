# Cayley — source note

- Upstream: https://github.com/lauramionel/cayley-flight-simulator
- Author: Lionel Mora (https://github.com/lauramionel)
- Commit served here: 2d52a5b76208c19d9dcd18ac1a3f954e859f6948
- Licence: MIT (see LICENSE in this folder)
- Playable upstream: https://lauramionel.github.io/cayley-flight-simulator/

## What we changed

Nothing in the simulation. Cayley is a static site — `index.html`, `style.css`,
`js/` and `vendor/three*.js` — so those files are served exactly as the author
publishes them. Copied: index.html, style.css, js/, vendor/, LICENSE and the
upstream README (kept as SOURCE-upstream.md).

Not copied: test/, tools/, docs/ and validation.html. They are development
material and are not needed to fly.

## Network use

The simulator streams real-world data while you fly: map tiles and terrain
from OpenFreeMap / Mapzen / OpenMapTiles / OpenStreetMap, airport data from
OurAirports and live weather from Open-Meteo. Those requests go from your
browser to those services; nothing else leaves this site. The arcade cover is
cropped from the author's own docs/hero.jpg.
