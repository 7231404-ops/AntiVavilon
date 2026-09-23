import os
import sqlite3
import time
import subprocess
import requests

DB_PATH = os.path.expanduser('~/AntiVavilon/data/mustang_depot.db')
ALERT_SCRIPT = os.path.expanduser('~/AntiVavilon/send_tg_alert.sh')
GATEWAY_URL = "http://localhost:3000/send"

def send_via_gateway(phone, message):
    try:
        r = requests.post(GATEWAY_URL, json={"phone": phone, "message": message}, timeout=10)
        if r.status_code == 200:
            return True
    except Exception:
        pass
    
    cli_cmd = f"bash $HOME/AntiVavilon/wa_gateway/send.sh '{phone}' '{message}' 2>/dev/null"
    res = subprocess.run(cli_cmd, shell=True)
    return res.returncode == 0

def process_queue():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    
    cur.execute("SELECT id, company_name, phone, message FROM b2b_queue WHERE status = 'ready_to_send'")
    tasks = cur.fetchall()
    
    if not tasks:
        print("Очередь пуста или нет сообщений со статусом ready_to_send.")
        conn.close()
        return

    sent_count = 0
    for task_id, name, raw_phone, msg in tasks:
        phone = raw_phone.strip("'\"")
        if phone.startswith("+7700000000"):
            print(f"⚠️ Пропуск тестового номера для {name} ({phone})")
            continue

        print(f"Отправка оффера: {name} ({phone})...")
        success = send_via_gateway(phone, msg)
        
        now = int(time.time())
        if success:
            cur.execute("UPDATE b2b_queue SET status = 'sent', sent_at = ? WHERE id = ?", (now, task_id))
            conn.commit()
            sent_count += 1
            print(f"✅ Доставлено: {name}")
            time.sleep(12)
        else:
            print(f"❌ Ошибка отправки: {name}")

    conn.close()

    if sent_count > 0 and os.path.exists(ALERT_SCRIPT):
        alert_text = (
            f"📤 <b>A18 B2B DISPATCHER // ОТПРАВКА ЗАВЕРШЕНА</b>\n\n"
            f"Успешно разослано офферов: <b>{sent_count}</b>\n"
            f"Контур переведен в режим ожидания входящих лидов."
        )
        subprocess.run(["bash", ALERT_SCRIPT, alert_text])

if __name__ == '__main__':
    process_queue()
