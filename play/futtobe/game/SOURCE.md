# Futtobe — source and changes

- Upstream: https://github.com/tingwei628/Futtobe (MIT, Copyright (c) 2026 Tingwei)
- Files hosted here: the repository's `public/` folder, unmodified, except that `_headers` (a Cloudflare Pages header file) was removed.
- Licence text: `LICENSE-futtobe.txt` (MIT). Third-party notices: `THIRD-PARTY-NOTICES.md` (three.js r180 MIT; Barlow and Barlow Condensed fonts, SIL OFL 1.1).
- Not hosted: the `worker/` folder (Cloudflare Worker + Durable Object room relay). The game's Multiplayer button looks for a room relay at `/api/room/…` on the same site; this static host has none, so online rooms are off here and the single-player mode (up to 16 fighters, bots fill the rest) is the active mode.
- Kept as-is: fonts, models, audio, game logic. No modifications were made to the game code.
