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

TUNNEL_UUID="06d364a7-7ef5-4fd8-89aa-20efcf6de0a5"
PUBLIC_HOST="leads.a18.systems"
PUBLIC_URL="https://$PUBLIC_HOST/"
ORIGIN_URL="http://127.0.0.1:5000/"

STAMP="$(date +%Y%m%d_%H%M%S)"
STATE="$PROJECT/runtime/dns_route_repair_$STAMP"
REPORT="$HOME/storage/downloads/A18_WEB_LEADS_DNS_ROUTE_REPAIR_$STAMP.txt"

mkdir -p "$STATE"

exec > >(tee "$REPORT") 2>&1

fail() {
    echo
    echo "DNS_ROUTE_REPAIR=FAIL"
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
echo " A18 WEB LEADS — DNS ROUTE REPAIR"
echo "============================================"
date
echo "PUBLIC_HOST=$PUBLIC_HOST"
echo "TUNNEL_UUID=$TUNNEL_UUID"
echo "REPORT=$REPORT"
echo

[ -x "$CLOUDFLARED" ] ||
    fail "cloudflared not found"

[ -f "$CONFIG" ] ||
    fail "cloudflared configuration not found"

[ -f "$LOGFILE" ] ||
    fail "cloudflared logfile not found"

echo "============================================"
echo " 1. RUNTIME BASELINE"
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

ORIGIN_CODE="$(
    curl \
        --connect-timeout 5 \
        --max-time 15 \
        --silent \
        --show-error \
        --header "Host: $PUBLIC_HOST" \
        --output "$STATE/origin.body" \
        --write-out '%{http_code}' \
        "$ORIGIN_URL" \
        2>"$STATE/origin.stderr" ||
        true
)"

echo "BACKEND_STATUS=$BACKEND_STATUS"
echo "BACKEND_PID=${BACKEND_PID:-NONE}"
echo "TUNNEL_STATUS=$TUNNEL_STATUS"
echo "TUNNEL_PID=${TUNNEL_PID:-NONE}"
echo "ORIGIN_HTTP_CODE=${ORIGIN_CODE:-000}"

[ -n "$BACKEND_PID" ] &&
    kill -0 "$BACKEND_PID" 2>/dev/null ||
    fail "backend process is not alive"

[ -n "$TUNNEL_PID" ] &&
    kill -0 "$TUNNEL_PID" 2>/dev/null ||
    fail "tunnel process is not alive"

[ "$ORIGIN_CODE" = "200" ] ||
    fail "local origin is not returning HTTP 200"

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

grep -Fq \
    'service: http://127.0.0.1:5000' \
    "$STATE/ingress_rule.txt" ||
    fail "public hostname is not mapped to the expected origin"

echo "RUNTIME_BASELINE=PASS"

echo
echo "============================================"
echo " 2. FORCE CORRECT PROXIED DNS ROUTE"
echo "============================================"

"$CLOUDFLARED" \
    tunnel \
    route \
    dns \
    --overwrite-dns \
    "$TUNNEL_UUID" \
    "$PUBLIC_HOST" \
    2>&1 |
    tee "$STATE/dns_route_overwrite.txt"

echo "DNS_ROUTE_OVERWRITE=PASS"

echo
echo "============================================"
echo " 3. RESOLVE REAL PUBLIC EDGE ADDRESSES"
echo "============================================"

DNS_READY=0
DNS_RECORDS_FILE="$STATE/dns_records.txt"

BOOTSTRAPS=(
    "8.8.8.8"
    "8.8.4.4"
    "[2001:4860:4860::8888]"
    "[2001:4860:4860::8844]"
)

for ATTEMPT in $(seq 1 30); do
    rm -f "$STATE"/dns_*.json
    rm -f "$STATE"/dns_*.stderr

    QUERY_INDEX=0

    for BOOTSTRAP in "${BOOTSTRAPS[@]}"; do
        QUERY_INDEX=$((QUERY_INDEX + 1))

        for QTYPE in A AAAA CNAME; do
            OUTPUT="$STATE/dns_${QUERY_INDEX}_${QTYPE}.json"
            STDERR="$STATE/dns_${QUERY_INDEX}_${QTYPE}.stderr"

            curl \
                --resolve "dns.google:443:$BOOTSTRAP" \
                --connect-timeout 8 \
                --max-time 20 \
                --silent \
                --show-error \
                --header 'accept: application/dns-json' \
                "https://dns.google/resolve?name=$PUBLIC_HOST&type=$QTYPE" \
                --output "$OUTPUT" \
                2>"$STDERR" ||
                true
        done
    done

    STATE_PATH="$STATE" python3 - <<'PY' > "$DNS_RECORDS_FILE"
import json
import os
from pathlib import Path

state = Path(os.environ["STATE_PATH"])

seen = set()

for path in sorted(state.glob("dns_*.json")):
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
        record_type = answer.get("type")
        value = str(answer.get("data", "")).strip()

        if not value:
            continue

        if record_type == 1:
            key = ("A", value)

        elif record_type == 28:
            key = ("AAAA", value)

        elif record_type == 5:
            key = ("CNAME", value.rstrip("."))

        else:
            continue

        if key in seen:
            continue

        seen.add(key)
        print(f"{key[0]}\t{key[1]}")
PY

    echo "DNS_WAIT= attempt=$ATTEMPT"

    if grep -Eq '^(A|AAAA)[[:space:]]' \
        "$DNS_RECORDS_FILE"; then

        DNS_READY=1
        break
    fi

    sleep 2
done

echo
echo "=== RESOLVED DNS RECORDS ==="
cat "$DNS_RECORDS_FILE" 2>/dev/null || true

if [ "$DNS_READY" -ne 1 ]; then
    echo
    echo "=== DNS QUERY ERRORS ==="

    for FILE in "$STATE"/dns_*.stderr; do
        [ -s "$FILE" ] || continue

        echo "--- $FILE"
        cat "$FILE"
    done

    fail \
        "no public A or AAAA records were returned after route overwrite"
fi

EXPECTED_CNAME="$TUNNEL_UUID.cfargotunnel.com"

if grep -q '^CNAME' "$DNS_RECORDS_FILE"; then
    CNAME_VALUE="$(
        awk \
            '$1 == "CNAME" {print $2; exit}' \
            "$DNS_RECORDS_FILE"
    )"

    echo "CNAME_VALUE=$CNAME_VALUE"
    echo "EXPECTED_CNAME=$EXPECTED_CNAME"

    [ "$CNAME_VALUE" = "$EXPECTED_CNAME" ] ||
        fail "hostname points to an unexpected CNAME target"
fi

echo "PUBLIC_DNS_RESOLUTION=PASS"

echo
echo "============================================"
echo " 4. REAL PUBLIC HTTPS REQUEST"
echo "============================================"

LOG_OFFSET="$(
    wc -c < "$LOGFILE" 2>/dev/null ||
        echo 0
)"

PUBLIC_CODE="000"
PUBLIC_ADDRESS=""
TEST_INDEX=0

while IFS=$'\t' read -r RECORD_TYPE ADDRESS; do
    case "$RECORD_TYPE" in
        A|AAAA)
            ;;
        *)
            continue
            ;;
    esac

    TEST_INDEX=$((TEST_INDEX + 1))

    RESOLVE_ADDRESS="$ADDRESS"

    if printf '%s' "$ADDRESS" | grep -q ':'; then
        RESOLVE_ADDRESS="[$ADDRESS]"
    fi

    CODE="$(
        curl \
            --resolve "$PUBLIC_HOST:443:$RESOLVE_ADDRESS" \
            --http1.1 \
            --connect-timeout 10 \
            --max-time 30 \
            --silent \
            --show-error \
            --dump-header "$STATE/public_${TEST_INDEX}.headers" \
            --output "$STATE/public_${TEST_INDEX}.body" \
            --write-out '%{http_code}' \
            "$PUBLIC_URL" \
            2>"$STATE/public_${TEST_INDEX}.stderr" ||
            true
    )"

    echo \
        "PUBLIC_TEST=" \
        "type=$RECORD_TYPE" \
        "address=$ADDRESS" \
        "code=${CODE:-000}"

    if [ "$CODE" = "200" ]; then
        PUBLIC_CODE="$CODE"
        PUBLIC_ADDRESS="$ADDRESS"

        cp \
            "$STATE/public_${TEST_INDEX}.headers" \
            "$STATE/public.headers"

        cp \
            "$STATE/public_${TEST_INDEX}.body" \
            "$STATE/public.body"

        cp \
            "$STATE/public_${TEST_INDEX}.stderr" \
            "$STATE/public.stderr"

        break
    fi

    if [ "$PUBLIC_CODE" = "000" ] &&
       [ -n "$CODE" ]; then

        PUBLIC_CODE="$CODE"
        PUBLIC_ADDRESS="$ADDRESS"

        cp \
            "$STATE/public_${TEST_INDEX}.headers" \
            "$STATE/public.headers" \
            2>/dev/null ||
            true

        cp \
            "$STATE/public_${TEST_INDEX}.body" \
            "$STATE/public.body" \
            2>/dev/null ||
            true

        cp \
            "$STATE/public_${TEST_INDEX}.stderr" \
            "$STATE/public.stderr" \
            2>/dev/null ||
            true
    fi
done < "$DNS_RECORDS_FILE"

sleep 3

LOG_PATH="$LOGFILE" \
LOG_OFFSET="$LOG_OFFSET" \
TRACE_PATH="$STATE/cloudflared_request.log" \
python3 - <<'PY'
import os
from pathlib import Path

log_path = Path(os.environ["LOG_PATH"])
trace_path = Path(os.environ["TRACE_PATH"])
offset = int(os.environ["LOG_OFFSET"])

with log_path.open("rb") as source:
    source.seek(offset)
    content = source.read()

trace_path.write_bytes(content)
PY

echo
echo "PUBLIC_HTTP_CODE=${PUBLIC_CODE:-000}"
echo "PUBLIC_EDGE_ADDRESS=${PUBLIC_ADDRESS:-NONE}"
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
sed -n '1,100p' \
    "$STATE/public.headers" \
    2>/dev/null ||
    true

echo
echo "=== PUBLIC RESPONSE BODY ==="
sed -n '1,120p' \
    "$STATE/public.body" \
    2>/dev/null ||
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
echo " 5. FINAL CLASSIFICATION"
echo "============================================"

if [ "$PUBLIC_CODE" = "200" ]; then
    echo "DNS_ROUTE_GATE=PASS"
    echo "PUBLIC_HTTPS_GATE=PASS"
    echo "BACKEND_PID_STABLE=$BACKEND_PID"
    echo "TUNNEL_PID_STABLE=$TUNNEL_PID"
    echo "A18_WEB_LEADS_PUBLIC_RELEASE=CLOSED_SUCCESSFULLY"
    echo "REPORT=$REPORT"
    echo "STATE=$STATE"
    exit 0
fi

if grep -Eqi \
    'unable to reach|origin service|dial tcp|connection refused|connection reset|malformed HTTP|x509|context deadline' \
    "$STATE/cloudflared_request.log"; then

    echo "DNS_ROUTE_GATE=PASS"
    echo "PUBLIC_HTTPS_GATE=FAIL"
    echo "PUBLIC_FAILURE_CLASS=ORIGIN_CONNECTION_FAILURE"

    fail \
        "request reached the tunnel but cloudflared could not serve the origin"
fi

if [ ! -s "$STATE/cloudflared_request.log" ]; then
    echo "DNS_ROUTE_GATE=PASS"
    echo "PUBLIC_HTTPS_GATE=FAIL"
    echo "PUBLIC_FAILURE_CLASS=EDGE_ROUTE_CONFLICT"

    fail \
        "valid request did not reach the active connector"
fi

echo "DNS_ROUTE_GATE=PASS"
echo "PUBLIC_HTTPS_GATE=FAIL"
echo "PUBLIC_FAILURE_CLASS=UNCLASSIFIED_TUNNEL_RESPONSE"

fail \
    "public endpoint did not return HTTP 200"
