#!/data/data/com.termux/files/usr/bin/bash
set -e
echo "[*] Инициализация окружения A18 Sovereign Node..."
pkg update -y && pkg upgrade -y
pkg install -y git python sqlite openssl cronie rsync curl jq librsvg
pip install --upgrade pip
pip install requests
mkdir -p "$HOME/AntiVavilon"
echo "[✔] Базовое окружение Termux готово."
