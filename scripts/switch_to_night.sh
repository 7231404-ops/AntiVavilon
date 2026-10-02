#!/bin/bash
BASE_DIR="$HOME/AntiVavilon"
NIGHT_PL="$BASE_DIR/night_playlist.txt"
CURR_PL="$BASE_DIR/current_playlist.txt"

# 1. Проверяем или генерируем ночной список
if [ ! -f "$NIGHT_PL" ]; then
    python3 "$BASE_DIR/scripts/build_night_playlist.py"
fi

# 2. Атомарная подмена активного плейлиста
cp "$NIGHT_PL" "$CURR_PL"
echo "[*] [$(date +'%Y-%m-%d %H:%M:%S')] Плейлист переключен на ночной режим 432 Гц."

# 3. Мягкое уведомление radio_engine (перечитывание очереди)
sv hup radio_engine 2>/dev/null || pkill -HUP -f "radio_engine.py" 2>/dev/null || true
echo "✅ Ротация на полночь активирована."
