#!/bin/bash
echo "[INIT] Запуск Standalone Radio Engine..."
nohup python3 ~/AntiVavilon/custom_radio/radio_engine.py > ~/AntiVavilon/custom_radio/radio.log 2>&1 &
echo "[OK] Сервер запущен в фоне. Логи: ~/AntiVavilon/custom_radio/radio.log"
