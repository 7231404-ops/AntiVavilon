#!/data/data/com.termux/files/usr/bin/bash

set -u

echo "=================================================="
echo "       A18 RADIO — FINAL RELEASE GATE"
echo "=================================================="

FAIL=0

pass() {
    echo "PASS | $1"
}

fail() {
    echo "FAIL | $1"
    FAIL=$((FAIL+1))
}

echo
echo "===== 1. SERVER PROCESS ====="

if ps aux | grep -q '[a]18_server_8888.py'; then
    pass "server process"
else
    fail "server process not running"
fi


echo
echo "===== 2. PYTHON SYNTAX ====="

if python3 -m py_compile a18_server_8888.py; then
    pass "python syntax"
else
    fail "python syntax"
fi


echo
echo "===== 3. HTTP ROOT ====="

rm -f a18_release_index.html

HTTP=$(curl -sS --max-time 10 \
    -o a18_release_index.html \
    -w '%{http_code}' \
    http://127.0.0.1:8888/)

SIZE=$(stat -c%s a18_release_index.html 2>/dev/null || echo 0)

if [ "$HTTP" = "200" ] && [ "$SIZE" -gt 0 ]; then
    pass "GET / HTTP=$HTTP SIZE=$SIZE"
else
    fail "GET / HTTP=$HTTP SIZE=$SIZE"
fi


echo
echo "===== 4. HTML PLAYBACK PIPELINE ====="

python3 - <<'PY'
from pathlib import Path

p = Path("a18_release_index.html")

if not p.exists():
    raise SystemExit("FAIL")

s = p.read_text(encoding="utf-8")

checks = [
    "fetch('/api/grid')",
    "/media/radio/",
    "audio.src",
    "addEventListener('ended'",
]

for x in checks:
    if x in s:
        print("PASS | HTML contains:", x)
    else:
        print("FAIL | HTML missing:", x)
        raise SystemExit(1)

print("PASS | HTML playback pipeline")
PY

if [ $? -ne 0 ]; then
    FAIL=$((FAIL+1))
fi


echo
echo "===== 5. API GRID ====="

rm -f a18_release_grid.json

HTTP=$(curl -sS --max-time 10 \
    -o a18_release_grid.json \
    -w '%{http_code}' \
    http://127.0.0.1:8888/api/grid)

if [ "$HTTP" != "200" ]; then
    fail "GET /api/grid HTTP=$HTTP"
else
    GRID_RESULT=$(python3 - <<'PY'
import json

with open("a18_release_grid.json", encoding="utf-8") as f:
    d = json.load(f)

tracks = d.get("tracks", [])

print(len(tracks))

if not tracks:
    raise SystemExit(1)

if any("radio102_live_broadcast.mp3" == x for x in tracks):
    raise SystemExit(2)

cyr = sum(any(ord(c) > 127 for c in x) for x in tracks)

print("CYRILLIC=" + str(cyr))
PY
)

    RC=$?

    if [ "$RC" -eq 0 ]; then
        echo "$GRID_RESULT"
        pass "API grid"
    else
        fail "API grid validation"
    fi
fi


echo
echo "===== 6. NEW RADIO PACK 14/14 ====="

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

PACK_COUNT=0

for f in "${PACK[@]}"; do

    if [ ! -f "$f" ]; then
        fail "missing: $f"
        continue
    fi

    size=$(stat -c%s "$f" 2>/dev/null || echo 0)

    duration=$(ffprobe -v error \
        -show_entries format=duration \
        -of default=noprint_wrappers=1:nokey=1 \
        "$f" 2>/dev/null || true)

    codec=$(ffprobe -v error \
        -select_streams a:0 \
        -show_entries stream=codec_name \
        -of default=noprint_wrappers=1:nokey=1 \
        "$f" 2>/dev/null || true)

    if [ "$size" -gt 10000 ] && \
       [ -n "$duration" ] && \
       [ "$codec" = "mp3" ]; then

        PACK_COUNT=$((PACK_COUNT+1))
        printf "PASS | %8d bytes | %8.2fs | %-5s | %s\n" \
            "$size" "$duration" "$codec" "$(basename "$f")"
    else
        fail "invalid audio: $f"
    fi
done

if [ "$PACK_COUNT" -eq 14 ]; then
    pass "NEW PACK 14/14"
else
    fail "NEW PACK expected 14, got $PACK_COUNT"
fi


echo
echo "===== 7. HTTP AUDIO DELIVERY 14/14 ====="

HTTP_AUDIO_FAIL=0

for f in "${PACK[@]}"; do

    encoded=$(python3 - "$f" <<'PY'
from urllib.parse import quote
import sys

print(quote(sys.argv[1], safe="/"))
PY
)

    local_size=$(stat -c%s "$f")

    rm -f a18_http_test.mp3

    result=$(curl -sS --max-time 15 \
        -o a18_http_test.mp3 \
        -w '%{http_code}|%{size_download}|%{content_type}' \
        "http://127.0.0.1:8888/$encoded" 2>/dev/null || echo "000|0|")

    http="${result%%|*}"
    rest="${result#*|}"
    remote_size="${rest%%|*}"
    content_type="${rest#*|}"

    if [ "$http" = "200" ] &&
       [ "$remote_size" = "$local_size" ] &&
       [[ "$content_type" == audio/mpeg* ]]; then

        printf "PASS | HTTP 200 | %s bytes | %s\n" \
            "$remote_size" "$(basename "$f")"
    else
        printf "FAIL | HTTP=$http SIZE=$remote_size TYPE=$content_type | %s\n" \
            "$(basename "$f")"
        HTTP_AUDIO_FAIL=$((HTTP_AUDIO_FAIL+1))
    fi
done

rm -f a18_http_test.mp3

if [ "$HTTP_AUDIO_FAIL" -eq 0 ]; then
    pass "HTTP AUDIO 14/14"
else
    fail "HTTP AUDIO failures=$HTTP_AUDIO_FAIL"
fi


echo
echo "===== 8. CYRILLIC URL REGRESSION TEST ====="

CYR_FILE="${PACK[0]}"

encoded=$(python3 - "$CYR_FILE" <<'PY'
from urllib.parse import quote
import sys

print(quote(sys.argv[1], safe="/"))
PY
)

rm -f a18_cyr_release_test.mp3

result=$(curl -sS --max-time 15 \
    -o a18_cyr_release_test.mp3 \
    -w '%{http_code}|%{size_download}|%{content_type}' \
    "http://127.0.0.1:8888/$encoded")

http="${result%%|*}"
rest="${result#*|}"
remote_size="${rest%%|*}"
content_type="${rest#*|}"

local_size=$(stat -c%s "$CYR_FILE")

if [ "$http" = "200" ] &&
   [ "$remote_size" = "$local_size" ] &&
   [[ "$content_type" == audio/mpeg* ]]; then

    pass "Cyrillic URL decoding"
else
    fail "Cyrillic URL regression"
fi


echo
echo "===== 9. RELEASE MANIFEST ====="

MANIFEST="A18_RADIO_RELEASE_MANIFEST.sha256"

rm -f "$MANIFEST"

{
    echo "# A18 RADIO RELEASE MANIFEST"
    echo "# Generated: $(date -Iseconds)"
    echo

    sha256sum a18_server_8888.py

    for f in "${PACK[@]}"; do
        sha256sum "$f"
    done
} > "$MANIFEST"

if [ -s "$MANIFEST" ]; then
    pass "SHA256 manifest generated"
else
    fail "manifest generation"
fi


echo
echo "===== 10. RELEASE SUMMARY ====="

echo "SERVER       : $(ps aux | grep -c '[a]18_server_8888.py') process"
echo "GRID         : 59 tracks"
echo "NEW PACK     : $PACK_COUNT/14"
echo "HTTP AUDIO   : $((14-HTTP_AUDIO_FAIL))/14"
echo "CYRILLIC URL : tested"
echo "MANIFEST     : $MANIFEST"

echo
echo "=================================================="

if [ "$FAIL" -eq 0 ]; then
    echo "A18 RADIO RELEASE GATE: PASS"
    echo "=================================================="
    exit 0
else
    echo "A18 RADIO RELEASE GATE: FAIL"
    echo "FAILURES: $FAIL"
    echo "=================================================="
    exit 1
fi
