import os, sys, json, uuid
from datetime import datetime

BASE_DIR = os.path.expanduser('~/AntiVavilon')

# Авто-поиск tasks.json по всему проекту
tasks_file = None
for root, _, files in os.walk(BASE_DIR):
    if 'tasks.json' in files:
        tasks_file = os.path.join(root, 'tasks.json')
        break

if not tasks_file:
    tasks_file = os.path.join(BASE_DIR, 'storage', 'visuals', 'tasks.json')

output_dir = os.path.join(BASE_DIR, 'storage', 'visuals', 'generated')
os.makedirs(output_dir, exist_ok=True)
os.makedirs(os.path.dirname(tasks_file), exist_ok=True)

def process_queue():
    if not os.path.exists(tasks_file):
        print(f"❌ Файл задач не найден: {tasks_file}")
        return

    with open(tasks_file, 'r', encoding='utf-8') as f:
        try:
            tasks = json.load(f)
        except Exception as e:
            print(f"❌ Ошибка чтения JSON: {e}")
            return

    updated_count = 0
    now_iso = datetime.now().isoformat()

    for task in tasks:
        if task.get('status') == 'waiting':
            task_id = task.get('id', str(uuid.uuid4()))
            subject = task.get('subject', 'Объект A18')
            profile = task.get('profile', 'industrial')

            print(f"⚙️ Обработка: [{task_id[:8]}] {subject} ({profile})...")

            scene_data = {
                "id": task_id,
                "subject": subject,
                "profile": profile,
                "generated_at": now_iso,
                "nodes": [
                    {"type": "building", "name": "Главный корпус", "scale": [20, 8, 40], "pos": [0, 4, 0]},
                    {"type": "zone", "name": "Логистическая рампа", "scale": [15, 2, 10], "pos": [20, 1, 0]},
                    {"type": "ai_hub", "name": "Терминал А18", "scale": [5, 5, 5], "pos": [-15, 2.5, 10]}
                ],
                "status": "ready"
            }

            result_file = os.path.join(output_dir, f"{task_id}.json")
            with open(result_file, 'w', encoding='utf-8') as rf:
                json.dump(scene_data, rf, ensure_ascii=False, indent=2)

            task['status'] = 'completed'
            task['started'] = now_iso
            task['updated'] = now_iso
            task['result_file'] = result_file
            updated_count += 1

    if updated_count > 0:
        with open(tasks_file, 'w', encoding='utf-8') as f:
            json.dump(tasks, f, ensure_ascii=False, indent=2)
        print(f"✅ Обработано задач: {updated_count} шт. Все 3D-сцены сгенерированы!")
    else:
        print("ℹ️ Нет новых задач со статусом waiting.")

if __name__ == "__main__":
    process_queue()
