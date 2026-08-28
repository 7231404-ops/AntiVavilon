#!/data/data/com.termux/files/usr/bin/bash
cd /data/data/com.termux/files/home/AntiVavilon || exit 1
mkdir -p logs run
python3 -u super_orchestrator.py start >> logs/orchestrator_cron.log 2>&1
