#!/usr/bin/env bash
set -e
cd ~/AntiVavilon

PID_FILE="$HOME/AntiVavilon/data/telegram_poller.pid"

# 1. Мягкая остановка (SIGTERM)
pkill -TERM -f "remote_bot.py" 2>/dev/null || true

for i in 1 2 3 4 5; do
    if ! pgrep -f "remote_bot.py" >/dev/null; then
        break
    fi
    sleep 0.5
done

# Принудительная зачистка только если процесс завис
if pgrep -f "remote_bot.py" >/dev/null; then
    pkill -9 -f "remote_bot.py" 2>/dev/null || true
fi

# Удаляем старый PID-файл перед запуском
rm -f "$PID_FILE"

# 2. Чистый фоновый запуск
nohup python3 -u "$HOME/AntiVavilon/remote_bot.py" >> "$HOME/AntiVavilon/logs/remote_bot.log" 2>&1 &

# 3. Ожидание саморегистрации PID самим ботом (до 5 секунд)
for i in $(seq 1 10); do
    if [ -s "$PID_FILE" ]; then
        BOT_PID=$(cat "$PID_FILE")
        echo "✅ Remote Bot успешно поднят. PID: $BOT_PID (саморегистрация подтверждена)"
        exit 0
    fi
    sleep 0.5
done

echo "⚠️ Внимание: PID-файл не сформирован вовремя. Проверьте logs/remote_bot.log"
exit 1
