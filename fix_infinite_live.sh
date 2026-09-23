#!/bin/bash

# 1. Обновляем плеер в a18_server_8888.py на нативный бесконечный Live-поток
sed -i 's/<audio controls/<audio controls autoplay/g' ~/AntiVavilon/a18_server_8888.py 2>/dev/null

# 2. Перезапускаем сервер и стример
pkill -9 -f "a18_server_8888.py"
pkill -9 -f "radio_streamer.py"

python3 ~/AntiVavilon/radio_streamer.py > /dev/null 2>&1 &
python3 ~/AntiVavilon/a18_server_8888.py > /dev/null 2>&1 &

echo "✅ Режим непрерывного Live-вещания активирован!"
