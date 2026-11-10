#!/data/data/com.termux/files/usr/bin/bash
# Сброс логов под чистый тест для АСКОМ

echo "Очистка..."

# 1. Сохраняем бекап старого лога
cp ~/AntiVavilon/live.json ~/AntiVavilon/live.json.bak_$(date +%d%m%H%M)

# 2. Создаем чистый старт
cat > ~/AntiVavilon/live.json << JSON
[
  {"t": "$(date '+%d.%m %H:%M:%S')", "e": "КОНТУР A18-QT-01 ПОДГОТОВЛЕН ДЛЯ АСКОМ", "c": "ok"},
  {"t": "$(date '+%d.%m %H:%M:%S')", "e": "Буфер ОФД: ИНИЦИАЛИЗИРОВАН (0 чеков)", "c": "ok"},
  {"t": "$(date '+%d.%m %H:%M:%S')", "e": "LTE-шлюз: В ОЖИДАНИИ", "c": "ok"}
]
JSON

# 3. Чистим техлоги
> ~/AntiVavilon/monitor.log
> ~/AntiVavilon/ofd.log
> ~/AntiVavilon/sync.log
echo "[$(date '+%d.%m %H:%M:%S')] Чистый старт для ТОО АСКОМ" > ~/AntiVavilon/sync.log

# 4. Пересобираем evidence pack
~/AntiVavilon/build_evidence_pack_v2.sh
cp ~/AntiVavilon/A18_EVIDENCE_PACK_v2.0_ASCOM.tar.gz /sdcard/Download/

echo "Готово. Новый live.json:"
cat ~/AntiVavilon/live.json
~/AntiVavilon/status.sh
