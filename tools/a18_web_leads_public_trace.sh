#!/data/data/com.termux/files/usr/bin/bash

set -Eeuo pipefail
umask 077

PREFIX="${PREFIX:-/data/data/com.termux/files/usr}"
PROJECT="$HOME/AntiVavilon"

BACKEND="$PREFIX/var/service/a18-web-leads"
TUNNEL="$PREFIX/var/service/a18-web-leads-tunnel"

CLOUDFLARED="$PREFIX/bin/cloudflared"
CONFIG="$PROJECT/config/cloudflared/a18-web-leads.yml"
LOGFILE="$PROJECT/logs/a18-web-leads-tunnel.log"

PUBLIC_HOST="leads.a18.systems"
PUBLIC_URL="https://$PUBLIC_HOST/"
ORIGIN_URL="http://127.0.0.1:5000/"

STAMP="$(date +%Y%m%d_%H%M%S)"
STATE="$PROJECT/runtime/public_trace_$STAMP"
REPORT="$HOME/storage/downloads/A18_WEB_LEADS_PUBLIC_TRACE_$STAMP.txt"

mkdir -p "$STATE"

exec > >(tee "$REPORT") 2>&1

fail() {
    echo
    echo "PUBLIC_TRACE=FAIL"
    echo "REASON=$*"
    echo "REPORT=$REPORT"
    echo "STATE=$STATE"
    exit 1
}

extract_main_pid() {
    sed -n \
        's/^[^;]*(pid \([0-9][0-9]*\)).*/\1/p' |
        head -n 1
}

echo "============================================"
echo " A18 WEB LEADS — PUBLIC REQUEST TRACE"
echo "============================================"
date
echo "PUBLIC_URL=$PUBLIC_URL"
echo "REPORT=$REPORT"
echo

[ -x "$CLOUDFLARED" ] ||
    fail "cloudflared not found"

[ -f "$CONFIG" ] ||
    fail "cloudflared config not found"

[ -f "$LOGFILE" ] ||
    fail "cloudflared logfile not found"

echo "============================================"
echo " 1. PROCESS STATE"
echo "============================================"

BACKEND_STATUS="$(sv status "$BACKEND" 2>&1 || true)"
TUNNEL_STATUS="$(sv status "$TUNNEL" 2>&1 || true)"

BACKEND_PID="$(
    printf '%s\n' "$BACKEND_STATUS" |
        extract_main_pid
)"

TUNNEL_PID="$(
    printf '%s\n' "$TUNNEL_STATUS" |
        extract_main_pid
)"

echo "BACKEND_STATUS=$BACKEND_STATUS"
echo "BACKEND_PID=${BACKEND_PID:-NONE}"
echo "TUNNEL_STATUS=$TUNNEL_STATUS"
echo "TUNNEL_PID=${TUNNEL_PID:-NONE}"

[ -n "$BACKEND_PID" ] &&
    kill -0 "$BACKEND_PID" 2>/dev/null ||
    fail "backend process is not alive"

[ -n "$TUNNEL_PID" ] &&
    kill -0 "$TUNNEL_PID" 2>/dev/null ||
    fail "tunnel process is not alive"

echo "PROCESS_STATE=PASS"

echo
echo "============================================"
echo " 2. INGRESS RULE"
echo "============================================"

"$CLOUDFLARED" \
    tunnel \
    --config "$CONFIG" \
    ingress validate ||
    fail "ingress validation failed"

"$CLOUDFLARED" \
    tunnel \
    --config "$CONFIG" \
    ingress rule "$PUBLIC_URL" |
    tee "$STATE/ingress_rule.txt"

if ! grep -Fq \
    'service: http://127.0.0.1:5000' \
    "$STATE/ingress_rule.txt"; then

    fail "public hostname does not match the expected origin"
fi

echo "INGRESS_RULE_GATE=PASS"

echo
echo "============================================"
echo " 3. ORIGIN WITH PUBLIC HOST HEADER"
echo "============================================"

ORIGIN_CODE="$(
    curl \
        --http1.1 \
        --connect-timeout 5 \
        --max-time 15 \
        --silent \
        --show-error \
        --header "Host: $PUBLIC_HOST" \
        --dump-header "$STATE/origin.headers" \
        --output "$STATE/origin.body" \
        --write-out '%{http_code}' \
        "$ORIGIN_URL" \
        2>"$STATE/origin.stderr" ||
        true
)"

echo "ORIGIN_HOST_HEADER_HTTP_CODE=${ORIGIN_CODE:-000}"
echo "ORIGIN_BODY_BYTES=$(
    wc -c < "$STATE/origin.body" 2>/dev/null ||
        echo 0
)"

[ "$ORIGIN_CODE" = "200" ] ||
    fail \
        "origin does not return HTTP 200 with public Host header"

echo "ORIGIN_HOST_HEADER_GATE=PASS"

echo
echo "============================================"
echo " 4. PUBLIC DNS THROUGH GOOGLE DOH"
echo "============================================"

for QTYPE in A AAAA CNAME; do
    curl \
        --connect-timeout 8 \
        --max-time 20 \
        --silent \
        --show-error \
        "https://dns.google/resolve?name=$PUBLIC_HOST&type=$QTYPE" \
        --output "$STATE/dns_${QTYPE}.json" \
        2>"$STATE/dns_${QTYPE}.stderr" ||
        true
done

DNS_ADDRESS="$(
    STATE_PATH="$STATE" python3 - <<'PY'
import json
import os
from pathlib import Path

state = Path(os.environ["STATE_PATH"])

for filename, expected_type in (
    ("dns_A.json", 1),
    ("dns_AAAA.json", 28),
):
    path = state / filename

    if not path.is_file() or path.stat().st_size == 0:
        continue

    try:
        data = json.loads(
            path.read_text(
                encoding="utf-8",
                errors="strict",
            )
        )
    except Exception:
        continue

    if data.get("Status") != 0:
        continue

    for answer in data.get("Answer") or []:
        if answer.get("type") == expected_type:
            value = str(answer.get("data", "")).strip()

            if value:
                print(value)
                raise SystemExit(0)
PY
)"

DNS_SOURCE="GOOGLE_DOH"

if [ -z "$DNS_ADDRESS" ]; then
    echo "GOOGLE_DOH_ADDRESS=NOT_AVAILABLE"
    echo "FALLBACK=USE_EXISTING_CLOUDFLARE_EDGE_ADDRESS"

    DNS_ADDRESS="$(
        python3 - <<'PY'
import socket

infos = socket.getaddrinfo(
    "api.cloudflare.com",
    443,
    socket.AF_INET,
    socket.SOCK_STREAM,
)

seen = set()

for info in infos:
    address = info[4][0]

    if address not in seen:
        print(address)
        break
PY
    )"

    DNS_SOURCE="CLOUDFLARE_EDGE_FALLBACK"
fi

echo "PUBLIC_TEST_ADDRESS=${DNS_ADDRESS:-NONE}"
echo "PUBLIC_TEST_ADDRESS_SOURCE=$DNS_SOURCE"

[ -n "$DNS_ADDRESS" ] ||
    fail "no Cloudflare edge address available"

RESOLVE_ADDRESS="$DNS_ADDRESS"

if printf '%s' "$DNS_ADDRESS" | grep -q ':'; then
    RESOLVE_ADDRESS="[$DNS_ADDRESS]"
fi

echo
echo "============================================"
echo " 5. CONTROLLED PUBLIC REQUEST"
echo "============================================"

LOG_OFFSET="$(
    wc -c < "$LOGFILE" 2>/dev/null ||
        echo 0
)"

PUBLIC_CODE="$(
    curl \
        --resolve "$PUBLIC_HOST:443:$RESOLVE_ADDRESS" \
        --http1.1 \
        --connect-timeout 10 \
        --max-time 30 \
        --silent \
        --show-error \
        --dump-header "$STATE/public.headers" \
        --output "$STATE/public.body" \
        --write-out '%{http_code}' \
        "$PUBLIC_URL" \
        2>"$STATE/public.stderr" ||
        true
)"

sleep 3

LOG_PATH="$LOGFILE" \
LOG_OFFSET="$LOG_OFFSET" \
TRACE_PATH="$STATE/cloudflared_request.log" \
python3 - <<'PY'
import os
from pathlib import Path

log = Path(os.environ["LOG_PATH"])
trace = Path(os.environ["TRACE_PATH"])
offset = int(os.environ["LOG_OFFSET"])

with log.open("rb") as source:
    source.seek(offset)
    content = source.read()

trace.write_bytes(content)
PY

echo "PUBLIC_HTTP_CODE=${PUBLIC_CODE:-000}"
echo "PUBLIC_BODY_BYTES=$(
    wc -c < "$STATE/public.body" 2>/dev/null ||
        echo 0
)"
echo "NEW_CLOUDFLARED_LOG_BYTES=$(
    wc -c < "$STATE/cloudflared_request.log" 2>/dev/null ||
        echo 0
)"

echo
echo "=== PUBLIC RESPONSE HEADERS ==="
sed -n '1,80p' \
    "$STATE/public.headers" 2>/dev/null ||
    true

echo
echo "=== PUBLIC RESPONSE BODY ==="
sed -n '1,120p' \
    "$STATE/public.body" 2>/dev/null ||
    true

echo
echo "=== PUBLIC CURL STDERR ==="
cat "$STATE/public.stderr" 2>/dev/null ||
    true

echo
echo "=== CLOUDFLARED REQUEST TRACE ==="
cat "$STATE/cloudflared_request.log" 2>/dev/null ||
    true

echo
echo "============================================"
echo " 6. CLASSIFICATION"
echo "============================================"

if [ "$PUBLIC_CODE" = "200" ]; then
    echo "PUBLIC_REQUEST_GATE=PASS"
    echo "PUBLIC_TRACE_CLASS=FULL_END_TO_END_PASS"
    echo "A18_WEB_LEADS_PUBLIC_RELEASE=CLOSED_SUCCESSFULLY"
    echo "REPORT=$REPORT"
    echo "STATE=$STATE"
    exit 0
fi

if grep -Eqi \
    'unable to reach|origin service|dial tcp|connection refused|connection reset|malformed HTTP|x509|context deadline' \
    "$STATE/cloudflared_request.log"; then

    echo "PUBLIC_REQUEST_GATE=FAIL"
    echo "PUBLIC_TRACE_CLASS=ORIGIN_CONNECTION_FAILURE"

    fail \
        "cloudflared received the request but failed while contacting origin"
fi

if [ ! -s "$STATE/cloudflared_request.log" ]; then
    echo "PUBLIC_REQUEST_GATE=FAIL"
    echo "PUBLIC_TRACE_CLASS=REQUEST_DID_NOT_REACH_CONNECTOR"

    fail \
        "request was handled before the active connector; inspect Cloudflare DNS, Worker, Load Balancer or hostname route"
fi

echo "PUBLIC_REQUEST_GATE=FAIL"
echo "PUBLIC_TRACE_CLASS=UNCLASSIFIED_EDGE_RESPONSE"

fail \
    "public response is not HTTP 200; request trace saved"
