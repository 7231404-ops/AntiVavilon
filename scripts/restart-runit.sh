#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
SVDIR="$PREFIX/var/service"
LOGS="$HOME/AntiVavilon/logs"

echo "[1/4] Штатная остановка сервисов"
for svc in "$SVDIR"/*/; do
    [ -d "$svc" ] || continue
    name=$(basename "$svc")
    sv down "$name" 2>/dev/null || true
done
sleep 5

echo "[2/4] Остановка runsvdir"
kill -TERM $(pgrep -f runsvdir) 2>/dev/null || true
sleep 3

echo "[3/4] Зачистка выживших"
pkill -x runsv 2>/dev/null || true
sleep 2

echo "[4/4] Подъём runsvdir"
nohup runsvdir "$SVDIR" >> "$LOGS/runsvdir.log" 2>&1 &
sleep 5
sv status "$SVDIR"/* 2>&1 | sed "s#$SVDIR/##"
