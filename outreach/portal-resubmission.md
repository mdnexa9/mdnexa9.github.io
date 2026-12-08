# Portal re-submission pack

For GameDistribution, GamePix and Lagged. Written after CrazyGames rejected the build,
so the first section is the rejection itself rather than a pitch.

## 1. What we were told

CrazyGames (see `/articles/crazygames-said-no/`) turned the game down on quality. Their
reviewers see thousands of one-input obstacle games a month; "move, dodge, score" reads as
a prototype, not a game. That is a fair verdict and it is also a fixable one: every portal
below has the same two gates, and we were failing the first, not the second.

## 2. The two gates

**Gate A — is it a game?** A player must be able to answer "what am I trying to do, and what
changes when I get better at it" in ten seconds. Our own builds answered the first half and
not the second.

**Gate B — is it integrable?** Each portal injects its own SDK for ads, saves and lifecycle.
A game that assumes its own scoreboard and its own loop will be sent back regardless of how
good it is.

Gate B is a weekend of work. Gate A is the reason to wait a month instead of submitting now.

## 3. What we actually have (verified, not claimed)

| Asset | Where | State |
| --- | --- | --- |
| 128 playable HTML5 games | `/play/` | live, all reachable from the index |
| 107 games written by MD Nexa | `play/games.json` (`own: true`) | licensable, own code |
| ~21 games by other authors | `/play/`, each card names its licence | **cannot be submitted or relicensed** |
| 16:9 trailer and 2:3 portrait video pipeline | `outreach/` scripts, `/products/trailer-kit/` | works, built for portal specs |
| Play Store packaging kit | `/downloads/play-upload-kit.zip` | live |
| Screenshots and covers | `play/covers/`, `assets/covers/` | PNG/SVG per game |
| Android wrapper | `/products/play-launch-kit/` | live, demo playable |

Two facts to keep straight in every email: 128 games are on the site, and **107 of them are
ours to license**. Never offer the other 21 — most are MIT/Apache, some are not, and a
mis-stated licence is the fastest way to lose a partner.

## 4. Fix Gate A on the five games worth submitting

Pick the five with the cleanest loop (`play/games.json` scores them). For each, before the
first email:

1. **One sentence of goal.** "Sort every colour into its own tube" — not "a relaxing puzzle".
2. **Three named levels of progression.** New mechanic, not "faster". Keep the existing
   procedural solvers, they are the unfair advantage: Color Sort proves solvability
   depth-first, Arrow Out's greedy clear cannot dead-end.
3. **A visible count of something** — level reached, stars, streaks. Score alone is a snack
   metric; portals monetise retention.
4. **A one-tap restart and a pause**, plus a keyboard fallback. Reviewers test on desktop.
5. **The SDK hook points marked in code** (`sdk.start()`, `midgame`, `rewarded`) even before
   the SDK is wired. Reviewers look for the seams.

## 5. Per-portal checklist

The three differ in SDK name, required cover ratio and revenue share. Do not copy one
submission into the other two. For each portal, open its developer page and fill this table
before submitting; every row is a rejection reason if wrong.

| Row | GameDistribution | GamePix | Lagged |
| --- | --- | --- | --- |
| SDK file and init call | | | |
| Required cover art ratio | | | |
| Max ZIP size / file count | | | |
| Metadata fields (title, description, tags, controls) | | | |
| External links allowed? | | | |
| Ads: pre-roll, midgame, rewarded | | | |
| Save system: own or SDK | | | |
| Review time quoted | | | |
| Revenue share | | | |
| Contact address for the submission | | | |

## 6. Email — first submission

Subject: `HTML5 game submission — <game name> — MD Nexa`

> Hello,
>
> I would like to submit `<game name>` for your catalogue.
>
> It is a `<one line>` game in plain JavaScript, `<size>` KB, no external requests, no
> login, and it runs on low-end Android. `<Your SDK>` is integrated with pre-roll and
> rewarded hooks wired at the points you document.
>
> Playable build: `<link>` — cover art and screenshots are attached, and the source
> archive is `<size>` KB.
>
> I have five more in the same family if this one fits.
>
> — MD Nexa, mdnexa.online, mdnexa9@gmail.com

Why it is written that way: the reviewer's decision takes about ninety seconds, and every
number they would otherwise have to ask for is in the first three lines.

## 7. Email — resubmission after a quality rejection

Subject: `Resubmission — <game name> — what changed`

> Hello,
>
> You turned `<game name>` down on quality. You were right: it had one input, obstacles and
> a score, and nothing that rewarded a second session.
>
> What changed: `<named mechanic 1>`, `<named mechanic 2>`, a level counter, and a restart
> that does not require a page reload. Same build size, same engine, no new dependencies.
>
> Playable: `<link>`. If it is still short of the bar, tell me which of the two it misses —
> the loop or the integration — and I will not resubmit until it is fixed.
>
> — MD Nexa

The last line is the one that gets answered. It asks for a diagnosis rather than a favour.

## 8. Order of operations

1. Fix Gate A on five games (2–3 weeks). Do not send anything before this.
2. Do Gate B for one portal only, the one with the shortest review time.
3. Submit five games to that one portal. Learn from the answer.
4. Only then repeat Gate B for the other two — the SDK work is per-portal, the game work
   is shared.
