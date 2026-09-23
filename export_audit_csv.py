import os
import csv
import sqlite3
import datetime
import subprocess

BASE_DIR = os.path.expanduser('~/AntiVavilon')
DB_PATH = os.path.join(BASE_DIR, 'mustang_depot.db')
CSV_PATH = os.path.join(BASE_DIR, 'data/audit_report_24h.csv')
TOKEN = "***REMOVED_A18_OLD_1***"
ADMIN_ID = "1853566764"

os.makedirs(os.path.dirname(CSV_PATH), exist_ok=True)

def export_audit_to_csv():
    if not os.path.exists(DB_PATH):
        return

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Выбираем записи за последние 24 часа
    cur.execute("""
        SELECT id, timestamp, action, details, result 
        FROM admin_actions 
        WHERE datetime(timestamp) >= datetime('now', '-1 day')
        ORDER BY id DESC
    """)
    rows = cur.fetchall()
    conn.close()

    if not rows:
        print("ℹ️ Нет записей аудита за последние 24 часа.")
        return

    with open(CSV_PATH, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['ID', 'Timestamp_UTC', 'Action', 'Details', 'Result'])
        writer.writerows(rows)

    today = datetime.date.today().isoformat()
    cmd = [
        "curl", "-s", "-X", "POST",
        f"https://api.telegram.org/bot{TOKEN}/sendDocument",
        "-F", f"chat_id={ADMIN_ID}",
        "-F", f"document=@{CSV_PATH}",
        "-F", f"caption=📜 <b>Журнал аудита действий (24ч) | {today}</b>",
        "-F", "parse_mode=HTML"
    ]
    subprocess.run(cmd)
    print("✅ CSV-отчет аудита сформирован и отправлен.")

if __name__ == "__main__":
    export_audit_to_csv()
