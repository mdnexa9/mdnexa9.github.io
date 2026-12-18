#!/usr/bin/env bash
# MD Nexa analytics worker — one-shot deploy.
#
# What it does, in order:
#   1. Checks the Cloudflare credentials in the environment.
#   2. Creates the D1 database "mdnexa-hits" if it does not exist and
#      writes its id into wrangler.jsonc.
#   3. Applies schema.sql (safe to run again: CREATE ... IF NOT EXISTS).
#   4. Stores the STATS_TOKEN secret and deploys the worker.
#   5. Points the site at the new worker URL (assets/track.js and
#      play/arcade-events.js).
#   6. Sends test arcade events and checks that they appear in /api/stats.
#
# Required environment variables (save them in Freebuff: Settings ->
# Project settings -> Secrets):
#   CLOUDFLARE_API_TOKEN    token with Workers Scripts:Edit and D1:Edit
#   CLOUDFLARE_ACCOUNT_ID   account id from the Cloudflare dashboard
#   STATS_TOKEN             any long random string (also used to read stats)
#
# Usage:
#   bash worker/analytics/deploy.sh            # real deploy
#   bash worker/analytics/deploy.sh --dry-run  # print the plan, change nothing
#   bash worker/analytics/deploy.sh --help

set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
DB_NAME="mdnexa-hits"
WORKER_NAME="mdnexa-hits"
CONFIG="$HERE/wrangler.jsonc"
SCHEMA="$HERE/schema.sql"
ORIGIN="https://mdnexa.online"
OLD_URL="https://md-nexa-ndryar-preview.freebuff.site/api/hit"
WRANGLER=(npx wrangler@4)
DRY=0

for arg in "$@"; do
  case "$arg" in
    --dry-run) DRY=1 ;;
    -h|--help)
      sed -n '2,30p' "$0" | sed 's/^# \{0,1\}//'
      exit 0
      ;;
    *)
      echo "Unknown option: $arg (try --help)" >&2
      exit 64
      ;;
  esac
done

say() { printf '\n== %s\n' "$*"; }
ok() { printf 'OK   %s\n' "$*"; }
warn() { printf 'WARN %s\n' "$*"; }
die() { printf 'ERROR %s\n' "$*" >&2; exit 1; }

run() {
  if [ "$DRY" = 1 ]; then
    printf 'DRY  %s\n' "$*"
  else
    "$@"
  fi
}

# ---------------------------------------------------------------- 1. credentials

say "1/6 credentials"
MISSING=()
[ -n "${CLOUDFLARE_API_TOKEN:-}" ] || MISSING+=("CLOUDFLARE_API_TOKEN")
[ -n "${CLOUDFLARE_ACCOUNT_ID:-}" ] || MISSING+=("CLOUDFLARE_ACCOUNT_ID")
[ -n "${STATS_TOKEN:-}" ] || MISSING+=("STATS_TOKEN")

if [ "${#MISSING[@]}" -gt 0 ]; then
  if [ "$DRY" = 1 ]; then
    warn "missing in this shell: ${MISSING[*]}"
    warn "a real run would stop here. Save them in Freebuff: Settings -> Project settings -> Secrets."
  else
    printf 'ERROR missing environment variables: %s\n' "${MISSING[*]}" >&2
    printf 'Save them in Freebuff: Settings -> Project settings -> Secrets, then run this script again.\n' >&2
    exit 2
  fi
else
  ok "all three secrets are set (values not printed)"
fi

for f in "$CONFIG" "$SCHEMA" "$ROOT/assets/track.js" "$ROOT/play/arcade-events.js"; do
  [ -f "$f" ] || die "file not found: $f"
done
command -v curl >/dev/null 2>&1 || die "curl is required"
command -v python3 >/dev/null 2>&1 || die "python3 is required"

if [ "$DRY" = 1 ]; then
  say "2/6 plan: database"
  echo "DRY  ${WRANGLER[*]} d1 list --json   # look for $DB_NAME"
  echo "DRY  ${WRANGLER[*]} d1 create $DB_NAME   # only when missing"
  echo "DRY  write the new database_id into worker/analytics/wrangler.jsonc"
  say "3/6 plan: schema"
  echo "DRY  ${WRANGLER[*]} d1 execute $DB_NAME --remote --file=schema.sql"
  say "4/6 plan: secret + deploy"
  echo "DRY  ${WRANGLER[*]} secret put STATS_TOKEN   # reads the value from \$STATS_TOKEN"
  echo "DRY  ${WRANGLER[*]} deploy --config wrangler.jsonc   # prints https://$WORKER_NAME.<account>.workers.dev"
  say "5/6 plan: point the site at the worker"
  echo "DRY  rewrite $OLD_URL in assets/track.js and play/arcade-events.js"
  echo "DRY  with the new https://$WORKER_NAME.<account>.workers.dev/api/hit"
  say "6/6 plan: verify arcade events"
  echo "DRY  POST game_open, game_start, game_score, arcade_filter to /api/hit (origin $ORIGIN)"
  echo "DRY  GET /api/stats?days=1 with x-stats-token and check the counts went up"
  say "dry run finished — nothing was changed"
  exit 0
fi

if [ "${#MISSING[@]}" -gt 0 ]; then exit 2; fi
export CLOUDFLARE_API_TOKEN CLOUDFLARE_ACCOUNT_ID

say "checking Cloudflare login"
if ! "${WRANGLER[@]}" whoami >/tmp/mdn-whoami.txt 2>&1; then
  cat /tmp/mdn-whoami.txt >&2
  die "wrangler is not authenticated. Check CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID."
fi
grep -qi "you are logged in\|associated with the email\|Account ID" /tmp/mdn-whoami.txt || {
  cat /tmp/mdn-whoami.txt >&2
  die "wrangler did not accept the token"
}
ok "Cloudflare accepted the token"

# ---------------------------------------------------------------- 2. database

say "2/6 database $DB_NAME"
DB_ID="$(python3 - "$CONFIG" <<'PY'
import json, re, sys, pathlib
text = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
text = re.sub(r"//.*", "", text)
m = re.search(r'"database_id"\s*:\s*"([^"]+)"', text)
print(m.group(1) if m else "")
PY
)"
if [ -z "$DB_ID" ] || printf '%s' "$DB_ID" | grep -q '<'; then
  DB_ID=""
fi

if [ -z "$DB_ID" ]; then
  LIST="$("${WRANGLER[@]}" d1 list --json 2>/tmp/mdn-d1-list.err || true)"
  DB_ID="$(printf '%s' "$LIST" | python3 -c '
import json, sys
try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)
if isinstance(data, dict):
    data = data.get("result", data.get("databases", []))
for row in data or []:
    if isinstance(row, dict) and row.get("name") == "'"$DB_NAME"'":
        print(row.get("uuid") or row.get("database_id") or "")
        break
')"
fi

if [ -z "$DB_ID" ]; then
  echo "database $DB_NAME not found, creating it"
  CREATE="$("${WRANGLER[@]}" d1 create "$DB_NAME" 2>&1)" || { printf '%s\n' "$CREATE" >&2; die "d1 create failed"; }
  printf '%s\n' "$CREATE"
  DB_ID="$(printf '%s' "$CREATE" | grep -Eo '[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}' | head -n1 || true)"
  [ -n "$DB_ID" ] || die "could not read the database id from d1 create output"
  if [ -z "$(grep -Eo '"database_id"\s*:\s*"[^"<]+' "$CONFIG" || true)" ]; then
    python3 - "$CONFIG" "$DB_ID" <<'PY'
import re, sys, pathlib
p = pathlib.Path(sys.argv[1]); db = sys.argv[2]
text = p.read_text(encoding="utf-8")
text, n = re.subn(r'("database_id"\s*:\s*")[^"]*(")', lambda m: m.group(1) + db + m.group(2), text, count=1)
if n != 1:
    raise SystemExit("database_id line not found in wrangler.jsonc")
p.write_text(text, encoding="utf-8")
print("wrangler.jsonc updated with database_id")
PY
  fi
fi
ok "database id: $DB_ID"

# ---------------------------------------------------------------- 3. schema

say "3/6 schema"
"${WRANGLER[@]}" d1 execute "$DB_NAME" --remote --file="$SCHEMA"
ok "schema applied (tables and indexes exist)"

# ---------------------------------------------------------------- 4. deploy

say "4/6 secret + deploy"
printf '%s' "$STATS_TOKEN" | "${WRANGLER[@]}" secret put STATS_TOKEN --config "$CONFIG" >/dev/null
ok "STATS_TOKEN stored on the worker"
DEPLOY_OUT="$("${WRANGLER[@]}" deploy --config "$CONFIG" 2>&1)" || { printf '%s\n' "$DEPLOY_OUT" >&2; die "wrangler deploy failed"; }
printf '%s\n' "$DEPLOY_OUT" | tail -n 20
WORKER_URL="$(printf '%s' "$DEPLOY_OUT" | grep -Eo "https://${WORKER_NAME}\.[a-z0-9-]+\.workers\.dev" | head -n1 || true)"
[ -n "$WORKER_URL" ] || WORKER_URL="$(printf '%s' "$DEPLOY_OUT" | grep -Eo 'https://[a-z0-9.-]+\.workers\.dev' | head -n1 || true)"
[ -n "$WORKER_URL" ] || die "deployed, but could not find the workers.dev URL in the output"
HIT_URL="$WORKER_URL/api/hit"
ok "worker live at $WORKER_URL"

# ---------------------------------------------------------------- 5. point site

say "5/6 point the site at the new worker"
python3 - "$ROOT" "$HIT_URL" <<'PY'
import re, sys, pathlib
root = pathlib.Path(sys.argv[1]); new = sys.argv[2]
old = "https://md-nexa-ndryar-preview.freebuff.site/api/hit"
pat = re.compile(r"https://[a-z0-9.-]+\.workers\.dev/api/hit|" + re.escape(old))
changed = 0
for rel in ("assets/track.js", "play/arcade-events.js"):
    p = root / rel
    text = p.read_text(encoding="utf-8")
    updated, n = pat.subn(new, text)
    if n == 0 and new not in text:
        raise SystemExit("counter URL not found in " + rel)
    if updated != text:
        p.write_text(updated, encoding="utf-8")
        changed += 1
    print(("updated " if updated != text else "already set ") + rel)
print("files updated:", changed)
PY
ok "site now posts to $HIT_URL"

# ---------------------------------------------------------------- 6. verify events

say "6/6 verify arcade events in /api/stats"
BASE="$WORKER_URL"
PROBE="/play/__deploy_probe_$(date +%s)__/play/"

stats() {
  curl -fsS -m 20 -H "x-stats-token: $STATS_TOKEN" "$BASE/api/stats?days=1"
}

before="$(stats)" || die "/api/stats did not answer with STATS_TOKEN (status or token problem)"
echo "$before" | python3 -c 'import json,sys; d=json.load(sys.stdin); print("before:", {r["event"]: r["n"] for r in d.get("totals", [])})'

send() {
  local body="$1"
  curl -sS -m 20 -o /dev/null -w '%{http_code}' \
    -X POST -H "content-type: text/plain" -H "origin: $ORIGIN" \
    --data "$body" "$BASE/api/hit"
}

for payload in \
  "{\"e\":\"game_open\",\"p\":\"$PROBE\"}" \
  "{\"e\":\"game_start\",\"p\":\"$PROBE\"}" \
  "{\"e\":\"game_score\",\"p\":\"$PROBE\"}" \
  "{\"e\":\"arcade_filter\",\"p\":\"$PROBE\"}"; do
  code="$(send "$payload")"
  [ "$code" = "204" ] || die "/api/hit answered $code for $payload"
done
ok "4 test events accepted with HTTP 204"

sleep 2
after="$(stats)" || die "/api/stats failed after the test events"

echo "$before" > /tmp/mdn-stats-before.json
echo "$after" > /tmp/mdn-stats-after.json
if python3 - <<'PY'
import json
before = {r["event"]: r["n"] for r in json.load(open("/tmp/mdn-stats-before.json")).get("totals", [])}
after = {r["event"]: r["n"] for r in json.load(open("/tmp/mdn-stats-after.json")).get("totals", [])}
need = ["game_open", "game_start", "game_score", "arcade_filter"]
ok = True
for e in need:
    b = before.get(e, 0); a = after.get(e, 0)
    print(f"{e}: {b} -> {a} {'OK' if a > b else 'MISSING'}")
    ok = ok and a > b
raise SystemExit(0 if ok else 1)
PY
then
  ok "arcade events arrive in /api/stats"
  printf '\nDone. The site files (assets/track.js, play/arcade-events.js, worker/analytics/wrangler.jsonc) changed:\n'
  printf 'publish them with the usual site publish/commit.\n'
else
  die "test events did not show up in /api/stats"
fi
