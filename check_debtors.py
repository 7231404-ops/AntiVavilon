import requests, json, os

IIN = "680123350263"
BOT_TOKEN = ""  # Укажи токен Telegram-бота
CHAT_ID = ""    # Укажи свой Chat ID

def check_oip():
    url = f"https://aisoip.adilet.gov.kz/api/public/debtors/search?iin={IIN}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Linux; Android 10; Mobile) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Referer": "https://aisoip.adilet.gov.kz/"
    }
    
    try:
        r = requests.get(url, headers=headers, timeout=10)
        if r.status_code == 200:
            try:
                data = r.json()
                records = data.get("result", {}).get("records", []) if isinstance(data.get("result"), dict) else []
                
                if not records:
                    msg = "✅ *АИС ОИП:* Активных исполнительных производств в открытом доступе не найдено."
                else:
                    msg = f"🚨 *АИС ОИП:* Найдено записей: {len(records)}\n\n"
                    for rec in records:
                        csi = rec.get("executiveDoc", {}).get("csiName", "Не указан")
                        category = rec.get("categoryName", "Не указана")
                        msg += f"• *ЧСИ:* {csi}\n• *Категория:* {category}\n---\n"
                print(msg)
            except json.JSONDecodeError:
                print("ℹ️ Портал АИС ОИП защищен Cloudflare/Captcha. Прямой JSON-запрос перехвачен.")
        else:
            print(f"ℹ️ Статус АИС ОИП: {r.status_code}")
    except Exception as e:
        print(f" Ошибка сети: {e}")

if __name__ == '__main__':
    check_oip()
