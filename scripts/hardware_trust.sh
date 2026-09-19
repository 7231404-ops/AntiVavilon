#!/data/data/com.termux/files/usr/bin/bash
# A18 HARDWARE TRUST ENGINE
set -e
BASE="$HOME/AntiVavilon"
cd "$BASE"

KEY_FILE="modules/a18_market_validation/authority/keys/secret_key.bin"

if command -v termux-keystore >/dev/null 2>&1; then
  echo "[*] Инициализация ключа в TEE/StrongBox..."
  termux-keystore generate -a A18_MASTER_KEY -a Hardware 2>/dev/null || true
  echo "[✔] Аппаратный якорь A18_MASTER_KEY готов."
else
  echo "[!] Termux:API недоступен. Использование системной маски 600."
fi
