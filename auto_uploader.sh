#!/data/data/com.termux/files/usr/bin/bash

# Пути
QUEUE_DIR="$HOME/queue"
DONE_DIR="$HOME/queue/uploaded"
LOG_FILE="$HOME/AntiVavilon/uploader.log"

mkdir -p "$QUEUE_DIR" "$DONE_DIR"

# Проверка файлов в очереди
for video in "$QUEUE_DIR"/*.mp4; do
    [ -e "$video" ] || continue

    filename=$(basename "$video" .mp4)
    txt_file="$QUEUE_DIR/$filename.txt"

    # Чтение заголовка и описания
    if [ -f "$txt_file" ]; then
        TITLE=$(head -n 1 "$txt_file")
        DESC=$(tail -n +2 "$txt_file")
    else
        TITLE="$filename [A18 MESH]"
        DESC="Автоматическая публикация узла. #AntiVavilon #A18Mesh"
    fi

    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Загрузка: $filename" >> "$LOG_FILE"

    # Запуск Python-скрипта выгрузки
    python3 ~/AntiVavilon/upload_yt.py "$video" "$TITLE" "$DESC" >> "$LOG_FILE" 2>&1

    if [ $? -eq 0 ]; then
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Успешно. Перемещение в архив." >> "$LOG_FILE"
        mv "$video" "$DONE_DIR/"
        [ -f "$txt_file" ] && mv "$txt_file" "$DONE_DIR/"
    else
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Ошибка загрузки $filename" >> "$LOG_FILE"
    fi
    break # Загружаем по одному видео за раз
done
