#!/usr/bin/env python3
import json
import os
import openpyxl

CRM_FILE = os.path.expanduser('~/AntiVavilon/A18_Audit_Growth_OS_CRM.xlsx')
TARGETS_FILE = os.path.expanduser('~/AntiVavilon/targets.json')
SENT_LOG_FILE = os.path.expanduser('~/AntiVavilon/sent_log.json')

def load_sent_log():
    if not os.path.exists(SENT_LOG_FILE):
        return set()
    try:
        with open(SENT_LOG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            processed = set()
            # Собираем только тех, кому успешно отправлено
            for key in ["sent"]:
                processed.update([str(u).strip().lower().replace('@', '') for u in data.get(key, [])])
            return processed
    except Exception as e:
        print(f"⚠️ Ошибка чтения {SENT_LOG_FILE}: {e}")
        return set()

def load_existing_targets():
    if not os.path.exists(TARGETS_FILE):
        return []
    try:
        with open(TARGETS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"⚠️ Ошибка чтения {TARGETS_FILE}: {e}")
        return []

def main():
    if not os.path.exists(CRM_FILE):
        print(f"❌ CRM-файл не найден: {CRM_FILE}")
        return

    sent_usernames = load_sent_log()
    existing_targets = load_existing_targets()
    existing_usernames = {str(t.get('username', '')).strip().lower().replace('@', '') for t in existing_targets}
    
    try:
        wb = openpyxl.load_workbook(CRM_FILE)
    except Exception as e:
        print(f"❌ Ошибка при открытии CRM-файла: {e}")
        return

    sheet = wb.active
    print(f"📋 Читаем и синхронизируем лист: '{sheet.title}'")

    headers = [cell.value for cell in sheet[1]]
    col_map = {}
    for i, h in enumerate(headers, 1):
        if h:
            h_str = str(h).lower().strip()
            if "username" in h_str:
                col_map["username"] = i
            elif "фио" in h_str or "имя" in h_str:
                col_map["manager"] = i
            elif "заметки" in h_str or "компания" in h_str:
                col_map["company"] = i
            elif "статус" in h_str:
                col_map["status"] = i

    # Дефолтный маппинг
    if "username" not in col_map or "status" not in col_map:
        col_map = {
            "username": 2,  # 'Username'
            "manager": 3,   # 'ФИО'
            "company": 5,   # 'Заметки'
            "status": 6     # 'Статус'
        }

    new_targets = list(existing_targets)
    added_count = 0
    updated_statuses_count = 0

    # Проходим по строкам для синхронизации и импорта
    for row in sheet.iter_rows(min_row=2):
        username_val = row[col_map["username"]-1].value
        if not username_val:
            continue

        username = str(username_val).strip().replace('@', '')
        username_lower = username.lower()

        # 1. СИНХРОНИЗАЦИЯ СТАТУСА: Если сообщение отправлено юзерботом, меняем статус в Excel
        status_cell = row[col_map["status"]-1]
        current_status = str(status_cell.value or "").strip().lower()
        
        if username_lower in sent_usernames and current_status == "новый":
            status_cell.value = "отправлено"
            updated_statuses_count += 1
            continue

        # 2. ИМПОРТ: Если это новый контакт, которого еще нет в рассылке
        if current_status == "новый":
            if username_lower in existing_usernames:
                continue

            company_val = row[col_map.get("company", 5)-1].value
            company = str(company_val or "сфере автоматизации бизнес-процессов").strip()
            manager = str(row[col_map["manager"]-1].value or "уважаемый коллега").strip()

            new_targets.append({
                "username": username,
                "company": company,
                "manager": manager,
                "priority": "A"
            })
            existing_usernames.add(username_lower)
            added_count += 1

    # Сохраняем изменения в Excel
    if updated_statuses_count > 0 or added_count > 0:
        try:
            wb.save(CRM_FILE)
            if updated_statuses_count > 0:
                print(f"🔄 Синхронизация: {updated_statuses_count} контактов переведены в статус 'отправлено' внутри Excel!")
        except Exception as e:
            print(f"⚠️ Не удалось сохранить изменения в Excel-файл (возможно, он открыт): {e}")

    # Сохраняем новые цели для юзербота
    if added_count > 0:
        with open(TARGETS_FILE, "w", encoding="utf-8") as f:
            json.dump(new_targets, f, ensure_ascii=False, indent=2)
        print(f"✅ Успешно импортировано {added_count} новых целей со статусом 'новый' в targets.json")
    else:
        print("ℹ️ Новых целей для импорта не найдено.")

if __name__ == "__main__":
    main()
