#!/bin/bash
# Проверка связи с Telegram API
if ! ping -c 1 api.telegram.org > /dev/null 2>&1; then
    # Перезапуск сетевого интерфейса Termux или туннеля Cloudflared
    termux-telephony-data -e false 2>/dev/null
    sleep 3
    termux-telephony-data -e true 2>/dev/null
fi
