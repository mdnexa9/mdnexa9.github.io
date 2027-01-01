# Futtobe — source and changes

- Upstream: https://github.com/tingwei628/Futtobe (MIT, Copyright (c) 2026 Tingwei)
- Files hosted here: the repository's `public/` folder, unmodified, except:
  - `_headers` (a Cloudflare Pages header file) was removed.
  - **Online rooms now work on this static host.** `net/socket.js` (new) replaces `WebSocket` in `net/lobby.js` (one line) with a room relay on Supabase Realtime public broadcast channels of the arena project (free plan): Presence lists members and the lowest-id member runs `net/room-core.js` (new), a plain-JS port of the upstream Cloudflare Durable Object `worker/index.js` room state machine. The wire protocol (version 10: join / welcome / room / signal / proposal / confirm / starting / go / live / freeze / frozen / rewind / resynced / resume / finished / abort / leave) is unchanged, so WebRTC signaling (mesh.js) and lockstep (lockstep.js) are untouched. If the coordinating member leaves, the next lowest id takes over and the room returns to the ready screen.
  - `app.js`: after a **solo** match, `conclude()` posts the arena score to the play page with `postMessage({type:'mdn:score', game:'futtobe'})`: `20 × knockouts + 50 × (fighters − 1)` for a win (0 for a loss without knockouts). Nothing else in the game logic changed.
- Differences from the upstream worker: no per-IP rate limiter and no hibernating Durable Object storage; per-client limits stay in force (64 messages/s, 400 messages, 16 KB signal size, 256 KB Supabase broadcast limit is far above it). Channels are public: the 16-character room code is the only secret; direct WebRTC connections can expose network addresses (same warning as upstream).
- Licence text: `LICENSE-futtobe.txt` (MIT). Third-party notices: `THIRD-PARTY-NOTICES.md` (three.js r180 MIT; Barlow and Barlow Condensed fonts, SIL OFL 1.1).
- Kept as-is: fonts, models, audio, view code.
