#!/data/data/com.termux/files/usr/bin/bash

set -u

BASE="$PWD/.e2e_tmp"
mkdir -p "$BASE"

FAIL=0

pass() {
    echo "PASS | $1"
}

fail() {
    echo "FAIL | $1"
    FAIL=$((FAIL+1))
}

echo "=================================================="
echo "       A18 RADIO — E2E SMOKE TEST v2"
echo "=================================================="

echo
echo "===== 1. SERVER ====="

if ps aux | grep -q '[a]18_server_8888.py'; then
    pass "server running"
else
    fail "server not running"
fi

echo
echo "===== 2. ROOT ====="

rm -f "$BASE/index.html"

HTTP=$(curl -sS --max-time 10 \
    -o "$BASE/index.html" \
    -w '%{http_code}' \
    http://127.0.0.1:8888/)

SIZE=$(stat -c%s "$BASE/index.html" 2>/dev/null || echo 0)

if [ "$HTTP" = "200" ] && [ "$SIZE" -gt 0 ]; then
    pass "GET / HTTP=$HTTP SIZE=$SIZE"
else
    fail "GET / HTTP=$HTTP SIZE=$SIZE"
fi

echo
echo "===== 3. API GRID ====="

rm -f "$BASE/grid.json"

HTTP=$(curl -sS --max-time 10 \
    -o "$BASE/grid.json" \
    -w '%{http_code}' \
    http://127.0.0.1:8888/api/grid)

if [ "$HTTP" != "200" ]; then
    fail "GET /api/grid HTTP=$HTTP"
else
    python3 - "$BASE/grid.json" <<'PY'
import json
import sys

p = sys.argv[1]

with open(p, encoding="utf-8") as f:
    d = json.load(f)

tracks = d.get("tracks", [])

print("TRACKS:", len(tracks))

if not tracks:
    raise SystemExit("EMPTY GRID")

if "radio102_live_broadcast.mp3" in tracks:
    raise SystemExit("LIVE BROADCAST MUST NOT BE IN GRID")

cyr = sum(any(ord(c) > 127 for c in x) for x in tracks)

print("CYRILLIC:", cyr)
PY

    if [ $? -eq 0 ]; then
        pass "API grid validation"
    else
        fail "API grid validation"
    fi
fi

echo
echo "===== 4. HTML PLAYBACK PIPELINE ====="

python3 - "$BASE/index.html" <<'PY'
from pathlib import Path
import sys

s = Path(sys.argv[1]).read_text(encoding="utf-8")

checks = [
    "fetch('/api/grid')",
    "/media/radio/",
    "audio.src",
    "addEventListener('ended'",
]

for x in checks:
    if x in s:
        print("PASS |", x)
    else:
        print("FAIL |", x)
        raise SystemExit(1)
PY

if [ $? -eq 0 ]; then
    pass "HTML playback pipeline"
else
    fail "HTML playback pipeline"
fi

echo
echo "===== 5. REAL CYRILLIC MP3 ====="

CYR_FILE="media/radio/01_СПЕКТАКЛЬ_Кухонный_совет_Самовар_Холодильник.mp3"

ENCODED=$(python3 - "$CYR_FILE" <<'PY'
from urllib.parse import quote
import sys
print(quote(sys.argv[1], safe="/"))
PY
)

rm -f "$BASE/cyr.mp3"

RESULT=$(curl -sS --max-time 15 \
    -o "$BASE/cyr.mp3" \
    -w '%{http_code}|%{size_download}|%{content_type}' \
    "http://127.0.0.1:8888/$ENCODED")

HTTP="${RESULT%%|*}"
REST="${RESULT#*|}"
REMOTE_SIZE="${REST%%|*}"
TYPE="${REST#*|}"

LOCAL_SIZE=$(stat -c%s "$CYR_FILE")

echo "HTTP=$HTTP SIZE=$REMOTE_SIZE TYPE=$TYPE"

if [ "$HTTP" = "200" ] &&
   [ "$REMOTE_SIZE" = "$LOCAL_SIZE" ] &&
   [[ "$TYPE" == audio/mpeg* ]]; then
    pass "Cyrillic MP3 delivery"
else
    fail "Cyrillic MP3 delivery"
fi

echo
echo "===== 6. AUDIO DECODING ====="

if ffprobe -v error \
    -show_entries format=duration \
    -show_entries stream=codec_name \
    -of default=noprint_wrappers=1 \
    "$BASE/cyr.mp3"; then
    pass "ffprobe decode"
else
    fail "ffprobe decode"
fi

echo
echo "===== 7. HTTP RANGE / SEEK ====="

rm -f "$BASE/range.mp3" "$BASE/range_headers.txt"

curl -sS --max-time 15 \
    -D "$BASE/range_headers.txt" \
    -H "Range: bytes=0-1023" \
    -o "$BASE/range.mp3" \
    "http://127.0.0.1:8888/$ENCODED"

RANGE_SIZE=$(stat -c%s "$BASE/range.mp3" 2>/dev/null || echo 0)
RANGE_STATUS=$(head -1 "$BASE/range_headers.txt" 2>/dev/null || true)

echo "$RANGE_STATUS"
echo "RANGE BODY SIZE=$RANGE_SIZE"

if grep -q "206" "$BASE/range_headers.txt" &&
   [ "$RANGE_SIZE" -eq 1024 ]; then
    pass "HTTP Range / Seek"
else
    fail "HTTP Range / Seek NOT IMPLEMENTED"
fi

echo
echo "===== 8. HTML/API CONSISTENCY ====="

python3 - "$BASE/grid.json" "$BASE/index.html" <<'PY'
import json
import sys

grid = json.load(open(sys.argv[1], encoding="utf-8"))
html = open(sys.argv[2], encoding="utf-8").read()

tracks = grid["tracks"]

if "fetch('/api/grid')" not in html:
    raise SystemExit("API reference missing")

if "/media/radio/" not in html:
    raise SystemExit("audio route missing")

print("GRID TRACKS:", len(tracks))
print("HTML/API references: PASS")
PY

if [ $? -eq 0 ]; then
    pass "HTML/API consistency"
else
    fail "HTML/API consistency"
fi

echo
echo "=================================================="

if [ "$FAIL" -eq 0 ]; then
    echo "A18 RADIO E2E SMOKE TEST v2: PASS"
    echo "=================================================="
    exit 0
else
    echo "A18 RADIO E2E SMOKE TEST v2: FAIL"
    echo "FAILURES: $FAIL"
    echo "=================================================="
    exit 1
fi
