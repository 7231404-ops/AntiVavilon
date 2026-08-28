#!/bin/bash
BACKUP_DIR=~/AntiVavilon/backups
mkdir -p $BACKUP_DIR

# Делаем копию базы данных с меткой времени
DATE=$(date +%Y%m%d_%H%M%S)
if [ -f ~/AntiVavilon/a18_audit_log.db ]; then
    cp ~/AntiVavilon/a18_audit_log.db $BACKUP_DIR/audit_$DATE.db
    # Оставляем только последние 7 бэкапов
    ls -t $BACKUP_DIR/audit_*.db | tail -n +8 | xargs rm -f 2>/dev/null
fi

# Обрезаем старый log-файл, если он больше 5 МБ
LOG_SIZE=$(stat -c%s ~/AntiVavilon/app.log 2>/dev/null || echo 0)
if [ $LOG_SIZE -gt 5242880 ]; then
    tail -n 1000 ~/AntiVavilon/app.log > ~/AntiVavilon/app.log.tmp
    mv ~/AntiVavilon/app.log.tmp ~/AntiVavilon/app.log
fi
