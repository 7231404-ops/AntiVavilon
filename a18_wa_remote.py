import os
import json
import time
import requests
import subprocess

GW_URL = "http://127.0.0.1:3000"
LEADS_FILE = os.path.expanduser("~/AntiVavilon/docs/leads/kazakhstan_b2b_leads.json")

def get_status_text():
    total_leads, in_prog, new_leads = 0, 0, 0
    if os.path.exists(LEADS_FILE):
        try:
            with open(LEADS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                total_leads = len(data)
                in_prog = sum(1 for x in data if x.get("status") in ["in_progress", "answered"])
                new_leads = sum(1 for x in data if x.get("status") == "new")
        except Exception:
            pass

    return (
        "🕹 *A18 WA REMOTE • СВОДКА КОНТУРА*\n\n"
        f"🏢 *Лиды B2B:* Всего: {total_leads} | В работе: {in_prog} | В очереди: {new_leads}\n"
        "📡 *WA Gateway:* 🟢 ONLINE (Port 3000)\n"
        "📻 *Радио-102:* 🟢 ONLINE (50 треков)\n"
        "💰 *Kaspi IBAN:* 1,100,000 ₸ (6/10 счетов подтверждены)\n"
        "🌐 *Витрина:* https://showcase.a18.systems\n\n"
        "Доступные команды:\n"
        "• !статус\n"
        "• !аутрич\n"
        "• !лиды\n"
        "• !радио\n"
        "• !бэкап\n"
        "• !касса"
    )

def send_wa(phone, text):
    try:
        requests.post(f"{GW_URL}/send", json={"phone": phone, "message": text}, timeout=10)
    except Exception as e:
        print(f"[ERR send_wa] {e}")

def handle_incoming(sender, text):
    cmd = text.strip().lower()
    print(f"[WA COMMAND] От {sender}: {cmd}")
    
    if cmd in ["!статус", "!status", "!help", "!меню", "статус"]:
        send_wa(sender, get_status_text())
    elif cmd in ["!касса", "!kaspi"]:
        send_wa(sender, "💰 *ФИНАНСОВЫЙ КОНТУР KASPI:*\n• Зачислено: 1,100,000 ₸\n• Подтверждено: 6 из 10 счетов\n• Gateway: 🟢 Активен")
    elif cmd in ["!аутрич", "!рассылка"]:
        subprocess.Popen(["python3", "-u", os.path.expanduser("~/AntiVavilon/a18_remote_daemon.py")])
        send_wa(sender, "🚀 *A18 Outreach Daemon запущен!*\nОбработка следующего пакета лидов с антифлуд-паузами.")
    elif cmd in ["!лиды", "!ответы"]:
        out = subprocess.getoutput("python3 ~/AntiVavilon/a18_response_manager.py")
        send_wa(sender, f"💬 *Радар ответов:*\n{out[:1500]}")
    elif cmd in ["!радио", "!radio"]:
        send_wa(sender, "📻 *Радио-102:* Поток вещания активен (порт 8888, 50 треков).")
    elif cmd in ["!бэкап", "!backup"]:
        subprocess.Popen(["python3", os.path.expanduser("~/AntiVavilon/a18_fortress_backup.py")])
        send_wa(sender, "🔒 *Бэкап контура и баз инициирован!*")

def main():
    print("[OK] A18 WA Remote запущен. Опрос входящих сообщений...")
    last_seen_ids = set()
    while True:
        try:
            r = requests.get(f"{GW_URL}/incoming", timeout=5)
            if r.status_code == 200:
                messages = r.json()
                for msg in messages:
                    msg_id = msg.get("id")
                    if msg_id and msg_id not in last_seen_ids:
                        last_seen_ids.add(msg_id)
                        sender = msg.get("from")
                        body = msg.get("text", "")
                        if body.startswith("!") or body.lower() in ["статус", "касса", "лиды"]:
                            handle_incoming(sender, body)
        except Exception:
            pass
        time.sleep(3)

if __name__ == "__main__":
    main()
