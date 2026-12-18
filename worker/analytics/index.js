/**
 * MD Nexa — first-party hit counter.
 *
 * POST /api/hit   text/plain JSON from assets/track.js  -> 204
 * GET  /api/stats JSON, requires the STATS_TOKEN secret -> counts for the last N days
 *
 * The site is static (GitHub Pages), so this Worker is the only server piece.
 * Nothing personal is stored: no cookie, no IP, no user agent. A hit is a path,
 * a referrer host, an event name and a day. That is deliberately not enough to
 * identify anyone, which is what makes it safe to run without a consent banner.
 *
 * See README.md for the deploy steps.
 */

const MAX_BODY = 2 * 1024;
const ALLOWED_EVENTS = new Set([
  'page', 'buy_click',
  // Arcade events (play/arcade-events.js, play/arcade-pwa.js, play/bridge.js).
  'arcade_search', 'arcade_filter', 'arcade_install', 'arcade_offline',
  'game_open', 'game_start', 'game_exit', 'game_score'
]);

function cors(origin, allowed) {
  const ok = allowed.includes(origin);
  return {
    'access-control-allow-origin': ok ? origin : allowed[0] || 'https://mdnexa.online',
    'access-control-allow-methods': 'POST, GET, OPTIONS',
    'access-control-allow-headers': 'content-type',
    'access-control-max-age': '86400',
    vary: 'origin'
  };
}

function clean(value, max) {
  return typeof value === 'string' ? value.slice(0, max) : '';
}

function referrerHost(ref) {
  const value = clean(ref, 300);
  if (!value) return '';
  try {
    return new URL(value).hostname.toLowerCase().slice(0, 120);
  } catch {
    return '';
  }
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const allowed = (env.ALLOWED_ORIGINS || 'https://mdnexa.online,https://www.mdnexa.online')
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);
    const headers = cors(request.headers.get('origin') || '', allowed);

    if (request.method === 'OPTIONS') {
      return new Response(null, { status: 204, headers });
    }

    if (url.pathname === '/api/hit' && request.method === 'POST') {
      const origin = request.headers.get('origin') || '';
      // A beacon without an Origin (curl, a script) is not a browser on our site.
      if (origin && !allowed.includes(origin)) {
        return new Response(null, { status: 403, headers });
      }

      const raw = await request.text();
      if (raw.length > MAX_BODY) return new Response(null, { status: 413, headers });

      let body;
      try {
        body = JSON.parse(raw);
      } catch {
        return new Response(null, { status: 400, headers });
      }

      const event = clean(body.e || 'page', 32);
      if (!ALLOWED_EVENTS.has(event)) return new Response(null, { status: 204, headers });

      const path = clean(body.p || '/', 200) || '/';
      const ref = referrerHost(body.r);
      const sku = clean(body.sku, 64);
      const price = Number.parseFloat(body.price);
      const day = new Date().toISOString().slice(0, 10);

      try {
        await env.DB.prepare(
          'INSERT INTO hits (day, path, referrer, event, sku, price) VALUES (?, ?, ?, ?, ?, ?)'
        )
          .bind(day, path, ref, event, sku, Number.isFinite(price) ? price : null)
          .run();
      } catch {
        // Never surface a storage failure to the visitor's browser.
        return new Response(null, { status: 204, headers });
      }
      return new Response(null, { status: 204, headers });
    }

    if (url.pathname === '/api/stats' && request.method === 'GET') {
      const token = request.headers.get('x-stats-token') || url.searchParams.get('token') || '';
      if (!env.STATS_TOKEN || token !== env.STATS_TOKEN) {
        return new Response(JSON.stringify({ error: 'unauthorized' }), {
          status: 401,
          headers: { ...headers, 'content-type': 'application/json' }
        });
      }
      const days = Math.min(Math.max(Number.parseInt(url.searchParams.get('days') || '30', 10) || 30, 1), 365);
      const since = new Date(Date.now() - days * 86400000).toISOString().slice(0, 10);

      const totals = await env.DB.prepare(
        "SELECT event, COUNT(*) AS n FROM hits WHERE day >= ? GROUP BY event"
      )
        .bind(since)
        .all();
      const paths = await env.DB.prepare(
        "SELECT path, COUNT(*) AS n FROM hits WHERE day >= ? AND event = 'page' GROUP BY path ORDER BY n DESC LIMIT 50"
      )
        .bind(since)
        .all();
      const referrers = await env.DB.prepare(
        "SELECT referrer, COUNT(*) AS n FROM hits WHERE day >= ? AND event = 'page' AND referrer <> '' GROUP BY referrer ORDER BY n DESC LIMIT 25"
      )
        .bind(since)
        .all();
      const buys = await env.DB.prepare(
        "SELECT sku, COUNT(*) AS n FROM hits WHERE day >= ? AND event = 'buy_click' GROUP BY sku ORDER BY n DESC LIMIT 25"
      )
        .bind(since)
        .all();

      return new Response(
        JSON.stringify(
          {
            since,
            days,
            totals: totals.results,
            top_paths: paths.results,
            referrers: referrers.results,
            buy_clicks: buys.results
          },
          null,
          2
        ),
        { headers: { ...headers, 'content-type': 'application/json', 'cache-control': 'no-store' } }
      );
    }

    return new Response('not found', { status: 404, headers });
  }
};
