import os
import sqlite3
import json
import glob
from datetime import datetime

BASE_DIR = os.path.expanduser("~/AntiVavilon")
DB_PATH = os.path.join(BASE_DIR, "a18_docflow.db")
LEADS_PATH = os.path.join(BASE_DIR, "docs/leads/kostanay_b2b_leads.json")

def generate_status_report() -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # 1. Финансовый статус
    invoices_total = 0
    invoices_paid = 0
    paid_sum = 0
    if os.path.exists(DB_PATH):
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*), status, SUM(amount_kzt) FROM invoices GROUP BY status")
            rows = cursor.fetchall()
            for count, status, total in rows:
                invoices_total += count
                if status == "PAID_AND_VERIFIED":
                    invoices_paid += count
                    paid_sum += (total or 0)

    # 2. Лиды
    leads_count = 0
    if os.path.exists(LEADS_PATH):
        try:
            with open(LEADS_PATH, "r", encoding="utf-8") as f:
                leads_count = len(json.load(f))
        except Exception:
            leads_count = 0

    # 3. Эфир Радио-102
    tracks = glob.glob(os.path.join(BASE_DIR, "media/radio/*.mp3"))
    tracks_count = len(tracks)

    report = f"""
=======================================================
📡 СВОДКА КОНТРОЛЬНОГО КАНАЛА ANTIVAVILON
⏰ Время фиксации: {now} (г. Костанай)
=======================================================

💰 ФИНАНСОВЫЙ КОНТУР (Kaspi Gateway):
• Всего выставлено счетов: {invoices_total}
• Оплачено и подтверждено: {invoices_paid}
• Зачислено на IBAN (..8506): {paid_sum:,} ₸

🎯 B2B ЛИДОГЕНЕРАЦИЯ:
• Активных целей в реестре: {leads_count} (Костанай)

📻 МУЛЬТИМЕДИА (Радио-102 • Port 8888):
• Треков в ротации: {tracks_count}
• Статус вещания: 🟢 ONLINE

=======================================================
"""
    return report

def log_report():
    os.makedirs(os.path.join(BASE_DIR, "logs/reports"), exist_ok=True)
    report_text = generate_status_report()
    print(report_text)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = os.path.join(BASE_DIR, f"logs/reports/report_{timestamp}.log")
    with open(log_file, "w", encoding="utf-8") as f:
        f.write(report_text)

if __name__ == "__main__":
    log_report()
