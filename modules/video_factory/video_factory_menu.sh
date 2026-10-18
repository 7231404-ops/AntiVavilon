#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

BASE="$HOME/AntiVavilon/modules/video_factory"
ASSEMBLER="$BASE/assemble_promo.sh"
DEMO="$HOME/AntiVavilon/data/Radio102_Digest_A18.mp4"

if [ ! -x "$ASSEMBLER" ]; then
    echo "[ERROR] Не найден сборщик: $ASSEMBLER"
    exit 1
fi

while true; do
    echo
    echo "===== A18 VIDEO FACTORY ====="
    echo "1. Собрать тестовое видеопромо"
    echo "2. Указать свой MP4"
    echo "0. Назад"
    read -r -p "Выбор [0-2]: " choice

    case "$choice" in
        1)
            INPUT="$DEMO"
            ;;
        2)
            read -r -p "Полный путь к MP4: " INPUT
            INPUT="${INPUT/#\~/$HOME}"
            ;;
        0)
            exit 0
            ;;
        *)
            echo "Неверный выбор."
            continue
            ;;
    esac

    if [ ! -f "$INPUT" ]; then
        echo "[ERROR] Файл не найден: $INPUT"
        continue
    fi

    read -r -p "Имя выходного MP4 (Enter — автоматически): " NAME
    if [ -z "$NAME" ]; then
        NAME="promo_$(date +%Y%m%d_%H%M%S).mp4"
    fi

    case "$NAME" in
        */*|*..*)
            echo "[ERROR] Введите только имя файла, без пути."
            continue
            ;;
    esac

    case "$NAME" in
        *.mp4|*.MP4) ;;
        *) NAME="${NAME}.mp4" ;;
    esac

    OUTPUT="$BASE/output/$NAME"
    mkdir -p "$BASE/output"

    if [ -e "$OUTPUT" ]; then
        echo "[ERROR] Такой файл уже существует: $OUTPUT"
        continue
    fi

    echo "[RUN] Сборка начинается..."
    if bash "$ASSEMBLER" "$INPUT" "$NAME"; then
        echo "[DONE] Результат: $OUTPUT"
    else
        RC=$?
        echo "[FAIL] Сборка завершилась с ошибкой (код $RC)."
    fi
done
