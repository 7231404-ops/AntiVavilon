#!/bin/bash
cd ~/AntiVavilon
# Получаем данные из API
likes=$(curl -s http://localhost:5001/likes?episode_id=default | grep -o '"likes":[0-9]*' | cut -d':' -f2)
listens=$(curl -s http://localhost:5001/history?episode_id=default | grep -o '"history":\[[^]]*\]' | wc -l)
if [ -z "$likes" ]; then likes=0; fi
if [ -z "$listens" ]; then listens=0; fi

# Генерируем простую HTML-страницу
cat > public/stats.html << HTML
<!DOCTYPE html>
<html>
<head><title>A18 Статистика</title></head>
<body style="font-family:sans-serif;background:#0b0f1a;color:#e0e0e0;padding:20px;text-align:center;">
    <h1>📊 A18.radio — Статистика</h1>
    <p style="font-size:2em;">❤️ Лайков: ${likes}</p>
    <p style="font-size:2em;">🎧 Прослушиваний: ${listens}</p>
    <hr>
    <p><a href="https://a18-radio.surge.sh" style="color:#fbc02d;">Вернуться к плееру</a></p>
    <p style="font-size:0.8em;color:#666;">Обновлено: $(date)</p>
</body>
</html>
HTML

# Деплоим на Surge
surge ./public a18-radio.surge.sh
echo "✅ Статистика опубликована: https://a18-radio.surge.sh/stats"
