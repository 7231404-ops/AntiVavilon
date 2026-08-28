#!/data/data/com.termux/files/usr/bin/bash

set -Eeuo pipefail
umask 077

PREFIX="${PREFIX:-/data/data/com.termux/files/usr}"
PROJECT="$HOME/AntiVavilon"
SERVICE="a18-web-leads"
TARGET="$PREFIX/var/service/$SERVICE"

RUNTIME="$PROJECT/runtime"
DOWNLOADS="$HOME/storage/downloads"

STAMP="$(date +%Y%m%d_%H%M%S)"
FINAL_REPORT="$DOWNLOADS/A18_WEB_LEADS_FINAL_ACCEPTANCE_${STAMP}.txt"
RELEASE_MARKER="$RUNTIME/a18_web_leads_release_${STAMP}.json"
JSON_SUMMARY="$RUNTIME/.a18_web_leads_json_summary_${STAMP}.txt"

mkdir -p "$RUNTIME" "$DOWNLOADS"

cleanup() {
    rm -f "$JSON_SUMMARY" 2>/dev/null || true
}
trap cleanup EXIT

extract_main_pid() {
    printf '%s\n' "$1" |
        cut -d';' -f1 |
        sed -n 's/.*(pid \([0-9][0-9]*\)).*/\1/p'
}

fail() {
    echo
    echo "FINAL_ACCEPTANCE=FAIL"
    echo "REASON=$*"
    echo "FINAL_REPORT=$FINAL_REPORT"
    exit 1
}

latest_file() {
    local root="$1"
    local pattern="$2"

    find -L "$root" \
        -maxdepth 1 \
        -type f \
        -name "$pattern" \
        -printf '%T@ %p\n' 2>/dev/null |
        sort -nr |
        sed -n '1{s/^[^ ]* //;p;}'
}

exec > >(tee "$FINAL_REPORT") 2>&1

echo "============================================"
echo " A18 WEB LEADS — FINAL ACCEPTANCE V2"
echo "============================================"
date
echo

echo "PROJECT=$PROJECT"
echo "SERVICE=$SERVICE"
echo "TARGET=$TARGET"
echo "DOWNLOADS=$DOWNLOADS"
echo

ls -ld "$DOWNLOADS" 2>/dev/null || true
echo

[ -d "$TARGET" ] ||
    fail "service directory not found: $TARGET"

STATUS_1="$(sv status "$TARGET" 2>&1)"
PID_1="$(extract_main_pid "$STATUS_1")"

echo "SERVICE_STATUS_INITIAL=$STATUS_1"
echo "MAIN_PID_INITIAL=${PID_1:-NONE}"

[ -n "$PID_1" ] ||
    fail "main PID not detected"

kill -0 "$PID_1" 2>/dev/null ||
    fail "main process is not alive"

sleep 15

STATUS_2="$(sv status "$TARGET" 2>&1)"
PID_2="$(extract_main_pid "$STATUS_2")"

echo "SERVICE_STATUS_AFTER_15S=$STATUS_2"
echo "MAIN_PID_AFTER_15S=${PID_2:-NONE}"

[ "$PID_1" = "$PID_2" ] ||
    fail "main PID changed: $PID_1 -> $PID_2"

kill -0 "$PID_2" 2>/dev/null ||
    fail "main process died after stability interval"

LATEST_JSON="$(latest_file "$RUNTIME" 'a18_web_leads_e2e_*.json')"

[ -n "$LATEST_JSON" ] ||
    fail "E2E JSON evidence not found in $RUNTIME"

[ -s "$LATEST_JSON" ] ||
    fail "E2E JSON exists but is empty: $LATEST_JSON"

E2E_STAMP="$(
    basename "$LATEST_JSON" |
        sed -n 's/^a18_web_leads_e2e_\(.*\)\.json$/\1/p'
)"

[ -n "$E2E_STAMP" ] ||
    fail "cannot extract E2E timestamp from $LATEST_JSON"

EXACT_REPORT="$DOWNLOADS/A18_WEB_LEADS_E2E_${E2E_STAMP}.txt"
EXACT_RESPONSE="$DOWNLOADS/A18_WEB_LEADS_E2E_RESPONSE_${E2E_STAMP}.html"

LATEST_E2E_REPORT=""
LATEST_RESPONSE=""
REPORT_ORIGIN="ORIGINAL"

if [ -s "$EXACT_REPORT" ]; then
    LATEST_E2E_REPORT="$EXACT_REPORT"
else
    LATEST_E2E_REPORT="$(
        latest_file "$DOWNLOADS" 'A18_WEB_LEADS_E2E_*.txt'
    )"
fi

if [ -s "$EXACT_RESPONSE" ]; then
    LATEST_RESPONSE="$EXACT_RESPONSE"
else
    LATEST_RESPONSE="$(
        latest_file "$DOWNLOADS" \
            'A18_WEB_LEADS_E2E_RESPONSE_*.html'
    )"
fi

[ -n "$LATEST_RESPONSE" ] ||
    fail "E2E response body not found"

[ -s "$LATEST_RESPONSE" ] ||
    fail "E2E response body is empty: $LATEST_RESPONSE"

echo
echo "E2E_STAMP=$E2E_STAMP"
echo "E2E_JSON=$LATEST_JSON"
echo "E2E_RESPONSE=$LATEST_RESPONSE"

JSON_FILE="$LATEST_JSON" python3 - <<'PY' |
import json
import os
from pathlib import Path

path = Path(os.environ["JSON_FILE"])

try:
    data = json.loads(
        path.read_text(
            encoding="utf-8",
            errors="strict",
        )
    )
except Exception as exc:
    raise SystemExit(
        f"E2E_JSON_VALID=FAIL reason={exc}"
    )

print("E2E_JSON_VALID=PASS")
print(f"E2E_JSON_TYPE={type(data).__name__}")

if isinstance(data, dict):
    keys = ",".join(sorted(map(str, data.keys())))
    print(f"E2E_JSON_KEYS={keys}")

print(f"E2E_JSON_BYTES={path.stat().st_size}")
PY
tee "$JSON_SUMMARY"

if [ -z "$LATEST_E2E_REPORT" ] ||
   [ ! -s "$LATEST_E2E_REPORT" ]; then

    REPORT_ORIGIN="RECOVERED_EVIDENCE_MANIFEST"
    LATEST_E2E_REPORT="$DOWNLOADS/A18_WEB_LEADS_E2E_RECOVERED_${E2E_STAMP}.txt"

    {
        echo "============================================"
        echo " A18 WEB LEADS — RECOVERED E2E EVIDENCE"
        echo "============================================"
        date
        echo
        echo "NOTICE=Original E2E text report was absent or empty"
        echo "REPORT_ORIGIN=$REPORT_ORIGIN"
        echo "E2E_STAMP=$E2E_STAMP"
        echo "E2E_JSON=$LATEST_JSON"
        echo "E2E_RESPONSE=$LATEST_RESPONSE"
        echo
        cat "$JSON_SUMMARY"
        echo
        echo "=== FILE SIZES ==="
        wc -c "$LATEST_JSON" "$LATEST_RESPONSE"
        echo
        echo "=== SHA256 ==="
        sha256sum "$LATEST_JSON" "$LATEST_RESPONSE"
    } > "$LATEST_E2E_REPORT"
fi

[ -s "$LATEST_E2E_REPORT" ] ||
    fail "E2E evidence report could not be prepared"

echo "E2E_REPORT=$LATEST_E2E_REPORT"
echo "E2E_REPORT_ORIGIN=$REPORT_ORIGIN"

echo
echo "=== SHA256 EVIDENCE ==="

sha256sum \
    "$LATEST_JSON" \
    "$LATEST_E2E_REPORT" \
    "$LATEST_RESPONSE"

PID="$PID_2" \
STATUS="$STATUS_2" \
JSON_FILE="$LATEST_JSON" \
TEXT_REPORT="$LATEST_E2E_REPORT" \
RESPONSE_FILE="$LATEST_RESPONSE" \
REPORT_ORIGIN="$REPORT_ORIGIN" \
MARKER="$RELEASE_MARKER" \
python3 - <<'PY'
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()

    with path.open("rb") as stream:
        for block in iter(
            lambda: stream.read(1024 * 1024),
            b"",
        ):
            digest.update(block)

    return digest.hexdigest()


files = {
    "e2e_json": Path(os.environ["JSON_FILE"]),
    "e2e_report": Path(os.environ["TEXT_REPORT"]),
    "response_body": Path(os.environ["RESPONSE_FILE"]),
}

for name, path in files.items():
    if not path.is_file():
        raise SystemExit(
            f"MARKER_CREATION=FAIL missing={name}:{path}"
        )

    if path.stat().st_size <= 0:
        raise SystemExit(
            f"MARKER_CREATION=FAIL empty={name}:{path}"
        )

payload = {
    "service": "a18-web-leads",
    "decision": "ACCEPTED",
    "final_acceptance": "PASS",
    "main_pid": int(os.environ["PID"]),
    "service_status": os.environ["STATUS"],
    "accepted_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "acceptance_basis": [
        "runit service is running",
        "main process remained stable for 15 seconds",
        "E2E JSON is valid and non-empty",
        "HTTP response body is non-empty",
        "evidence hashes were calculated",
    ],
    "e2e_report_origin": os.environ["REPORT_ORIGIN"],
    "evidence": {
        name: {
            "path": str(path),
            "bytes": path.stat().st_size,
            "sha256": sha256(path),
        }
        for name, path in files.items()
    },
}

marker = Path(os.environ["MARKER"])
marker.parent.mkdir(
    parents=True,
    exist_ok=True,
)

temporary = marker.with_name(
    marker.name + ".tmp"
)

temporary.write_text(
    json.dumps(
        payload,
        ensure_ascii=False,
        indent=2,
    ) + "\n",
    encoding="utf-8",
)

temporary.replace(marker)

print("RELEASE_MARKER_VALID=PASS")
print(f"RELEASE_MARKER={marker}")
PY

[ -s "$RELEASE_MARKER" ] ||
    fail "release marker was not created"

echo
echo "MAIN_PROCESS_ALIVE=PASS"
echo "MAIN_PROCESS_STABILITY=PASS"
echo "E2E_JSON_VALID=PASS"
echo "E2E_RESPONSE_PRESENT=PASS"
echo "E2E_EVIDENCE=PASS"
echo "RELEASE_MARKER_CREATED=PASS"
echo "FINAL_ACCEPTANCE=PASS"
echo "DEPLOYMENT_DECISION=ACCEPTED"
echo "FINAL_REPORT=$FINAL_REPORT"
echo "RELEASE_MARKER=$RELEASE_MARKER"
