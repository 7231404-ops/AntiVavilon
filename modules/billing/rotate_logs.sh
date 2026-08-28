#!/data/data/com.termux/files/usr/bin/bash
LOG_DIR="/data/data/com.termux/files/home/AntiVavilon/modules/billing"

# Очищаем или ротируем старые логи
find "$LOG_DIR" -name "*.log" -size +5M -exec truncate -s 1M {} +
find "$LOG_DIR" -name "billing_backup_*.db" -mtime +7 -delete 2>/dev/null || true
