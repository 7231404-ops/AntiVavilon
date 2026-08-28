import os, requests

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
PRODUCT_URL = "https://claudecodeflow.gumroad.com/l/edfyd"

POST_TEXT = f"""🚀 **A18 OS: Соберите автономную бизнес-операционную систему за 1 день.**

Разработка архитектуры окончена. Мы официально перевели **A18 OS** из локального терминала в глобальный доступ.

**Что делает A18 OS?**
Это не очередная подборка промптов. Это архитектурный контур для связки агентов, базы данных, маршрутизации решений и автоматизации рутины на вашем устройстве (Local-First):

• 🤖 **Telegram Agents** — автономные ассистенты управления.
• 📊 **Executive Dashboard** — метрики в реальном времени.
• 🔀 **Decision Routing** — обработка сигналов и распределение задач.
• 🔒 **Local-First Architecture** — полный контроль над данными и инфраструктурой.

🏷️ **Первая волна (Early Adopter Price):** всего **$19** *(цена увеличится до $49 после первых 10 клиентов)*.

🔗 **Забрать свой комплект и запустить систему:**
👉 {PRODUCT_URL}

*A18 Systems — от идеи до глобального рынка за 1 шаг.* ⚡"""

def post_launch_announcement():
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("⚠️ Не заданы TELEGRAM_BOT_TOKEN или TELEGRAM_CHAT_ID в env!")
        return

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": POST_TEXT,
        "parse_mode": "Markdown",
        "disable_web_page_preview": False
    }

    try:
        res = requests.post(url, json=payload, timeout=10)
        data = res.json()
        if data.get("ok"):
            print("🚀 [A18 Publisher] Пост о запуске успешно опубликован агентом в Telegram!")
        else:
            print(f"❌ Ошибка публикации: {data.get("description")}")
    except Exception as e:
        print(f"❌ Ошибка соединения: {e}")

if __name__ == "__main__":
    post_launch_announcement()
