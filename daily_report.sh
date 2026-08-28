#!/bin/bash
cd ~/AntiVavilon
source ~/.bashrc  # загружаем переменные окружения (TELEGRAM_TOKEN)
# Получаем статистику
likes=$(curl -s http://localhost:5001/likes?episode_id=default | grep -o '"likes":[0-9]*' | cut -d':' -f2)
listens=$(curl -s http://localhost:5001/history?episode_id=default | wc -l)
if [ -z "$likes" ]; then likes=0; fi
if [ -z "$listens" ]; then listens=0; fi
# Отправляем в Telegram (используем токен бота)
curl -s -X POST "https://api.telegram.org/bot${TELEGRAM_TOKEN}/sendMessage" \
    -d "chat_id=${NOTIFICATION_CHAT_ID}" \
    -d "text=📊 *Ежедневный отчёт A18*\n\n❤️ Лайков: ${likes}\n🎧 Прослушиваний: ${listens}\n\n🔗 Статистика: https://a18-radio.surge.sh/stats" \
    -d "parse_mode=Markdown"
