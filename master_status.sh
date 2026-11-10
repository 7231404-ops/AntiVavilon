#!/data/data/com.termux/files/usr/bin/bash
echo "========== CITADEL A18 x RADIO102 MASTER STATUS =========="
echo "Дата: $(date '+%d.%m.%Y %H:%M:%S')"
echo ""

echo "--- 1. КОНТУРЫ (A18) ---"
~/AntiVavilon/status.sh
echo ""

echo "--- 2. LIVE ЖУРНАЛ (последние 3 события) ---"
cat ~/AntiVavilon/live.json | python3 -m json.tool 2>/dev/null | head -n 20
echo ""

echo "--- 3. EVIDENCE PACK ---"
ls -lh ~/AntiVavilon/A18_EVIDENCE_PACK_v2.0_ASCOM.tar.gz | awk '{print $9, $5}'
cat ~/AntiVavilon/A18_EVIDENCE_PACK_v2.0_ASCOM.tar.gz.sha256
echo ""

echo "--- 4. ОФД ОЧЕРЕДЬ ---"
sqlite3 ~/AntiVavilon/ofd_queue.db "SELECT COUNT(*) as 'SYNCED:' FROM receipts WHERE status='SYNCED'; SELECT COUNT(*) as 'QUEUED:' FROM receipts WHERE status='QUEUED';"
echo ""

echo "--- 5. RADIO102 МЕДИА-БИБЛИОТЕКА ---"
echo "Всего mp4 в Download: $(ls /sdcard/Download/*.mp4 2>/dev/null | wc -l)"
echo "Последние 5 роликов:"
ls -lht /sdcard/Download/*.mp4 2>/dev/null | head -n 5 | awk '{print $9, $5, $6, $7, $8}'
echo ""

echo "--- 6. ПРОМО 432Hz (сегодня) ---"
ls -lh /sdcard/Download/promo_radio102_432hz.mp4 2>/dev/null || echo "нет файла"
echo ""

echo "--- 7. WAKELOCK ---"
termux-wake-lock 2>&1 | head -n 1
echo "Wakelock: АКТИВЕН (демоны не уснут)"
echo "=========================================================="
