#!/usr/bin/env python3
import sys
import os
import json
import glob
import hashlib
import subprocess
from pathlib import Path

BASE_DIR = Path('/data/data/com.termux/files/home/AntiVavilon')
MEM_DIR = BASE_DIR / 'memory_of_kostanay'
STORIES_DIR = MEM_DIR / 'db' / 'stories'
LORE_DIR = MEM_DIR / 'lore'
AUDIO_DIR = MEM_DIR / 'audio' / 'master'
QUEUE_LEDGER = MEM_DIR / 'db' / 'queue_ledger.jsonl'
BROADCAST_LEDGER = MEM_DIR / 'db' / 'broadcast_ledger.jsonl'

def cmd_status():
    print("==================================================================")
    print("                АНТИВАВИЛОН // СТАТУС ВЕЩАНИЯ                     ")
    print("==================================================================")
    
    # 1. Служба
    res = subprocess.run(["sv", "status", "tubeteika-8088"], capture_output=True, text=True)
    status_line = res.stdout.strip() if res.returncode == 0 else "Служба не отвечает"
    print(f"Служба (runit):      {status_line}")

    # 2. Пантеон
    chars = list(LORE_DIR.glob("*.json")) if LORE_DIR.exists() else []
    print(f"Персонажей в lore/:  {len(chars)}")

    # 3. Истории и спектакли
    stories = list(STORIES_DIR.glob("*.json")) if STORIES_DIR.exists() else []
    counts = {"approved": 0, "queued": 0, "broadcasted": 0, "other": 0}
    for s in stories:
        try:
            d = json.load(open(s, encoding='utf-8'))
            st = d.get('lifecycle', {}).get('status', 'other')
            if st in counts:
                counts[st] += 1
            else:
                counts['other'] += 1
        except Exception:
            pass
    print(f"Артефактов в эфире:  Всего: {len(stories)} | В очереди: {counts['queued']} | Сыграло: {counts['broadcasted']} | Готово: {counts['approved']}")

    # 4. Последний эфир
    print("------------------------------------------------------------------")
    print("ПОСЛЕДНИЙ ВЫХОД В ЭФИР (EXECUTION):")
    if BROADCAST_LEDGER.exists() and BROADCAST_LEDGER.stat().st_size > 0:
        with open(BROADCAST_LEDGER, 'r', encoding='utf-8') as f:
            lines = [l.strip() for l in f if l.strip()]
            if lines:
                last_b = json.loads(lines[-1])
                print(f"Время: {last_b.get('timestamp')} | ID: {last_b.get('story_id')}")
                print(f"Название: {last_b.get('title')}")
                print(f"SHA-256:  {last_b.get('master_sha256')[:24]}...")
            else:
                print("Записей нет")
    else:
        print("Леджер физического эфира пуст")
    print("==================================================================")

def cmd_chars():
    print("=== КАТАЛОГ ПЕРСОНАЖЕЙ (LORE) ===")
    if not LORE_DIR.exists():
        print("Каталог lore/ не найден")
        return
    for f in sorted(LORE_DIR.glob("*.json")):
        d = json.load(open(f, encoding='utf-8'))
        print(f"[{d.get('id')}] {d.get('name')} — {d.get('alias')}")
        anchor = d.get('physical_anchor', {})
        print(f"    Якорь: {anchor.get('object')} ({anchor.get('location')})")

def cmd_audit(story_id=None):
    if not story_id:
        print("Использование: av audit <story_id> (например: av audit kst-lore-000001)")
        return
    
    story_path = STORIES_DIR / f"{story_id}.json"
    if not story_path.exists():
        print(f"Ошибка: Артефакт {story_id} не найден.")
        return

    with open(story_path, 'r', encoding='utf-8') as f:
        story = json.load(f)

    # Поиск в очереди
    q_event = None
    if QUEUE_LEDGER.exists():
        for line in open(QUEUE_LEDGER, 'r', encoding='utf-8'):
            if line.strip():
                rec = json.loads(line)
                if rec.get('story_id') == story_id:
                    q_event = rec

    # Поиск в эфире
    b_event = None
    if BROADCAST_LEDGER.exists():
        for line in open(BROADCAST_LEDGER, 'r', encoding='utf-8'):
            if line.strip():
                rec = json.loads(line)
                if rec.get('story_id') == story_id:
                    b_event = rec

    print(f"=== АУДИТ АРТЕФАКТА: {story_id} ===")
    print(f"Название:       {story.get('title')}")
    print(f"Статус:         {story.get('lifecycle', {}).get('status')}")
    print(f"Эфиров:         {story.get('lifecycle', {}).get('broadcast_count')}")
    print(f"Master SHA-256: {story.get('audio', {}).get('master_sha256')}")
    print("------------------------------------------------------------------")
    if q_event:
        print(f"[+] План (Intent):   {q_event.get('timestamp')} (смещение {q_event.get('offset_seconds')}с)")
    else:
        print("[-] План (Intent):   Не найден в queue_ledger")

    if b_event:
        print(f"[+] Факт (Execution): {b_event.get('timestamp')}")
        matched = b_event.get('master_sha256') == story.get('audio', {}).get('master_sha256')
        print(f"[+] Совпадение хэша:  {'100% ВЕРИФИЦИРОВАНО' if matched else 'ОШИБКА ХЭША'}")
    else:
        print("[-] Факт (Execution): Не зафиксирован в эфирном леджере")

def cmd_reset(story_id=None):
    if not story_id:
        print("Использование: av reset <story_id>")
        return
    story_path = STORIES_DIR / f"{story_id}.json"
    if not story_path.exists():
        print(f"Ошибка: {story_id} не найден.")
        return
    with open(story_path, 'r', encoding='utf-8') as f:
        d = json.load(f)
    d['lifecycle']['status'] = 'approved'
    d['lifecycle']['queued_at'] = None
    with open(story_path, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    print(f"[OK] {story_id} возвращен в статус approved.")

def cmd_report():
    subprocess.run([sys.executable, str(BASE_DIR / 'scripts' / 'av_report.py')])

def cmd_health():
    subprocess.run([sys.executable, str(BASE_DIR / 'scripts' / 'av_health.py')])

def cmd_daily():
    subprocess.run([sys.executable, str(BASE_DIR / 'scripts' / 'av_daily.py')])

def cmd_metrics():
    subprocess.run([sys.executable, str(BASE_DIR / 'scripts' / 'av_metrics.py')])

def cmd_help():
    print("""
Команды пульта управления AntiVavilon (av):
  av report            - Сформировать контрольный регламентный отчет
  av metrics           - Историческая телеметрия и наблюдаемость
  av health            - Индекс здоровья и целостности узла
  av daily             - Выполнить полный автономный цикл вещания
  av status            - Текущее состояние радио, очередей и последнего эфира
  av chars             - Список всех зарегистрированных персонажей (lore)
  av audit <story_id>  - Трёхслойная криптографическая сверка артефакта
  av reset <story_id>  - Сбросить статус карточки в approved для повторного эфира
  av restart           - Перезапустить службу вещания tubeteika-8088
  av logs              - Показать последние события эфира
""")

def main():
    if len(sys.argv) < 2:
        cmd_help()
        return

    action = sys.argv[1].lower()
    if action == "report":
        cmd_report()
    elif action == "metrics":
        cmd_metrics()
    elif action == "daily":
        cmd_daily()
    elif action == "health":
        cmd_health()
    elif action == "status":
        cmd_status()
    elif action == "chars":
        cmd_chars()
    elif action == "audit":
        sid = sys.argv[2] if len(sys.argv) > 2 else None
        cmd_audit(sid)
    elif action == "reset":
        sid = sys.argv[2] if len(sys.argv) > 2 else None
        cmd_reset(sid)
    elif action == "restart":
        subprocess.run(["sv", "restart", "tubeteika-8088"])
        subprocess.run(["sv", "status", "tubeteika-8088"])
    elif action == "logs":
        log_path = BASE_DIR / "data" / "tubeteika_mesh_events.jsonl"
        if log_path.exists():
            subprocess.run(["tail", "-n", "15", str(log_path)])
        else:
            print("Лог-файл событий пока не создан.")
    else:
        cmd_help()

if __name__ == "__main__":
    main()
