import os, json, requests

env = {}
if os.path.exists(".env"):
    for line in open(".env", encoding="utf-8"):
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            val = v.strip().replace("", "").replace('', "")
            env[k.strip()] = val

TOKEN = env.get("TELEGRAM_BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN")
CHAT = env.get("TELEGRAM_CHAT_ID") or os.getenv("TELEGRAM_CHAT_ID")

def get_donation_info():
    info = "💳 *ФОНД ПОДДЕРЖКИ РАЗРАБОТКИ A18 OS:*\n\n"
    info += "Поддержите независимую экосистему цифрового контроля ресурсов и нейро-медиа!\n\n"
    info += "• *Kaspi Pay:* `+7 (777) XXX-XX-XX` (Сергей Петрович)\n"
    info += "• *Crypto (USDT TRC20):* `TXXXXXXXXXXXXXXXXXXXXXXXXXXXXX`\n"
    info += "• *Telegram Stars:* Поддержка прямо в чате!\n\n"
    info += "🎁 *Каждый меценат получает:* Доступ к закрытому VIP-каналу с нейро-треками и B2B-аналитикой!"
    return info

def send_donation_panel():
    if TOKEN and CHAT:
        p = {"chat_id": CHAT, "text": get_donation_info(), "parse_mode": "Markdown"}
        try: requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", json=p, timeout=10)
        except: pass

if __name__ == "__main__":
    send_donation_panel()
    print("✅ [A18 Donation] Панель поддержки успешно сформирована!")
