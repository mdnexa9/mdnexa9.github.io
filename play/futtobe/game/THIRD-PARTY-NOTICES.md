# Futtobe licenses and third-party notices

Copyright (c) 2026 Tingwei. The original Futtobe code and assets are distributed under the [MIT License](LICENSE). The components below retain their respective licenses and copyright notices.

## Bundled components

| Component | Files and attribution | License |
| --- | --- | --- |
| [Three.js](https://github.com/mrdoob/three.js/tree/r180) | `three` 0.180.0, unmodified `three.module.min.js` and `three.core.min.js`. Copyright © 2010–2025 three.js authors. | [MIT](public/vendor/three-LICENSE.txt) |
| [Barlow](https://github.com/jpt/barlow) | `@fontsource/barlow` 5.3.1, Latin 700 normal WOFF2. Copyright 2017 The Barlow Project Authors. | [OFL 1.1](public/vendor/barlow-LICENSE.txt) |
| [Barlow Condensed](https://github.com/jpt/barlow) | `@fontsource/barlow-condensed` 5.3.1, Latin 800 italic WOFF2. Copyright 2017 The Barlow Project Authors. | [OFL 1.1](public/vendor/barlow-condensed-LICENSE.txt) |

The font files are distributed unchanged from Fontsource. Include the license texts and copyright notices in [public/vendor](public/vendor) when redistributing the bundled files.

## Development tools

Wrangler 4.177.0 (MIT OR Apache-2.0) handles local development and deployment. [package-lock.json](package-lock.json) records the toolchain versions and declared licenses. Some platform-specific packages for sharp and libvips include components under LGPL-3.0-or-later. These binaries are excluded from the browser assets and Worker. Review their licenses separately if you redistribute the toolchain or `node_modules`.

## Original assets and review scope

Futtobe builds the fighters, helmets, scarves, hammers, floating islands, trees, and arena markings from geometry in [models.js](public/view/models.js). The project supplies the SVG title and icons, character animations, wave effects, shields, and particles. Web Audio oscillators synthesize short sound effects. The game uses no external audio recordings, music, or samples.

The source review covered the project files, package declarations, and bundled assets. It found no commercial game files, copied characters, external asset CDNs, or unlisted asset libraries. The review did not include a trademark search, a market-wide design comparison, or independent legal review. It does not establish whether the name can be registered in any jurisdiction.
