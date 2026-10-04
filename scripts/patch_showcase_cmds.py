#!/usr/bin/env python3
"""Встраивает /verify, /treasury, /help в bot_showcase.py — перед матрицей имени"""
from pathlib import Path
import shutil

bs = Path.home() / "AntiVavilon" / "commercial" / "gateway" / "bot_showcase.py"
code = bs.read_text(encoding="utf-8")

# Бэкап
shutil.copy(bs, bs.with_suffix(".py.bak"))

# === 1. Функции-хендлеры (модульный уровень, перед def main) ===
helpers = '''
def _cmd_help(chat_id):
    txt = (
        "🛡 <b>КОМАНДЫ УПРАВЛЕНИЯ TCH-20</b>\\n\\n"
        "/verify &lt;ОРДЕР&gt; — проверить артефакт (напр. <code>/verify A18-1</code>)\\n"
        "/treasury — срез казны узла (P&amp;L)\\n"
        "/help — этот список\\n\\n"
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
            f"🏛 <b>КАЗНАЧЕЙСТВО TCH-20 [КОСТАНАЙ]</b>\\n"
            f"─────────────────────\\n"
            f"<b>PAID артефактов:</b> {p_cnt} шт. | {p_sum:,} KZT\\n"
            f"<b>Подтверждённых заказов:</b> {o_cnt} шт. | {o_sum:,} KZT\\n"
            f"─────────────────────\\n"
            f"<b>ИТОГО КАЗНА:</b> {total:,} KZT\\n"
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
                    f"✅ <b>АРТЕФАКТ {order_id} ПОДЛИНЕН</b>\\n"
                    f"─────────────────────\\n"
                    f"Держатель: <b>{row[0]}</b>\\n"
                    f"Номинал: <b>{row[1]} KZT</b>\\n"
                    f"Статус: <b>{row[3]}</b>\\n"
                    f"Дата: <code>{row[4]}</code>\\n"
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
                    f"✅ <b>ПАСПОРТ {order_id} ПОДЛИНЕН</b>\\n"
                    f"Держатель: <b>{row[0]}</b>\\n"
                    f"Корень: <b>{row[1]}</b>\\n"
                    f"Статус: <b>{row[3]}</b>\\n"
                    f"Пломба: <code>{row[2][:32]}...</code>"
                ))
            else:
                send_message(chat_id, f"❌ Ордер <code>{order_id}</code> не найден в реестре.")
    except Exception as e:
        send_message(chat_id, f"❌ Ошибка верификации: <code>{e}</code>")


'''
if "_cmd_verify" not in code:
    code = code.replace("def main():", helpers + "def main():", 1)
    print("[+] Хендлеры добавлены перед def main()")

# === 2. Роутер в handle_update ===
old_anchor = '    text = message.get("text", "").strip()'
new_anchor = '''    text = message.get("text", "").strip()

    # === КОМАНДНЫЙ РОУТЕР TCH-20 ===
    if text.startswith("/verify"):
        _cmd_verify(text, chat_id)
        return
    if text.startswith("/treasury"):
        _cmd_treasury(chat_id)
        return
    if text.startswith("/help"):
        _cmd_help(chat_id)
        return
    # === /start, /terms и имя пользователя — идут дальше штатно ===
'''

if old_anchor in code:
    code = code.replace(old_anchor, new_anchor, 1)
    print("[+] Роутер вставлен после text = ...")
else:
    print("[!] Анкер '    text = message.get(...)' не найден")

bs.write_text(code, encoding="utf-8")
print("[+] Патч записан. Бэкап: bot_showcase.py.bak")
