#!/usr/bin/env python3
import time
import json
import urllib.request
import urllib.parse
from pathlib import Path

import sys
from pathlib import Path
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from commercial.slavic_matrix.artifact_issuer import ArtifactIssuer
from commercial.gateway.config import CONFIG
from commercial.gateway.order_manager import mark_paid
from commercial.gateway.certificate_renderer import CertificateRenderer
from commercial.gateway.logger import logger

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
ENV_FILE = ROOT_DIR / ".control_channel.env"

# Чтение токена бота
TOKEN = ""
if ENV_FILE.exists():
    for line in ENV_FILE.read_text().splitlines():
        if line.startswith("TELEGRAM_BOT_TOKEN="):
            TOKEN = line.split("=", 1)[1].strip().strip('"').strip("'")

if not TOKEN:
    raise RuntimeError("TELEGRAM_BOT_TOKEN не найден в .control_channel.env")

API_URL = f"https://api.telegram.org/bot{TOKEN}"
issuer = ArtifactIssuer()
renderer = CertificateRenderer()

def tg_call(method, payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{API_URL}/{method}",
        data=data,
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode())
    except Exception as e:
        logger.error(f"TG_ERROR: {e}")
        return None

def send_message(chat_id, text, reply_markup=None):
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "Markdown"
    }
    if reply_markup:
        payload["reply_markup"] = reply_markup
    return tg_call("sendMessage", payload)

def send_document(chat_id, file_path, caption):
    boundary = "----WebKitFormBoundaryA18Core"
    body = bytearray()
    
    # chat_id
    body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{chat_id}\r\n".encode())
    # caption
    body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n{caption}\r\n".encode())
    # document
    file_bytes = Path(file_path).read_bytes()
    filename = Path(file_path).name
    body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"document\"; filename=\"{filename}\"\r\nContent-Type: image/svg+xml\r\n\r\n".encode())
    body.extend(file_bytes)
    body.extend(f"\r\n--{boundary}--\r\n".encode())

    req = urllib.request.Request(
        f"{API_URL}/sendDocument",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}
    )
    try:
        with urllib.request.urlopen(req, timeout=40) as resp:
            return json.loads(resp.read().decode())
    except Exception as e:
        logger.error(f"SEND_DOC_ERROR: {e}")
        return None

def handle_update(update):
    message = update.get("message", {})
    chat_id = message.get("chat", {}).get("id")
    text = (message.get("text") or "").strip()

    if not chat_id or not text:
        return

    # Команда /start
    if text == "/start":
        msg = (
            "🏛 *A18 SOVEREIGN MATRIX: СЕРТИФИКАЦИЯ ИМЕНИ*\n\n"
            "Отправьте ваше славянское или родовое имя (например: *Сергей* или *Ярослав*).\n"
            "Узел произведет расчет по матрице Буквицы и сороковому счету."
        )
        send_message(chat_id, msg)
        return

    # Админская команда подтверждения оплаты: /confirm_SEAL
    if text.startswith("/confirm_"):
        seal = text.replace("/confirm_", "").strip()
        if mark_paid(seal):
            cert_path = renderer.render(seal)
            send_document(chat_id, cert_path, f"📜 *Паспорт Артефакта 0+0=1 активирован!*\nПломба: `{seal[:16]}...`")
            send_message(chat_id, "✅ Статус переведен в `PAID`. Средства учтены в казне узла.")
        else:
            send_message(chat_id, "❌ Ошибка: пломба не найдена.")
        return

    # Обработка имени клиента
    name = text.split()[0].capitalize()
    order = issuer.issue_passport(name, 5000)
    seal = order["seal"]
    analysis = order["analysis"]
    short_seal = seal[:16]

    # Ссылка на Kaspi
    kaspi_comment = urllib.parse.quote(f"A18-{short_seal[:8]}")
    kaspi_url = f"https://kaspi.kz/pay/{CONFIG.kaspi_phone}?amount=5000&comment={kaspi_comment}"

    reply_text = (
        f"⚡️ *ЭКСПРЕСС-АНАЛИЗ ИМЕНИ:* `{name}`\n"
        f"• Буквица: `{analysis['bukvy_chain']}`\n"
        f"• Славянская мера: *{analysis['slavic_measure']}*\n"
        f"• Числовой корень (Коло): *{analysis['root_value']}*\n\n"
        f"🔐 Ордер: `#{order['order_id']}`\n"
        f"Пломба SHA-256: `{short_seal}...`\n\n"
        f"Для выпуска официального векторного паспорта с вечной фиксацией в реестре оплатите *5 000 KZT*."
    )

    markup = {
        "inline_keyboard": [
            [{"text": "💳 Оплатить 5 000 KZT через Kaspi", "url": kaspi_url}],
            [{"text": "⚡️ Подтвердить оплату (Тест)", "callback_data": f"pay_{short_seal}"}]
        ]
    }

    send_message(chat_id, reply_text, reply_markup=markup)

def main():
    offset = 0
    print("[A18 SHOWCASE] Бот витрины слушает эфир...")
    while True:
        res = tg_call("getUpdates", {"offset": offset, "timeout": 20})
        if res and res.get("ok"):
            for update in res.get("result", []):
                offset = update["update_id"] + 1
                try:
                    handle_update(update)
                except Exception as e:
                    logger.error(f"UPDATE_PROC_ERR: {e}")
        time.sleep(1)

if __name__ == "__main__":
    main()
