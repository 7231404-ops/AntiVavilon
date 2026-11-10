#!/data/data/com.termux/files/usr/bin/bash
# Автономная генерация математического Shorts в сутки
export PATH="/data/data/com.termux/files/usr/bin:$PATH"

TODAY=$(date "+%Y%m%d")
OUT_DIR="/data/data/com.termux/files/home/AntiVavilon/media/shorts/ready_to_publish"
mkdir -p "$OUT_DIR"

TARGET_FILE="$OUT_DIR/scope_math_${TODAY}.mp4"

# Запуск основного рендера
python3 /data/data/com.termux/files/home/AntiVavilon/scripts/generate_scope_shorts.py

# Копирование в каталог готовых публикаций
SOURCE_FILE="/data/data/com.termux/files/home/AntiVavilon/media/shorts/math_oscilloscope_shorts.mp4"
if [ -f "$SOURCE_FILE" ]; then
    cp "$SOURCE_FILE" "$TARGET_FILE"
    echo "[OK] Ролик сохранен для публикации: $TARGET_FILE ($(du -h "$TARGET_FILE" | cut -f1))"
else
    echo "[!] Ошибка: файл не сгенерирован"
fi
