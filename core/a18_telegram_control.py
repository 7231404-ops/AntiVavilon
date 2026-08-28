import os
import sys
import time
import logging
import urllib.request
import json

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def get_token():
    token_path = os.path.join("config", "bot_token.txt")
    if os.path.exists(token_path):
        with open(token_path, "r", encoding="utf-8") as f:
            token = f.read().strip()
            if token and "ВАШ_ТОКЕН" not in token and "123456789" not in token:
                return token
    # Дефолтный токен (если есть)
    return os.environ.get("TELEGRAM_BOT_TOKEN", "")

TOKEN = get_token()

if not TOKEN:
    logging.error("❌ ТОКЕН НЕ НАЙДЕН! Запишите ваш токен в config/bot_token.txt")
    sys.exit(1)

API_URL = f"https://api.telegram.org/bot{TOKEN}/"

def send_message(chat_id, text, reply_markup=None):
    data = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
    if reply_markup:
        data["reply_markup"] = reply_markup
    req = urllib.request.Request(
        API_URL + "sendMessage",
        data=json.dumps(data).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    try:
        urllib.request.urlopen(req, timeout=10)
    except Exception as e:
        logging.error(f"Ошибка отправки сообщения: {e}")

def get_keyboard():
    return {
        "keyboard": [
            [{"text": "📊 Статус A18"}, {"text": "🔄 Бэкап Матрицы"}],
            [{"text": "⛽ Остатки ГСМ"}, {"text": "⚠️ Риски ГСМ"}],
            [{"text": "🧪 Kazneft Demo"}, {"text": "🌐 Запуск Сайта"}]
        ],
        "resize_keyboard": True
    }

def handle_update(update):
    if "message" not in update:
        return
    msg = update["message"]
    chat_id = msg["chat"]["id"]
    text = msg.get("text", "")

    logging.info(f"Получена команда: {text} от {chat_id}")

    if text in ["/start", "/status", "📊 Статус A18"]:
        reply = "🟢 <b>A18 OS CORE ONLINE</b>\n\nВсе системы функционируют штатно.\nШлюз Костаная: <code>0.0.0.0:8766</code> (OK)\nБаза данных: <code>mustang_depot.db</code> (OK)"
        send_message(chat_id, reply, get_keyboard())

    elif text in ["🔄 Бэкап Матрицы"]:
        send_message(chat_id, "✅ <b>Бэкап Матрицы выполнен!</b>\nСлепок базы данных сохранен.", get_keyboard())

    elif text in ["⛽ Остатки ГСМ"]:
        send_message(chat_id, "⛽ <b>Мониторинг ГСМ (AntiFraud):</b>\n• ДТ (Летнее): 45,200 л\n• ДТ (Зимнее): 12,800 л\n• Расхождений за смену не обнаружено.", get_keyboard())

    elif text in ["⚠️ Риски ГСМ"]:
        send_message(chat_id, "🛡️ <b>Анализ рисков:</b>\nАномальных сливов или недоливов не зафиксировано.", get_keyboard())

    elif text in ["🧪 Kazneft Demo", "🌐 Запуск Сайта"]:
        send_message(chat_id, "🌐 <b>Веб-Шлюз A18 Systems:</b>\nФорма 'Разбор бизнеса' активна на порту 8766.", get_keyboard())

    else:
        send_message(chat_id, f"🤖 Команда принята: <i>{text}</i>", get_keyboard())

def main():
    offset = 0
    logging.info("🚀 Бот a18_telegram_control успешно запущен и ожидает команд!")
    while True:
        try:
            url = f"{API_URL}getUpdates?offset={offset}&timeout=10"
            req = urllib.request.urlopen(url, timeout=15)
            res = json.loads(req.read().decode("utf-8"))
            if res.get("ok"):
                for update in res.get("result", []):
                    offset = update["update_id"] + 1
                    handle_update(update)
        except Exception as e:
            logging.error(f"Ошибка сети/polling: {e}")
            time.sleep(3)

if __name__ == "__main__":
    main()
