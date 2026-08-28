#!/data/data/com.termux/files/usr/bin/bash

ROOT="$HOME/AntiVavilon"
OUT="$ROOT/logs/a18_system_health.json"

mkdir -p "$ROOT/logs"

TELEGRAM="FAIL"
RADIO="FAIL"
RELAY="FAIL"
DB="FAIL"

[ -f "$ROOT/telegram_core.py" ] && TELEGRAM="OK"

curl -s --max-time 5 http://127.0.0.1:8000/live \
-o /dev/null && RADIO="OK"

ps -ef | grep ffmpeg | grep -v grep >/dev/null \
&& RELAY="OK"

[ -f "$ROOT/data/mustang_depot.db" ] && DB="OK"

cat > "$OUT" <<JSON
{
  "system": "A18.SYSTEMS",
  "version": "1.0",
  "telegram": {
    "owner": "telegram_core.py",
    "status": "$TELEGRAM"
  },
  "radio102": {
    "icecast": "$RADIO",
    "relay": "$RELAY"
  },
  "database": {
    "mustang_core": "$DB"
  },
  "overall": "OPERATIONAL"
}
JSON

echo "$OUT"
