# White-label arcade — offer, prices, emails

The fastest path to money that does not need 15,000 monthly visitors. One buyer at $2,400
replaces 200 sales of a $12 file, and an arcade is the rare thing MD Nexa already owns
outright: 107 games in plain JavaScript, no engine, no dependencies, no server.

## 1. What is being sold

Not the site. A licence to run the games under the buyer's brand, on the buyer's domain.

| Tier | Price | Includes |
| --- | --- | --- |
| **Starter** | **$900** one time | 40 games chosen by the buyer, their logo and colours, one landing page, deployed on their domain or ours, 30 days of fixes |
| **Full arcade** | **$2,400** one time | All 107 own games, categories and search, Arabic + English interface with RTL, their branding, first-party hit counter, deploy + handover, 60 days of fixes |
| **Care** | **$300 / month** | Hosting support, one new game a month, fixes, a monthly traffic note |
| **Custom game** | **$900** each | A branded single-mechanic game built to their campaign brief, 3 weeks |

**Boundaries, stated up front because they protect the deal:**

- 107 games are ours (`play/games.json`, `own: true`). The other ~21 on the site belong to
  other authors under their own licences and are **excluded** from every tier.
- The buyer may not resell the games as a template or a kit. They can run them, brand them,
  monetise them on their own domain.
- Source code is handed over on the Full tier written request. Starter gets a deployed build.

## 2. Who to email

Ranked by how likely a reply is, not by how big the logo is.

1. **Arabic-market web agencies** — they win small brand campaigns and need a "fun" page
   they cannot build in a week.
2. **Telecom / ISP customer portals** — a games tab with no ads and no login is cheap
   retention, and they have a marketing budget line for exactly this.
3. **Kids' education and family content sites** — they need volume, offline-safe, ad-light.
4. **Esports cafés and gaming lounges** — a branded arcade tab for their own site.
5. **Universities and student unions** — orientation pages, stress-week pages, an easy yes
   with a real budget and a hard deadline.
6. **Local news and radio sites** — puzzles drive return visits better than another article.

Twenty targeted emails beat a thousand cold ones. Send ten per day, follow up twice.

## 3. Email 1 — the offer

Subject: `Arcade of 107 games for <their brand> — can be live this month`

> Hi `<name>`,
>
> I build browser games — 107 of them, all my own code, all running here: mdnexa.online/play
>
> I licence the whole arcade to one brand per market, with their logo and colours, on their
> own domain. No ads required, no login, no app to install, and it works on a cheap Android
> phone in a weak connection because there is no server involved.
>
> Two numbers, so you can decide without a call: `$900` for 40 games branded and deployed,
> `$2,400` for all 107 with Arabic and English interfaces and a handover.
>
> If a games tab is on your roadmap this quarter, I can have a branded demo on your domain
> in three days. Want me to send it?
>
> — `<your name>`, MD Nexa · mdnexa.online · mdnexa9@gmail.com

The last line is deliberate: it asks for a small yes (a demo) instead of a large one (a
purchase). Demo first, price second, contract third.

## 4. Email 2 — the demo follow-up (day 3)

Subject: `Re: Arcade for <their brand> — the demo is up`

> Small update: I put the arcade under `<their brand>` colours at `<link>`, 40 games, no
> sign-up. It took a day, which is the point — this is not a build project for you.
>
> If it is not the right moment, say so and I will close the file. If it is, the next step
> is a one-page agreement and a domain.
>
> — `<your name>`

## 5. Email 3 — the close (day 10)

Subject: `Closing the loop — arcade licence for <their brand>`

> I will not keep filling your inbox. Two things if the timing changes:
>
> 1. The licence is one brand per market, so the Arabic arcade slot is open until someone
>    takes it.
> 2. Care is `$300` a month and includes a new game every month, so the arcade does not go
>    stale after launch.
>
> Reply with "later" and I will come back in Q1.
>
> — `<your name>`

## 6. Objections and the honest answers

| They say | Answer |
| --- | --- |
| "We can get a free arcade script." | You can, and it will be 15 games from 2014 with dead ads and a licence you cannot show a lawyer. These are 107 games with a named author and a written licence. |
| "Why one-time and not monthly?" | Because a file does not need a subscription. Care exists for people who want new games, not as a hostage fee. |
| "Can we get exclusivity?" | In their market and category, yes, for 12 months, priced at 2× the tier. |
| "Can you make it look like ours?" | Logo, palette, fonts, copy. The games themselves keep their mechanics — reskinning 107 games is a different project and priced as one. |
| "What if a game breaks on iOS?" | Fixes are included for 30–60 days, and after that Care covers it. Every game is vanilla JS; there is no build to rot. |

## 7. What to have ready before the first email

- [ ] A branded demo of 10 games under a fake logo, deployed on a subdomain. Screenshots of
      a branded arcade convert far better than a description of one.
- [ ] A one-page licence PDF: scope (107 games, named), term, territory, what is excluded
      (the other authors' games), what the buyer may not do (resell as a kit).
- [ ] A one-page invoice template and one payment method that works internationally.
- [ ] The hit counter deployed (`worker/analytics/`), so the first month of the buyer's
      traffic is a number you can put in the Care renewal email.
