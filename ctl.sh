#!/data/data/com.termux/files/usr/bin/bash

BASE_DIR="$HOME/AntiVavilon"
SCRIPTS_DIR="$BASE_DIR/scripts"
MEDIA_DIR="$BASE_DIR/media"
SD_OUT="/sdcard/Download"

# Подгрузка ключей Telegram
[ -f "$BASE_DIR/.env" ] && source "$BASE_DIR/.env"

case "$1" in
    run)
        echo "[*] Запуск пакетного производства контента..."
        python3 "$SCRIPTS_DIR/batch_producer.py"
        ;;
    send)
        FILE="$2"
        CAPTION="${3:-Радио-102 | Эфир}"
        if [ -z "$FILE" ] || [ ! -f "$FILE" ]; then
            echo "[!] Укажите существующий файл: ctl.sh send <путь_к_видео> [описание]"
            exit 1
        fi
        echo "[*] Отправка в Telegram: $(basename "$FILE")..."
        curl -s -F "chat_id=$TG_CHAT_ID" \
             -F "video=@$FILE" \
             -F "caption=$CAPTION" \
             "https://api.telegram.org/bot$TG_BOT_TOKEN/sendVideo" > /dev/null
        if [ $? -eq 0 ]; then
            echo "[✓] Доставлено в канал управления."
        else
            echo "[!] Ошибка при отправке."
        fi
        ;;
    clean)
        echo "[*] Очистка временных файлов рендеринга..."
        rm -f "$MEDIA_DIR"/*.mp4 "$MEDIA_DIR"/*.mp3 "$MEDIA_DIR"/*.jpg "$MEDIA_DIR"/*.txt "$MEDIA_DIR"/*.wav 2>/dev/null
        echo "[+] Временный кэш чист. Архитектура папок сохранена."
        ;;
    status)
        echo "=== [ТЕЛЕМЕТРИЯ АНТИВАВИЛОН / РАДИО-102] ==="
        echo "Дата и время: $(date)"
        df -h /data | awk 'NR==2 {print "Дисковое пространство: "$4" свободно из "$2}'
        echo "Файлы в Загрузках:"
        ls -lh "$SD_OUT"/Radio102_*.mp4 2>/dev/null || echo "Нет готовых видео"
        count=$(ls "$MEDIA_DIR"/*.mp4 2>/dev/null | wc -l)
        echo "Временные файлы рендера: $count шт."
        ;;
    *)
        echo "Использование: $0 {run|send|clean|status}"
        exit 1
        ;;
esac
