import os, time, requests, subprocess, json

TOKEN = "REDACTED_TG_TOKEN"
ALLOWED_CHAT = 1853566764
URL = f"https://api.telegram.org/bot{TOKEN}"
AI_URL = "http://127.0.0.1:9007/v1/chat/completions"

def get_updates(offset=None):
    try:
        r = requests.get(f"{URL}/getUpdates", params={"offset": offset, "timeout": 20}, timeout=25)
        return r.json().get("result", [])
    except:
        return []

def send_msg(text):
    try:
        requests.post(f"{URL}/sendMessage", data={"chat_id": ALLOWED_CHAT, "text": text, "parse_mode": "HTML"})
    except:
        pass

def ask_ai(user_text):
    payload = {
        "model": "a18-sovereign-deepseek-v3",
        "messages": [
            {"role": "user", "content": user_text}
        ]
    }
    try:
        r = requests.post(AI_URL, json=payload, timeout=10)
        if r.status_code == 200:
            res_data = r.json()
            return res_data["choices"][0]["message"]["content"].strip()
    except Exception:
        pass
    return "Командир, канал :9007 кратковременно занят. Квартет держит строй. Повторите запрос."

offset = None
while True:
    updates = get_updates(offset)
    for u in updates:
        offset = u["update_id"] + 1
        msg = u.get("message", {})
        if msg.get("chat", {}).get("id") != ALLOWED_CHAT:
            continue
        text = msg.get("text", "").strip()

        if text == "/status":
            subprocess.run("bash /data/data/com.termux/files/home/AntiVavilon/scripts/daily_report.sh", shell=True)
        elif text == "/ping":
            send_msg("🟢 Kostanay TCH-20 на связи. Квартет в строю, Сергей Петрович.")
        elif text == "/restart":
            subprocess.run("bash /data/data/com.termux/files/home/AntiVavilon/scripts/keepalive_gate.sh", shell=True)
            send_msg("🔄 Супервизор выполнил проверку и перезапуск сервисов.")
        elif text:
            reply = ask_ai(text)
            send_msg(reply)
    time.sleep(1)
