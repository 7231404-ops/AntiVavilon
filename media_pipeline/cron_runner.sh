#!/data/data/com.termux/files/usr/bin/bash

export PATH="/data/data/com.termux/files/usr/bin:/data/data/com.termux/files/usr/bin/applets:$PATH"
export HOME="/data/data/com.termux/files/home"
export LANG="en_US.UTF-8"

BASE_DIR="$HOME/AntiVavilon"
LOG_FILE="$BASE_DIR/cron_pipeline.log"

echo "========================================" >> "$LOG_FILE"
echo "[*] CRON TRIGGER: $(date '+%Y-%m-%d %H:%M:%S')" >> "$LOG_FILE"

termux-wake-lock

cd "$BASE_DIR" || exit 1
python3 "$BASE_DIR/media_pipeline/slavic_matrix_engine.py" >> "$LOG_FILE" 2>&1

# Автоочистка локального кэша старше 3 суток
find "$BASE_DIR/output" -type f \( -name "*.mp4" -o -name "*.wav" -o -name "*.mp3" \) -mtime +3 -delete >> "$LOG_FILE" 2>&1

# Ротация лога при превышении 5 МБ
if [ -f "$LOG_FILE" ] && [ $(stat -c%s "$LOG_FILE" 2>/dev/null || echo 0) -gt 5242880 ]; then
    tail -n 1000 "$LOG_FILE" > "$LOG_FILE.tmp" && mv "$LOG_FILE.tmp" "$LOG_FILE"
fi

echo "[+] RUN FINISHED: $(date '+%Y-%m-%d %H:%M:%S')" >> "$LOG_FILE"
