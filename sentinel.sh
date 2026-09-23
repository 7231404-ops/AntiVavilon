#!/data/data/com.termux/files/usr/bin/bash
TARGET_URL="https://growthsystemquest.com/api/products"
STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$TARGET_URL")

if [ "$STATUS" -eq 200 ]; then
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] [OK] Витрина в строю (200 OK)"
else
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] [CRITICAL] Сбой узла! Код: $STATUS"
    # Отправка SOS-сигнала в ваш канал при падении
fi
