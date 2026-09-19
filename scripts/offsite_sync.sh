#!/data/data/com.termux/files/usr/bin/bash
set -e
BASE="$HOME/AntiVavilon"
REMOTE="${1:-}"

if [ -z "$REMOTE" ]; then
  echo "Usage: bash offsite_sync.sh rclone_remote:path"
  echo "Example: bash offsite_sync.sh gdrive:AntiVavilon"
  exit 1
fi

LATEST=$(ls -t "$BASE/backups"/a18_*.enc 2>/dev/null | head -n1)
[ -z "$LATEST" ] && echo "[!] No backup found" && exit 1

command -v rclone >/dev/null || pkg install -y rclone
echo "[*] Latest backup: $LATEST ($(du -h "$LATEST" | cut -f1))"
rclone copy "$LATEST" "$REMOTE" --progress
rclone ls "$REMOTE" | tail -n 10
echo "[✔] Offsite synced"
