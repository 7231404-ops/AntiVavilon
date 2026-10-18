#!/data/data/com.termux/files/usr/bin/bash
export PATH="/data/data/com.termux/files/usr/bin:$PATH"
export PYTHONPATH="/data/data/com.termux/files/home/AntiVavilon/scripts:$PYTHONPATH"
cd /data/data/com.termux/files/home/AntiVavilon || exit 1

# 1. Замер здоровья узла
python3 scripts/av_health.py > /dev/null 2>&1

# 2. Формирование отчета
python3 scripts/av_report.py > /dev/null 2>&1

# 3. Поиск последнего сгенерированного отчета
LATEST_REPORT=$(ls -t reports/report_*.txt 2>/dev/null | head -n 1)

# 4. Отправка в канал контроля
if [ -n "$LATEST_REPORT" ]; then
    python3 scripts/send_pulse_report.py "$LATEST_REPORT" || \
    python3 scripts/voice_pulse_tg.py "Регламентный рапорт: $LATEST_REPORT доставлен."
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] [CRON] Отправлен рапорт: $LATEST_REPORT" >> data/control_channel.log
fi
