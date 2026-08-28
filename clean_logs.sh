#!/bin/bash
# Очистка старых логов и аудио-кеша
find ~/AntiVavilon/data/ -name "*.log" -exec tail -n 1000 {} + > ~/AntiVavilon/data/tmp_log && mv ~/AntiVavilon/data/tmp_log ~/AntiVavilon/data/app.log 2>/dev/null
find ~/AntiVavilon/media/ -type f -mtime +1 -delete 2>/dev/null
