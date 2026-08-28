import json
import requests
import time
from pathlib import Path

BASE = Path.home() / "AntiVavilon"
OUTREACH_FILE = BASE / "docs/outreach/kostanay_outreach.json"
WA_API = "http://127.0.0.1:3000/send"

def main():
    with open(OUTREACH_FILE, "r", encoding="utf-8") as f:
        contacts = json.load(f)

    for c in contacts:
        phone = c.get("phone", "").replace("+", "")
        message = c.get("message", "")
        if not phone or not message:
            continue
        print(f"Отправляю на {phone}...")
        try:
            resp = requests.post(WA_API, json={"phone": phone, "message": message}, timeout=15)
            if resp.status_code == 200:
                print(f"✅ {c['company']}: отправлено")
            else:
                print(f"❌ {c['company']}: ошибка {resp.status_code} {resp.text[:200]}")
        except Exception as e:
            print(f"❌ {c['company']}: {e}")
        time.sleep(3)

if __name__ == "__main__":
    main()
