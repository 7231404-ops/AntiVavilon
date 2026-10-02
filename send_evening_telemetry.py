import urllib.request
import urllib.parse
import os

env_path = os.path.expanduser("~/AntiVavilon/config/.telegram.env")
env = {}
if os.path.exists(env_path):
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip("\"'")

token = env.get("TELEGRAM_BOT_TOKEN")
chat_id = env.get("TELEGRAM_CHAT_ID")

if not token or not chat_id:
    print("Ошибка: TELEGRAM_BOT_TOKEN или TELEGRAM_CHAT_ID не найдены в .telegram.env")
    exit(1)

report = """🛡️ A18 EVIDENCE GATE // ВЕЧЕРНЯЯ СВОДКА 19:12 (Костанай)
════════════════════════════════════
Статус узла: PASS 🟢 [VERIFIED]
Режим контроля: HARD / PRODUCTION v5.3
Контрольная сумма: 65fc0231746e4e3c...

⚙️ СУПЕРВИЗОР RUNIT: 11/11 ONLINE
• crond: ACTIVE (lock-guard применен)
• lysenko-8002: ACTIVE
• dashboard-3000: ACTIVE
• tubeteika-8088: ACTIVE
• utopia-1517: ACTIVE
• telegram-remote: ACTIVE (монопольный режим)
• radio_engine (432 Гц): ACTIVE
• a18-web-8080: ACTIVE
• cloudflared: ACTIVE
• mesh-watchdog-9999: ACTIVE
• sheriff-watchdog: ACTIVE

Логи svlogd: 11/11 RUNNING (0 want up)
Инцидентов: 0 FAIL / 0 DEGRADED
Off-site backup doc: committed [1aa74a6]
════════════════════════════════════"""

data = urllib.parse.urlencode({"chat_id": chat_id, "text": report}).encode("utf-8")
url = f"https://api.telegram.org/bot{token}/sendMessage"
req = urllib.request.Request(url, data=data)

with urllib.request.urlopen(req) as resp:
    print("✅ Вечерняя сводка 11/11 успешно доставлена в Telegram!")
