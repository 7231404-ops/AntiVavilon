#!/data/data/com.termux/files/usr/bin/bash

set -Eeuo pipefail
umask 077

PREFIX="${PREFIX:-/data/data/com.termux/files/usr}"
PROJECT="$HOME/AntiVavilon"

SERVICE="a18-web-leads-tunnel"
TARGET="$PREFIX/var/service/$SERVICE"

BACKEND_SERVICE="a18-web-leads"
BACKEND_TARGET="$PREFIX/var/service/$BACKEND_SERVICE"

CONFIG="$PROJECT/config/cloudflared/a18-web-leads.yml"
CLOUDFLARED="$PREFIX/bin/cloudflared"

TUNNEL_NAME="a18-web-leads-public"
PUBLIC_URL="https://leads.a18.systems"

STAMP="$(date +%Y%m%d_%H%M%S)"
STATE="$PROJECT/runtime/tunnel_recovery_$STAMP"
BACKUP="$PROJECT/backups/tunnel_recovery_$STAMP"
REPORT="$HOME/storage/downloads/A18_WEB_LEADS_TUNNEL_RECOVERY_$STAMP.txt"

mkdir -p "$STATE" "$BACKUP"

exec > >(tee "$REPORT") 2>&1

fail() {
    echo
    echo "TUNNEL_RECOVERY=FAIL"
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

echo "============================================"
echo " A18 WEB LEADS — TUNNEL RECOVERY"
echo "============================================"
date
echo "SERVICE=$SERVICE"
echo "CONFIG=$CONFIG"
echo "PUBLIC_URL=$PUBLIC_URL"
echo "REPORT=$REPORT"
echo

[ -x "$CLOUDFLARED" ] ||
    fail "cloudflared executable not found"

[ -d "$TARGET" ] ||
    fail "tunnel runit service not found"

[ -f "$TARGET/run" ] ||
    fail "tunnel run script not found"

[ -f "$CONFIG" ] ||
    fail "cloudflared configuration not found"

[ -d "$BACKEND_TARGET" ] ||
    fail "backend service not found"

cp -a "$CONFIG" "$BACKUP/a18-web-leads.yml.before"
cp -a "$TARGET/run" "$BACKUP/tunnel-run.before"

if [ -f "$TARGET/log/run" ]; then
    cp -a "$TARGET/log/run" "$BACKUP/tunnel-log-run.before"
fi

echo "============================================"
echo " 1. CURRENT SERVICE STATE"
echo "============================================"

BACKEND_STATUS_BEFORE="$(sv status "$BACKEND_TARGET" 2>&1 || true)"
TUNNEL_STATUS_BEFORE="$(sv status "$TARGET" 2>&1 || true)"

BACKEND_PID_BEFORE="$(
    printf '%s\n' "$BACKEND_STATUS_BEFORE" |
        extract_main_pid
)"

TUNNEL_PID_BEFORE="$(
    printf '%s\n' "$TUNNEL_STATUS_BEFORE" |
        extract_main_pid
)"

echo "BACKEND_STATUS_BEFORE=$BACKEND_STATUS_BEFORE"
echo "BACKEND_PID_BEFORE=${BACKEND_PID_BEFORE:-NONE}"
echo "TUNNEL_STATUS_BEFORE=$TUNNEL_STATUS_BEFORE"
echo "TUNNEL_PID_BEFORE=${TUNNEL_PID_BEFORE:-NONE}"

echo
echo "=== TUNNEL RUN SCRIPT ==="
sed -n '1,160p' "$TARGET/run"

echo
echo "=== CLOUDFLARED PROCESSES ==="
ps -A -o pid,ppid,args 2>/dev/null |
    grep '[c]loudflared' || true

echo
echo "=== CURRENT TUNNEL LOG ==="

LOG_CURRENT="$TARGET/log/main/current"

if [ -f "$LOG_CURRENT" ]; then
    tail -n 160 "$LOG_CURRENT" |
        tee "$STATE/tunnel_before.log"
else
    echo "TUNNEL_LOG_CURRENT=NOT_FOUND"

    find "$TARGET" \
        -maxdepth 4 \
        -type f \
        -printf '%p\n' 2>/dev/null || true
fi

echo
echo "============================================"
echo " 2. ORIGIN CONFIGURATION GATE"
echo "============================================"

ORIGIN_URL="$(
    CONFIG_PATH="$CONFIG" python3 - <<'PY'
import os
from pathlib import Path

path = Path(os.environ["CONFIG_PATH"])

for raw_line in path.read_text(
    encoding="utf-8",
    errors="strict",
).splitlines():
    stripped = raw_line.strip()

    if not stripped.startswith("service:"):
        continue

    value = stripped.split(":", 1)[1].strip()
    value = value.strip("'\"")

    if value.startswith("http_status:"):
        continue

    print(value)
    break
PY
)"

echo "ORIGIN_URL=${ORIGIN_URL:-NOT_FOUND}"

[ -n "$ORIGIN_URL" ] ||
    fail "origin service was not found in cloudflared config"

ORIGIN_HTTP_CODE="$(
    curl \
        --connect-timeout 5 \
        --max-time 10 \
        --silent \
        --show-error \
        --output "$STATE/origin.body" \
        --write-out '%{http_code}' \
        "$ORIGIN_URL" 2>"$STATE/origin.stderr" ||
        true
)"

echo "ORIGIN_HTTP_CODE=${ORIGIN_HTTP_CODE:-000}"
echo "ORIGIN_BODY_BYTES=$(
    wc -c < "$STATE/origin.body" 2>/dev/null ||
        echo 0
)"

if [ "$ORIGIN_HTTP_CODE" != "200" ]; then
    echo
    echo "=== ORIGIN STDERR ==="
    cat "$STATE/origin.stderr" 2>/dev/null || true

    fail "configured tunnel origin is not returning HTTP 200"
fi

echo "ORIGIN_CONFIGURATION_GATE=PASS"

echo
echo "============================================"
echo " 3. NETWORK CONNECTIVITY PRECHECK"
echo "============================================"

python3 - <<'PY' | tee "$STATE/network_precheck.txt"
import socket

checks = [
    ("region1.v2.argotunnel.com", 7844),
    ("region2.v2.argotunnel.com", 7844),
    ("api.cloudflare.com", 443),
    ("leads.a18.systems", 443),
]

for host, port in checks:
    print(f"CHECK={host}:{port}")

    try:
        infos = socket.getaddrinfo(
            host,
            port,
            socket.AF_UNSPEC,
            socket.SOCK_STREAM,
        )
    except Exception as exc:
        print(f"DNS=FAIL error={exc}")
        continue

    addresses = []

    for info in infos:
        address = info[4][0]

        if address not in addresses:
            addresses.append(address)

    print("DNS=PASS")
    print("ADDRESSES=" + ",".join(addresses[:8]))

    connected = False
    last_error = None

    for address in addresses:
        family = (
            socket.AF_INET6
            if ":" in address
            else socket.AF_INET
        )

        sock = socket.socket(
            family,
            socket.SOCK_STREAM,
        )
        sock.settimeout(5)

        try:
            target = (
                (address, port, 0, 0)
                if family == socket.AF_INET6
                else (address, port)
            )

            sock.connect(target)
            print(f"TCP_CONNECT=PASS address={address}")
            connected = True
            break

        except Exception as exc:
            last_error = exc

        finally:
            sock.close()

    if not connected:
        print(f"TCP_CONNECT=FAIL error={last_error}")

    print()
PY

echo
echo "============================================"
echo " 4. APPLY HTTP2 + IPV4 FALLBACK"
echo "============================================"

CONFIG_PATH="$CONFIG" python3 - <<'PY'
import os
import re
from pathlib import Path

path = Path(os.environ["CONFIG_PATH"])

text = path.read_text(
    encoding="utf-8",
    errors="strict",
)

lines = text.splitlines()

cleaned = []

for line in lines:
    if re.match(
        r"^(protocol|edge-ip-version)\s*:",
        line,
    ):
        continue

    if line.strip() == "# A18_TUNNEL_NETWORK_FALLBACK":
        continue

    cleaned.append(line)

insert_at = None

for index, line in enumerate(cleaned):
    if re.match(r"^ingress\s*:\s*$", line):
        insert_at = index
        break

if insert_at is None:
    raise SystemExit(
        "CONFIG_PATCH=FAIL ingress section not found"
    )

fallback = [
    "# A18_TUNNEL_NETWORK_FALLBACK",
    "protocol: http2",
    "edge-ip-version: 4",
    "",
]

patched = (
    cleaned[:insert_at] +
    fallback +
    cleaned[insert_at:]
)

path.write_text(
    "\n".join(patched).rstrip() + "\n",
    encoding="utf-8",
)

print("CONFIG_NETWORK_FALLBACK=APPLIED")
PY

chmod 600 "$CONFIG"

echo
echo "=== PATCHED CONFIGURATION ==="

sed -E \
    's#(credentials-file:[[:space:]]*).*#\1[PATH_REDACTED]#' \
    "$CONFIG"

"$CLOUDFLARED" \
    tunnel \
    --config "$CONFIG" \
    ingress validate

echo "CLOUDFLARE_INGRESS_VALID_AFTER_PATCH=PASS"

echo
echo "============================================"
echo " 5. RESTART TUNNEL SERVICE"
echo "============================================"

sv down "$TARGET" || true
sleep 3

if ps -A -o pid,args 2>/dev/null |
    grep '[c]loudflared.*a18-web-leads' >/dev/null; then

    echo "WARNING=CLOUDFLARED_PROCESS_REMAINED_AFTER_DOWN"

    ps -A -o pid,ppid,args 2>/dev/null |
        grep '[c]loudflared' || true
fi

sv up "$TARGET"

TUNNEL_READY=0
TUNNEL_PID_INITIAL=""

for ATTEMPT in $(seq 1 30); do
    STATUS="$(
        sv status "$TARGET" 2>&1 ||
        true
    )"

    PID="$(
        printf '%s\n' "$STATUS" |
            extract_main_pid
    )"

    echo \
        "TUNNEL_START_WAIT=" \
        "attempt=$ATTEMPT" \
        "pid=${PID:-NONE}" \
        "status=$STATUS"

    if printf '%s\n' "$STATUS" |
        grep -q '^run:' &&
       [ -n "$PID" ] &&
       kill -0 "$PID" 2>/dev/null; then

        TUNNEL_PID_INITIAL="$PID"
        TUNNEL_READY=1
        break
    fi

    sleep 1
done

[ "$TUNNEL_READY" -eq 1 ] ||
    fail "tunnel process did not start"

sleep 12

TUNNEL_STATUS_STABLE="$(
    sv status "$TARGET" 2>&1 ||
    true
)"

TUNNEL_PID_STABLE="$(
    printf '%s\n' "$TUNNEL_STATUS_STABLE" |
        extract_main_pid
)"

echo "TUNNEL_PID_INITIAL=$TUNNEL_PID_INITIAL"
echo "TUNNEL_PID_AFTER_12S=${TUNNEL_PID_STABLE:-NONE}"
echo "TUNNEL_STATUS_AFTER_12S=$TUNNEL_STATUS_STABLE"

if [ "$TUNNEL_PID_INITIAL" != "$TUNNEL_PID_STABLE" ]; then
    echo
    echo "=== TUNNEL LOG AFTER PID CHANGE ==="

    tail -n 220 "$LOG_CURRENT" 2>/dev/null || true

    fail "cloudflared process is restarting or exiting"
fi

kill -0 "$TUNNEL_PID_STABLE" 2>/dev/null ||
    fail "cloudflared process is not alive"

echo "TUNNEL_PROCESS_STABILITY=PASS"

echo
echo "============================================"
echo " 6. CLOUDFLARED LOG AND TUNNEL INFO"
echo "============================================"

if [ -f "$LOG_CURRENT" ]; then
    tail -n 220 "$LOG_CURRENT" |
        tee "$STATE/tunnel_after.log"
else
    echo "TUNNEL_LOG_AFTER=NOT_FOUND"
fi

echo
echo "=== TUNNEL INFO ==="

"$CLOUDFLARED" \
    tunnel \
    info "$TUNNEL_NAME" \
    2>&1 |
    tee "$STATE/tunnel_info.txt" ||
    true

echo
echo "============================================"
echo " 7. PUBLIC END-TO-END GATE"
echo "============================================"

PUBLIC_HTTP_CODE="000"
PUBLIC_HTTP_CODE_IPV4="000"

for ATTEMPT in $(seq 1 45); do
    PUBLIC_HTTP_CODE="$(
        curl \
            --connect-timeout 8 \
            --max-time 15 \
            --silent \
            --show-error \
            --output "$STATE/public.body" \
            --write-out '%{http_code}' \
            "$PUBLIC_URL" \
            2>"$STATE/public.stderr" ||
            true
    )"

    PUBLIC_HTTP_CODE_IPV4="$(
        curl \
            --ipv4 \
            --connect-timeout 8 \
            --max-time 15 \
            --silent \
            --show-error \
            --output "$STATE/public_ipv4.body" \
            --write-out '%{http_code}' \
            "$PUBLIC_URL" \
            2>"$STATE/public_ipv4.stderr" ||
            true
    )"

    echo \
        "PUBLIC_WAIT=" \
        "attempt=$ATTEMPT" \
        "normal=${PUBLIC_HTTP_CODE:-000}" \
        "ipv4=${PUBLIC_HTTP_CODE_IPV4:-000}"

    case "$PUBLIC_HTTP_CODE" in
        200|201|202|204|301|302|303|307|308)
            break
            ;;
    esac

    case "$PUBLIC_HTTP_CODE_IPV4" in
        200|201|202|204|301|302|303|307|308)
            PUBLIC_HTTP_CODE="$PUBLIC_HTTP_CODE_IPV4"
            break
            ;;
    esac

    sleep 2
done

echo
echo "PUBLIC_HTTP_CODE=${PUBLIC_HTTP_CODE:-000}"
echo "PUBLIC_HTTP_CODE_IPV4=${PUBLIC_HTTP_CODE_IPV4:-000}"

echo "PUBLIC_BODY_BYTES=$(
    wc -c < "$STATE/public.body" 2>/dev/null ||
        echo 0
)"

if [ "$PUBLIC_HTTP_CODE" = "000" ]; then
    echo
    echo "=== PUBLIC CURL STDERR ==="
    cat "$STATE/public.stderr" 2>/dev/null || true

    echo
    echo "=== PUBLIC IPV4 CURL STDERR ==="
    cat "$STATE/public_ipv4.stderr" 2>/dev/null || true
fi

case "$PUBLIC_HTTP_CODE" in
    200|201|202|204|301|302|303|307|308)
        PUBLIC_GATE=PASS
        ;;
    *)
        PUBLIC_GATE=FAIL
        ;;
esac

echo "PUBLIC_GATE=$PUBLIC_GATE"

if [ "$PUBLIC_GATE" != "PASS" ]; then
    echo
    echo "=== FINAL TUNNEL STATUS ==="
    sv status "$TARGET" 2>&1 || true

    echo
    echo "=== FINAL CLOUDFLARED PROCESSES ==="
    ps -A -o pid,ppid,args 2>/dev/null |
        grep '[c]loudflared' || true

    echo
    echo "=== FINAL TUNNEL LOG ==="
    tail -n 300 "$LOG_CURRENT" 2>/dev/null || true

    fail \
        "public endpoint did not pass after HTTP2/IPv4 recovery"
fi

echo
echo "============================================"
echo " 8. BACKEND REGRESSION GATE"
echo "============================================"

BACKEND_STATUS_AFTER="$(
    sv status "$BACKEND_TARGET" 2>&1 ||
    true
)"

BACKEND_PID_AFTER="$(
    printf '%s\n' "$BACKEND_STATUS_AFTER" |
        extract_main_pid
)"

echo "BACKEND_STATUS_AFTER=$BACKEND_STATUS_AFTER"
echo "BACKEND_PID_AFTER=${BACKEND_PID_AFTER:-NONE}"

[ -n "$BACKEND_PID_AFTER" ] ||
    fail "backend PID disappeared"

kill -0 "$BACKEND_PID_AFTER" 2>/dev/null ||
    fail "backend process is not alive"

if [ -n "$BACKEND_PID_BEFORE" ] &&
   [ "$BACKEND_PID_BEFORE" != "$BACKEND_PID_AFTER" ]; then

    fail "backend PID changed during tunnel recovery"
fi

echo "BACKEND_REGRESSION_GATE=PASS"

echo
echo "============================================"
echo " A18 WEB LEADS — TUNNEL RECOVERY COMPLETE"
echo "============================================"
echo "CONFIG_NETWORK_FALLBACK=HTTP2_IPV4"
echo "TUNNEL_PROCESS_STABILITY=PASS"
echo "ORIGIN_CONFIGURATION_GATE=PASS"
echo "PUBLIC_GATE=PASS"
echo "BACKEND_REGRESSION_GATE=PASS"
echo "A18_WEB_LEADS_PUBLIC_RELEASE=RECOVERED_SUCCESSFULLY"
echo "REPORT=$REPORT"
echo "STATE=$STATE"
echo "BACKUP=$BACKUP"
