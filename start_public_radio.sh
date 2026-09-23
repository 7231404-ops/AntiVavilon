#!/usr/bin/env bash
LOG_FILE="/data/data/com.termux/files/home/AntiVavilon/logs/tunnel.log"
mkdir -p "$(dirname "$LOG_FILE")"

echo "📡 Запуск глобального туннеля для Радио ТЮБИТЕЙКА (порт 8088)..."
pkill -9 -f "cloudflared tunnel" 2>/dev/null
sleep 1

# Запуск cloudflared в фоне с перенаправлением на локальный порт 8088
nohup cloudflared tunnel --url http://127.0.0.1:8088 > "$LOG_FILE" 2>&1 &

echo "⏳ Ожидание генерации защищенной HTTPS-ссылки..."
sleep 4

# Извлечение ссылки из лога
PUBLIC_URL=$(grep -o 'https://[-a-zA-Z0-9@:%._\+~#=]\+\.trycloudflare\.com' "$LOG_FILE" | head -n 1)

if [ -n "$PUBLIC_URL" ]; then
    echo "=================================================="
    echo "🎉 Радио «ТЮБИТЕЙКА» В МИРОВОМ ЭФИРЕ!"
    echo "👉 Публичная ссылка: $PUBLIC_URL"
    echo "👉 Прямой аудиопоток: $PUBLIC_URL/stream"
    echo "=================================================="
else
    echo "⚠️ Туннель поднимается, проверьте ссылку через пару секунд:"
    echo "cat $LOG_FILE | grep trycloudflare.com"
fi
