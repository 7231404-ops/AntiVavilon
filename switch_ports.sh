#!/usr/bin/env bash
set -e

echo "=================================================="
echo " A18 RADIO v1.3 — AIDIVENCE FREEZE / DEPLOY"
echo "=================================================="

PID12=$(cat a18_radio_v12_prod.pid 2>/dev/null || echo "")
PID13=$(cat a18_radio_v13_candidate.pid 2>/dev/null || echo "")

if [ -z "$PID12" ] || [ -z "$PID13" ]; then
    echo "Oshibka: Nie processy v1.2 ili v1.3 nie najdeny!"
    exit 1
fi

echo "--- 1. OSTANOVKA V1.2 ---"
if kill -0 "$PID12" 2>/dev/null; then
    kill "$PID12"
    echo "V1.2 (PID $PID12) ostanovlen."
fi

echo "--- 2. OSTANOVKA v1.3 NA 8890 ---"
if kill -0 "$PID13" 2>/dev/null; then
    kill "$PID13"
    echo "V1.3 (PID $PID13) snyat s 8890."
fi

sleep 1

echo "--- 3. ZAPUSK v1.3 NA 8888 ---"
python3 a18_server_8888.py --port 8888 > production_v13.log 2>&1 &
NEW_PID=$!

echo "$NEW_PID" > a18_radio_v12_prod.pid

echo "--- 4. PROVERKA STATUSA ---"
sleep 2
if kill -0 "$NEW_PID" 2>/dev/null; then
    echo "DEPLOY PASS | V1.3 NA 8888"
else
    echo "OSHIBKA: Server upal! Log"
    cat production_v13.log
    exit 1
fi