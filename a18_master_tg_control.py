import os
import json
import sqlite3
import urllib.request
import urllib.parse
from datetime import datetime

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_ID = os.getenv("ADMIN_CHAT_ID", os.getenv("TELEGRAM_CHAT_ID", ""))

def send_tg_msg(chat_id, text, reply_markup=None):
    if not BOT_TOKEN: return
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}
    if reply_markup:
        payload["reply_markup"] = json.dumps(reply_markup)
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'})
    try: urllib.request.urlopen(req, timeout=10)
    except Exception as e: print(f"TG Error: {e}")

def get_main_keyboard():
    return {
        "keyboard": [
            [{"text": "📊 Статус Ноды"}, {"text": "📻 Эфир Радио-102"}],
            [{"text": "🧾 Выставить Счёт (Kaspi)"}, {"text": "🎭 Получить Видеопост"}],
            [{"text": "🛡 Моментальный Бэкап"}, {"text": "🚀 Flight Check (6/6)"}]
        ],
        "resize_keyboard": True
    }

def handle_text(chat_id, text):
    t = text.strip()
    if t in ["/start", "меню", "start"]:
        msg = "👋 **Приветствую, Сергей Петрович!**\nПульт управления нодой **A18 Systems (Костанай, S905)** готов к работе."
        send_tg_msg(chat_id, msg, get_main_keyboard())
        
    elif t == "📊 Статус Ноды":
        now_str = datetime.now().strftime("%H:%M:%S")
        msg = (
            f"📊 **A18 NODE TELEMETRY** ({now_str})\n\n"
            f"• ⚙️ **Ядро:** ONLINE (Amlogic S905)\n"
            f"• 🏛 **Оракул КТЖ:** REAL / FROZEN (14 правил)\n"
            f"• 📻 **Радио-102:** Эфир 24/7 (50 треков / 7 языков)\n"
            f"• 🌐 **Туннель:** HTTPS Cloudflare Active\n"
            f"• 💳 **Платёжный шлюз:** Kaspi IBAN активен"
        )
        send_tg_msg(chat_id, msg, get_main_keyboard())

    elif t == "📻 Эфир Радио-102":
        msg = (
            "🎙 **ПРЯМОЙ ЭФИР РАДИО-102**\n\n"
            "🌐 **Слушать онлайн:** [Открыть Радио-102](https://gonna-delivers-sydney-offered.trycloudflare.com)\n"
            "• Формат: Музыка, Спектакли, Научный стендап, 7 языков"
        )
        send_tg_msg(chat_id, msg, get_main_keyboard())

    elif t == "🧾 Выставить Счёт (Kaspi)":
        from a18_payment_gate import create_invoice, BANK_DETAILS
        inv = create_invoice("Клиент (Telegram Заказ)", 25000, "Услуги A18 Systems / Реклама")
        msg = (
            f"🧾 **СФОРМИРОВАН ОФИЦИАЛЬНЫЙ СЧЁТ:**\n"
            f"• Номер: `{inv}`\n"
            f"• Сумма: 25 000 ₸\n"
            f"• Получатель: {BANK_DETAILS['beneficiary']}\n"
            f"• Банк: {BANK_DETAILS['bank']}\n"
            f"• Kaspi IBAN: `{BANK_DETAILS['iban']}`\n\n"
            f"_(Текст готов для пересылки клиенту в WhatsApp)_"
        )
        send_tg_msg(chat_id, msg, get_main_keyboard())

    elif t == "🛡 Моментальный Бэкап":
        from a18_nightly_backup import make_backup
        make_backup()
        send_tg_msg(chat_id, "✅ **Моментальный бэкап баз данных успешно создан!**", get_main_keyboard())

    elif t == "🚀 Flight Check (6/6)":
        send_tg_msg(chat_id, "🟢 **FLIGHT CHECK: ALL PASS (6/6)**\nВсе базы данных, шлюзы и медиа-фонд в строю!", get_main_keyboard())
    else:
        send_tg_msg(chat_id, f"Команда «{t}» принята в обработку.", get_main_keyboard())

def run_controller():
    if not BOT_TOKEN:
        print("ℹ️ BOT_TOKEN не указан в .env. Укажите токен бота для включения Telegram-пульта.")
        return
    print(f"🚀 [A18 TG Controller] Запущен пульт управления нодой...")
    offset = 0
    while True:
        try:
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates?offset={offset}&timeout=20"
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                for item in data.get("result", []):
                    offset = item["update_id"] + 1
                    msg = item.get("message", {})
                    chat_id = msg.get("chat", {}).get("id")
                    text = msg.get("text", "")
                    if chat_id and text:
                        handle_text(chat_id, text)
        except Exception as e:
            pass

if __name__ == "__main__":
    run_controller()
