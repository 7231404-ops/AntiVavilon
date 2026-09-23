#!/data/data/com.termux/files/usr/bin/bash

echo "=== [A18 Storage Optimizer] Запуск очистки диска ==="

# 1. Очистка пакетного менеджера и временных файлов Termux
pkg clean -y >/dev/null 2>&1 || apt-get clean >/dev/null 2>&1
rm -rf $HOME/.cache/* /data/data/com.termux/files/usr/tmp/* 2>/dev/null
rm -rf $HOME/AntiVavilon/__pycache__ $HOME/AntiVavilon/*/__pycache__ 2>/dev/null

# 2. Ротация старых логов больше 10MB
find $HOME/AntiVavilon/logs -type f -name "*.log" -size +10M -exec truncate -s 1M {} + 2>/dev/null

# 3. Удаление бэкапов старше 7 дней (защита от разрастания)
mkdir -p $HOME/AntiVavilon/backups
find $HOME/AntiVavilon/backups -type f -mtime +7 -delete 2>/dev/null

echo "✅ Очистка завершена. Текущее состояние диска:"
df -h /data | awk 'NR==1 || NR==2'
