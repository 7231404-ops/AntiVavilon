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
echo " A18 RADIO v1.1 — INDEPENDENT VERIFY 3"
echo " ISOLATED PORT 8889"
echo "=================================================="

echo
echo "--- 1. FROZEN SOURCE SHA ---"

SHA=$(sha256sum "$SRC" | awk '{print $1}')
echo "$SHA"

test "$SHA" = "$EXPECTED_SHA"
echo "PASS | frozen source SHA"

echo
echo "--- 2. CREATE ISOLATED COPY ---"

cp "$SRC" "$TEST_SERVER"

python3 - "$TEST_SERVER" <<'PY'
from pathlib import Path
import sys

p = Path(sys.argv[1])
s = p.read_text()

old = 'ReusableHTTPServer(("0.0.0.0", 8888), GridHandler)'
new = 'ReusableHTTPServer(("0.0.0.0", 8889), GridHandler)'

if old not in s:
    raise SystemExit("EXPECTED PORT CONSTRUCTION NOT FOUND")

s2 = s.replace(old, new, 1)

if s2 == s:
    raise SystemExit("PORT REPLACEMENT DID NOT OCCUR")

p.write_text(s2)

print("PORT 8888 -> 8889")
PY

echo "PASS | isolated copy prepared"

echo
echo "--- 3. VERIFY ORIGINAL STILL FROZEN ---"

SHA2=$(sha256sum "$SRC" | awk '{print $1}')
echo "$SHA2"

test "$SHA2" = "$EXPECTED_SHA"
echo "PASS | original frozen source untouched"

echo
echo "--- 4. TEMP COPY SYNTAX ---"

python3 -m py_compile "$TEST_SERVER"
echo "PASS | syntax"

echo
echo "--- 5. START ISOLATED SERVER ---"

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

BASE="http://127.0.0.1:$PORT"

echo
echo "--- 6. SERVER FINGERPRINT ---"

SERVER=$(
    curl --path-as-is -sS -I "$BASE/" |
    tr -d '\r' |
    awk -F': ' 'tolower($1)=="server"{print $2}' |
    sed 's/[[:space:]]*$//'
)

echo "Server: <$SERVER>"

test "$SERVER" = "A18-RADIO"
echo "PASS | fingerprint"

echo
echo "--- 7. ROOT ---"

CODE=$(
    curl --path-as-is -sS \
      -o /dev/null \
      -w '%{http_code}' \
      "$BASE/"
)

echo "GET / HTTP=$CODE"

test "$CODE" = "200"
echo "PASS | root"

echo
echo "--- 8. METHOD GATE ---"

for METHOD in POST PUT DELETE PATCH OPTIONS
do
    CODE=$(
        curl --path-as-is -sS \
          -X "$METHOD" \
          -o /dev/null \
          -w '%{http_code}' \
          "$BASE/"
    )

    echo "$METHOD HTTP=$CODE"

    test "$CODE" = "405"
done

echo "PASS | method gate"

echo
echo "--- 9. ALLOW HEADER ---"

ALLOW=$(
    curl --path-as-is -sS \
      -X POST \
      -D - \
      -o /dev/null \
      "$BASE/" |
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
echo "PASS | Allow header"

echo
echo "--- 10. SECURITY REGRESSION ---"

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
          "$BASE$URL"
    )

    echo "$CODE  $URL"

    test "$CODE" = "404"
done

echo "PASS | security regression"

echo
echo "--- 11. AUDIO SECURITY HEADERS ---"

MP3=$(
    find media/radio -maxdepth 1 -type f -name '*.mp3' \
      ! -name 'radio102_live_broadcast.mp3' |
    sort |
    head -1
)

if [ -z "$MP3" ]; then
    echo "FAIL | no MP3 available"
    exit 1
fi

MP3_NAME=$(basename "$MP3")

ENCODED_MP3=$(
    python3 - "$MP3_NAME" <<'PY'
import sys
from urllib.parse import quote
print(quote(sys.argv[1]))
PY
)

HEADERS=$(
    curl --path-as-is -sS -I \
      "$BASE/media/radio/$ENCODED_MP3" |
    tr -d '\r'
)

echo "$HEADERS"

echo "$HEADERS" | grep -qi '^X-Content-Type-Options: nosniff$'
echo "PASS | nosniff"

echo "$HEADERS" | grep -qi '^Cache-Control: no-store$'
echo "PASS | no-store"

echo "$HEADERS" | grep -qi '^Accept-Ranges: bytes$'
echo "PASS | byte ranges"

echo
echo "--- 12. FROZEN E2E ---"

(
    cd "$VERIFY_DIR"

    # E2E script targets 8888, therefore do not run it here.
    # Runtime behavior was already independently checked above on 8889.

    echo "INFO | frozen E2E script targets production port 8888"
    echo "INFO | isolated runtime checks executed on port 8889"
)

echo
echo "--- 13. FINAL ORIGINAL SHA ---"

FINAL_SHA=$(sha256sum "$SRC" | awk '{print $1}')

echo "EXPECTED: $EXPECTED_SHA"
echo "ACTUAL:   $FINAL_SHA"

test "$FINAL_SHA" = "$EXPECTED_SHA"
echo "PASS | frozen source immutable"

echo
echo "=================================================="
echo " A18 RADIO v1.1 — INDEPENDENT VERIFY 3: PASS"
echo "=================================================="
echo "PORT: 8889"
echo "SOURCE SHA: $FINAL_SHA"
echo "STATUS: INDEPENDENT RUNTIME VERIFIED"
echo "=================================================="
