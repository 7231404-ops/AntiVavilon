#!/data/data/com.termux/files/usr/bin/bash

set -u

BASE="$HOME/AntiVavilon"

LOG="$BASE/modules/radio102/watchdog/watchdog.log"
ALERT="$BASE/modules/radio102/watchdog/radio102_alerts.py"
PYTHON="$BASE/.venv-core/bin/python"

ICECAST_SERVICE="a18-radio102-icecast"
RELAY_SERVICE="a18-radio102-relay"

ICECAST_URL="http://127.0.0.1:8000/status-json.xsl"
STREAM_URL="http://127.0.0.1:8000/live"

STREAM_RETRIES=2
STREAM_MIN_BYTES=4096

log() {
    mkdir -p "$(dirname "$LOG")"
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "$LOG"
}

service_running() {
    sv status "$1" 2>/dev/null | grep -q '^run:'
}

icecast_ok() {
    curl -fsS \
        --max-time 5 \
        "$ICECAST_URL" \
        2>/dev/null |
        grep -q '"server_id":"Icecast'
}

stream_ok() {
    local attempt
    local test_file
    local size

    for attempt in $(seq 1 "$STREAM_RETRIES"); do

        test_file="$(mktemp)"

        timeout 5 curl -sS \
            "$STREAM_URL" \
            -o "$test_file" \
            2>/dev/null || true

        size="$(wc -c < "$test_file" 2>/dev/null || echo 0)"

        rm -f "$test_file"

        if [ "$size" -ge "$STREAM_MIN_BYTES" ]; then
            return 0
        fi

        sleep 1
    done

    return 1
}

send_alert() {
    local status="$1"
    local details="${2:-}"

    if [ ! -x "$PYTHON" ]; then
        log "WARN: Python venv not found: $PYTHON"
        return 1
    fi

    if [ ! -f "$ALERT" ]; then
        log "WARN: Telegram alert module not found: $ALERT"
        return 1
    fi

    "$PYTHON" \
        "$ALERT" \
        "$status" \
        "$details" \
        >> "$LOG" 2>&1 || true
}

log "=== RADIO102 WATCHDOG v1.3 CHECK ==="

ICECAST_STATE="DOWN"
RELAY_STATE="DOWN"
STREAM_STATE="DOWN"

# ============================================================
# 1. ICECAST
# ============================================================

if service_running "$ICECAST_SERVICE"; then
    if icecast_ok; then
        ICECAST_STATE="UP"
        log "OK: Icecast service + API healthy"
    else
        log "WARN: Icecast service running but API check FAILED"
    fi
else
    log "CRITICAL: Icecast service is DOWN"
    log "ACTION: starting Icecast"

    sv up "$ICECAST_SERVICE"
    sleep 5

    if service_running "$ICECAST_SERVICE" && icecast_ok; then
        ICECAST_STATE="UP"
        log "RECOVERED: Icecast started successfully"
    fi
fi

# ============================================================
# 2. RELAY
# ============================================================

if service_running "$RELAY_SERVICE"; then
    RELAY_STATE="UP"
    log "OK: Relay service is running"
else
    log "CRITICAL: Relay service is DOWN"
    log "ACTION: starting Relay"

    sv up "$RELAY_SERVICE"
    sleep 5

    if service_running "$RELAY_SERVICE"; then
        RELAY_STATE="UP"
        log "RECOVERED: Relay started successfully"
    fi
fi

# ============================================================
# 3. STREAM
# ============================================================

if stream_ok; then
    STREAM_STATE="UP"
    log "OK: /live stream is responding"
else
    log "WARN: /live stream check FAILED"
    log "WAIT: first stream retry after 10 seconds"
    sleep 10

    if stream_ok; then
        STREAM_STATE="UP"
        log "RECOVERED: /live stream is responding after first retry"
    else
        log "WARN: /live stream first retry FAILED"
        log "WAIT: second stream retry after 10 seconds"
        sleep 10

        if stream_ok; then
            STREAM_STATE="UP"
            log "RECOVERED: /live stream is responding after second retry"
        else
            STREAM_STATE="DOWN"
            log "CRITICAL: /live stream still unavailable after retries"
        fi
    fi
fi

# ============================================================
# 4. DETERMINE GLOBAL STATE
# ============================================================

if [ "$ICECAST_STATE" = "UP" ] &&
   [ "$RELAY_STATE" = "UP" ] &&
   [ "$STREAM_STATE" = "UP" ]; then

    GLOBAL_STATE="HEALTHY"
    DETAILS="Icecast, Relay и /live stream работают штатно."

elif [ "$ICECAST_STATE" = "DOWN" ] &&
     [ "$RELAY_STATE" = "DOWN" ] &&
     [ "$STREAM_STATE" = "DOWN" ]; then

    GLOBAL_STATE="DOWN"
    DETAILS="Icecast, Relay и /live stream недоступны."

else

    GLOBAL_STATE="DEGRADED"

    DETAILS="Icecast=$ICECAST_STATE; Relay=$RELAY_STATE; Stream=$STREAM_STATE"

fi

# ============================================================
# 5. TELEGRAM STATE MACHINE
# ============================================================

log "GLOBAL STATE: $GLOBAL_STATE"

send_alert "$GLOBAL_STATE" "$DETAILS"

# ============================================================
# 6. FINAL STATUS
# ============================================================

log "=== FINAL STATUS ==="

sv status "$ICECAST_SERVICE" 2>&1 | tee -a "$LOG"
sv status "$RELAY_SERVICE" 2>&1 | tee -a "$LOG"

if ps -ef | grep '[f]fmpeg' >/dev/null 2>&1; then
    log "OK: FFmpeg process detected"
else
    log "WARN: FFmpeg process NOT detected"
fi

log "=== WATCHDOG v1.3 CHECK COMPLETE ==="
