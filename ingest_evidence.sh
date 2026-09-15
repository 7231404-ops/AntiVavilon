#!/usr/bin/env bash
set -e
INPUT_FILE="$1"
if [ -z "$INPUT_FILE" ] || [ ! -f "$INPUT_FILE" ]; then
    echo "[ERR] Использование: ./ingest_evidence.sh <файл_акта_или_json>"
    exit 1
fi

DEST_DIR="$HOME/AntiVavilon/data/evidence_vault"
mkdir -p "$DEST_DIR"
HASH=$(sha256sum "$INPUT_FILE" | awk '{print $1}')
EXT="${INPUT_FILE##*.}"
TARGET="$DEST_DIR/evidence_${HASH:0:10}.$EXT"

cp "$INPUT_FILE" "$TARGET"
echo "$HASH  $TARGET" >> "$DEST_DIR/checksums.sha256"

echo "========================================"
echo "[OK] EVIDENCE ЗАФИКСИРОВАН В СЕЙФЕ"
echo "Файл: $TARGET"
echo "SHA-256: $HASH"
echo "========================================"

# Звуковой и тактильный сигнал готовности
termux-vibrate -d 300 2>/dev/null || true
termux-tts-speak -l ru-RU "Пакет телеметрии зафиксирован в сейфе." 2>/dev/null || true
