#!/data/data/com.termux/files/usr/bin/bash

ROOT="$HOME/AntiVavilon"

echo "================================="
echo " A18.SYSTEMS HEALTH CHECK v1.0"
echo "================================="
echo

echo "[ TELEGRAM CONTROL PLANE ]"
echo "Owner:"
echo "telegram_core.py"

if [ -f "$ROOT/telegram_core.py" ]; then
    echo "Core: OK"
else
    echo "Core: FAIL"
fi

echo

echo "[ RADIO102 STREAMING ]"

if curl -s --max-time 5 http://127.0.0.1:8000/live -o /dev/null; then
    echo "Icecast: OK"
else
    echo "Icecast: FAIL"
fi

if ps -ef | grep ffmpeg | grep -v grep >/dev/null; then
    echo "Relay: OK"
else
    echo "Relay: FAIL"
fi

echo

echo "[ RUNIT SERVICES ]"

for svc in \
a18-system-bot \
a18-radio102-icecast \
a18-radio102-relay \
a18-radio102-watchdog

do
    if sv status "$svc" >/dev/null 2>&1; then
        echo "$svc: CHECKED"
    fi
done

echo

echo "[ DATABASE ]"

if [ -f "$ROOT/data/mustang_depot.db" ]; then
    echo "Mustang Core DB: OK"
else
    echo "Mustang Core DB: NOT FOUND"
fi

echo

echo "================================="
echo " END A18 HEALTH CHECK"
echo "================================="
