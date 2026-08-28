import os
import requests

env_vars = {}
if os.path.exists(".env"):
    with open(".env", "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                env_vars[k.strip()] = v.strip().strip("\"'")

token = env_vars.get("TELEGRAM_BOT_TOKEN") or env_vars.get("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN")
chat_id = env_vars.get("TELEGRAM_CHAT_ID") or env_vars.get("CHAT_ID") or os.getenv("TELEGRAM_CHAT_ID")

print(f"🔍 Найден токен: {token[:10]}..." if token else "❌ Токен НЕ найден")
print(f"🔍 Найден Chat ID: {chat_id}" if chat_id else "❌ Chat ID НЕ найден")

if token and chat_id:
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    text = (
        "🚀 *A18 OS: Соберите автономную бизнес-операционную систему за 1 день.*\n\n"
        "Разработка окончена. Продукт переведен в глобальный доступ!\n\n"
        "• 🤖 *Telegram Agents* — автономные ассистенты\n"
        "• 📊 *Executive Dashboard* — метрики в реальном времени\n"
        "• 🔀 *Decision Routing* — маршрутизация решений\n"
        "• 🔒 *Local-First Architecture* — полный контроль\n\n"
        "🏷️ *Early Adopter Price:* $19\n"
        "🔗 *Запустить систему:* https://claudecodeflow.gumroad.com/l/edfyd"
    )
    res = requests.post(url, json={"chat_id": chat_id, "text": text, "parse_mode": "Markdown"})
    print("Результат отправки:", res.json())
else:
    print("⚠️ Проверьте наличие ключей в файле .env")
