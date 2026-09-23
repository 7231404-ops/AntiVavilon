#!/data/data/com.termux/files/usr/bin/sh
set -e

OUTPUT="Temir_Toleugazyuly_Greeting.mp4"

# 1. Формируем текст поздравления
TITLE="ҚҰРМЕТТІ ТЕМІР ТӨЛЕУҒАЗЫҰЛЫ!"
SUBTITLE="ТУҒАН КҮНІҢІЗ ҚҰТТЫ БОЛСЫН!"
LINE1="Сізге ұзақ өмір, мықты денсаулық,"
LINE2="жанұяңызға бақыт, амандық, бақ-дәулет тілеймін!"
LINE3="Жұмысыңыз алға басып,"
LINE4="әрқашан биіктен көріне беріңіз!"

echo "[+] Рендеринг видеопоздравления (1080x1920, 432 Hz)..."

# 2. Рендерим вертикальное видео с динамической подсветкой и текстом
ffmpeg -y \
  -f lavfi -i "color=c=0x0a192f:s=1080x1920:d=15" \
  -f lavfi -i "sine=frequency=432:duration=15" \
  -vf "
    drawbox=x=40:y=40:w=1000:h=1840:color=0xd4af37@0.8:t=4,
    drawbox=x=60:y=60:w=960:h=1800:color=0xd4af37@0.3:t=2,
    drawtext=text='${TITLE}':fontcolor=0xffffff:fontsize=52:x=(w-text_w)/2:y=420,
    drawtext=text='${SUBTITLE}':fontcolor=0xd4af37:fontsize=46:x=(w-text_w)/2:y=520,
    drawtext=text='${LINE1}':fontcolor=0xe6edf3:fontsize=40:x=(w-text_w)/2:y=820,
    drawtext=text='${LINE2}':fontcolor=0xe6edf3:fontsize=40:x=(w-text_w)/2:y=900,
    drawtext=text='${LINE3}':fontcolor=0xf1e05a:fontsize=44:x=(w-text_w)/2:y=1180,
    drawtext=text='${LINE4}':fontcolor=0xf1e05a:fontsize=44:x=(w-text_w)/2:y=1260,
    drawtext=text='★ ★ ★':fontcolor=0xd4af37:fontsize=36:x=(w-text_w)/2:y=1500
  " \
  -c:v libx264 -preset ultrafast -pix_fmt yuv420p \
  -c:a aac -b:a 192k -shortest \
  "$OUTPUT"

echo "[✔] Видеопоздравление готово: ~/AntiVavilon/$OUTPUT"
ls -lh "$OUTPUT"
