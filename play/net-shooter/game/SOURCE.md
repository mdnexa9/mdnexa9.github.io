# Net Shooter — source and changes

- Upstream: https://github.com/ai-2070/net-fps (MIT, Copyright (c) 2026 AI 2070 Contributors)
- Files hosted here: the static build written by `npm ci && npm run build` (esbuild) from the repository's `master` branch: `index.html`, `css/style.css`, `js/main.js`, `js/net-*.js`, `js/chunk-*.js`, `js/net_leaf.js`, `js/net_leaf_bg.wasm`.
- Licence text: `LICENSE-net-shooter.txt` (MIT). Dependencies bundled in `js/`: three.js (MIT) and @net-mesh/browser (MIT or Apache-2.0).
- Network: solo play loads no networking code. Co-op (2–4 players, peer-to-peer WebRTC) uses NET's public anchor `https://anchor.ai2070.net` only to introduce players to each other. Typography loads from Google Fonts.
- Changes: `score-bridge.js` (new, MD Nexa) is loaded from `index.html` before `js/main.js`. It reads `#hud-kills` ("Targets down") and, when the HUD hides (run ends / back to menu) or the page closes, posts `{type:'mdn:score', score, game:'net-shooter'}` to the play page (`/play/bridge.js`), which records the personal best and posts it to the arena board. No game or network code was changed. The upstream `<link rel="canonical">`/Open Graph tags still point at the upstream demo and are not used inside the iframe.
