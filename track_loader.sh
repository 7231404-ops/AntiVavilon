#!/bin/bash

PLAYLIST_DIR="$HOME/AntiVavilon/media/playlist"
mkdir -p "$PLAYLIST_DIR"

# Удаляем мусорные файлы размером 0 байт
find "$PLAYLIST_DIR" -type f -size 0 -delete 2>/dev/null

if [ -z "$1" ]; then
    echo "Использование:"
    echo "  1) Скачать по ссылке:"
    echo "     ~/AntiVavilon/track_loader.sh \"https://адрес/аудио.mp3\" \"Имя_Трека\""
    echo "  2) Пакетная загрузка из файла со ссылками:"
    echo "     ~/AntiVavilon/track_loader.sh --batch links.txt"
    exit 1
fi

if [ "$1" = "--batch" ]; then
    FILE="$2"
    if [ ! -f "$FILE" ]; then
        echo "❌ Файл $FILE не найден!"
        exit 1
    fi
    echo "📥 Пакетная загрузка из $FILE..."
    while IFS= read -r line || [ -n "$line" ]; do
        url=$(echo "$line" | xargs)
        [ -z "$url" ] && continue
        echo "⬇️ Загрузка: $url"
        yt-dlp -x --audio-format mp3 -o "$PLAYLIST_DIR/%(title)s.%(ext)s" "$url" 2>/dev/null || curl -sL "$url" -o "$PLAYLIST_DIR/track_$(date +%s).mp3"
    done < "$FILE"
    echo "✅ Пакетная загрузка завершена!"
    exit 0
fi

URL="$1"
TITLE="${2:-track_$(date +%s)}"

echo "🎵 Загрузка трека: $TITLE..."

# Проверяем через yt-dlp
if yt-dlp -x --audio-format mp3 -o "$PLAYLIST_DIR/$TITLE.%(ext)s" "$URL" 2>/dev/null; then
    echo "✅ Успешно загружено через yt-dlp!"
else
    # Пробуем curl
    curl -sL "$URL" -o "$PLAYLIST_DIR/$TITLE.mp3"
    if [ -s "$PLAYLIST_DIR/$TITLE.mp3" ]; then
        echo "✅ Успешно загружено через прямой URL!"
    else
        echo "❌ Ошибка загрузки по ссылке: $URL"
        rm -f "$PLAYLIST_DIR/$TITLE.mp3"
    fi
fi

# Подсчет валидных MP3 файлов
COUNT=$(find "$PLAYLIST_DIR" -type f -name "*.mp3" -size +1k 2>/dev/null | wc -l)
echo "📊 Всего активных треков в ротации: $COUNT"
