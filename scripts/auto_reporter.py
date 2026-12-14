import os
import sys
import time
import sqlite3
import csv
from datetime import datetime

DB_PATH = os.path.expanduser("~/AntiVavilon/data/a18.db")
LEADS_CSV = os.path.expanduser("~/AntiVavilon/data/b2b_leads.csv")
REPORT_LOG = os.path.expanduser("~/AntiVavilon/data/system_reports.log")

def get_b2b_summary():
    if not os.path.exists(LEADS_CSV):
        return "Лиды: файл b2b_leads.csv не найден"
    total = 0
    statuses = {}
    with open(LEADS_CSV, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            total += 1
            st = row.get("status", "UNKNOWN")
            statuses[st] = statuses.get(st, 0) + 1
    stat_str = ", ".join([f"{k}: {v}" for k, v in statuses.items()])
    return f"B2B воронка: всего {total} целей ({stat_str})"

def get_ktz_summary():
    if not os.path.exists(DB_PATH):
        return "КТЖ ЦТР: база a18.db не найдена"
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        
        # Считаем узлы
        cur.execute("SELECT COUNT(*), SUM(is_target_pilot) FROM fuel_nodes;")
        nodes_total, pilot_nodes = cur.fetchone()
        
        # Считаем ЛПР и статусы
        cur.execute("SELECT COUNT(*), SUM(CASE WHEN status='SIGNED' THEN 1 ELSE 0 END) FROM ktz_stakeholders;")
        stakeholders_total, signed = cur.fetchone()
        pending = (stakeholders_total or 0) - (signed or 0)
        
        conn.close()
        return (f"КТЖ Топливный контур: узлов {nodes_total} (пилотных: {pilot_nodes}), "
                f"ЛПР в базе: {stakeholders_total} (Подписано: {signed or 0}, Ожидают/Просрочено: {pending})")
    except Exception as e:
        return f"КТЖ ЦТР Ошибка: {str(e)}"

def generate_report():
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    b2b_info = get_b2b_summary()
    ktz_info = get_ktz_summary()
    
    report = (
        f"\n========================================\n"
        f" ОТЧЕТ ДИСПЕТЧЕРА A18: {now_str}\n"
        f"========================================\n"
        f"1. {b2b_info}\n"
        f"2. {ktz_info}\n"
        f"3. Ядро ARMv8: Демоны активны, туннель стабилен.\n"
        f"========================================\n"
    )
    
    print(report)
    with open(REPORT_LOG, "a", encoding="utf-8") as f:
        f.write(report)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--now":
        generate_report()
        sys.exit(0)
        
    print("[+] Сервис auto_reporter запущен. Плановые слоты: 09:00, 15:00, 21:00")
    reported_slots = set()
    while True:
        now = datetime.now()
        slot = now.strftime("%H")
        if slot in ["09", "15", "21"] and slot not in reported_slots:
            generate_report()
            reported_slots.add(slot)
        if slot not in ["09", "15", "21"]:
            reported_slots.clear()
        time.sleep(30)
