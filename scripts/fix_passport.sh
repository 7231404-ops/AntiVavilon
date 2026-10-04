#!/data/data/com.termux/files/usr/bin/bash

PASSPORT_SRC="$HOME/AntiVavilon/media/output/system_passport_a18.json"
PASSPORT_DST="$HOME/AntiVavilon/web/system_passport_a18.json"

# Проверка: если файла нет в web/, копируем его из media/output
if [ -f "$PASSPORT_SRC" ]; then
  if [ ! -f "$PASSPORT_DST" ]; then
    cp "$PASSPORT_SRC" "$PASSPORT_DST"
    echo "[A18 Systems] Паспорт восстановлен в web/"
  else
    echo "[A18 Systems] Паспорт уже присутствует в web/"
  fi
else
  echo "[A18 Systems] ⚠️ Паспорт отсутствует в media/output!"
fi
