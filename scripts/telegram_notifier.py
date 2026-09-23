import os
import urllib.request
import urllib.parse
import json
import sys

# ============================================================
# НАСТРОЙКИ TELEGRAM (Замените значения на ваши реальные данные)
# ============================================================
# Токен получается у @BotFather в Telegram
BOT_TOKEN = os.getenv("BOT_TOKEN", "")

# ID вашего личного чата или группы (можно узнать у @userinfobot)
CHAT_ID = os.getenv("CHAT_ID", "")
# ============================================================

def send_telegram_notification(lead_id, name, phone, is_new=True, time_str=""):
    """
    Отправляет форматированное сообщение о лиде в Telegram.
    Использует стандартную библиотеку urllib (без сторонних зависимостей).
    """
    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE" or CHAT_ID == "YOUR_CHAT_ID_HERE":
        print("[ТЕЛЕГРАМ] Пропуск отправки: не заполнены BOT_TOKEN или CHAT_ID.")
        return False

    # Формируем заголовок в зависимости от новизны заявки
    if is_new:
        header = "🚀 <b>НОВАЯ ЗАЯВКА (MUSTANG DEPOT)</b>"
    else:
        header = "🔄 <b>ПОВТОРНОЕ ОБРАЩЕНИЕ КЛИЕНТА</b>"

    # Тело сообщения с поддержкой HTML-разметки
    text = (
        f"{header}\n\n"
        f"<b>Номер заявки:</b> #{lead_id}\n"
        f"<b>Клиент:</b> {name}\n"
        f"<b>Телефон:</b> <code>{phone}</code>\n"
        f"<b>Время фиксации:</b> {time_str or 'Только что'}\n"
        f"<b>Статус:</b> В обработке"
    )

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "HTML"
    }

    try:
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            if response.status == 200:
                print(f"[ТЕЛЕГРАМ] Уведомление по лиду #{lead_id} успешно доставлено.")
                sys.stdout.flush()
                return True
    except Exception as err:
        print(f"[ТЕЛЕГРАМ ОШИБКА] Не удалось доставить сообщение: {err}")
        sys.stdout.flush()
        return False

if __name__ == "__main__":
    # Тестовый запуск из командной строки
    print("[ТЕСТ] Отправка проверочного сообщения...")
    send_telegram_notification(
        lead_id=999,
        name="Давыдов Сергей Петрович",
        phone="+77785604142",
        is_new=True,
        time_str="2026-09-10 16:45:00 UTC"
    )
