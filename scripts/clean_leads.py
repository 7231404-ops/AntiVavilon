import csv
import os
import sys

INPUT_CSV = os.path.expanduser("~/AntiVavilon/static/mustang_leads.csv")
# Если файл скачивался браузером в стандартную папку загрузок Android:
DOWNLOADS_CSV = "/sdcard/Download/mustang_leads.csv"
OUTPUT_CSV = os.path.expanduser("~/AntiVavilon/data/mustang_leads_clean.csv")

def find_source_file():
    """Определяет местоположение исходного CSV-файла."""
    candidates = [
        DOWNLOADS_CSV,
        os.path.expanduser("~/AntiVavilon/data/mustang_leads.csv"),
        os.path.expanduser("~/mustang_leads.csv"),
        "mustang_leads.csv"
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None

def normalize_name(name):
    """Приводит имя к аккуратному виду с заглавными буквами."""
    parts = name.strip().split()
    return " ".join([p.capitalize() for p in parts])

def clean_and_deduplicate(source_path, target_path, keep="latest"):
    """
    Выполняет дедупликацию по номеру телефона.
    keep="latest" оставляет последнее обращение, keep="first" — самое первое.
    """
    print(f"[ИНФО] Чтение файла: {source_path}")
    
    with open(source_path, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter=";")
        rows = list(reader)

    if not rows:
        print("[ПРЕДУПРЕЖДЕНИЕ] Исходный файл пуст.")
        return

    # Группировка записей по номеру телефона
    grouped = {}
    for r in rows:
        phone = r.get("Телефон", "").strip().replace(" ", "").replace("-", "")
        if not phone:
            continue
        if phone not in grouped:
            grouped[phone] = []
        grouped[phone].append(r)

    cleaned_rows = []

    for phone, entries in grouped.items():
        # Сортируем по ID или времени
        entries_sorted = sorted(entries, key=lambda x: int(x.get("ID", 0)))
        
        target_entry = entries_sorted[-1] if keep == "latest" else entries_sorted[0]
        
        all_names = list(dict.fromkeys([normalize_name(e.get("Имя", "")) for e in entries_sorted if e.get("Имя")]))
        names_history = " -> ".join(all_names)

        cleaned_rows.append({
            "ID": target_entry.get("ID"),
            "Имя": normalize_name(target_entry.get("Имя", "")),
            "Телефон": phone,
            "Статус": target_entry.get("Статус", "new"),
            "Дата создания (UTC)": target_entry.get("Дата создания (UTC)", ""),
            "Повторов": len(entries),
            "История имен": names_history if len(all_names) > 1 else "Без изменений"
        })

    # Сортировка итогового списка по ID
    cleaned_rows.sort(key=lambda x: int(x["ID"]))

    # Запись чистого результата
    os.makedirs(os.path.dirname(target_path), exist_ok=True)
    with open(target_path, mode="w", encoding="utf-8-sig", newline="") as f:
        fieldnames = ["ID", "Имя", "Телефон", "Статус", "Дата создания (UTC)", "Повторов", "История имен"]
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=";")
        writer.writeheader()
        writer.writerows(cleaned_rows)

    print("=" * 65)
    print(f" [УСПЕХ] Обработка завершена.")
    print(f" Исходных строк : {len(rows)}")
    print(f" Уникальных лидов: {len(cleaned_rows)}")
    print(f" Файл сохранен   : {target_path}")
    print("=" * 65)
    
    # Вывод превью в терминал
    for row in cleaned_rows:
        print(f"ID #{row['ID']} | {row['Имя']} | {row['Телефон']} | Обращений: {row['Повторов']} | Примечание: {row['История имен']}")

if __name__ == "__main__":
    src = find_source_file()
    if not src:
        # Если файл выгружался прямо через скрипт экспорта базы данных:
        from app_server import DB_PATH, get_db_connection, export_leads_csv
        temp_src = os.path.expanduser("~/AntiVavilon/data/mustang_leads.csv")
        with open(temp_src, "w", encoding="utf-8-sig") as f:
            f.write(export_leads_csv())
        src = temp_src

    clean_and_deduplicate(src, OUTPUT_CSV, keep="latest")
