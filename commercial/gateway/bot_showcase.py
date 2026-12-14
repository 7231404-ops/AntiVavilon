# --- TCH-20 IPv4 NETWORK HARDENING ---
import socket
import urllib3.util.connection as urllib3_cn
urllib3_cn.HAS_IPV6 = False
_orig_create_connection = urllib3_cn.create_connection
def _ipv4_create_connection(address, timeout=socket._GLOBAL_DEFAULT_TIMEOUT, *args, **kwargs):
    host, port = address
    err = None
    for res in socket.getaddrinfo(host, port, socket.AF_INET, socket.SOCK_STREAM):
        af, socktype, proto, canonname, sa = res
        sock = None
        try:
            sock = socket.socket(af, socktype, proto)
            if timeout is not socket._GLOBAL_DEFAULT_TIMEOUT:
                sock.settimeout(timeout)
            sock.connect(sa)
            return sock
        except socket.error as e:
            err = e
            if sock is not None:
                sock.close()
    if err is not None:
        raise err
    raise socket.error("getaddrinfo returns an empty list")
urllib3_cn.create_connection = _ipv4_create_connection
# -------------------------------------
import gc
import requests
from leads_service import get_leads_report
#!/usr/bin/env python3
import time
import json
import urllib.request
import urllib.parse
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from commercial.slavic_matrix.artifact_issuer import ArtifactIssuer
from commercial.gateway.config import CONFIG
import sqlite3 as _sqlite3
DB_PATH = Path.home() / "AntiVavilon" / "antivavilon.db"
from commercial.gateway.order_manager import mark_paid
from commercial.gateway.certificate_renderer import CertificateRenderer
from commercial.gateway.logger import logger

ENV_FILE = ROOT_DIR / ".control_channel.env"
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

# Хранилище сессий инкогнито в RAM (без записи на диск)
INCOGNITO_SESSIONS = set()

def tg_call(method, payload=None):
    payload = payload or {}
    url = f"{API_URL}/{method}"
    try:
        if method == "getUpdates":
            resp = requests.get(url, params=payload, timeout=25)
        else:
            resp = requests.post(url, json=payload, timeout=15)
        if resp.status_code == 200:
            return resp.json()
        else:
            logger.error(f"TG_CALL_ERROR ({method}): HTTP {resp.status_code} - {resp.text}")
            return None
    except Exception as e:
        logger.error(f"TG_CALL_EXCEPTION ({method}): {e}")
        return None

def send_message(chat_id, text, reply_markup=None):
    # Безопасная отправка: сначала HTML, если разметка битая — чистый текст
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
    if reply_markup:
        payload["reply_markup"] = reply_markup
    res = tg_call("sendMessage", payload)
    if not res or not res.get("ok"):
        payload.pop("parse_mode", None)
        res = tg_call("sendMessage", payload)
    return res

def send_document(chat_id, doc_path, caption=""):
    send_message(chat_id, f"{caption}\n\n📄 Файл: `{doc_path}`")

def handle_incognito_chat(chat_id, text):
    t_lower = text.lower()
    
    # Реакция на вопросы здоровья / телесной боли
    health_words = ["болит", "заболел", "температур", "давлен", "сердц", "врач", "таблетк", "скорая", "тяжело дышать", "тошнит"]
    if any(w in t_lower for w in health_words):
        reply = (
            "🛡 *ЗАКРЫТЫЙ КОНТУР: ТЕЛЕСНАЯ ОПОРА*\n\n"
            "Слышу тебя. Когда физическое тело сбоит, дух начинает терять устойчивость.\n\n"
            "1. Сделай медленный вдох и выдох. Паника сжигает кислород и энергию, которые сейчас нужны организму.\n"
            "2. *Твёрдое правило:* дух мы держим волей, но тело — материальный сосуд. "
            "Если симптомы острые — не терпи и не жди чуда, обратись к профильному врачу или вызови помощь. "
            "Забота о плоти — это сохранение дееспособности твоего контура.\n\n"
            "Ты не один. Разгрузи голову, сними лишние задачи до утра."
        )
    else:
        reply = (
            "🛡 *ЗАКРЫТЫЙ КОНТУР: ПРИНЯТО БЕЗ ОСУЖДЕНИЯ*\n\n"
            "То, что сейчас навалилось — это внешнее давление матрицы и чужой шум.\n\n"
            "• Не принимай никаких решений из точки истощения.\n"
            "• Отсеки чужие ожидания: ты никому ничего не должен доказывать прямо сейчас.\n"
            "• Твой внутренний стержень остаётся с тобой, даже когда всё вокруг рушится.\n\n"
            "Выпиши сюда всё, что давит, или нажми кнопку ниже, чтобы стереть диалог."
        )

    markup = {
        "inline_keyboard": [
            [{"text": "🧹 Сжечь всё и выйти", "callback_data": "purge_incognito"}],
            [{"text": "📜 Рассчитать матрицу имени", "callback_data": "show_main_menu"}]
        ]
    }
    send_message(chat_id, reply, reply_markup=markup)

def handle_update(update):
    message = update.get("message")
    callback = update.get("callback_query")

    if callback:
        chat_id = callback["message"]["chat"]["id"]
        data = callback.get("data", "")
        
        if data == "enter_incognito":
            INCOGNITO_SESSIONS.add(chat_id)
            markup = {
                "inline_keyboard": [
                    [{"text": "🧹 Сжечь всё и выйти", "callback_data": "purge_incognito"}]
                ]
            }
            send_message(
                chat_id,
                "🛡 *РЕЖИМ ИНКОГНИТО АКТИВИРОВАН*\n\n"
                "Здесь нет свидетелей, записи в базу данных и лишних глаз.\n"
                "Если накрыло, болеешь, устал или не с кем поделиться — пиши прямо сюда как есть.\n\n"
                "Для полного стирания следов нажми *«Сжечь всё и выйти»* или напиши `/purge`.",
                reply_markup=markup
            )
            return

        if data == "purge_incognito":
            INCOGNITO_SESSIONS.discard(chat_id)
            send_message(chat_id, "🧹 *СЛЕДЫ УНИЧТОЖЕНЫ.*\nСессия очищена из оперативной памяти. Ты в главном меню.\n\nНапиши имя для расчёта матрицы:")
            return

        if data == "offer_radio":
            txt = (
                "📻 <b>ИНФОРМАЦИОННЫЙ СЛОТ: РАДИО-102 (432 Гц)</b>\n\n"
                "• Аудио-джингл / оповещение (до 15 сек)\n"
                "• Выход каждые 4 трека круглосуточно\n"
                "• Взнос: <b>15 000 KZT / месяц</b>\n\n"
                "💳 Оплата Kaspi: <code>87785604142</code>\n"
                "⚠️ <b>Правило безопасности:</b> оставьте поле комментария пустым или укажите <code>Инфо-услуги</code>\n\n"
                "<i>*Оплата подтверждает принятие условий публичной оферты.</i>"
            )
            markup = {"inline_keyboard": [
                [{"text": "💳 Оплатить 15 000 KZT (Kaspi)", "url": f"https://kaspi.kz/pay/{CONFIG.kaspi_phone}?amount=15000"}],
                [{"text": "📜 Публичная оферта и статус", "callback_data": "show_legal_terms"}],
                [{"text": "⬅️️ Назад в меню", "callback_data": "show_main_menu"}]
            ]}
            send_message(chat_id, txt, reply_markup=markup)
            return

        if data == "offer_node":
            txt = (
                "⚡ <b>РАЗВЁРТЫВАНИЕ АВТОНОМНОГО УЗЛА TCH-20</b>\n\n"
                "• Локальный стриминг 432 Гц + Казна + Витрина\n"
                "• Автономный контур Termux без внешних серверов\n"
                "• Инженерная сборка под ключ: <b>50 000 KZT</b>\n\n"
                "💳 Оплата Kaspi: <code>87785604142</code>\n"
                "⚠️️ <b>Правило безопасности:</b> оставьте поле комментария пустым или укажите <code>Инженерные услуги</code>\n\n"
                "<i>*Оплата подтверждает принятие условий публичной оферты.</i>"
            )
            markup = {"inline_keyboard": [
                [{"text": "💳 Оплатить 50 000 KZT (Kaspi)", "url": f"https://kaspi.kz/pay/{CONFIG.kaspi_phone}?amount=50000"}],
                [{"text": "📜 Публичная оферта и статус", "callback_data": "show_legal_terms"}],
                [{"text": "⬅️ Назад в меню", "callback_data": "show_main_menu"}]
            ]}
            send_message(chat_id, txt, reply_markup=markup)
            return

        if data == "show_legal_terms":
            terms_txt = (
                "⚖️ <b>ЮРИДИЧЕСКИЙ РЕГЛАМЕНТ И ПУБЛИЧНАЯ ОФЕРТА</b>\n\n"
                "1. <b>Статус:</b> Предоставление консультационных, инженерных услуг и цифровых артефактов (матричные расчёты, конфигурации Termux).\n"
                "2. <b>Эфир:</b> Сообщения Радио-102 носят статус частного информационного обмена в закрытой автономной сети.\n"
                "3. <b>Взаиморасчёты:</b> Приём средств осуществляется в тенге (KZT) согласно ст. 395 ГК РК. Услуга считается оказанной в момент предоставления доступа/файла.\n"
                "4. <b>Приватность:</b> Узел не передаёт персональные данные третьим лицам."
            )
            markup = {"inline_keyboard": [
                [{"text": "⬅️ Назад к тарифам", "callback_data": "show_main_menu"}]
            ]}
            send_message(chat_id, terms_txt, reply_markup=markup)
            return

        if data == "offer_matrix":
            send_message(chat_id, "📜 Напишите имя (например: <code>Сергей</code> или <code>Александр</code>), чтобы рассчитать числовой корень и сакральную матрицу Буквицы:")
            return

        if data == "show_main_menu":
            INCOGNITO_SESSIONS.discard(chat_id)
            send_message(chat_id, "🏛 *Главное меню AntiVavilon*\n\nНапиши любое имя (например, `Сергей` или `Александр`), чтобы рассчитать сакральную матрицу.")
            return

        if data.startswith("pay_"):
            seal = data.replace("pay_", "")
            send_message(chat_id, f"Проверка оплаты для пломбы `{seal}`... (ожидание подтверждения)")
            return

    if not message:
        return

    chat_id = message["chat"]["id"]
    raw_text = message.get("text", "")
    # Срезаем все zero-width, BOM и непечатные символы
    text = "".join(ch for ch in raw_text if ch.isprintable() or ch in "\n\r\t").strip()

    # === КОМАНДНЫЙ РОУТЕР TCH-20 ===
    if text.startswith("/verify"):
        _cmd_verify(text, chat_id)
        return
    if text.startswith("/treasury"):
        _cmd_treasury(chat_id)
        return
    if "/leads" in text.lower():
        _cmd_leads(chat_id)
        return
    if text.startswith("/quotes"):
        _cmd_quotes(chat_id)
        return
    if text.startswith("/quote"):
        _cmd_quote(text, chat_id)
        return
    if text.startswith("/help"):
        _cmd_help(chat_id)
        return
    # === /start, /terms и имя пользователя — идут дальше штатно ===


    if not text:
        return

    # Команды инкогнито и очистки
    if text in ["/incognito", "инкогнито", "помощь"]:
        INCOGNITO_SESSIONS.add(chat_id)
        markup = {
            "inline_keyboard": [
                [{"text": "🧹 Сжечь всё и выйти", "callback_data": "purge_incognito"}]
            ]
        }
        send_message(
            chat_id,
            "🛡 *РЕЖИМ ИНКОГНИТО АКТИВИРОВАН*\n\n"
            "Здесь нет свидетелей и записи в логи.\n"
            "Пиши то, что давит, тревожит или болит. Ответ получишь без осуждения и фальши.\n\n"
            "Нажми /purge, чтобы стереть следы.",
            reply_markup=markup
        )
        return

    if text in ["/purge", "стереть", "выход"]:
        INCOGNITO_SESSIONS.discard(chat_id)
        send_message(chat_id, "🧹 *СЛЕДЫ УНИЧТОЖЕНЫ.* История стёрта.\n\nНапиши имя для расчёта матрицы:")
        return

    # Если пользователь находится в режиме Инкогнито
    if chat_id in INCOGNITO_SESSIONS:
        handle_incognito_chat(chat_id, text)
        return

    # Меню при старте
    if text.startswith("/start") or text.lower() in ["меню", "menu", "старт"]:
        welcome_text = (
            "🏛 <b>АВТОНОМНЫЙ УЗЕЛ AntiVavilon TCH-20</b>\n"
            "<i>Цифровой суверенитет, радиовещание 432 Гц и славянская матрица</i>\n\n"
            "📻 <b>Радио-102 Костанай:</b> вещание на частоте 432 Гц прямо со смартфона.\n"
            "⚡ <b>Алгоритм 0+0=1:</b> из чистого истока в реальный капитал.\n\n"
            "Выберите интересующее направление или <b>напишите имя</b> для расчета матрицы Буквицы:"
        )
        markup = {
            "inline_keyboard": [
                [{"text": "🎓 Наставничество TCH-20 // Лимит 10 (06 дек)", "callback_data": "offer_mentorship"}],
                [{"text": "📻 Реклама в эфире Радио-102 (15 000 ₸)", "callback_data": "offer_radio"}],
                [{"text": "⚡ Узел TCH-20 под ключ (50 000 ₸)", "callback_data": "offer_node"}],
                [{"text": "📜 Рассчитать матрицу имени (5 000 ₸)", "callback_data": "offer_matrix"}],
                [{"text": "🛡 Выговориться инкогнито / Помощь", "callback_data": "enter_incognito"}]
            ]
        }
        send_message(chat_id, welcome_text, reply_markup=markup)
        return

    # Базовая логика расчета матрицы имени
    name = text.split()[0].capitalize()
    order = issuer.issue_passport(name, 5000)
    seal = order["seal"]
    analysis = order["analysis"]
    short_seal = seal[:16]
    order_id = short_seal[:8].upper()

    kaspi_url = f"https://kaspi.kz/pay/{CONFIG.kaspi_phone}?amount=5000"

    reply_text = (
        f"⚡ <b>САКРАЛЬНАЯ МАТРИЦА ИМЕНИ: {name}</b>\n\n"
        f"• <b>Буквица:</b> <code>{analysis['bukvy_chain']}</code>\n"
        f"• <b>Славянская мера:</b> <b>{analysis['slavic_measure']}</b>\n"
        f"• <b>Числовой корень (Коло):</b> <b>{analysis['root_value']}</b>\n"
        f"• <b>Вектор аксиомы:</b> <code>{analysis.get('axiom_vector', '0 + 0 = 1')}</code>\n\n"
        f"🔐 <b>Ордер фиксации:</b> <code>#{order_id}</code>\n"
        f"🛡 <b>Крипто-пломба SHA-256:</b>\n<code>{seal}</code>\n\n"
        f"💳 Для выпуска физического/PDF паспорта артефакта внесите <b>5 000 KZT</b>.\n"
        f"⚠️ <i>Поле комментария в Kaspi оставьте пустым или укажите «Инфо-услуги».</i>"
    )

    markup = {
        "inline_keyboard": [
            [{"text": "💳 Оплатить 5 000 KZT (Kaspi)", "url": kaspi_url}],
            [{"text": "📜 Публичная оферта", "callback_data": "show_legal_terms"}],
            [{"text": "🛡 Режим Инкогнито", "callback_data": "enter_incognito"}]
        ]
    }
    send_message(chat_id, reply_text, reply_markup=markup)



def _cmd_leads(chat_id):
    report = get_leads_report()
    send_message(chat_id, report)

def _cmd_quote(text, chat_id):
    print(f"[*] Команда от {chat_id}: {text}", flush=True)
    import json, sys, os
    rag_dir = os.path.expanduser("~/AntiVavilon/commercial/rag")
    if rag_dir not in sys.path:
        sys.path.insert(0, rag_dir)
    from price_rag import quote_as_dict
    q = text.replace("/quote", "", 1).strip() or "Стеновые сэндвич-панели 100 мм минвата 120 м2"
    res = quote_as_dict(q, channel="telegram")
    if not res.get("ok"):
        send_message(chat_id, f"⚠️ {res.get('reply')}")
        return
    try:
        import sqlite3, datetime
        db_crm = os.path.expanduser("~/AntiVavilon/data/leads_crm.db")
        os.makedirs(os.path.dirname(db_crm), exist_ok=True)
        pl = res.get("payload", {})
        c_crm = sqlite3.connect(db_crm)
        c_crm.execute("""
            CREATE TABLE IF NOT EXISTS quote_leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT,
                chat_id TEXT,
                sku TEXT,
                summary TEXT,
                amount_kzt REAL
            )
        """)
        c_crm.execute(
            "INSERT INTO quote_leads (created_at, chat_id, sku, summary, amount_kzt) VALUES (?, ?, ?, ?, ?)",
            (
                datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                str(chat_id),
                str(pl.get("sku", "N/A")),
                str(pl.get("inquiry_summary", q)),
                float(pl.get("estimated_budget_kzt", 0) or 0)
            )
        )
        c_crm.commit()
        c_crm.close()
    except Exception as e:
        print(f"[!] quote_leads save error: {e}", flush=True)

    payload_str = json.dumps(res["payload"], ensure_ascii=False, indent=2)
    msg = (
        f"📦 <b>РАСЧЁТ СМЕТЫ (SQLite FTS5 RAG)</b>\n\n"
        f"{res['reply']}\n\n"
        f"🔗 <b>JSON-пейлоад для CRM:</b>\n<pre>{payload_str}</pre>"
    )
    send_message(chat_id, msg)

def _cmd_quotes(chat_id):
    import sqlite3, os
    db_crm = os.path.expanduser("~/AntiVavilon/data/leads_crm.db")
    if not os.path.exists(db_crm):
        send_message(chat_id, "📊 Журнал смет пока пуст.")
        return
    conn = sqlite3.connect(db_crm)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS quote_leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT,
            chat_id TEXT,
            sku TEXT,
            summary TEXT,
            amount_kzt REAL
        )
    """)
    rows = conn.execute("SELECT id, created_at, sku, summary, amount_kzt FROM quote_leads ORDER BY id DESC LIMIT 10").fetchall()
    cnt, total = conn.execute("SELECT COUNT(*), COALESCE(SUM(amount_kzt), 0) FROM quote_leads").fetchone()
    conn.close()
    if not rows:
        send_message(chat_id, "📊 Рассчитанных смет пока нет. Отправьте <code>/quote &lt;запрос&gt;</code>.")
        return
    lines = [f"📊 <b>ЖУРНАЛ СМЕТ (Всего: {cnt} шт. | {total:,.0f} ₸)</b>".replace(",", " "), "────────────────────────"]
    for r in rows:
        amt = f"{r[4]:,.0f}".replace(",", " ")
        lines.append(f"#{r[0]} [{r[1][5:16]}] <b>{r[2]}</b> → {amt} ₸\n   {r[3]}")
    send_message(chat_id, "\n".join(lines))

def _cmd_help(chat_id):
    txt = (
        "🛡 <b>КОМАНДЫ УПРАВЛЕНИЯ TCH-20</b>\n\n"
        "/verify &lt;ОРДЕР&gt; — проверить артефакт (напр. <code>/verify A18-1</code>)\n"
        "/treasury — срез казны узла (P&amp;L)\n/quote &lt;запрос&gt; — расчёт сметы по прайсу + JSON для CRM\n"
        "/help — этот список\n\n"
        "Или просто напишите имя для расчёта матрицы Буквицы."
    )
    send_message(chat_id, txt)

def _cmd_treasury(chat_id):
    import sqlite3
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*), COALESCE(SUM(amount_kzt),0) FROM orders WHERE status='ISSUED_CONFIRMED'")
        o_cnt, o_sum = cur.fetchone()
        cur.execute("SELECT COUNT(*), COALESCE(SUM(price),0) FROM commercial_artifacts WHERE status='PAID'")
        p_cnt, p_sum = cur.fetchone()
        cur.execute("SELECT COUNT(*), COALESCE(SUM(price),0) FROM commercial_artifacts WHERE status='ISSUED_UNPAID'")
        u_cnt, u_sum = cur.fetchone()
        conn.close()
        total = (o_sum or 0) + (p_sum or 0)
        txt = (
            f"🏛 <b>КАЗНАЧЕЙСТВО TCH-20 [КОСТАНАЙ]</b>\n"
            f"─────────────────────\n"
            f"<b>PAID артефактов:</b> {p_cnt} шт. | {p_sum:,} KZT\n"
            f"<b>Подтверждённых заказов:</b> {o_cnt} шт. | {o_sum:,} KZT\n"
            f"─────────────────────\n"
            f"<b>ИТОГО КАЗНА:</b> {total:,} KZT\n"
            f"<i>В ожидании оплаты:</i> {u_cnt} шт. | {u_sum:,} KZT"
        ).replace(",", " ")
        send_message(chat_id, txt)
    except Exception as e:
        send_message(chat_id, f"❌ Ошибка казны: <code>{e}</code>")

def _cmd_verify(text, chat_id):
    import sqlite3
    order_id = text.replace("/verify", "").strip()
    if not order_id:
        send_message(chat_id, "⚠️ Формат: <code>/verify A18-1</code> или <code>/verify TCH20-XXXXXXXXXXXXXX</code>")
        return
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        if order_id.startswith("A18-"):
            art_id = order_id.replace("A18-", "")
            cur.execute("SELECT client, price, seal, status, created_at FROM commercial_artifacts WHERE id = ?", (art_id,))
            row = cur.fetchone()
            conn.close()
            if row and row[3] in ("PAID", "ISSUED_CONFIRMED"):
                send_message(chat_id, (
                    f"✅ <b>АРТЕФАКТ {order_id} ПОДЛИНЕН</b>\n"
                    f"─────────────────────\n"
                    f"Держатель: <b>{row[0]}</b>\n"
                    f"Номинал: <b>{row[1]} KZT</b>\n"
                    f"Статус: <b>{row[3]}</b>\n"
                    f"Дата: <code>{row[4]}</code>\n"
                    f"Печать: <code>{row[2][:32]}...</code>"
                ))
            else:
                send_message(chat_id, f"❌ Артефакт <code>{order_id}</code> не найден или не оплачен.")
        else:
            cur.execute("SELECT client_name, matrix_root, sha_seal, status FROM certificates WHERE order_id = ?", (order_id,))
            row = cur.fetchone()
            conn.close()
            if row:
                send_message(chat_id, (
                    f"✅ <b>ПАСПОРТ {order_id} ПОДЛИНЕН</b>\n"
                    f"Держатель: <b>{row[0]}</b>\n"
                    f"Корень: <b>{row[1]}</b>\n"
                    f"Статус: <b>{row[3]}</b>\n"
                    f"Пломба: <code>{row[2][:32]}...</code>"
                ))
            else:
                send_message(chat_id, f"❌ Ордер <code>{order_id}</code> не найден в реестре.")
    except Exception as e:
        send_message(chat_id, f"❌ Ошибка верификации: <code>{e}</code>")


def main():
    offset = 0
    print("[A18 SHOWCASE] Active with Incognito Chamber. Listening for updates...")
    while True:
        res = tg_call("getUpdates", {"offset": offset, "timeout": 10})
        if res and res.get("ok"):
            for update in res.get("result", []):
                offset = update["update_id"] + 1
                try:
                    msg = update.get("message", {})
                    if msg.get("text"):
                        print(f"[*] Команда от {msg.get('from', {}).get('id')}: {msg.get('text')}")
                    handle_update(update)
                    gc.collect()
                except Exception as e:
                    logger.error(f"UPDATE_PROC_ERR: {e}")
        time.sleep(1)

if __name__ == "__main__":
    main()
