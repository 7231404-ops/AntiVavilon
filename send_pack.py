import os
import re
import requests

token = os.getenv("A18_BOT_TOKEN")
if not token:
    bashrc = os.path.expanduser("~/.bashrc")
    if os.path.exists(bashrc):
        with open(bashrc, "r", encoding="utf-8") as b:
            for line in b:
                if "A18_BOT_TOKEN=" in line:
                    token = line.split("=")[1].strip().strip('"').strip("'")

chat_id = None
log_path = os.path.expanduser("~/AntiVavilon/bot.log")
if os.path.exists(log_path):
    with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()
        m = re.findall(r"'chat':\s*\{'id':\s*([0-9]+)", content)
        if not m:
            m = re.findall(r"chat_id[=:\s]+([0-9]+)", content)
        if m:
            chat_id = m[-1]

if not chat_id:
    try:
        r = requests.get(f"https://api.telegram.org/bot{token}/getUpdates", timeout=5).json()
        if r.get("result"):
            chat_id = r["result"][-1]["message"]["chat"]["id"]
    except Exception:
        pass

if chat_id:
    file_path = os.path.expanduser("~/AntiVavilon/A18_MESH_EVIDENCE_PACK_v1.1_GOLD.tar.gz")
    sha_path = file_path + ".sha256"
    h = "UNKNOWN"
    if os.path.exists(sha_path):
        with open(sha_path, "r") as f:
            h = f.read().split()[0]
    
    with open(file_path, "rb") as doc:
        res = requests.post(
            f"https://api.telegram.org/bot{token}/sendDocument",
            data={
                "chat_id": chat_id,
                "caption": f"📦 EVIDENCE PACK v1.1 GOLD\nSHA-256: {h}\nСодержит: Baseline + VM-001 + GATES 01-12"
            },
            files={"document": doc},
            timeout=30
        )
    if res.status_code == 200:
        print(f"[✓] Архив успешно доставлен в чат {chat_id} (@A18_SYSTEMS_bot)!")
    else:
        print(f"[!] Ошибка отправки: {res.text}")
else:
    print("[!] Chat ID не найден. Отправьте команду /start боту @A18_SYSTEMS_bot в Telegram и запустите скрипт снова.")
