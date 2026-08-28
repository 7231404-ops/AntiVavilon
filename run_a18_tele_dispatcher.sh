#!/data/data/com.termux/files/usr/bin/bash
set -eu
ROOT="/data/data/com.termux/files/home/AntiVavilon"
cd "$ROOT"
set -a
. "$ROOT/.env.dispatcher"
set +a
exec /data/data/com.termux/files/usr/bin/python3 "$ROOT/a18_tele_dispatcher.py" >> "$ROOT/logs/a18_tele_dispatcher.log" 2>&1
