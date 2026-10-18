#!/usr/bin/env python3
import json
import subprocess
from datetime import datetime
from pathlib import Path

BASE_DIR = Path('/data/data/com.termux/files/home/AntiVavilon')
MEM_DIR = BASE_DIR / 'memory_of_kostanay'
STORIES_DIR = MEM_DIR / 'db' / 'stories'
LORE_DIR = MEM_DIR / 'lore'
BROADCAST_LEDGER = MEM_DIR / 'db' / 'broadcast_ledger.jsonl'
REPORTS_DIR = BASE_DIR / 'reports'
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

now = datetime.now()
timestamp_str = now.strftime('%Y-%m-%d %H:%M:%S')
date_str = now.strftime('%Y-%m-%d')
hour_str = now.strftime('%H%M')

# 1. Служба
res = subprocess.run(["sv", "status", "tubeteika-8088"], capture_output=True, text=True)
service_status = res.stdout.strip() if res.returncode == 0 else "Не отвечает"

# 2. Персонажи и истории
chars_count = len(list(LORE_DIR.glob("*.json"))) if LORE_DIR.exists() else 0
stories = list(STORIES_DIR.glob("*.json")) if STORIES_DIR.exists() else []

counts = {"approved": 0, "queued": 0, "broadcasted": 0, "other": 0}
for s in stories:
    try:
        d = json.load(open(s, encoding='utf-8'))
        st = d.get('lifecycle', {}).get('status', 'other')
        counts[st] = counts.get(st, 0) + 1
    except Exception:
        pass

# 3. Последний выход
last_event = {}
if BROADCAST_LEDGER.exists() and BROADCAST_LEDGER.stat().st_size > 0:
    with open(BROADCAST_LEDGER, 'r', encoding='utf-8') as f:
        lines = [l.strip() for l in f if l.strip()]
        if lines:
            last_event = json.loads(lines[-1])

report_text = f"""==================================================================
        АНТИВАВИЛОН // РЕГЛАМЕНТНЫЙ ОТЧЕТ УЗЛА (3 РАЗА В ДЕНЬ)
==================================================================
Дата и время фиксации: {timestamp_str}
Статус службы (runit):  {service_status}
Реестр сущностей (lore): {chars_count} активных архетипов
Каталог сюжетов:         Всего: {len(stories)} | В эфире: {counts['broadcasted']} | В очереди: {counts.get('queued_for_broadcast', 0)} | Готово: {counts['approved']}

ПОСЛЕДНИЙ ВЕРИФИЦИРОВАННЫЙ ЭФИР:
- Время:   {last_event.get('timestamp', 'Нет данных')}
- ID:      {last_event.get('story_id', '-')}
- Сюжет:   {last_event.get('title', '-')}
- Локация: {last_event.get('district', '-')}
- SHA-256: {last_event.get('master_sha256', '-')}
==================================================================
"""

# Сохраняем текстовый отчёт
report_file = REPORTS_DIR / f"report_{date_str}_{hour_str}.txt"
with open(report_file, 'w', encoding='utf-8') as f:
    f.write(report_text)

# Сохраняем последний как latest.txt
with open(REPORTS_DIR / "latest.txt", 'w', encoding='utf-8') as f:
    f.write(report_text)

print(report_text)
print(f"[OK] Отчет сохранен: {report_file.name}")
