#!/data/data/com.termux/files/usr/bin/bash

# Проверка наличия ffmpeg
if ! command -v ffmpeg &> /dev/null; then
    echo "📦 Установка ffmpeg..."
    pkg install -y ffmpeg
fi

OUTPUT_FILE="$HOME/AntiVavilon/radio102_promo_432hz.mp4"
AUDIO_TMP="$HOME/AntiVavilon/tone_432hz.wav"

echo "🎵 1. Генерация гармонического тона 432 Гц..."
ffmpeg -y -f lavfi -i "sine=frequency=432:duration=15" -af "afade=t=in:ss=0:d=1,afade=t=out:st=14:d=1" "$AUDIO_TMP" > /dev/null 2>&1

echo "🎬 2. Рендеринг вертикального видео 9:16 (15 сек)..."
ffmpeg -y -f lavfi -i "color=c=0x090a0f:s=1080x1920:d=15" \
  -i "$AUDIO_TMP" \
  -filter_complex "
    [0:v]drawtext=text='РАДИО-102':fontcolor=0x00ff88:fontsize=72:x=(w-text_w)/2:y=350,
         drawtext=text='ЧАСТОТА 432 ГЦ':fontcolor=0xffffff:fontsize=48:x=(w-text_w)/2:y=450,
         drawtext=text='ВЫХОД ИЗ ШУМА МАТРИЦЫ':fontcolor=0x9ca3af:fontsize=36:x=(w-text_w)/2:y=530,
         drawtext=text='ANTIVAVILON A18 HUB':fontcolor=0x6366f1:fontsize=52:x=(w-text_w)/2:y=1250,
         drawtext=text='AI Gateway API | OpenAI Format':fontcolor=0xffffff:fontsize=38:x=(w-text_w)/2:y=1330,
         drawtext=text='Key: promo_f1f69d ($100)':fontcolor=0x00ff88:fontsize=42:x=(w-text_w)/2:y=1400,
         drawtext=text='Бот управления: @a18_sheriff_bot':fontcolor=0xffd700:fontsize=40:x=(w-text_w)/2:y=1550[v]
  " \
  -map "[v]" -map 1:a \
  -c:v libx264 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest "$OUTPUT_FILE" > /dev/null 2>&1

rm -f "$AUDIO_TMP"

echo "=========================================="
echo "✅ Видеоролик готов: $OUTPUT_FILE"
echo "=========================================="
