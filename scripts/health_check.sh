#!/data/data/com.termux/files/usr/bin/sh
echo "=== runsvdir ==="
pgrep -af runsvdir | wc -l
echo "=== run ==="
SVDIR=/data/data/com.termux/files/usr/var/service
sv status "$SVDIR"/* 2>&1 | grep -c '^run:'
echo "=== down/fail ==="
sv status "$SVDIR"/* 2>&1 | grep -E 'down|fail'
echo "=== порты ==="
for p in 8085 8088 8002 1517; do
    c=$(curl -s -o /dev/null -w "%{http_code}" --max-time 2 "http://127.0.0.1:$p/" 2>/dev/null)
    echo ":$p → $c"
done
echo "=== диск ==="
df -h /data | tail -1
echo "=== boot ==="
grep -E 'BOOT_TIME|SERVICE_READY' ~/AntiVavilon/runtime/phase13_boot_marker.env
