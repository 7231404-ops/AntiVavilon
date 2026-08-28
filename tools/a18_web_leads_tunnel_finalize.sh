#!/data/data/com.termux/files/usr/bin/bash

set -Eeuo pipefail
umask 077

PREFIX="${PREFIX:-/data/data/com.termux/files/usr}"
PROJECT="$HOME/AntiVavilon"

BACKEND_TARGET="$PREFIX/var/service/a18-web-leads"
TUNNEL_TARGET="$PREFIX/var/service/a18-web-leads-tunnel"

CLOUDFLARED="$PREFIX/bin/cloudflared"
CONFIG="$PROJECT/config/cloudflared/a18-web-leads.yml"

TUNNEL_UUID="06d364a7-7ef5-4fd8-89aa-20efcf6de0a5"
PUBLIC_HOST="leads.a18.systems"
PUBLIC_URL="https://$PUBLIC_HOST"
ORIGIN_URL="http://127.0.0.1:5000"

STAMP="$(date +%Y%m%d_%H%M%S)"
STATE="$PROJECT/runtime/tunnel_finalize_$STAMP"
BACKUP="$PROJECT/backups/tunnel_finalize_$STAMP"
REPORT="$HOME/storage/downloads/A18_WEB_LEADS_TUNNEL_FINALIZE_$STAMP.txt"
LOGFILE="$PROJECT/logs/a18-web-leads-tunnel.log"
PIDFILE="$PROJECT/runtime/a18-web-leads-tunnel.connected.pid"

mkdir -p \
    "$STATE" \
    "$BACKUP" \
    "$PROJECT/logs" \
    "$PROJECT/runtime"

exec > >(tee "$REPORT") 2>&1

fail() {
    echo
    echo "TUNNEL_FINALIZE=FAIL"
    echo "REASON=$*"
    echo "REPORT=$REPORT"
    echo "STATE=$STATE"
    echo "BACKUP=$BACKUP"
    exit 1
}

extract_main_pid() {
    sed -n \
        's/^[^;]*(pid \([0-9][0-9]*\)).*/\1/p' |
        head -n 1
}

public_code_with_resolve() {
    local address="$1"
    local resolve_address="$address"

    if printf '%s' "$address" | grep -q ':'; then
        resolve_address="[$address]"
    fi

    curl \
        --resolve "$PUBLIC_HOST:443:$resolve_address" \
        --connect-timeout 8 \
        --max-time 20 \
        --silent \
        --show-error \
        --output "$STATE/public.body" \
        --write-out '%{http_code}' \
        "$PUBLIC_URL" \
        2>"$STATE/public.stderr" ||
        true
}

query_public_dns() {
    local qtype="$1"
    local output="$2"
    local resolver

    for resolver in \
        '1.1.1.1' \
        '1.0.0.1' \
        '[2606:4700:4700::1111]' \
        '[2606:4700:4700::1001]'
    do
        if curl \
            --resolve "cloudflare-dns.com:443:$resolver" \
            --connect-timeout 8 \
            --max-time 20 \
            --silent \
            --show-error \
            --header 'accept: application/dns-json' \
            "https://cloudflare-dns.com/dns-query?name=$PUBLIC_HOST&type=$qtype" \
            --output "$output"; then

            if DNS_JSON="$output" QTYPE="$qtype" python3 - <<'PY'
import json
import os
from pathlib import Path

path = Path(os.environ["DNS_JSON"])
qtype = os.environ["QTYPE"]
expected = 1 if qtype == "A" else 28

data = json.loads(
    path.read_text(
        encoding="utf-8",
        errors="strict",
    )
)

if data.get("Status") != 0:
    raise SystemExit(1)

answers = data.get("Answer") or []

if not any(
    item.get("type") == expected
    for item in answers
):
    raise SystemExit(1)
PY
            then
                echo "DOH_RESOLVER=$resolver"
                return 0
            fi
        fi
    done

    return 1
}

echo "============================================"
echo " A18 WEB LEADS — TUNNEL FINALIZATION"
echo "============================================"
date
echo "CONFIG=$CONFIG"
echo "PUBLIC_URL=$PUBLIC_URL"
echo "REPORT=$REPORT"
echo

[ -x "$CLOUDFLARED" ] ||
    fail "cloudflared executable not found"

[ -f "$CONFIG" ] ||
    fail "cloudflared config not found"

[ -d "$BACKEND_TARGET" ] ||
    fail "backend runit service not found"

[ -d "$TUNNEL_TARGET" ] ||
    fail "tunnel runit service not found"

cp -a \
    "$CONFIG" \
    "$BACKUP/a18-web-leads.yml.before"

cp -a \
    "$TUNNEL_TARGET/run" \
    "$BACKUP/tunnel-run.before"

for script in \
    "$PROJECT/tools/a18_web_leads_public_deploy.sh" \
    "$PROJECT/tools/a18_web_leads_tunnel_recovery.sh"
do
    [ -f "$script" ] || continue

    cp -a \
        "$script" \
        "$BACKUP/$(basename "$script").before"
done

if [ -f "$LOGFILE" ]; then
    cp -a \
        "$LOGFILE" \
        "$BACKUP/cloudflared.log.before"
fi

echo "============================================"
echo " 1. REPAIR PID EXTRACTION"
echo "============================================"

PROJECT_PATH="$PROJECT" python3 - <<'PY'
import os
from pathlib import Path

project = Path(os.environ["PROJECT_PATH"])

scripts = [
    project / "tools/a18_web_leads_public_deploy.sh",
    project / "tools/a18_web_leads_tunnel_recovery.sh",
]

old = """extract_main_pid() {
    sed -n \\
        's/.*(pid \\([0-9][0-9]*\\)).*/\\1/p' |
        head -n 1
}
"""

new = """extract_main_pid() {
    sed -n \\
        's/^[^;]*(pid \\([0-9][0-9]*\\)).*/\\1/p' |
        head -n 1
}
"""

for path in scripts:
    if not path.is_file():
        print(f"PID_EXTRACTOR_SKIP={path}")
        continue

    text = path.read_text(
        encoding="utf-8",
        errors="strict",
    )

    if new in text:
        print(
            f"PID_EXTRACTOR_ALREADY_FIXED={path}"
        )

    elif old in text:
        path.write_text(
            text.replace(old, new, 1),
            encoding="utf-8",
        )

        print(f"PID_EXTRACTOR_FIXED={path}")

    else:
        print(
            f"PID_EXTRACTOR_PATTERN_NOT_FOUND={path}"
        )
PY

for script in \
    "$PROJECT/tools/a18_web_leads_public_deploy.sh" \
    "$PROJECT/tools/a18_web_leads_tunnel_recovery.sh"
do
    [ -f "$script" ] || continue

    chmod 700 "$script"

    bash -n "$script" ||
        fail \
            "syntax failed after PID patch: $script"
done

echo "PID_EXTRACTION_REPAIR=PASS"

echo
echo "============================================"
echo " 2. APPLY VALID CLOUDFLARED POLICY"
echo "============================================"

CONFIG_PATH="$CONFIG" \
LOG_PATH="$LOGFILE" \
PID_PATH="$PIDFILE" \
python3 - <<'PY'
import os
import re
from pathlib import Path

path = Path(os.environ["CONFIG_PATH"])
log_path = os.environ["LOG_PATH"]
pid_path = os.environ["PID_PATH"]

lines = path.read_text(
    encoding="utf-8",
    errors="strict",
).splitlines()

keys = {
    "protocol",
    "edge-ip-version",
    "loglevel",
    "logfile",
    "pidfile",
}

cleaned = []

for line in lines:
    stripped = line.strip()

    if stripped == "# A18_TUNNEL_RUNTIME_POLICY":
        continue

    match = re.match(
        r"^([A-Za-z0-9_-]+)\s*:",
        line,
    )

    if match and match.group(1) in keys:
        continue

    cleaned.append(line)

insert_at = None

for index, line in enumerate(cleaned):
    if re.match(
        r"^ingress\s*:\s*$",
        line,
    ):
        insert_at = index
        break

if insert_at is None:
    raise SystemExit(
        "CONFIG_PATCH=FAIL "
        "ingress section not found"
    )

policy = [
    "# A18_TUNNEL_RUNTIME_POLICY",
    "protocol: http2",
    'edge-ip-version: "auto"',
    "loglevel: info",
    f'logfile: "{log_path}"',
    f'pidfile: "{pid_path}"',
    "",
]

patched = (
    cleaned[:insert_at] +
    policy +
    cleaned[insert_at:]
)

path.write_text(
    "\n".join(patched).rstrip() + "\n",
    encoding="utf-8",
)

print("CLOUDFLARED_POLICY_PATCH=APPLIED")
PY

chmod 600 "$CONFIG"

echo
echo "=== EFFECTIVE CONFIGURATION ==="

sed -E \
    's#(credentials-file:[[:space:]]*).*#\1[PATH_REDACTED]#' \
    "$CONFIG"

"$CLOUDFLARED" \
    tunnel \
    --config "$CONFIG" \
    ingress validate ||
    fail "cloudflared config validation failed"

echo "CLOUDFLARED_CONFIG_VALID=PASS"

echo
echo "============================================"
echo " 3. BACKEND BASELINE"
echo "============================================"

BACKEND_STATUS_BEFORE="$(
    sv status "$BACKEND_TARGET" 2>&1 ||
    true
)"

BACKEND_PID_BEFORE="$(
    printf '%s\n' "$BACKEND_STATUS_BEFORE" |
        extract_main_pid
)"

ORIGIN_CODE="$(
    curl \
        --connect-timeout 5 \
        --max-time 10 \
        --silent \
        --show-error \
        --output "$STATE/origin.body" \
        --write-out '%{http_code}' \
        "$ORIGIN_URL" \
        2>"$STATE/origin.stderr" ||
        true
)"

echo "BACKEND_STATUS_BEFORE=$BACKEND_STATUS_BEFORE"
echo "BACKEND_PID_BEFORE=${BACKEND_PID_BEFORE:-NONE}"
echo "ORIGIN_HTTP_CODE=${ORIGIN_CODE:-000}"

[ -n "$BACKEND_PID_BEFORE" ] ||
    fail "backend main PID not found"

kill -0 "$BACKEND_PID_BEFORE" 2>/dev/null ||
    fail "backend process is not alive"

[ "$ORIGIN_CODE" = "200" ] ||
    fail "local origin is not returning HTTP 200"

echo "BACKEND_BASELINE=PASS"

echo
echo "============================================"
echo " 4. RESTART AND EDGE-CONNECTION GATE"
echo "============================================"

rm -f "$PIDFILE"
: > "$LOGFILE"

sv down "$TUNNEL_TARGET" || true
sleep 3
sv up "$TUNNEL_TARGET"

CONNECTED=0
TUNNEL_PID=""

for ATTEMPT in $(seq 1 60); do
    TUNNEL_STATUS="$(
        sv status "$TUNNEL_TARGET" 2>&1 ||
        true
    )"

    TUNNEL_PID="$(
        printf '%s\n' "$TUNNEL_STATUS" |
            extract_main_pid
    )"

    CONNECTED_PID=""

    if [ -s "$PIDFILE" ]; then
        CONNECTED_PID="$(
            tr -dc '0-9' < "$PIDFILE"
        )"
    fi

    echo \
        "EDGE_WAIT=" \
        "attempt=$ATTEMPT" \
        "service_pid=${TUNNEL_PID:-NONE}" \
        "connected_pid=${CONNECTED_PID:-NONE}"

    if [ -n "$TUNNEL_PID" ] &&
       kill -0 "$TUNNEL_PID" 2>/dev/null &&
       [ -n "$CONNECTED_PID" ] &&
       [ "$CONNECTED_PID" = "$TUNNEL_PID" ]; then

        CONNECTED=1
        break
    fi

    sleep 1
done

if [ "$CONNECTED" -ne 1 ]; then
    echo
    echo "=== CLOUDFLARED LOG ==="

    tail -n 240 \
        "$LOGFILE" 2>/dev/null ||
        true

    fail \
        "cloudflared did not establish its first edge connection"
fi

sleep 10

TUNNEL_STATUS_STABLE="$(
    sv status "$TUNNEL_TARGET" 2>&1 ||
    true
)"

TUNNEL_PID_STABLE="$(
    printf '%s\n' "$TUNNEL_STATUS_STABLE" |
        extract_main_pid
)"

CONNECTED_PID_STABLE="$(
    tr -dc '0-9' \
        < "$PIDFILE" 2>/dev/null ||
    true
)"

echo "TUNNEL_STATUS_STABLE=$TUNNEL_STATUS_STABLE"
echo "TUNNEL_PID_INITIAL=$TUNNEL_PID"
echo "TUNNEL_PID_AFTER_10S=${TUNNEL_PID_STABLE:-NONE}"
echo "CONNECTED_PID_AFTER_10S=${CONNECTED_PID_STABLE:-NONE}"

[ "$TUNNEL_PID" = "$TUNNEL_PID_STABLE" ] ||
    fail "tunnel PID changed after connection"

[ "$TUNNEL_PID_STABLE" = "$CONNECTED_PID_STABLE" ] ||
    fail \
        "connected PID does not match runit main PID"

kill -0 "$TUNNEL_PID_STABLE" 2>/dev/null ||
    fail "tunnel process is not alive"

echo "EDGE_CONNECTION_GATE=PASS"
echo "TUNNEL_PROCESS_STABILITY=PASS"

echo
echo "=== TUNNEL INFO ==="

"$CLOUDFLARED" \
    tunnel \
    info "$TUNNEL_UUID" \
    2>&1 |
    tee "$STATE/tunnel_info.txt" ||
    true

echo
echo "=== CLOUDFLARED LOG ==="

tail -n 160 \
    "$LOGFILE" 2>/dev/null ||
    true

echo
echo "============================================"
echo " 5. AUTHORITATIVE DNS GATE"
echo "============================================"

"$CLOUDFLARED" \
    tunnel \
    route dns "$TUNNEL_UUID" "$PUBLIC_HOST" \
    2>&1 |
    tee "$STATE/dns_route.txt" ||
    true

LOCAL_DNS="FAIL"

if PUBLIC_HOST_VALUE="$PUBLIC_HOST" python3 - <<'PY'
import os
import socket

host = os.environ["PUBLIC_HOST_VALUE"]

infos = socket.getaddrinfo(
    host,
    443,
    socket.AF_UNSPEC,
    socket.SOCK_STREAM,
)

addresses = []

for info in infos:
    address = info[4][0]

    if address not in addresses:
        addresses.append(address)

print(
    "LOCAL_DNS_ADDRESSES=" +
    ",".join(addresses)
)
PY
then
    LOCAL_DNS="PASS"
fi

echo "LOCAL_DEVICE_DNS=$LOCAL_DNS"

DNS_TYPE=""
DNS_ADDRESS=""

if query_public_dns \
    A \
    "$STATE/doh_A.json"; then

    DNS_TYPE="A"

    DNS_ADDRESS="$(
        DNS_JSON="$STATE/doh_A.json" python3 - <<'PY'
import json
import os
from pathlib import Path

data = json.loads(
    Path(
        os.environ["DNS_JSON"]
    ).read_text(
        encoding="utf-8",
        errors="strict",
    )
)

for item in data.get("Answer") or []:
    if item.get("type") == 1:
        print(item.get("data", ""))
        break
PY
    )"

elif query_public_dns \
    AAAA \
    "$STATE/doh_AAAA.json"; then

    DNS_TYPE="AAAA"

    DNS_ADDRESS="$(
        DNS_JSON="$STATE/doh_AAAA.json" python3 - <<'PY'
import json
import os
from pathlib import Path

data = json.loads(
    Path(
        os.environ["DNS_JSON"]
    ).read_text(
        encoding="utf-8",
        errors="strict",
    )
)

for item in data.get("Answer") or []:
    if item.get("type") == 28:
        print(item.get("data", ""))
        break
PY
    )"
fi

echo "AUTHORITATIVE_DNS_TYPE=${DNS_TYPE:-NONE}"
echo "AUTHORITATIVE_DNS_ADDRESS=${DNS_ADDRESS:-NONE}"

[ -n "$DNS_ADDRESS" ] ||
    fail \
        "public hostname has no A or AAAA answer through Cloudflare DoH"

echo "AUTHORITATIVE_DNS_GATE=PASS"

echo
echo "============================================"
echo " 6. PUBLIC HTTPS END-TO-END GATE"
echo "============================================"

PUBLIC_CODE="000"

for ATTEMPT in $(seq 1 30); do
    PUBLIC_CODE="$(
        public_code_with_resolve \
            "$DNS_ADDRESS"
    )"

    echo \
        "PUBLIC_WAIT=" \
        "attempt=$ATTEMPT" \
        "code=${PUBLIC_CODE:-000}" \
        "address=$DNS_ADDRESS"

    if [ "$PUBLIC_CODE" = "200" ]; then
        break
    fi

    sleep 2
done

echo "PUBLIC_HTTP_CODE=${PUBLIC_CODE:-000}"

echo "PUBLIC_BODY_BYTES=$(
    wc -c \
        < "$STATE/public.body" \
        2>/dev/null ||
    echo 0
)"

if [ "$PUBLIC_CODE" != "200" ]; then
    echo
    echo "=== PUBLIC RESPONSE BODY ==="

    sed -n '1,120p' \
        "$STATE/public.body" \
        2>/dev/null ||
        true

    echo
    echo "=== PUBLIC CURL STDERR ==="

    cat \
        "$STATE/public.stderr" \
        2>/dev/null ||
        true

    echo
    echo "=== FINAL CLOUDFLARED LOG ==="

    tail -n 260 \
        "$LOGFILE" \
        2>/dev/null ||
        true

    fail \
        "public endpoint is not returning HTTP 200"
fi

echo "PUBLIC_HTTPS_GATE=PASS"

echo
echo "============================================"
echo " 7. BACKEND REGRESSION GATE"
echo "============================================"

BACKEND_STATUS_AFTER="$(
    sv status "$BACKEND_TARGET" 2>&1 ||
    true
)"

BACKEND_PID_AFTER="$(
    printf '%s\n' "$BACKEND_STATUS_AFTER" |
        extract_main_pid
)"

ORIGIN_CODE_AFTER="$(
    curl \
        --connect-timeout 5 \
        --max-time 10 \
        --silent \
        --show-error \
        --output "$STATE/origin_after.body" \
        --write-out '%{http_code}' \
        "$ORIGIN_URL" \
        2>"$STATE/origin_after.stderr" ||
        true
)"

echo "BACKEND_STATUS_AFTER=$BACKEND_STATUS_AFTER"
echo "BACKEND_PID_AFTER=${BACKEND_PID_AFTER:-NONE}"
echo "ORIGIN_HTTP_CODE_AFTER=${ORIGIN_CODE_AFTER:-000}"

[ "$BACKEND_PID_BEFORE" = "$BACKEND_PID_AFTER" ] ||
    fail \
        "backend PID changed during tunnel finalization"

[ "$ORIGIN_CODE_AFTER" = "200" ] ||
    fail "backend origin regressed"

echo "BACKEND_REGRESSION_GATE=PASS"

echo
echo "============================================"
echo " A18 WEB LEADS — PUBLIC RELEASE COMPLETE"
echo "============================================"
echo "CLOUDFLARED_CONFIG_VALID=PASS"
echo "EDGE_CONNECTION_GATE=PASS"
echo "TUNNEL_PROCESS_STABILITY=PASS"
echo "AUTHORITATIVE_DNS_GATE=PASS"
echo "PUBLIC_HTTPS_GATE=PASS"
echo "BACKEND_REGRESSION_GATE=PASS"
echo "LOCAL_DEVICE_DNS=$LOCAL_DNS"
echo "A18_WEB_LEADS_PUBLIC_RELEASE=CLOSED_SUCCESSFULLY"
echo "REPORT=$REPORT"
echo "STATE=$STATE"
echo "BACKUP=$BACKUP"
