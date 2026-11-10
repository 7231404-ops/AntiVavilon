#!/data/data/com.termux/files/usr/bin/bash
set -e

source "$HOME/AntiVavilon/.env" 2>/dev/null || true

AUDIO="/sdcard/Download/A18_NIGHT_DIALOGUE_TEASER_30s_432hz.mp3"
OUT="$HOME/AntiVavilon/radio102_night_promo.mp4"

if [ ! -f "$AUDIO" ]; then
    echo "[!] Аудиофайл не найден: $AUDIO"
    exit 1
fi

echo "[*] Рендеринг видео 9:16 (1080x1920) на базе $AUDIO..."

# Генерация вертикального видео 1080x1920 с визуализатором showwaves
ffmpeg -y -i "$AUDIO" \
  -filter_complex "[0:a]showwaves=s=1080x1920:mode=line:colors=0x00E5FF|0x1DE9B6:scale=cbrt[v]" \
  -map "[v]" -map 0:a \
  -c:v libx264 -pix_fmt yuv420p -b:v 2M -preset ultrafast \
  -c:a aac -b:a 192k -t 15 \
  "$OUT"

echo "[OK] Видео успешно собрано: $OUT"

CAPTION=$(cat << 'EOT'
📻 Радио-102 • Ночной Диалог (432 Гц)
Прямая трансляция для ясного сознания. 
Чистый акустический строй, подавление паразитных гармоник и суверенная волна.

#радио102 #костанай #ночнойэфир #432hz #ambient #глубокийзвук
EOT
)

if [ -f "$OUT" ] && [ -n "$BOT_TOKEN" ] && [ -n "$CHAT_ID" ]; then
    echo "[*] Отправка видео в Telegram-пульт..."
    curl -s -F chat_id="$CHAT_ID" \
         -F video=@"$OUT" \
         -F caption="$CAPTION" \
         https://api.telegram.org/bot$BOT_TOKEN/sendVideo > /dev/null
    echo "[OK] Вечерний медиапакет успешно доставлен в пульт."
else
    echo "[!] Ошибка: проверьте наличие BOT_TOKEN / CHAT_ID в ~/.env"
fi
