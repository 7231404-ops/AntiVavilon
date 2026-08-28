#!/bin/bash
echo "🔄 Обновляю радио-часть..."

# Добавляем импорт
sed -i '/import os/a from radio_handler import get_latest_track' a18_sales_bot.py 2>/dev/null || echo "from radio_handler import get_latest_track" >> a18_sales_bot.py

echo "✅ Обновление завершено"
ls -l radio_handler.py
