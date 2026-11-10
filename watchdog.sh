#!/data/data/com.termux/files/usr/bin/bash

DB="$HOME/AntiVavilon/ofd_queue.db"

while true; do
  DATE=$(date '+%H:%M:%S')

  # 1. Сетевой мониторинг для дашборда
  if ping -c 1 -W 1 8.8.8.8 > /dev/null 2>&1; then
    STATUS="ONLINE"
    COLOR="#4ade80"
  else
    STATUS="OFFLINE (FAILOVER ACTIVE)"
    COLOR="#f87171"
  fi
  echo "{\"time\": \"$DATE\", \"status\": \"$STATUS\", \"color\": \"$COLOR\"}" > ~/AntiVavilon/status.json

  # 2. Супервизор B2B-контура (Принцип 0+0=1: упал -> поднят мгновенно)
  if ! pgrep -f "sync_worker.sh" > /dev/null; then
    nohup /data/data/com.termux/files/usr/bin/bash ~/AntiVavilon/sync_worker.sh >> ~/AntiVavilon/sync_worker_err.log 2>&1 &
  fi

  if ! pgrep -f "ofd_buffer.py" > /dev/null; then
    nohup python3 ~/AntiVavilon/ofd_buffer.py >> ~/AntiVavilon/ofd_err.log 2>&1 &
  fi

  sleep 2
done
