#!/data/data/com.termux/files/usr/bin/bash
BASE_DIR="$HOME/AntiVavilon"
[ -f "$BASE_DIR/.env" ] && source "$BASE_DIR/.env"

python3 "$BASE_DIR/scripts/treasury_report.py" >> "$BASE_DIR/treasury_cron.log" 2>&1
