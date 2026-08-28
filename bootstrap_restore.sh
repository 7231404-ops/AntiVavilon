#!/bin/bash
echo "🚀 Старт автоматического восстановления узла A18.SYSTEMS..."

# 1. Обновление пакетов и установка окружения
pkg update -y && pkg upgrade -y
pkg install -y python git cronie termux-api tar

# 2. Установка необходимых Python-библиотек
pip install --upgrade pip
pip install requests streamlit psutil

# 3. Восстановление расписания Cron
echo "📅 Настройка планировщика задачи (Backup & Monitoring)..."
(crontab -l 2>/dev/null | grep -v "AntiVavilon"; echo "0 */6 * * * python3 ~/AntiVavilon/auto_backup_tg.py >> ~/AntiVavilon/data/backup.log 2>&1") | crontab -
(crontab -l 2>/dev/null | grep -v "make_snapshot.py"; echo "0 23 * * * python3 ~/AntiVavilon/make_snapshot.py >> ~/AntiVavilon/data/snapshot.log 2>&1") | crontab -

echo "✅ Восстановление завершено! Узел A18 готов к запуску."
