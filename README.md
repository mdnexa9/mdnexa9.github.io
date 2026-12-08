# MD Nexa

Source of the MD Nexa studio site, published with GitHub Pages at https://mdnexa.online/ .

The site presents the studio and its four Android products (MD Work, MD Corpses, MD Bolt Master, MD Darkflow), answers support questions, and serves `app-ads.txt` from the domain root for AdMob verification.

## Structure

- `/` — English home, built on the current design system (`assets/site.css`).
- `/ar/` — Arabic home, same design system with `dir="rtl"`.
- `/md-work/`, `/md-corpses/`, `/md-boltmaster/`, `/md-darkflow/` — English product pages; `/ar/md-work/`, `/ar/md-corpses/`, `/ar/md-boltmaster/`, `/ar/md-darkflow/` — the Arabic ones.
- `/studio/`, `/brand/`, `/contact/`, `/privacy/` — English studio pages.
- `/company/`, `/services/`, `/support/`, `/guide/`, `/articles/`, `/work-hours/`, `/games/`, `/hisab-saat-al-amal/`, `/ajr-al-sa-a/`, `/saat-al-amal-fi-al-shahr/`, `/saat-idafiya/`, `/ajr-mutaakhkhir/` — Arabic pages, still on the older shell (`styles.css`).
- `/en/company/`, `/en/services/`, `/en/support/`, `/en/guide/`, `/en/articles/`, `/en/work-hours/`, `/en/work-hours-tracker/`, `/en/hourly-wage-calculator/`, `/en/overtime-pay-calculator/`, `/en/day-rate-vs-hourly-rate/`, `/en/unpaid-wages/`, `/en/work-time-record/` — English long-form pages on the older shell.
- `/it/`, `/de/`, `/es/`, `/fr/` — localized home pages.
- `/en/`, `/en/md-work/`, `/en/md-corpses/`, `/en/privacy/` are now redirect stubs; their content moved to `/`, `/md-work/`, `/md-corpses/`, `/privacy/`.

## Files

- `index.html`, `assets/site.css` — the current design system (dark navy, cyan-to-violet gradient, Space Grotesk/Cairo loaded per page).
- `styles.css` — the older shell used by the long-form pages.
- `app.js` — language switch for the older shell pages (Arabic/English toggle, contact labels).
- `sitemap.xml` — every public page with its `hreflang` cluster; regenerate it when a page is added.
- `llms.txt`, `llms-full.txt` — machine-readable product facts for assistants.
- `app-ads.txt` — AdMob seller record, must stay at the repository root so Pages serves it at `/app-ads.txt`.
- `assets/` — logo, icons, share card, and `assets/shots/` screenshots used by the product pages.

## Language pairs

Every page repeats the full cluster in its `<link rel="alternate" hreflang>` block, including itself, plus one `x-default` (the English URL when there is one):

| English | Arabic | Italian |
| --- | --- | --- |
| `/` | `/ar/` | — (also `/de/`, `/es/`, `/fr/`) |
| `/md-work/` | `/ar/md-work/` | — |
| `/md-corpses/` | `/ar/md-corpses/` | — |
| `/md-boltmaster/` | `/ar/md-boltmaster/` | — |
| `/md-darkflow/` | `/ar/md-darkflow/` | — |
| `/privacy/` | `/ar/privacy/` | `/it/privacy/` |
| `/en/company/` | `/company/` | — |
| `/en/services/` | `/services/` | — |
| `/en/support/` | `/support/` | — |
| `/en/guide/` | `/guide/` | `/it/` |
| `/en/articles/` | `/articles/` | `/it/articoli/` |
| `/en/work-hours/` | `/work-hours/` | `/it/registro-ore-lavorate/` |

When you add or move a page, update its canonical URL, its alternate block, the same block on every page in its cluster, and `sitemap.xml`.

## Editing

The WhatsApp number and email live in the `CONTACT` object at the top of `app.js`, used by the older-shell pages. The new pages carry the number inline in their contact links.

## Measurement

`assets/track.js` is the only tracker the site loads. 266 pages include it with
`<script src="/assets/track.js" defer></script>`; nothing else should paste a counter inline —
`.github/scripts/counter_host.py` fails if one does.

It does four things: keeps first-touch attribution (`utm_*`, `gclid`, `fbclid`, referrer) in
`localStorage`, stamps every Gumroad link with `utm_source/medium/campaign/content`, pushes
`buy_click`, `outbound_click` and `quote_request` into the `GTM-T6RJDZLR` dataLayer, and sends
one page hit to the first-party counter. Inside a frame it sends nothing: the game stage is a
frame on a page that already counted the visit, so counting both would double every game page.

The counter endpoint is `window.MDNEXA_HIT_URL`, else `<meta name="mdnexa-hit">`, else the
legacy preview host. Deploy the repository's own Worker (`worker/analytics/`) and add the meta
tag to move it in-house — the code and the deploy steps are both in that folder.

GA4 itself lives inside the GTM container: it needs a configuration tag plus three custom-event
triggers (`buy_click`, `outbound_click`, `quote_request`). The dataLayer contract is in
`assets/track.js` and nothing else.

## Scripts

Each one is idempotent and has a `--check` mode for CI:

| Script | Keeps |
| --- | --- |
| `tools/build_sitemap.py` | `sitemap.xml` in step with `content/pages.json` |
| `tools/fix_hreflang.py` | every page's alternate block identical to its cluster in `content/pages.json` |
| `tools/add_utm.py` | every Gumroad link carrying `utm_*` |
| `tools/swap_tracker.py` | every measured page loading `assets/track.js` and no inline counter |
| `.github/scripts/counter_host.py` | no page pasting a beacon of its own |
| `tools/fix_counts.py` | the published game count equal to `play/*/index.html` minus `play/launch-kit` |

## Outbound webhooks

Key site events reach customer endpoints through [Svix](https://docs.svix.com/quickstart): Svix signs each delivery to the Standard Webhooks spec and handles retries and delivery logs, so the site only sends the event.

- `scripts/svix-events.mjs` — creates the Svix client from `SVIX_API_KEY`, ensures the `md-nexa` application, and sends `site.published` with the pages listed in `sitemap.xml`.
- `.github/workflows/webhooks.yml` — runs it after every site push; skipped until the `SVIX_API_KEY` repository secret exists.
- Locally: `npm ci && SVIX_API_KEY=... npm run send-event`; add `DRY_RUN=1` to print the payload without sending.

Environment: `SVIX_API_KEY` (required, empty in `.env.example`), optional `SVIX_APP_ID` (default `md-nexa`), `SVIX_APP_NAME`, `SITEMAP`, `HOST`, `EVENTS_TYPE`, `EVENT_ID`.

## Contact

- WhatsApp: +39 376 144 3811
- Email: mdnexa9@gmail.com
