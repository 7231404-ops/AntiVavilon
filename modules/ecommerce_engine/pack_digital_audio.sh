#!/data/data/com.termux/files/usr/bin/bash
TARGET_DIR=~/storage/shared/Download/A18_DIGITAL_RELAX_PACK_432HZ
mkdir -p "$TARGET_DIR"

cp ~/storage/shared/Download/A18_NIGHT_DIALOGUE_PILOT_PRO_v1_432hz.mp3 "$TARGET_DIR/" 2>/dev/null
cp ~/storage/shared/Download/A18_NIGHT_DIALOGUE_TEASER_30s_432hz.mp3 "$TARGET_DIR/" 2>/dev/null
cp ~/storage/shared/Download/A18_TECHHOUSE_TECHNICAL_MIX_v1_432hz.mp3 "$TARGET_DIR/" 2>/dev/null

echo "=================================================="
echo "[✓] Цифровой продукт собран в папке:"
echo "$TARGET_DIR"
echo "Файлы готовы к отправке покупателю в один клик."
echo "=================================================="
ls -lh "$TARGET_DIR"
