#!/data/data/com.termux/files/usr/bin/bash

echo "=== RADIO102 HEALTH CHECK ==="

echo
echo "[1] ICECAST HTTP"

curl -s --max-time 5 \
http://127.0.0.1:8000/live \
-o /dev/null

if [ $? -eq 0 ]; then
    echo "ICECAST: OK"
else
    echo "ICECAST: FAIL"
fi


echo
echo "[2] ACTIVE PROCESSES"

ps -ef | grep -E "icecast|ffmpeg" | grep -v grep


echo
echo "[3] RUNIT SERVICES"

sv status 2>/dev/null | grep -iE "radio|icecast|relay|watchdog" || true


echo
echo "=== END ==="
