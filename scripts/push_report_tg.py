#!/usr/bin/env python3
import os, glob, json, urllib.request

TOKEN_FILE = os.path.expanduser("~/AntiVavilon/data/bot_token.txt")
CHAT_ID = "1853566764"
REPORTS_DIR = os.path.expanduser("~/AntiVavilon/reports")

if not os.path.exists(TOKEN_FILE):
    print("❌ bot_token.txt не найден")
    exit(1)

with open(TOKEN_FILE, "r", encoding="utf-8") as f:
    token = f.read().strip()

files = sorted(glob.glob(os.path.join(REPORTS_DIR, "report_*.txt")))
if not files:
    print("❌ Файлы отчетов в папке reports не найдены")
    exit(1)

target = files[-1]
with open(target, "r", encoding="utf-8") as f:
    body = f.read().strip()

msg = f"📊 <b>АНТИВАВИЛОН // РЕГЛАМЕНТНЫЙ ОТЧЕТ УЗЛА</b>\n<pre>{body}</pre>"

url = f"https://api.telegram.org/bot{token}/sendMessage"
payload = {"chat_id": CHAT_ID, "text": msg, "parse_mode": "HTML"}
req = urllib.request.Request(
    url,
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

try:
    with urllib.request.urlopen(req, timeout=10) as resp:
        if resp.status == 200:
            print(f"✅ Успешно доставлен: {os.path.basename(target)}")
except Exception as e:
    print(f"❌ Ошибка отправки: {e}")
