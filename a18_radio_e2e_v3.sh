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
echo "       A18 RADIO — E2E SMOKE TEST v3"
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

rm -f "$BASE/v3_index.html"

HTTP=$(curl -sS --max-time 10 \
    -o "$BASE/v3_index.html" \
    -w '%{http_code}' \
    http://127.0.0.1:8888/)

SIZE=$(stat -c%s "$BASE/v3_index.html" 2>/dev/null || echo 0)

if [ "$HTTP" = "200" ] && [ "$SIZE" -gt 0 ]; then
    pass "GET / HTTP=$HTTP SIZE=$SIZE"
else
    fail "GET / HTTP=$HTTP SIZE=$SIZE"
fi

echo
echo "===== 3. API GRID ====="

rm -f "$BASE/v3_grid.json"

HTTP=$(curl -sS --max-time 10 \
    -o "$BASE/v3_grid.json" \
    -w '%{http_code}' \
    http://127.0.0.1:8888/api/grid)

if [ "$HTTP" = "200" ]; then

    python3 - "$BASE/v3_grid.json" <<'PY'
import json
import sys
from pathlib import Path

p = Path(sys.argv[1])
d = json.loads(p.read_text(encoding="utf-8"))

tracks = d.get("tracks", [])

print("TRACKS:", len(tracks))

if len(tracks) != 59:
    raise SystemExit(f"EXPECTED 59 TRACKS, GOT {len(tracks)}")

for t in tracks:
    if not isinstance(t, str):
        raise SystemExit("NON-STRING TRACK")

print("GRID STRUCTURE: PASS")
PY

    if [ $? -eq 0 ]; then
        pass "API grid"
    else
        fail "API grid"
    fi

else
    fail "GET /api/grid HTTP=$HTTP"
fi

echo
echo "===== 4. HTML PIPELINE ====="

python3 - "$BASE/v3_index.html" <<'PY'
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
    if x not in s:
        print("MISSING:", x)
        raise SystemExit(1)

print("HTML PLAYBACK REFERENCES: PASS")
PY

if [ $? -eq 0 ]; then
    pass "HTML playback pipeline"
else
    fail "HTML playback pipeline"
fi

echo
echo "===== 5. FROZEN 14/14 DELIVERY ====="

PACK=(
"media/radio/01_СПЕКТАКЛЬ_Кухонный_совет_Самовар_Холодильник.mp3"
"media/radio/02_СПЕКТАКЛЬ_Совет_Трикстеров_Насреддин_Алдар_Иван.mp3"
"media/radio/03_СПЕКТАКЛЬ_Шелковый_Путь_Китайский_Чай_Рельс.mp3"
"media/radio/04_СПЕКТАКЛЬ_Сказка_Кощей_БабаЯга_Фотон.mp3"
"media/radio/05_СПЕКТАКЛЬ_Дон_Кихот_и_Степной_Ветер.mp3"
"media/radio/06_СПЕКТАКЛЬ_Тазик_уполномочен_заявить.mp3"
"media/radio/07_НАУКА_Алдар_Иван_Молекула.mp3"
"media/radio/08_НАУКА_Шалтай_Ветер_Электрон.mp3"
"media/radio/09_ad_allur_autoplant.mp3"
"media/radio/10_ad_mustang_depo.mp3"
"media/radio/11_ad_melkombinat.mp3"
"media/radio/12_news_kostanay_morning.mp3"
"media/radio/13_qazaqsha_tany_aigul.mp3"
"media/radio/14_gift_sergey_petrovich.mp3"
)

for FILE in "${PACK[@]}"; do

    if [ ! -f "$FILE" ]; then
        fail "missing local file: $FILE"
        continue
    fi

    ENCODED=$(python3 - "$FILE" <<'PY'
from urllib.parse import quote
import sys
print(quote(sys.argv[1], safe="/"))
PY
)

    rm -f "$BASE/v3_audio.mp3"

    RESULT=$(curl -sS --max-time 15 \
        -o "$BASE/v3_audio.mp3" \
        -w '%{http_code}|%{size_download}|%{content_type}' \
        "http://127.0.0.1:8888/$ENCODED")

    HTTP="${RESULT%%|*}"
    REST="${RESULT#*|}"
    REMOTE_SIZE="${REST%%|*}"
    TYPE="${REST#*|}"

    LOCAL_SIZE=$(stat -c%s "$FILE")

    if [ "$HTTP" = "200" ] &&
       [ "$REMOTE_SIZE" = "$LOCAL_SIZE" ] &&
       [[ "$TYPE" == audio/mpeg* ]]; then

        echo "PASS | $(basename "$FILE")"

    else

        fail "delivery: $FILE HTTP=$HTTP SIZE=$REMOTE_SIZE LOCAL=$LOCAL_SIZE TYPE=$TYPE"

    fi
done

echo
echo "===== 6. HEAD ====="

CYR="${PACK[0]}"

ENCODED=$(python3 - "$CYR" <<'PY'
from urllib.parse import quote
import sys
print(quote(sys.argv[1], safe="/"))
PY
)

rm -f "$BASE/head.txt"

curl -sS --max-time 10 \
    -I \
    -D "$BASE/head.txt" \
    "http://127.0.0.1:8888/$ENCODED" \
    -o /dev/null

cat "$BASE/head.txt"

if grep -q "200" "$BASE/head.txt" &&
   grep -qi "Content-Type: audio/mpeg" "$BASE/head.txt" &&
   grep -qi "Accept-Ranges: bytes" "$BASE/head.txt"; then

    pass "HEAD audio headers"

else

    fail "HEAD audio headers"

fi

echo
echo "===== 7. RANGE 0-1023 ====="

rm -f "$BASE/range1.mp3" "$BASE/range1.txt"

curl -sS --max-time 10 \
    -D "$BASE/range1.txt" \
    -H "Range: bytes=0-1023" \
    -o "$BASE/range1.mp3" \
    "http://127.0.0.1:8888/$ENCODED"

SIZE=$(stat -c%s "$BASE/range1.mp3" 2>/dev/null || echo 0)

if grep -q "206" "$BASE/range1.txt" &&
   grep -q "Content-Range: bytes 0-1023/" "$BASE/range1.txt" &&
   [ "$SIZE" -eq 1024 ]; then

    pass "Range 0-1023"

else

    fail "Range 0-1023"

fi

echo
echo "===== 8. OPEN RANGE 1024- ====="

rm -f "$BASE/range2.mp3" "$BASE/range2.txt"

curl -sS --max-time 15 \
    -D "$BASE/range2.txt" \
    -H "Range: bytes=1024-" \
    -o "$BASE/range2.mp3" \
    "http://127.0.0.1:8888/$ENCODED"

SIZE=$(stat -c%s "$BASE/range2.mp3" 2>/dev/null || echo 0)

LOCAL_SIZE=$(stat -c%s "$CYR")

EXPECTED=$((LOCAL_SIZE - 1024))

if grep -q "206" "$BASE/range2.txt" &&
   [ "$SIZE" -eq "$EXPECTED" ]; then

    pass "Open Range 1024-"

else

    fail "Open Range 1024- SIZE=$SIZE EXPECTED=$EXPECTED"

fi

echo
echo "===== 9. SUFFIX RANGE -1024 ====="

rm -f "$BASE/range3.mp3" "$BASE/range3.txt"

curl -sS --max-time 10 \
    -D "$BASE/range3.txt" \
    -H "Range: bytes=-1024" \
    -o "$BASE/range3.mp3" \
    "http://127.0.0.1:8888/$ENCODED"

SIZE=$(stat -c%s "$BASE/range3.mp3" 2>/dev/null || echo 0)

if grep -q "206" "$BASE/range3.txt" &&
   [ "$SIZE" -eq 1024 ]; then

    pass "Suffix Range -1024"

else

    fail "Suffix Range -1024 SIZE=$SIZE"

fi

echo
echo "===== 10. INVALID RANGE ====="

rm -f "$BASE/range_bad.txt"

curl -sS --max-time 10 \
    -D "$BASE/range_bad.txt" \
    -H "Range: bytes=999999999-" \
    -o /dev/null \
    "http://127.0.0.1:8888/$ENCODED"

if grep -q "416" "$BASE/range_bad.txt" &&
   grep -qi "Content-Range: bytes \*/" "$BASE/range_bad.txt"; then

    pass "Invalid Range -> 416"

else

    fail "Invalid Range handling"

fi

echo
echo "===== 11. 404 ====="

HTTP=$(curl -sS --max-time 10 \
    -o /dev/null \
    -w '%{http_code}' \
    http://127.0.0.1:8888/media/radio/__a18_missing_track__.mp3)

if [ "$HTTP" = "404" ]; then
    pass "missing audio -> 404"
else
    fail "missing audio HTTP=$HTTP"
fi

echo
echo "===== 12. PATH TRAVERSAL ====="

HTTP=$(curl --path-as-is -sS --max-time 10 \
    -o "$BASE/traversal.txt" \
    -w '%{http_code}' \
    "http://127.0.0.1:8888/%2e%2e/a18_server_8888.py")

if [ "$HTTP" = "404" ]; then
    pass "path traversal blocked"
else
    fail "path traversal response HTTP=$HTTP"
fi

echo
echo "===== 13. AUDIO DECODING ====="

OK=1

for FILE in \
    "${PACK[0]}" \
    "${PACK[6]}" \
    "${PACK[13]}"
do

    rm -f "$BASE/probe.mp3"

    ENCODED=$(python3 - "$FILE" <<'PY'
from urllib.parse import quote
import sys
print(quote(sys.argv[1], safe="/"))
PY
)

    curl -sS --max-time 15 \
        -o "$BASE/probe.mp3" \
        "http://127.0.0.1:8888/$ENCODED"

    if ! ffprobe -v error \
        -show_entries stream=codec_name \
        -of default=noprint_wrappers=1 \
        "$BASE/probe.mp3" >/dev/null
    then
        OK=0
        echo "FAIL | ffprobe $FILE"
    else
        echo "PASS | ffprobe $(basename "$FILE")"
    fi
done

if [ "$OK" -eq 1 ]; then
    pass "audio decoding"
else
    fail "audio decoding"
fi

echo
echo "===== 14. GRID ↔ FILESYSTEM ====="

python3 - "$BASE/v3_grid.json" <<'PY'
import json
import sys
from pathlib import Path

d = json.load(open(sys.argv[1], encoding="utf-8"))

tracks = d["tracks"]
radio_root = Path("media/radio")

missing = []

for track in tracks:
    p = radio_root / track
    if not p.is_file():
        missing.append(track)

print("GRID:", len(tracks))
print("RADIO FILESYSTEM:", len(tracks) - len(missing))
print("MISSING:", len(missing))

if missing:
    for x in missing:
        print("MISSING FILE:", x)
    raise SystemExit(1)

print("PASS | GRID ↔ FILESYSTEM")
PY

if [ $? -eq 0 ]; then
    pass "grid ↔ filesystem"
else
    fail "grid ↔ filesystem"
fi

echo
echo "=================================================="

if [ "$FAIL" -eq 0 ]; then

    echo "A18 RADIO E2E SMOKE TEST v3: PASS"
    echo "=================================================="
    exit 0

else

    echo "A18 RADIO E2E SMOKE TEST v3: FAIL"
    echo "FAILURES: $FAIL"
    echo "=================================================="
    exit 1

fi
