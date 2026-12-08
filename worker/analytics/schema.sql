-- MD Nexa hit counter schema (Cloudflare D1).
-- Apply once per environment:
--   npx wrangler d1 execute mdnexa-hits --remote --file=worker/analytics/schema.sql
CREATE TABLE IF NOT EXISTS hits (
  id       INTEGER PRIMARY KEY AUTOINCREMENT,
  day      TEXT    NOT NULL,
  path     TEXT    NOT NULL,
  referrer TEXT    NOT NULL DEFAULT '',
  event    TEXT    NOT NULL DEFAULT 'page',
  sku      TEXT    NOT NULL DEFAULT '',
  price    REAL
);

CREATE INDEX IF NOT EXISTS idx_hits_day_event ON hits (day, event);
CREATE INDEX IF NOT EXISTS idx_hits_path      ON hits (path);
