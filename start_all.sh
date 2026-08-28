#!/data/data/com.termux/files/usr/bin/bash

# Захват фонового режима Android
termux-wake-lock

# 1. Запуск радио-движка
pkill -9 -f a18_radio_engine.py
nohup python3 ~/AntiVavilon/a18_radio_engine.py > ~/AntiVavilon/radio_engine.log 2>&1 &

# 2. Запуск Telegram-бота интерактива
pkill -9 -f tg_radio_bot.py
nohup python3 ~/AntiVavilon/tg_radio_bot.py > ~/AntiVavilon/tg_bot.log 2>&1 &

# 3. Подключение Cloudflare Tunnel
pkill -9 -f cloudflared
nohup cloudflared tunnel --url http://localhost:8000 > ~/AntiVavilon/tunnel.log 2>&1 &

echo "[✓] Все сервисы радиостанции AntiVavilon успешно запущены!"
