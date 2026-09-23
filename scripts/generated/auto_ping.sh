#!/bin/bash
[ -f "$HOME/.env" ] && source "$HOME/.env"
$HOME/AntiVavilon/check_hardware.sh || exit 1

# --- Автоматически сгенерированный код v5.3 Diamond ---
ping -c 2 8.8.8.8 && echo 'Сетевой контур в норме'

exit 0
