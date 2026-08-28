#!/data/data/com.termux/files/usr/bin/bash

set -u

ICECAST_SERVICE="a18-radio102-icecast"
RELAY_SERVICE="a18-radio102-relay"
ICECAST_URL="http://127.0.0.1:8000"
LIVE_URL="${ICECAST_URL}/live"
STATUS_URL="${ICECAST_URL}/status-json.xsl"

PASS=0
FAIL=0

ok() {
    printf 'PASS  %-24s %s\n' "$1" "$2"
    PASS=$((PASS + 1))
}

bad() {
    printf 'FAIL  %-24s %s\n' "$1" "$2"
    FAIL=$((FAIL + 1))
}

echo "=========================================="
echo " A18 RADIO102 HEALTH CHECK"
echo " $(date '+%Y-%m-%d %H:%M:%S %Z')"
echo "=========================================="

echo
echo "[1] ICECAST SERVICE"
if sv status "$ICECAST_SERVICE" 2>&1 | grep -q '^run:'; then
    ok "icecast_service" "run"
else
    bad "icecast_service" "not running"
fi

echo
echo "[2] RELAY SERVICE"
if sv status "$RELAY_SERVICE" 2>&1 | grep -q '^run:'; then
    ok "relay_service" "run"
else
    bad "relay_service" "not running"
fi

echo
echo "[3] FFMPEG COUNT"
FFMPEG_COUNT=$(pgrep -af 'ffmpeg.*127.0.0.1:8000/live' | wc -l)

if [ "$FFMPEG_COUNT" -eq 1 ]; then
    ok "ffmpeg_count" "1"
else
    bad "ffmpeg_count" "$FFMPEG_COUNT (expected 1)"
fi

echo
echo "[4] ICECAST API"

STATUS_JSON=$(curl -sS --max-time 3 "$STATUS_URL" 2>/dev/null || true)

if printf '%s' "$STATUS_JSON" | grep -q '"server_id":"Icecast 2.5.0"'; then
    ok "icecast_api" "reachable"
else
    bad "icecast_api" "unreachable/invalid"
fi

LISTENURL=$(printf '%s' "$STATUS_JSON" |
    grep -o '"listenurl":"[^"]*"' |
    head -1 || true)

if [ -n "$LISTENURL" ]; then
    ok "listenurl" "$LISTENURL"
else
    bad "listenurl" "missing"
fi

LISTENERS=$(printf '%s' "$STATUS_JSON" |
    grep -o '"listeners":[0-9]*' |
    head -1 || true)

echo "      $LISTENERS"

echo
echo "[5] LIVE HTTP"

LIVE_HEADERS=$(curl -sS --max-time 3 \
    "$LIVE_URL" \
    -o /dev/null \
    -w 'HTTP=%{http_code} BYTES=%{size_download}' \
    2>/dev/null || true)

HTTP_CODE=$(printf '%s' "$LIVE_HEADERS" | sed -n 's/.*HTTP=\([0-9]*\).*/\1/p')
BYTES=$(printf '%s' "$LIVE_HEADERS" | sed -n 's/.*BYTES=\([0-9]*\).*/\1/p')

if [ "$HTTP_CODE" = "200" ]; then
    ok "live_http" "HTTP 200"
else
    bad "live_http" "HTTP ${HTTP_CODE:-unknown}"
fi

if [ "${BYTES:-0}" -gt 0 ]; then
    ok "audio_payload" "${BYTES} bytes"
else
    bad "audio_payload" "0 bytes"
fi

echo
echo "=========================================="
echo " RESULT"
echo "=========================================="

TOTAL=$((PASS + FAIL))

echo "PASS:  $PASS"
echo "FAIL:  $FAIL"
echo "TOTAL: $TOTAL"

if [ "$FAIL" -eq 0 ]; then
    echo
    echo "A18 RADIO102 HEALTH: PASS"
    exit 0
else
    echo
    echo "A18 RADIO102 HEALTH: FAIL"
    exit 1
fi
