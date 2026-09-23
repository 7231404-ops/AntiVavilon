#!/data/data/com.termux/files/usr/bin/bash
exec 200>/data/data/com.termux/files/usr/tmp/sheriff.lock
flock -n 200 || exit 0
BASE_DIR="$HOME/AntiVavilon"
LOGFILE="$BASE_DIR/data/watchdog.log"
mkdir -p "$BASE_DIR/data" "$BASE_DIR/logs"
echo "[$(date -Iseconds)] 🛡️ Sheriff v4.0 PLATINUM LOW-RAM" >> "$LOGFILE"
while true; do
  curl -sf http://127.0.0.1:1517/evidence_7bfe469.json -o /dev/null || echo "[$(date)] UTOPIA DOWN" >> "$LOGFILE"
  pgrep -f "cloudflared.*a18-prod" >/dev/null || nohup cloudflared tunnel run a18-prod >> "$BASE_DIR/data/cloudflared.log" 2>&1 &
  pgrep -f "modules/gateway.py" >/dev/null || nohup python3 "$BASE_DIR/modules/gateway.py" >> "$BASE_DIR/data/dashboard.log" 2>&1 &
  pgrep -f "watchdog_v2.py" >/dev/null || nohup python3 "$BASE_DIR/modules/watchdog_v2.py" >> "$LOGFILE" 2>&1 &
  if [ -f "$BASE_DIR/data/cloudflared.log" ]; then
    SZ=$(stat -c%s "$BASE_DIR/data/cloudflared.log" 2>/dev/null || echo 0)
    [ "$SZ" -gt 10485760 ] && mv "$BASE_DIR/data/cloudflared.log" "$BASE_DIR/data/cloudflared.log.1" && : > "$BASE_DIR/data/cloudflared.log"
  fi
  sleep 60
done
