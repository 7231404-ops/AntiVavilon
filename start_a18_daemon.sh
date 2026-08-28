#!/bin/bash
cd ~/AntiVavilon
echo "=== [$(date)] Запуск A18 Live Daemon ===" >> a18_daemon.log
nohup python3 run_a18_live.py >> a18_daemon.log 2>&1 &
echo "[A18 Systems] Демон успешно запущен в фоновом режиме! PID: $!"
echo "[A18 Systems] Просмотр логов: tail -f a18_daemon.log"
