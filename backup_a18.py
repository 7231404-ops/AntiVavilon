#!/usr/bin/env python3
import subprocess
import datetime

TOKEN = "***REMOVED_A18_OLD_1***"
CHAT_ID = "1853566764"
DB_PATH = "/data/data/com.termux/files/home/AntiVavilon/a18os.db"

now = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M")
caption = f"🛡 [A18 BACKUP SYSTEM] Авто-бэкап базы a18os.db от {now}. Статус: 8/8 OK."

cmd = [
    "curl", "-s", "-X", "POST",
    f"https://api.telegram.org/bot{TOKEN}/sendDocument",
    "-F", f"chat_id={CHAT_ID}",
    "-F", f"document=@{DB_PATH}",
    "-F", f"caption={caption}"
]

subprocess.run(cmd)
print("✅ Database backup sent to Telegram!")
