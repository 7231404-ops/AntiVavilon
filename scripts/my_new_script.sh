#!/bin/bash
[ -f "$HOME/.env" ] && source "$HOME/.env"
$HOME/AntiVavilon/check_hardware.sh || exit 1

echo "Модуль запущен под управлением Diamond Master v5.3"
exit 0
