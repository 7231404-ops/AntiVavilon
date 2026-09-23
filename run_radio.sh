#!/usr/bin/env bash

echo "--- [1/3] Очистка старых процессов ---"
pkill -9 -f tubeteika_web_radio.py 2>/dev/null
pkill -9 -f cloudflared 2>/dev/null
pkill -9 -f "ssh.*serveo" 2>/dev/null
sleep 1

echo "--- [2/3] Запуск веб-радиоузла на порту 8088 ---"
mkdir -p ~/AntiVavilon/logs
python3 -u ~/AntiVavilon/tubeteika_web_radio.py > ~/AntiVavilon/logs/web_radio.log 2>&1 &
sleep 2

# Проверка локального ответа
CHECK=$(curl -s http://127.0.0.1:8088/api/next_track | grep -o '"id"')
if [ -z "$CHECK" ]; then
    echo "ОШИБКА: Локальный сервер не ответил. Смотрим лог:"
    cat ~/AntiVavilon/logs/web_radio.log | tail -n 10
    exit 1
fi

echo "--- [3/3] Поднятие глобального HTTPS туннеля Cloudflare ---"
nohup cloudflared tunnel --url http://127.0.0.1:8088 > ~/AntiVavilon/logs/tunnel.log 2>&1 &
sleep 6

URL=$(grep -o 'https://[-a-zA-Z0-9@:%._\+~#=]\+\.trycloudflare\.com' ~/AntiVavilon/logs/tunnel.log | tail -n 1)

echo "================================================="
echo "РАДИО ТЮБИТЕЙКА 24/7 УСПЕШНО ЗАПУЩЕНО!"
echo "Локальный вход (на этом телефоне): http://localhost:8088"
if [ ! -z "$URL" ]; then
    echo "Мировой эфир (HTTPS): $URL"
else
    echo "Ожидание ссылки... Выполните: tail -n 5 ~/AntiVavilon/logs/tunnel.log"
fi
echo "================================================="
