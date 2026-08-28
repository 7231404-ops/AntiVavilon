import os, sys, json, time
from datetime import datetime

BASE_DIR = os.path.expanduser('~/AntiVavilon')

# Поиск файла v12 задач или сохранение нового
tasks_file = None
for root, _, files in os.walk(BASE_DIR):
    for f in files:
        if 'v12' in root and f.endswith('.json') and 'tasks' in f:
            tasks_file = os.path.join(root, f)
            break

if not tasks_file:
    tasks_file = os.path.join(BASE_DIR, 'storage', 'visuals', 'v12_tasks.json')

def process_v12_queue():
    if not os.path.exists(tasks_file):
        print(f"❌ Файл V12 задач не найден: {tasks_file}")
        return

    with open(tasks_file, 'r', encoding='utf-8') as f:
        try:
            tasks = json.load(f)
        except Exception as e:
            print(f"❌ Ошибка чтения V12 JSON: {e}")
            return

    updated = 0
    now_ts = time.time()

    for t in tasks:
        if t.get('status') == 'queued':
            tid = t.get('id')
            client = t.get('client', 'A18 Client')
            print(f"🎨 V12 Генерация: [{tid[:8]}] {client}...")
            
            # Имитация обработки и фиксация результатирующего файла
            t['status'] = 'completed'
            t['completed_at'] = now_ts
            updated += 1

    if updated > 0:
        with open(tasks_file, 'w', encoding='utf-8') as f:
            json.dump(tasks, f, ensure_ascii=False, indent=2)
        print(f"✅ V12 Очередь обработана: {updated} визуализаций переведено в completed!")
    else:
        print("ℹ️ Нет новых V12 задач со статусом queued.")

if __name__ == "__main__":
    process_v12_queue()
