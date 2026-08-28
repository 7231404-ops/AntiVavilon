#!/bin/bash
echo "=== 🔍 ПОЛНЫЙ АУДИТ РАДИОСТАНЦИИ ANTI-VAVILON ==="
echo ""

echo "1. ⚙️ АКТИВНЫЕ ПРОЦЕССЫ И НАГРУЗКА:"
ps aux | grep -E "python|mpv|crond" | grep -v grep
echo ""

echo "2. 🌐 ОТКРЫТЫЕ СЕТЕВЫЕ Порты (Web UI / Stream):"
netstat -tuln 2>/dev/null || ss -tuln
echo ""

echo "3. 📂 ЦЕЛОСТНОСТЬ МЕДИАТЕКИ И ТЕМП-ФАЙЛОВ:"
ls -lh ~/AntiVavilon/media/radio/*.mp3 2>/dev/null | awk '{print $5, $9}'
echo ""

echo "4. 📜 ПОСЛЕДНИЕ ОШИБКИ И ЛОГИ СИСТЕМЫ:"
tail -n 10 ~/AntiVavilon/radio_engine.log 2>/dev/null
echo ""

echo "5. 💾 СВОБОДНОЕ МЕСТО НА ДИСКЕ:"
df -h ~ | tail -n 1
echo ""
echo "=== 🏁 АУДИТ ЗАВЕРШЕН ==="
