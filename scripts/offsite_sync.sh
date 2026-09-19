#!/data/data/com.termux/files/usr/bin/bash
# A18 OFFSITE SYNC — синхронизация зашифрованных бэкапов
set -e
BASE="$HOME/AntiVavilon"
REMOTE="${1:-}"

if [ -z "$REMOTE" ]; then
  echo "Использование: bash offsite_sync.sh <rclone_remote:path>"
  exit 1
fi

LATEST=$(ls -t "$BASE/backups"/a18_*.enc 2>/dev/null | head -n1)
if [ -z "$LATEST" ]; then
  echo "[!] Ошибка: зашифрованные бэкапы не найдены в $BASE/backups"
  exit 1
fi

command -v rclone >/dev/null || pkg install -y rclone
echo "[*] Передача резервной копии: $(basename "$LATEST") ➔ $REMOTE"
rclone copy "$LATEST" "$REMOTE" --progress
rclone ls "$REMOTE" | tail -n 10
echo "[✔] Оффсайт-синхронизация завершена успешно."
