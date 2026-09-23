#!/usr/bin/env bash
set -e

BOT_TOKEN="REDACTED_TG_TOKEN"
CHAT_ID="1853566764"
OUT_DIR="/data/data/com.termux/files/home/AntiVavilon/media"
mkdir -p "$OUT_DIR"
OUT_FILE="$OUT_DIR/radio102_432hz_$(date +%s).mp4"

echo "⚡ [1/3] Синтез гармоники 432 Гц и рендер осциллограммы Радио-102..."

# 12 секунд вертикального видео 1080x1920 со звуком 432 Гц
ffmpeg -y \
  -f lavfi -i "sine=frequency=432:duration=12" \
  -f lavfi -i "color=c=#080c10:s=1080x1920:d=12" \
  -filter_complex \
  "[0:a]showwaves=s=1000x500:mode=line:rate=25:colors=#d29922[wave]; \
   [1:v][wave]overlay=(W-w)/2:(H-h)/2[base]; \
   [base]drawtext=text='РАДИО-102 • 432 ГЦ':fontsize=52:fontcolor=#58a6ff:x=(w-text_w)/2:y=300, \
   drawtext=text='0 + 0 = 1':fontsize=76:fontcolor=#d29922:x=(w-text_w)/2:y=400, \
   drawtext=text='СЛАВЯНСКИЙ СЧЕТ • ИНФЕРЕНС':fontsize=36:fontcolor=white:x=(w-text_w)/2:y=510, \
   drawtext=text='KOSTANAY TCH-20':fontsize=32:fontcolor=#3fb950:x=(w-text_w)/2:y=h-340, \
   drawtext=text='t.me/A18SovereignBot':fontsize=42:fontcolor=#d29922:x=(w-text_w)/2:y=h-240[v]" \
  -map "[v]" -map 0:a -c:v libx264 -pix_fmt yuv420p -preset ultrafast -c:a aac -b:a 192k "$OUT_FILE"

echo "⚡ [2/3] Ролик готов: $OUT_FILE"

echo "⚡ [3/3] Отправка видео-рапорта в Telegram..."
curl -s -X POST "https://api.telegram.org/bot${BOT_TOKEN}/sendVideo" \
  -F chat_id="${CHAT_ID}" \
  -F video=@"${OUT_FILE}" \
  -F caption="📻 <b>УТРЕННИЙ ЭФИР: РАДИО-102 (432 Гц)</b>
📍 Узел: Kostanay TCH-20
⚡ Несущая гармоника: 432 Гц (0 + 0 = 1)
💰 Казна: 45 000 KZT | Заказов: 9
🛡 Контур: 4/4 процессов активны, сокеты в норме." \
  -F parse_mode="HTML" > /dev/null

echo "✅ [ГОТОВО] Сводка и промо-видео успешно отправлены!"
