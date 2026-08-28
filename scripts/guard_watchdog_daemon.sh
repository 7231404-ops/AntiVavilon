#!/bin/bash
# Демон для автоматического перезапуска watchdog
cd "$HOME/AntiVavilon"
while true; do
    python3 modules/a18_market_validation/authority/guard_watchdog.py >> /dev/null 2>&1
    sleep 1
done
