#!/data/data/com.termux/files/usr/bin/bash
while true; do
    echo "[$(date)] Запуск Citadel A18..." >> ~/AntiVavilon/data/node.log
    python ~/AntiVavilon/scripts/run_feed_router.py >> ~/AntiVavilon/data/node.log 2>&1
    echo "[$(date)] Процесс упал. Перезапуск через 3 сек..." >> ~/AntiVavilon/data/node.log
    sleep 3
done
