# First-party hit counter

The site is static, so this Worker is the only server code it has. It replaces the
`md-nexa-ndryar-preview.freebuff.site` endpoint that the pages used to call — a
preview host outside this repository, which is a bad place for the only number the
business is measured by.

What it stores per hit: day, path, referrer host, event name, product SKU, price.
No cookie, no IP, no user agent, no identifier of any kind. It cannot follow one
person between pages, which is why it needs no consent banner.

## Deploy (one time)

```sh
cd worker/analytics
npx wrangler d1 create mdnexa-hits          # copy the database_id into wrangler.jsonc
npx wrangler d1 execute mdnexa-hits --remote --file=schema.sql
npx wrangler secret put STATS_TOKEN          # any long random string you keep
npx wrangler deploy
```

`wrangler deploy` prints the Worker URL, something like
`https://mdnexa-hits.<account>.workers.dev`.

## Point the site at it

Add one line to the `<head>` of the pages you care about (store, products, home,
arcade). `assets/track.js` reads it and nothing else changes:

```html
<meta name="mdnexa-hit" content="https://mdnexa-hits.<account>.workers.dev/api/hit">
```

Without that tag, `track.js` falls back to the old preview endpoint, so no page is
ever silent. To change it in one place for every page, set `window.MDNEXA_HIT_URL`
in a shared inline script before `track.js` loads.

## Reading the numbers

```sh
curl -s -H "x-stats-token: $STATS_TOKEN" \
  "https://mdnexa-hits.<account>.workers.dev/api/stats?days=30"
```

Returns page totals, the 50 busiest paths, the top referrers and — the only line
that decides whether the store works — buy clicks per SKU.

## What this does not replace

The counter answers "how many, from where". It does not answer "who came back",
"which campaign converted" or "what happened after the click". That is what
GA4 through the existing `GTM-T6RJDZLR` container is for: `track.js` pushes
`buy_click`, `outbound_click` and `quote_request` into the dataLayer, so the
container needs three custom-event triggers and one GA4 configuration tag.
Gumroad reports the sale itself; the UTM on every link is what joins the two.
