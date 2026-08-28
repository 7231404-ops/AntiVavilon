#!/data/data/com.termux/files/usr/bin/bash
set -eu
ROOT="/data/data/com.termux/files/home/AntiVavilon"
cd "$ROOT"
set -a
. "$ROOT/.env.dispatcher"
set +a
exec /data/data/com.termux/files/usr/bin/python3 "$ROOT/a18_lead_notifier.py" >> "$ROOT/logs/a18_lead_notifier.log" 2>&1
