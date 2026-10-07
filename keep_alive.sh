#!/data/data/com.termux/files/usr/bin/bash

WEB_DIR="/data/data/com.termux/files/home/AntiVavilon/web"

while true; do
  if ! pgrep -f "a18_server_8080.py" > /dev/null; then
    echo "[$(date)] Запуск a18_server_8080 из $WEB_DIR..." >> ~/AntiVavilon/logs/server_watchdog.log
    cd "$WEB_DIR" && python3 ~/AntiVavilon/a18_server_8080.py > /dev/null 2>&1 &
  fi
  sleep 10
done
