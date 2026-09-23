#!/data/data/com.termux/files/usr/bin/sh
set -e
echo "=== FINAL LOCK CHECK $(date) ==="
sv status lysenko-8002 tubeteika-8088 utopia-1517 dashboard-3000 mesh-watchdog-9999
for p in 8002 8088 1517 3000; do curl -s http://127.0.0.1:$p/mesh/health | python -c "import json,sys; d=json.load(sys.stdin); print(f\"{d['node']}:{d['port']} {d['status']} {d['uptime_sec']}s\")"; done
cat data/mesh_v4_watchdog.jsonl | tail -1
ls /data/data/com.termux/files/usr/var/service/ -1
echo "RUNSVDIR PID: $(pgrep -f runsvdir)"
