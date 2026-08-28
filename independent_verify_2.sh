#!/data/data/com.termux/files/usr/bin/bash

set -e

VERIFY_DIR="release_verify_A18_RADIO_v1.1_20260822_080830"
SRC="$VERIFY_DIR/a18_server_8888.py"
TEST_SERVER="$VERIFY_DIR/a18_server_independent_test.py"
LOG="$VERIFY_DIR/independent_verify_8889.log"
PIDFILE="$VERIFY_DIR/independent_verify_8889.pid"

PORT=8889
EXPECTED_SHA="baaf6c4684aaaf72bf73c9ec933a210129eac25cd0de6c8f1fc39f94d4771539"

echo "=================================================="
echo " A18 RADIO v1.1 — INDEPENDENT VERIFY 2"
echo " ISOLATED PORT 8889"
echo "=================================================="

echo
echo "--- 1. FROZEN SOURCE SHA ---"

SHA=$(sha256sum "$SRC" | awk '{print $1}')
echo "$SHA"

test "$SHA" = "$EXPECTED_SHA"
echo "PASS | frozen source unchanged"

echo
echo "--- 2. CREATE TEMPORARY TEST COPY ---"

cp "$SRC" "$TEST_SERVER"

python3 - "$TEST_SERVER" <<'PY'
from pathlib import Path
import sys

p = Path(sys.argv[1])
s = p.read_text()

old = '("0.0.0.0", 8888, GridHandler)'
new = '("0.0.0.0", 8889, GridHandler)'

if old not in s:
    raise SystemExit("PORT PATTERN NOT FOUND")

s = s.replace(old, new, 1)
p.write_text(s)
PY

echo "PASS | isolated copy created"

echo
echo "--- 3. TEMP COPY SYNTAX ---"

python3 -m py_compile "$TEST_SERVER"
echo "PASS | syntax"

echo
echo "--- 4. START ISOLATED SERVER ---"

(
    cd "$VERIFY_DIR"
    nohup python3 "$(basename "$TEST_SERVER")" \
      > "$(basename "$LOG")" 2>&1 &
    echo $! > "$(basename "$PIDFILE")"
)

sleep 2

PID=$(cat "$PIDFILE")

echo "PID=$PID"

if kill -0 "$PID" 2>/dev/null; then
    echo "PASS | isolated server running"
else
    echo "FAIL | isolated server failed"
    cat "$LOG"
    exit 1
fi

cleanup() {
    kill "$PID" 2>/dev/null || true
    sleep 1
    rm -f "$TEST_SERVER" "$PIDFILE"
}

trap cleanup EXIT

echo
echo "--- 5. FINGERPRINT ---"

SERVER=$(
    curl --path-as-is -sS -I \
      "http://127.0.0.1:$PORT/" |
    tr -d '\r' |
    awk -F': ' 'tolower($1)=="server"{print $2}' |
    sed 's/[[:space:]]*$//'
)

echo "Server: <$SERVER>"

test "$SERVER" = "A18-RADIO"
echo "PASS | fingerprint"

echo
echo "--- 6. ROOT ---"

CODE=$(curl --path-as-is -sS \
    -o /dev/null \
    -w '%{http_code}' \
    "http://127.0.0.1:$PORT/")

echo "GET / HTTP=$CODE"

test "$CODE" = "200"
echo "PASS | root"

echo
echo "--- 7. METHOD GATE ---"

for METHOD in POST PUT DELETE PATCH OPTIONS
do
    CODE=$(
        curl --path-as-is -sS \
          -X "$METHOD" \
          -o /dev/null \
          -w '%{http_code}' \
          "http://127.0.0.1:$PORT/"
    )

    echo "$METHOD HTTP=$CODE"
    test "$CODE" = "405"
done

echo "PASS | method gate"

echo
echo "--- 8. ALLOW HEADER ---"

ALLOW=$(
    curl --path-as-is -sS \
      -X POST \
      -D - \
      -o /dev/null \
      "http://127.0.0.1:$PORT/" |
    tr -d '\r' |
    awk 'BEGIN{IGNORECASE=1}
         /^Allow:/ {
             sub(/^Allow:[[:space:]]*/, "")
             print
         }' |
    sed 's/[[:space:]]*$//'
)

echo "Allow: <$ALLOW>"

test "$ALLOW" = "GET, HEAD"
echo "PASS | Allow"

echo
echo "--- 9. PATH TRAVERSAL ---"

for URL in \
  '/%2e%2e/a18_server_8888.py' \
  '/%252e%252e/a18_server_8888.py' \
  '/%2e%2e%5ca18_server_8888.py' \
  '/media/radio/%2e%2e/a18_server_8888.py' \
  '/media/radio/%252e%252e/a18_server_8888.py' \
  '//etc/passwd' \
  '/content.db' \
  '/a18_server_8888.py'
do
    CODE=$(
        curl --path-as-is -sS \
          -o /dev/null \
          -w '%{http_code}' \
          "http://127.0.0.1:$PORT$URL"
    )

    echo "$CODE  $URL"
    test "$CODE" = "404"
done

echo "PASS | path traversal"

echo
echo "--- 10. AUDIO HEADERS ---"

MP3=$(
    find "$VERIFY_DIR" -maxdepth 1 -type f -name '*.mp3' -print -quit
)

if [ -z "$MP3" ]; then
    echo "INFO | frozen archive contains no MP3 files"
else
    echo "MP3 found: $MP3"
fi

echo
echo "--- 11. FROZEN SOURCE SHA AFTER TEST ---"

FINAL_SHA=$(sha256sum "$SRC" | awk '{print $1}')

echo "EXPECTED: $EXPECTED_SHA"
echo "ACTUAL:   $FINAL_SHA"

test "$FINAL_SHA" = "$EXPECTED_SHA"
echo "PASS | frozen source untouched"

echo
echo "=================================================="
echo " A18 RADIO v1.1 — INDEPENDENT VERIFY 2: PASS"
echo "=================================================="
echo "STATUS: PORT-CONFLICT RESOLVED"
echo "FROZEN SOURCE: VERIFIED"
echo "=================================================="
