#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re

FLOW_TRIGGER = re.compile(r"\bFLOW\b|ФЛОУ", re.I)
FLOW_PAYLOAD_TEXT = """Готово. Вот связка 1 мысль → 5 постов за 30 сек:

1. Reels Script (хук 2 сек)
2. Carousel (3-5 слайдов)
3. FB Post (с CTA)
4. Stories (опрос+вопрос)
5. Hook (первая строка)

Шаблон промпта: 'Возьми мысль [___] и разложи на 5 форматов без воды, тон: эксперт B2B, CTA: пиши FLOW'

Сохрани это сообщение. На каком этапе зависаешь чаще: 1/2/3/4/5?

💡 Нужен полный автономный комплект (промпт-шаблоны + скрипт авто-нарезки видео без платных сервисов)?
Оформить доступ к базе: /buy_flow (5 000 ₸)"""

import os
from pathlib import Path
import sys
import time
import json
import sqlite3
import logging
import urllib.request
import urllib.parse
from datetime import datetime

import socket as _sock
# Termux/Android: urlopen(timeout=) не срабатывает на long polling getUpdates.
# Глобальный socket-таймаут гарантирует возврат за 15 сек.
_sock.setdefaulttimeout(15)
# Termux/Android: IPv6 до api.telegram.org висит 15-30s. Форсим IPv4.
_orig_gai = _sock.getaddrinfo
def _gai_ipv4(host, port, family=0, type=0, proto=0, flags=0):
    return _orig_gai(host, port, _sock.AF_INET, type, proto, flags)
_sock.getaddrinfo = _gai_ipv4


BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ENV_FILE = os.path.join(BASE_DIR, "config", "gumroad.env")
LOG_FILE = os.path.join(BASE_DIR, "var", "logs", "telegram_poller.log")
DB_PATH = os.path.join(BASE_DIR, "data", "tch20_ledger.db")
EVIDENCE_FILE = os.path.join(os.path.expanduser("~/AntiVavilon"), "evidence_report.json")

os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("A18_SALES_POLLER")

def load_env_token():
    if not os.path.exists(ENV_FILE):
        logger.error(f"Файл окружения {ENV_FILE} не найден.")
        return None
    with open(ENV_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.startswith("TELEGRAM_TOKEN="):
                val = line.split("=", 1)[1].strip()
                return val.strip("\"'")
    return None

BOT_TOKEN = load_env_token()
if not BOT_TOKEN:
    logger.critical("TELEGRAM_BOT_TOKEN не обнаружен в .env. Аварийный останов.")
    sys.exit(1)

API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

def api_call(method, payload=None, timeout=35):
    try:
        import requests
    except ImportError:
        logger.error("requests не установлен")
        return None
    url = f"{API_URL}/{method}"
    import time as _t
    _s = _t.time()
    try:
        r = requests.post(url, json=payload or {}, timeout=(30, min(timeout, 15)))
        _el = _t.time() - _s
        if _el > 10.0:
            logger.warning(f"{method}: очень медленный {_el:.1f}s")
        return r.json()
    except Exception as e:
        _el = _t.time() - _s
        logger.error(f"Ошибка API Telegram ({method}) за {_el:.1f}s: {type(e).__name__}: {e}")
        return None

def send_msg(chat_id, text):
    return api_call("sendMessage", {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "Markdown"
    })


def send_audio_artifact(chat_id):
    audio_dir = os.path.expanduser("~/AntiVavilon/content/audio")
    import glob, hashlib
    files = sorted(glob.glob(os.path.join(audio_dir, "kst-lore-*.mp3")))
    if not files:
        return send_msg(chat_id, "⚠️ Артефакты лора в узле пока не обнаружены.")
    latest = files[-1]
    art_id = os.path.basename(latest).replace(".mp3", "")
    caption = f"🏛 *{art_id.upper()}* // АВТОНОМНЫЙ ХРОНОТОП\n📍 Узел: Костанай (HTTP/8088)\n⚡ Инвариант: `0 + 0 = 1`"
    
    boundary = "----FormBoundary" + hashlib.md5(str(time.time()).encode()).hexdigest()
    lines = [
        f"--{boundary}".encode(),
        b"Content-Disposition: form-data; name=\"chat_id\"",
        b"",
        str(chat_id).encode(),
        f"--{boundary}".encode(),
        b"Content-Disposition: form-data; name=\"caption\"",
        b"",
        caption.encode("utf-8"),
        f"--{boundary}".encode(),
        b"Content-Disposition: form-data; name=\"parse_mode\"",
        b"",
        b"Markdown",
        f"--{boundary}".encode(),
        f"Content-Disposition: form-data; name=\"audio\"; filename=\"{os.path.basename(latest)}\"".encode(),
        b"Content-Type: audio/mpeg",
        b""
    ]
    with open(latest, "rb") as af:
        audio_bytes = af.read()
    body = b"\r\n".join(lines) + b"\r\n" + audio_bytes + b"\r\n" + f"--{boundary}--\r\n".encode()
    req = urllib.request.Request(
        f"{API_URL}/sendAudio",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            res = json.loads(resp.read().decode("utf-8"))
            if res.get("ok"):
                ev_path = os.path.expanduser("~/AntiVavilon/data/evidence_lore.jsonl")
                os.makedirs(os.path.dirname(ev_path), exist_ok=True)
                with open(ev_path, "a", encoding="utf-8") as ev:
                    ev.write(json.dumps({
                        "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
                        "id": art_id,
                        "chat_id": chat_id,
                        "dispatch": "ok"
                    }, ensure_ascii=False) + "\n")
                logger.info(f"Артефакт {art_id} успешно передан в чат {chat_id}")
            return res
    except Exception as e:
        logger.error(f"Ошибка передачи аудио {art_id}: {e}")
        return send_msg(chat_id, f"⚠️ Ошибка передачи файла: {e}")


def handle_check_bin(chat_id, text):
    parts = text.strip().split()
    if len(parts) < 2:
        return send_msg(chat_id, "⚠️ Укажите БИН для скоринга:\nПример: `/check 010340000270`")
    bin_clean = parts[1].strip()
    if len(bin_clean) != 12 or not bin_clean.isdigit():
        return send_msg(chat_id, "❌ *Ошибка:* БИН должен содержать ровно 12 цифр.")
    try:
        sys.path.append(os.path.expanduser("~/AntiVavilon/scripts"))
        from check_counterparty import LOCAL_RISK_REGISTRY
        if bin_clean in LOCAL_RISK_REGISTRY:
            info = LOCAL_RISK_REGISTRY[bin_clean]
            report = (
                f"🚩 *СТАТУС: ВЫСОКИЙ РИСК (КРАСНЫЙ)*\n\n"
                f"🏢 *Организация:* {info['name']}\n"
                f"💸 *Общий долг КГД:* `{info['debt']:,} KZT`\n"
                f"📌 *Основной долг:* `{info['main']:,} KZT`\n"
                f"⚠️ *Фактор риска:* {info['reason']}\n\n"
                f"⛔ *Рекомендация:* Запрет авансирования. Счета блокируются инкассо."
            )
        else:
            report = (
                f"✅ *СТАТУС: ЧИСТЫЙ / БЕЗ БЛОКИРОВОК (ЗЕЛЁНЫЙ)*\n\n"
                f"БИН `{bin_clean}` в публичном реестре критических должников КГД не числится.\n"
                f"_Рекомендуется контрольная выписка из лицевого счёта перед сделкой._"
            )
    except Exception as e:
        report = f"⚠️ Ошибка проверки контрагента: {e}"
    send_msg(chat_id, report)

def handle_list(chat_id=None):
    csv_path = os.path.expanduser("~/AntiVavilon/data/sales_clean.csv")
    total_rev = 0
    total_tr = 0
    cnt = 0
    recent_items = []

    if os.path.exists(csv_path):
        import csv
        with open(csv_path, "r", encoding="utf-8") as f:
            reader = list(csv.DictReader(f))
            cnt = len(reader)
            for row in reader:
                try:
                    price = int(float(row.get("price_kzt", 0)))
                    tr = int(float(row.get("treasury_15_pct", 0)))
                    total_rev += price
                    total_tr += tr
                except Exception:
                    pass
            recent_items = reader[-5:]

    lines = [
        "💰 РЕЕСТР СДЕЛОК // CITADEL A18",
        f"• Всего ордеров: {cnt}",
        f"• Оборот: {total_rev:,} KZT",
        f"• Фонд Казны (15%): {total_tr:,} KZT",
        "",
        "Последние поступления:"
    ]
    for itm in recent_items:
        pid = itm.get("purchase_id", "")
        name = itm.get("item_name", "")
        try:
            val = int(float(itm.get("price_kzt", 0)))
        except Exception:
            val = 0
        lines.append(f"• {pid} | {name}: {val:,} KZT")

    msg = "\n".join(lines)
    return msg


def handle_status():
    uptime = time.strftime("%Y-%m-%d %H:%M:%S")
    facts, root_hash = "N/A", "N/A"
    if os.path.exists(EVIDENCE_FILE):
        try:
            with open(EVIDENCE_FILE, "r", encoding="utf-8") as f:
                d = json.load(f)
                facts = len(d.get("facts", []))
                root_hash = d.get("integrity", {}).get("latest_hash", "0"*64)[:16]
        except Exception:
            pass
    return (
        "🛡 *СТАТУС УЗЛА CITADEL A18.SYSTEMS*\n"
        "------------------------------------\n"
        f"• Время ядра: `{uptime}`\n"
        f"• Инцидентов в реестре: `{facts}` (ст. Костанай)\n"
        f"• Корень цепи SHA-256: `{root_hash}...`\n"
        "• Модуль: `A18SalesBot Gateway`\n"
        "• Статус: *ONLINE / ACTIVE*"
    )

def handle_acts():
    return (
        "📑 *ЮРИДИЧЕСКИЕ АКТЫ A18*\n"
        "------------------------------------\n"
        "• ACT-EV-010: Зафиксирован (ТЧ-20 ст. Костанай)\n"
        "• Сумма предотвращенного ущерба: 133,676.80 KZT\n"
        "• Фонд Казны A18 (15%): 20,051.52 KZT\n"
        "• Статус: Подписан локальной ЭЦП узла"
    )

def main():
    logger.info("A18SalesBot поллер инициализирован. Запуск loop getUpdates...")
    offset = 0
    backoff = 2

    while True:
        try:
            updates = api_call("getUpdates", {"offset": offset, "timeout": 0}, timeout=10)
            if not updates:
                logger.warning(f"getUpdates вернул None, retry {backoff}s")
                time.sleep(backoff)
                backoff = min(backoff * 2, 30)
                continue
            if not updates.get("ok"):
                desc = updates.get("description", "?")
                logger.warning(f"getUpdates not ok: {desc}, retry {backoff}s")
                time.sleep(backoff)
                backoff = min(backoff * 2, 30)
                continue

            backoff = 2
            if not updates.get("result"):
                time.sleep(1)
                continue
            for item in updates.get("result", []):
                offset = item["update_id"] + 1
                msg = item.get("message")
                if not msg:
                    continue

                chat_id = msg["chat"]["id"]
                text = (msg.get("text") or "").strip()
                logger.info(f"Входящий текст: [{text}]")
                if FLOW_TRIGGER.search(text):
                    send_msg(chat_id, FLOW_PAYLOAD_TEXT)
                    continue


                if text == "/start":
                    welcome = (
                        "🏛 *Citadel A18: Коммерческий контур*\n"
                        "------------------------------------\n"
                        "Доступные команды:\n"
                        "/list — Боевой реестр сделок и Казна\n"
                        "/acts — Реестр юридических актов\n"
                        "/status — Состояние и целостность узла\n"
                        "/ping — Проверка связи\n/artifact — Передача сакрального аудио-хронотопа"
                    )
                    send_msg(chat_id, welcome)
                elif text == "/buy_flow":
                    order_id = f"ORD-{int(time.time())}"
                    msg = (
                        f"💳 ОФОРМЛЕНИЕ ЗАКАЗА {order_id}\n\n"
                        "• Комплект: «Контент-конвейер A18 (FLOW Kit)»\n"
                        "• Сумма к оплате: 5 000 KZT\n"
                        "• Фонд Казны A18 (15%): 750 KZT\n\n"
                        "Для подтверждения оплаты напишите: @Davydov_SP"
                    )
                    api_call("sendMessage", {"chat_id": chat_id, "text": msg})
                    try:
                        import csv
                        csv_file = os.path.expanduser("~/AntiVavilon/data/sales_clean.csv")
                        os.makedirs(os.path.dirname(csv_file), exist_ok=True)
                        with open(csv_file, "a", encoding="utf-8", newline="") as cf:
                            writer = csv.writer(cf)
                            writer.writerow([
                                order_id, 
                                time.strftime("%Y-%m-%d %H:%M:%S"), 
                                "FLOW Content Kit", 
                                5000, 
                                f"User {chat_id}", 
                                f"tg:{chat_id}", 
                                750, 
                                "PENDING"
                            ])
                    except Exception as err:
                        logger.error(f"Ошибка записи заказа {order_id}: {err}")
                elif text == "/list":
                    api_call("sendMessage", {"chat_id": chat_id, "text": handle_list()})
                elif text == "/acts":
                    send_msg(chat_id, handle_acts())
                elif text == "/status":
                    send_msg(chat_id, handle_status())
                elif text == "/ping":
                    send_msg(chat_id, "🏓 *PONG* | Контур на связи.")
                elif text == "/artifact":
                    send_audio_artifact(chat_id)
                elif text.startswith("/check"):
                    handle_check_bin(chat_id, text)
                elif text == "/ack":
                    flag = Path.home() / "AntiVavilon/status/ESCALATION.active"
                    if flag.exists():
                        flag.unlink()
                        send_msg(chat_id, "✅ *Эскалация снята*\nФлаг аварийного режима очищен. Повторы остановлены.")
                        try:
                            from core.event_bus import record_audit
                            record_audit("ESCALATION_ACKED", {"by_chat_id": str(chat_id)})
                        except Exception:
                            pass
                    else:
                        send_msg(chat_id, "ℹ️ Активной эскалации нет. Система в штатном режиме.")
                else:
                    if text.startswith("/"):
                        send_msg(chat_id, "Команда не распознана. Используйте /list, /acts, /status, /ping или /ack.")

        except KeyboardInterrupt:
            logger.info("Поллер остановлен оператором.")
            break
        except Exception as e:
            logger.error(f"Непредвиденный сбой основного цикла: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()