#!/usr/bin/env bash
# Finish the Trailer Kit on Gumroad: complete the upload, attach the file,
# add the cover, and publish the product.
#
# Why this exists: the Gumroad connector can presign and upload bytes, but it
# has no "complete upload" call, and it cannot set "published". Both need the
# account token. Put the token in a project secret named GUMROAD_ACCESS_TOKEN
# (Gumroad: Settings -> Advanced -> create an application token, scope "edit
# products"), then run this script.
#
#   bash tools/gumroad_finish.sh --presign
#   bash tools/gumroad_finish.sh --key KEY --url URL --etag ETAG
#
# --presign  start a fresh upload, PUT the ZIP, print the key/url/etag.
# --key/--url/--etag  finish an upload that was already PUT to S3.
set -euo pipefail

PRODUCT_ID="bB5L0m95bMnckjRzKEnRQg=="
ZIP="downloads/trailer-kit-v1.0.zip"
COVER_URL="https://mdnexa.online/assets/covers/trailer-kit.png"
API="https://api.gumroad.com/v2"

die() { echo "ERROR: $*" >&2; exit 1; }

[ -n "${GUMROAD_ACCESS_TOKEN:-}" ] || die "GUMROAD_ACCESS_TOKEN is not set. Save it as a project secret."

presign() {
  local size json key url
  size=$(wc -c <"$ZIP" | tr -d ' ')
  json=$(curl -sS -X POST "$API/files/presign" \
    -H "Authorization: Bearer $GUMROAD_ACCESS_TOKEN" \
    --data-urlencode "filename=md-nexa-trailer-kit-v1.0.zip" \
    --data-urlencode "file_size=$size")
  key=$(printf '%s' "$json" | python3 -c 'import json,sys;print(json.load(sys.stdin)["file_key"])')
  url=$(printf '%s' "$json" | python3 -c 'import json,sys;print(json.load(sys.stdin)["parts"][0]["presigned_url"])')
  local etag
  etag=$(curl -sS -X PUT --data-binary "@$ZIP" "$url" -D - -o /dev/null \
    | tr -d '\r' | awk 'tolower($1)=="etag:"{gsub(/"/,"",$2);print $2}')
  [ -n "$etag" ] || die "the S3 upload returned no ETag"
  echo "uploaded bytes to $key"
  echo "next: bash tools/gumroad_finish.sh --key '$key' --url 'https://s3.amazonaws.com/gumroad/$key' --etag '$etag'"
}

complete() {
  local key="$1" url="$2" etag="$3" json done_url
  json=$(curl -sS -X POST "$API/files/complete" \
    -H "Authorization: Bearer $GUMROAD_ACCESS_TOKEN" \
    --data-urlencode "file_key=$key" \
    --data-urlencode "file_url=$url" \
    --data-urlencode "parts[0][part_number]=1" \
    --data-urlencode "parts[0][etag]=$etag")
  printf '%s\n' "$json" | grep -q '"success":true' || die "complete failed: $json"
  done_url=$(printf '%s' "$json" | python3 -c 'import json,sys;print(json.load(sys.stdin).get("file_url",""))')
  [ -n "$done_url" ] || die "complete returned no file_url: $json"
  echo "uploaded: $done_url"
  printf '%s' "$done_url"
}

attach_and_publish() {
  local file_url="$1" out
  out=$(curl -sS -X PUT "$API/products/$PRODUCT_ID" \
    -H "Authorization: Bearer $GUMROAD_ACCESS_TOKEN" \
    -H "Content-Type: application/json" \
    -d "{\"published\":true,\"files\":[{\"url\":\"$file_url\",\"display_name\":\"md-nexa-trailer-kit-v1.0.zip\"}]}")
  printf '%s\n' "$out" | grep -q '"success":true' || die "product update failed: $out"
  printf '%s\n' "$out" | python3 -c 'import json,sys;p=json.load(sys.stdin)["product"];print("published:",p["published"],"price:",p["formatted_price"],"files:",len(p["files"]))'
}

add_cover() {
  local out
  out=$(curl -sS -X POST "$API/products/$PRODUCT_ID/covers" \
    -H "Authorization: Bearer $GUMROAD_ACCESS_TOKEN" \
    --data-urlencode "cover_url=$COVER_URL")
  printf '%s\n' "$out" | grep -q '"success":true' && echo "cover added" || echo "cover: $out"
}

case "${1:-}" in
  --presign)
    presign
    ;;
  --key)
    [ $# -eq 6 ] || die "usage: --key KEY --url URL --etag ETAG"
    file_url=$(complete "$2" "$4" "$6")
    attach_and_publish "$file_url"
    add_cover
    ;;
  *)
    echo "usage: $0 --presign | --key KEY --url URL --etag ETAG" >&2
    exit 2
    ;;
esac
