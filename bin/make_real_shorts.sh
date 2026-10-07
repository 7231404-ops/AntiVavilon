#!/usr/bin/env bash
set -e

BASE_DIR="$HOME/AntiVavilon"
OUT_DIR="$BASE_DIR/media/promo"
mkdir -p "$OUT_DIR"

SRC_VIDEO=$(ls -t $HOME/storage/dcim/Camera/VID_*.mp4 2>/dev/null | head -n 1)
SRC_AUDIO="$BASE_DIR/audio/Turn On The Light_432hz.mp3"
OUT_VIDEO="$OUT_DIR/Shorts_TCH20_432Hz.mp4"

if [ -z "$SRC_VIDEO" ]; then
    echo "[-] Живое видео не найдено, берем Cinematic_Viral_Short.mp4"
    SRC_VIDEO="$HOME/storage/dcim/Camera/Cinematic_Viral_Short.mp4"
fi

echo "[+] Исходник видео: $SRC_VIDEO"
echo "[+] Исходник аудио: $SRC_AUDIO"
echo "[+] Монтируем 15-секундный вертикальный Shorts (1080x1920)..."

# Берем первые 15 сек видео, центруем под 9:16 (1080x1920), накладываем формулу и сводим с треком 432 Гц
ffmpeg -y -ss 00:00:01 -t 15 -i "$SRC_VIDEO" -i "$SRC_AUDIO" \
  -filter_complex "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1, \
   drawbox=y=ih-420:color=black@0.5:width=iw:height=280:t=fill, \
   drawtext=text='0 + 0 = 1':fontcolor=0x00FF66:fontsize=84:x=(w-text_w)/2:y=h-380, \
   drawtext=text='ТЧ-20 • СУВЕРЕННЫЙ УЗЕЛ':fontcolor=white:fontsize=38:x=(w-text_w)/2:y=h-280, \
   drawtext=text='РАДИО-102 | 432 Hz':fontcolor=0x00FF66:fontsize=34:x=(w-text_w)/2:y=h-210[v]" \
  -map "[v]" -map 1:a -c:v libx264 -preset ultrafast -pix_fmt yuv420p \
  -c:a aac -b:a 192k -shortest "$OUT_VIDEO"

echo "[✓] Ролик готов: $OUT_VIDEO"
ls -lh "$OUT_VIDEO"

# Выгрузка в Telegram
if [ -n "$TELEGRAM_BOT_TOKEN" ] && [ -n "$TELEGRAM_CHAT_ID" ]; then
    echo "[+] Отправка видео в Telegram..."
    curl -s -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendVideo" \
      -F "chat_id=${TELEGRAM_CHAT_ID}" \
      -F "video=@${OUT_VIDEO}" \
      -F "caption=⚡️ ТЧ-20 Костанай • 0+0=1
Эфир Радио-102 (432 Гц)
Суверенный автономный контур"
    echo "[✓] Отправлено!"
else
    echo "[i] Переменные Telegram не экспортированы. Файл готов к отправке вручную из галереи!"
    # Копируем прямо в общую галерею, чтобы можно было отправить из любого приложения в 1 клик
    cp "$OUT_VIDEO" "$HOME/storage/dcim/Camera/Shorts_TCH20_432Hz.mp4"
    echo "[✓] Копия сохранена прямо в Галерею: DCIM/Camera/Shorts_TCH20_432Hz.mp4"
fi
