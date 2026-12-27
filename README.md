# Leaderboard health log

This branch is written by `.github/workflows/leaderboard-health.yml` on `main`.
The workflow checks the leaderboard API every 15 minutes and adds one JSON line per check to `leaderboard-health.jsonl`.
It also refreshes `summary.json` and this file. It never changes the site on `main`.

- API: `https://md-nexa-arcade-hub-cyd50b.freebuff.site`
- Calls: `GET /api/health` and `GET /api/week?limit=50&days=7`, with `Origin: https://mdnexa.online` (the same call the leaderboard page makes).
- `ok`: both calls answer HTTP 200 with valid JSON, the right CORS header and `ok: true`, under the slow limits.
- `slow`: both calls work, but health is over 2500 ms or week is over 4000 ms.
- `down`: timeout (12 s), network error, HTTP other than 200, bad JSON, `ok` not true, no players list, or CORS missing or wrong.
- The workflow run fails on `slow` or `down`, so the failure shows in the Actions tab and GitHub sends a notice.
- Times are UTC. The log keeps the last 60 days.

## Latest check

| Item | Value |
| --- | --- |
| Status | **OK** |
| Checked at | 2026-12-27 16:24:55 UTC |
| Reasons | none |
| Health | HTTP 200 in 1153 ms (TTFB 1152 ms) |
| Week | HTTP 200 in 451 ms (TTFB 451 ms), 34 players, no duplicate names |
| CORS (health / week) | `https://mdnexa.online` / `https://mdnexa.online` |
| Worker | version 10, 307 runs, 1 reviews, 10 votes, backup age 149 min |

## Last 24 hours and all recorded checks

| Window | Checks | OK | Slow | Down | Uptime | Avg health | Max health | Avg week | p95 week | Max week |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Last 24 h | 5 | 5 | 0 | 0 | 100.0% | 1062 ms | 1835 ms | 331 ms | 504 ms | 504 ms |
| All recorded | 26 | 25 | 1 | 0 | 100.0% | 868 ms | 1899 ms | 1151 ms | 3968 ms | 4692 ms |

Monitor since 2026-12-21 19:35:36 UTC. Last ok 2026-12-27 16:24:55 UTC. Last slow 2026-12-23 20:38:09 UTC. Last down -.

## Recent incidents (last 20)

| Time (UTC) | Status | Details |
| --- | --- | --- |
| 2026-12-23 20:38:09 UTC | slow | week slow: 4692 ms > 4000 ms |

## What one log line holds

Each `leaderboard-health.jsonl` line has `checked_at`, `status`, `reasons`, `health` and `week`.
`health` holds the HTTP code, DNS / connect / TLS / TTFB / total times in ms, CORS header, worker version, counts and backup age.
`week` holds the same timings plus the number of players and any duplicate names.
`summary.json` holds the same totals as this page.
