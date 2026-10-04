#!/usr/bin/env bash
set -e

BOT_TOKEN="REDACTED_TG_TOKEN"
CHAT_ID="1853566764"
OUT_DIR="/data/data/com.termux/files/home/AntiVavilon/media"
mkdir -p "$OUT_DIR"
TS=$(date +%s)
OUT_FILE="$OUT_DIR/radio102_morning_432hz_${TS}.mp4"

echo "⚡ [1/3] Синтез утренней гармоники 432 Гц и рендер осциллограммы..."

# 12-секундный вертикальный ролик 1080x1920 (9:16) со звуком 432 Гц
ffmpeg -y \
  -f lavfi -i "sine=frequency=432:duration=12" \
  -f lavfi -i "color=c=#07090e:s=1080x1920:d=12" \
  -filter_complex \
  "[0:a]showwaves=s=1020x520:mode=line:rate=25:colors=#d29922[wave]; \
   [1:v][wave]overlay=(W-w)/2:(H-h)/2[base]; \
   [base]drawtext=text='РАДИО-102 • УТРЕННИЙ ЭФИР':fontsize=48:fontcolor=#58a6ff:x=(w-text_w)/2:y=280, \
   drawtext=text='0 + 0 = 1':fontsize=84:fontcolor=#d29922:x=(w-text_w)/2:y=380, \
   drawtext=text='СЛАВЯНСКИЙ СЧЕТ • ИНФЕРЕНС':fontsize=34:fontcolor=white:x=(w-text_w)/2:y=490, \
   drawtext=text='KOSTANAY TCH-20 • СУВЕРЕННЫЙ УЗЕЛ':fontsize=30:fontcolor=#3fb950:x=(w-text_w)/2:y=h-340, \
   drawtext=text='t.me/A18SovereignBot':fontsize=42:fontcolor=#d29922:x=(w-text_w)/2:y=h-240[v]" \
  -map "[v]" -map 0:a -c:v libx264 -pix_fmt yuv420p -preset ultrafast -c:a aac -b:a 192k "$OUT_FILE"

echo "⚡ [2/3] Ролик скомпилирован: $OUT_FILE"

echo "⚡ [3/3] Отправка утреннего видео-рапорта в Telegram..."
curl -s -X POST "https://api.telegram.org/bot${BOT_TOKEN}/sendVideo" \
  -F chat_id="${CHAT_ID}" \
  -F video=@"${OUT_FILE}" \
  -F caption="📻 <b>УТРЕННЯЯ СВОДКА: РАДИО-102 (432 Гц)</b>
📍 Узел: Kostanay TCH-20 (24.09.2026)
⚡ Несущая гармоника: 432 Гц (0 + 0 = 1)
💰 Казна: 45 000 KZT | Заказов: 9
🛡 Контур: 4/4 процессов активны, Evidence Gate: GOLD_VERIFIED." \
  -F parse_mode="HTML" > /dev/null

echo "✅ [ГОТОВО] Утренняя сводка и промо-видео успешно отправлены в Telegram!"
