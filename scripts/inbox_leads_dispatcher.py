#!/usr/bin/env python3
import os
import sys
import json
import glob
import re
import subprocess
from datetime import datetime

BASE_DIR = os.path.expanduser("~/AntiVavilon")
INBOX_DIR = os.path.join(BASE_DIR, "data/pipeline/raw_inbox")
PROCESSED_DIR = os.path.join(BASE_DIR, "data/pipeline/processed_inbox")
CRM_FILE = os.path.join(BASE_DIR, "data/crm/partners_leads.jsonl")
LOG_FILE = os.path.join(BASE_DIR, "logs/leads_dispatcher.log")

os.makedirs(INBOX_DIR, exist_ok=True)
os.makedirs(PROCESSED_DIR, exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, "logs"), exist_ok=True)

def log_event(message):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"[{ts}] {message}"
    print(entry)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(entry + "\n")

def notify_termux(title, body):
    cmd = ["termux-notification", "--title", title, "--content", body]
    try:
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass

def parse_lead_content(content_dict):
    # Нормализация полей
    name = content_dict.get("name") or content_dict.get("имя", "Не указано")
    company = content_dict.get("company") or content_dict.get("компания", "B2B Заказчик")
    email = content_dict.get("email") or content_dict.get("почта", "")
    phone = content_dict.get("phone") or content_dict.get("телефон", "")
    task = content_dict.get("task") or content_dict.get("комментарий", "")
    
    # Категоризация
    task_lower = (task + " " + company).lower()
    category = "GENERAL_INQUIRY"
    if any(k in task_lower for k in ["copilot", "azure", "microsoft", "m365", "лиценз"]):
        category = "MICROSOFT_ECOSYSTEM"
    elif any(k in task_lower for k in ["аудит", "безопасность", "утечк", "security"]):
        category = "SECURITY_AUDIT_A18"
    elif any(k in task_lower for k in ["инвест", "фонд", "sturgeon", "pre-seed"]):
        category = "INVESTMENT_TRACK"

    lead_entry = {
        "ts": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "name": name.strip(),
        "company": company.strip(),
        "email": email.strip(),
        "phone": phone.strip(),
        "category": category,
        "task_summary": task.strip(),
        "status": "NEW_UNPROCESSED"
    }
    return lead_entry

def process_inbox():
    raw_files = glob.glob(os.path.join(INBOX_DIR, "*.json"))
    if not raw_files:
        log_event("Очередь raw_inbox пуста. Новых сырых заявок нет.")
        return 0

    processed_count = 0
    for file_path in raw_files:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            lead = parse_lead_content(data)
            
            # Дописываем в CRM реестр
            with open(CRM_FILE, "a", encoding="utf-8") as crm:
                crm.write(json.dumps(lead, ensure_ascii=False) + "\n")
            
            # Перемещаем обработанный файл
            filename = os.path.basename(file_path)
            dest_path = os.path.join(PROCESSED_DIR, f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}")
            os.rename(file_path, dest_path)
            
            log_event(f"УСПЕХ: Лид {lead['company']} ({lead['name']}) -> {lead['category']}")
            notify_termux("A18 CRM // НОВЫЙ ЛИД", f"{lead['company']} | {lead['category']}")
            processed_count += 1
        except Exception as e:
            log_event(f"ОШИБКА парсинга файла {file_path}: {e}")

    return processed_count

if __name__ == "__main__":
    count = process_inbox()
    print(f"Обработано заявок за цикл: {count}")
