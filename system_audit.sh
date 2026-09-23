#!/bin/bash
echo "=== [1/4] ПРОВЕРКА ОКРУЖЕНИЯ И ЗАВИСИМОСТЕЙ ==="
command -v ffmpeg >/dev/null 2>&1 && echo "[OK] FFmpeg: $(ffmpeg -version | head -n 1 | awk '{print $3}')" || echo "[ERR] FFmpeg не найден"
command -v edge-tts >/dev/null 2>&1 && echo "[OK] edge-tts: $(edge-tts --version 2>&1)" || echo "[ERR] edge-tts не найден"
command -v termux-clipboard-set >/dev/null 2>&1 && echo "[OK] Termux-API доступен" || echo "[WARN] Termux-API утилиты отсутствуют"

echo ""
echo "=== [2/4] АНАЛИЗ ИСХОДНОГО ВИДЕО ==="
V_FILE="/sdcard/DCIM/station_director_cut.mp4"
if [ -f "$V_FILE" ]; then
  ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,sample_rate,channels -show_entries format=duration,bit_rate -of default=noprint_wrappers=1 "$V_FILE"
else
  echo "[ERR] Исходник не найден: $V_FILE"
fi

echo ""
echo "=== [3/4] АНАЛИЗ САУНДТРЕКА A18 ==="
M_FILE="/sdcard/Download/A18_NIGHT_DIALOGUE_TEASER_30s.mp3"
if [ -f "$M_FILE" ]; then
  ffprobe -v error -show_entries stream=codec_name,sample_rate,channels -show_entries format=duration,bit_rate -of default=noprint_wrappers=1 "$M_FILE"
else
  echo "[ERR] Аудиофайл не найден: $M_FILE"
fi

echo ""
echo "=== [4/4] АУДИТ МАСТЕРА station_remix_03.mp4 ==="
OUT_FILE="/sdcard/DCIM/station_remix_03.mp4"
if [ -f "$OUT_FILE" ]; then
  echo "--- Спецификация контейнера ---"
  ffprobe -v error -show_entries stream=codec_name,r_frame_rate,sample_rate,channels -show_entries format=duration,size,bit_rate -of default=noprint_wrappers=1 "$OUT_FILE"
  echo "--- R128 Замеры громкости ---"
  ffmpeg -i "$OUT_FILE" -af ebur128=framelog=quiet -f null - 2>&1 | grep -A 8 "Summary:"
else
  echo "[WARN] Мастер-файл еще не создан по пути: $OUT_FILE"
fi
