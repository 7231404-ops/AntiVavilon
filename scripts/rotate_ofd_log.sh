#!/data/data/com.termux/files/usr/bin/bash
# Ротация ofd-sync.log: если > 10MB — сжать старый, оставить свежий
LOG="$HOME/AntiVavilon/ofd-sync.log"
MAX_SIZE=$((10 * 1024 * 1024))  # 10 MB

[ ! -f "$LOG" ] && exit 0

SIZE=$(stat -c%s "$LOG" 2>/dev/null || echo 0)

if [ "$SIZE" -gt "$MAX_SIZE" ]; then
    # Оставляем последние 5000 строк (актуальная история)
    tail -n 5000 "$LOG" > "${LOG}.tmp"
    # Старый целиком архивируем
    mv "$LOG" "${LOG}.$(date +%Y%m%d_%H%M%S).bak"
    gzip -f "${LOG}".*.bak 2>/dev/null
    mv "${LOG}.tmp" "$LOG"
    echo "[$(date)] ofd-sync.log rotated ($((SIZE/1024/1024)) MB -> $(stat -c%s "$LOG" 2>/dev/null) B)" >> ~/AntiVavilon/logs/rotate.log

    # Держим только 3 последних архива
    ls -1t ~/AntiVavilon/ofd-sync.log.*.bak.gz 2>/dev/null | tail -n +4 | xargs -r rm -f
fi
