#!/data/data/com.termux/files/usr/bin/bash

# 1. Удержание WakeLock
termux-wake-lock
bash ~/AntiVavilon/start_mesh_core.sh

LOG_FILE="$HOME/AntiVavilon/daemon.log"
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

# 2. Проверка витрины (порт 8888)
if ! curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8888/ | grep -q "200"; then
    echo "[$TIMESTAMP] ⚠️ Рестарт витрины (8888)..." >> "$LOG_FILE"
    pkill -9 -f "http.server 8888" 2>/dev/null
    cd ~/AntiVavilon && nohup python3 -m http.server 8888 > /dev/null 2>&1 &
fi

# 3. Проверка AI Gateway (порт 9005)
if ! curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:9005/v1/chat/completions -X POST 2>/dev/null | grep -E -q "200|400|401"; then
    echo "[$TIMESTAMP] ⚠️ Рестарт AI Gateway (9005)..." >> "$LOG_FILE"
    pkill -9 -f "ai_gateway.py" 2>/dev/null
    cd ~/AntiVavilon && nohup python3 ai_gateway.py > ~/AntiVavilon/gateway_run.log 2>&1 &
fi

# 4. Проверка устойчивости туннелей
SSH_COUNT=$(pgrep -f "nokey@localhost.run" | wc -l)
if [ "$SSH_COUNT" -lt 2 ]; then
    echo "[$TIMESTAMP] ⚠️ Обрыв туннелей. Перезапуск..." >> "$LOG_FILE"
    pkill -9 -f "ssh" 2>/dev/null
    nohup ssh -o StrictHostKeyChecking=no -o ServerAliveInterval=10 -o ServerAliveCountMax=3 -i ~/.ssh/id_rsa -R 80:127.0.0.1:8888 nokey@localhost.run > ~/AntiVavilon/store_tunnel.log 2>&1 &
    nohup ssh -o StrictHostKeyChecking=no -o ServerAliveInterval=10 -o ServerAliveCountMax=3 -i ~/.ssh/id_rsa -R 80:127.0.0.1:9005 nokey@localhost.run > ~/AntiVavilon/tunnel.log 2>&1 &
fi

# 5. Ротационный бэкап billing.db (раз в сутки)
BACKUP_DIR="$HOME/AntiVavilon/backups"
mkdir -p "$BACKUP_DIR"
TODAY=$(date '+%Y%m%d')
if [ -f "$HOME/billing.db" ] && [ ! -f "$BACKUP_DIR/billing_$TODAY.db" ]; then
    cp "$HOME/billing.db" "$BACKUP_DIR/billing_$TODAY.db"
    echo "[$TIMESTAMP] 💾 Создан бэкап: billing_$TODAY.db" >> "$LOG_FILE"
fi
