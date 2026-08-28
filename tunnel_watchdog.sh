#!/bin/bash
cd ~/AntiVavilon
if ! pgrep -f "cloudflared" > /dev/null; then
    echo "[$(date)] Туннель cloudflared был остановлен. Перезапуск..." >> data/tunnel_watchdog.log
    nohup cloudflared tunnel --url http://127.0.0.1:8888 > data/cloudflared.log 2>&1 &
fi
