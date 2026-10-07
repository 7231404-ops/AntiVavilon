#!/usr/bin/env python3
import os
import subprocess
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(BASE_DIR, ".last_report_slot")
SLOTS = [8, 14, 20]

def send_scheduled_report(slot_hour):
    try:
        import tg_remote_control as rc
        summary = rc.generate_evidence_summary()
        treasury = rc.get_treasury_summary()
        header = f"⏰ *ПЛАНОВАЯ СВОДКА A18.SYSTEMS | СРЕЗ {slot_hour:02d}:00*\n" \
                 f"📍 Станция Костанай (ТЧ-20) • Контур автономного надзора\n\n"
        full_msg = header + summary + "\n\n" + treasury
        rc.send_message(rc.ALLOWED_CHAT_ID, full_msg)
        print(f"[{datetime.now()}] Сводка за {slot_hour}:00 отправлена!")
    except Exception as e:
        print(f"Ошибка отправки сводки: {e}")

def check_and_run():
    now = datetime.now()
    cur_hour = now.hour
    today_str = now.strftime("%Y-%m-%d")
    for slot in SLOTS:
        if cur_hour == slot and now.minute < 15:
            slot_id = f"{today_str}_{slot}"
            last_slot = ""
            if os.path.exists(STATE_FILE):
                with open(STATE_FILE, "r") as f:
                    last_slot = f.read().strip()
            if last_slot != slot_id:
                send_scheduled_report(slot)
                with open(STATE_FILE, "w") as f:
                    f.write(slot_id)

if __name__ == "__main__":
    check_and_run()
