#!/data/data/com.termux/files/usr/bin/bash

echo "=================================================="
echo " A18 RADIO v1.1 — RC GATE 1C"
echo " FINAL NORMALIZED RELEASE CANDIDATE GATE"
echo "=================================================="

FAIL=0
EXPECTED_SHA="baaf6c4684aaaf72bf73c9ec933a210129eac25cd0de6c8f1fc39f94d4771539"

echo
echo "--- SHA256 ---"
SHA=$(sha256sum a18_server_8888.py | awk '{print $1}')
echo "$SHA"

if [ "$SHA" = "$EXPECTED_SHA" ]; then
    echo "PASS | release SHA"
else
    echo "FAIL | release SHA"
    FAIL=1
fi

echo
echo "--- SYNTAX ---"
if python3 -m py_compile a18_server_8888.py; then
    echo "PASS | syntax"
else
    echo "FAIL | syntax"
    FAIL=1
fi

echo
echo "--- SERVER PROCESS ---"
if ps aux | grep -q '[a]18_server_8888.py'; then
    ps aux | grep '[a]18_server_8888.py'
    echo "PASS | server process"
else
    echo "FAIL | server process"
    FAIL=1
fi

echo
echo "--- SERVER FINGERPRINT ---"

SERVER=$(
    curl --path-as-is -sS -I \
      http://127.0.0.1:8888/ |
    tr -d '\r' |
    awk -F': ' 'tolower($1)=="server"{print $2}' |
    sed 's/[[:space:]]*$//'
)

echo "Server: <$SERVER>"

if [ "$SERVER" = "A18-RADIO" ]; then
    echo "PASS | fingerprint"
else
    echo "FAIL | fingerprint"
    FAIL=1
fi

echo
echo "--- HTTP METHOD GATE ---"

for METHOD in POST PUT DELETE PATCH OPTIONS
do
    CODE=$(
        curl --path-as-is -sS \
          -X "$METHOD" \
          -o /dev/null \
          -w '%{http_code}' \
          http://127.0.0.1:8888/
    )

    echo "$METHOD HTTP=$CODE"

    if [ "$CODE" != "405" ]; then
        FAIL=1
    fi
done

echo
echo "--- ALLOW HEADER ---"

ALLOW=$(
    curl --path-as-is -sS \
      -X POST \
      -D - \
      -o /dev/null \
      http://127.0.0.1:8888/ |
    tr -d '\r' |
    awk 'BEGIN{IGNORECASE=1}
         /^Allow:/ {
             sub(/^Allow:[[:space:]]*/, "")
             print
         }' |
    sed 's/[[:space:]]*$//'
)

echo "Allow: <$ALLOW>"

if [ "$ALLOW" = "GET, HEAD" ]; then
    echo "PASS | Allow"
else
    echo "FAIL | Allow"
    FAIL=1
fi

echo
echo "--- SECURITY REGRESSION ---"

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
          "http://127.0.0.1:8888$URL"
    )

    echo "$CODE  $URL"

    if [ "$CODE" != "404" ]; then
        FAIL=1
    fi
done

echo
echo "--- AUDIO SECURITY HEADERS ---"

MP3=$(
python3 - <<'PY'
from pathlib import Path

files = sorted(
    p for p in Path("media/radio").glob("*.mp3")
    if p.name != "radio102_live_broadcast.mp3"
)

if not files:
    raise SystemExit("NO MP3 FOUND")

print(files[0].name)
PY
)

ENCODED_MP3=$(
python3 - "$MP3" <<'PY'
import sys
from urllib.parse import quote
print(quote(sys.argv[1]))
PY
)

HEADERS=$(
    curl --path-as-is -sS -I \
      "http://127.0.0.1:8888/media/radio/$ENCODED_MP3" |
    tr -d '\r'
)

echo "$HEADERS"

echo "$HEADERS" | grep -qi '^X-Content-Type-Options: nosniff$'
if [ $? -eq 0 ]; then
    echo "PASS | nosniff"
else
    echo "FAIL | nosniff"
    FAIL=1
fi

echo "$HEADERS" | grep -qi '^Cache-Control: no-store$'
if [ $? -eq 0 ]; then
    echo "PASS | no-store"
else
    echo "FAIL | no-store"
    FAIL=1
fi

echo "$HEADERS" | grep -qi '^Accept-Ranges: bytes$'
if [ $? -eq 0 ]; then
    echo "PASS | byte ranges"
else
    echo "FAIL | byte ranges"
    FAIL=1
fi

echo
echo "--- E2E v3 ---"

if ./a18_radio_e2e_v3.sh; then
    echo "PASS | E2E v3"
else
    echo "FAIL | E2E v3"
    FAIL=1
fi

echo
echo "--- SOURCE IMMUTABILITY ---"

FINAL_SHA=$(sha256sum a18_server_8888.py | awk '{print $1}')

echo "BEFORE: $SHA"
echo "AFTER:  $FINAL_SHA"

if [ "$SHA" = "$FINAL_SHA" ]; then
    echo "PASS | source unchanged"
else
    echo "FAIL | source changed"
    FAIL=1
fi

echo
echo "=================================================="

if [ "$FAIL" -eq 0 ]; then
    echo " A18 RADIO v1.1 — RELEASE CANDIDATE: PASS"
    echo " SHA256: $FINAL_SHA"
    echo " STATUS: READY FOR RC FREEZE"
else
    echo " A18 RADIO v1.1 — RELEASE CANDIDATE: FAIL"
    echo " STATUS: DO NOT FREEZE"
fi

echo "=================================================="
echo
echo "RC GATE FINISHED — SHELL REMAINS OPEN."
echo "RESULT_CODE=$FAIL"
