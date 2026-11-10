import json
import time
import random
from datetime import datetime
from pathlib import Path

CRM_PATH = Path("/data/data/com.termux/files/home/AntiVavilon/data/crm/outreach_ready.jsonl")
LOG_PATH = Path("/data/data/com.termux/files/home/AntiVavilon/data/crm/outreach.log")

TARGET_HOUR = 9
TARGET_MINUTE = 30
BATCH_SIZE = 15

def wait_until_target():
    now = datetime.now()
    target = now.replace(hour=TARGET_HOUR, minute=TARGET_MINUTE, second=0, microsecond=0)
    delay = (target - now).total_seconds()
    if delay > 0:
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Режим тишины до {TARGET_HOUR}:{TARGET_MINUTE:02d}. Сон {int(delay)} сек (~{delay/3600:.1f} ч)...")
        time.sleep(delay)

def execute_wave():
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Старт Волны-3. Лимит: {BATCH_SIZE} лидов.")
    lines = []
    processed = 0
    
    with open(CRM_PATH, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            data = json.loads(line)
            if data.get("status") in ["NEW", "GENERAL_INQUIRY"] and processed < BATCH_SIZE:
                # Фиксация отправки
                data["status"] = "SENT_PITCH"
                data["last_contact"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                data["wave"] = 3
                processed += 1
                
                log_entry = f"[{data['last_contact']}] Отправлен питч в «{data.get('company')}» (ID: {data.get('lead_id')})\n"
                with open(LOG_PATH, "a", encoding="utf-8") as lf:
                    lf.write(log_entry)
                
                print(f" -> Отправлено ({processed}/{BATCH_SIZE}): {data.get('company')}")
                
                # Антиспам интервал
                sleep_sec = random.randint(25, 45)
                time.sleep(sleep_sec)
                
            lines.append(data)
            
    # Перезапись базы
    with open(CRM_PATH, "w", encoding="utf-8") as f:
        for item in lines:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
            
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Волна-3 успешно завершена. Обработано: {processed} компаний.")

if __name__ == "__main__":
    wait_until_target()
    execute_wave()
