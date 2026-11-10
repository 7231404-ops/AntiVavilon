#!/usr/bin/env python3
import os
import re
import json
import time
import urllib.request
import sqlite3
import subprocess
from datetime import datetime

TOKEN_FILE = os.path.expanduser("~/AntiVavilon/data/bot_token.txt")
EXCEL_FILE = os.path.expanduser("~/AntiVavilon/reports/kaspi_unit_economics.xlsx")
DB_PATH = os.path.expanduser("~/AntiVavilon/data/kaspi_monitor.db")
SCRIPT_MONITOR = os.path.expanduser("~/AntiVavilon/scripts/kaspi_monitor.py")

if not os.path.exists(TOKEN_FILE):
    exit(1)

with open(TOKEN_FILE, "r", encoding="utf-8") as f:
    token = f.read().strip()

BASE_URL = f"https://api.telegram.org/bot{token}"

def send_file(chat_id, file_path, caption):
    if not os.path.exists(file_path):
        return
    boundary = "----WebKitFormBoundaryA18KaspiXlsx"
    body = bytearray()
    
    def add_field(k, v):
        body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode())

    add_field("chat_id", str(chat_id))
    add_field("caption", caption)
    add_field("parse_mode", "HTML")
    
    filename = os.path.basename(file_path)
    body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"document\"; filename=\"{filename}\"\r\nContent-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet\r\n\r\n".encode())
    with open(file_path, "rb") as f:
        body.extend(f.read())
    body.extend(f"\r\n--{boundary}--\r\n".encode())

    req = urllib.request.Request(
        f"{BASE_URL}/sendDocument",
        data=bytes(body),
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}
    )
    try:
        urllib.request.urlopen(req, timeout=30)
    except Exception as e:
        print(f"Ошибка отправки: {e}")

def calculate_unit(price, cost, fee_pct=12.0, delivery=950.0):
    fee_val = price * (fee_pct / 100.0)
    net_profit = price - cost - fee_val - delivery
    margin_pct = (net_profit / price) * 100.0 if price > 0 else 0
    roi_pct = (net_profit / cost) * 100.0 if cost > 0 else 0
    breakeven = (cost + delivery) / (1.0 - (fee_pct / 100.0)) if fee_pct < 100 else 0

    return (
        "📈 <b>РАСЧЕТ ЮНИТ-ЭКОНОМИКИ (1 ШТ)</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"• Цена на Kaspi: <b>{int(price):,} ₸</b>\n"
        f"• Себестоимость: <b>{int(cost):,} ₸</b>\n"
        f"• Комиссия Kaspi ({fee_pct}%): <b>{int(fee_val):,} ₸</b>\n"
        f"• Логистика Kaspi Доставка: <b>{int(delivery):,} ₸</b>\n"
        "────────────────────\n"
        f"💰 <b>Чистая прибыль: {int(net_profit):,} ₸</b>\n"
        f"📊 Маржинальность: <b>{margin_pct:.1f}%</b>\n"
        f"🚀 Окупаемость (ROI): <b>{roi_pct:.1f}%</b>\n"
        f"⚠️ Порог безубыточности: <b>{int(breakeven):,} ₸</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "<i>Ниже порога безубыточности продавать в минус!</i>"
    )

def calculate_batch(price, cost, quantity, fee_pct=12.0, delivery=950.0, title="Товар"):
    total_revenue = price * quantity
    total_cost = cost * quantity
    total_fee = (price * (fee_pct / 100.0)) * quantity
    total_delivery = delivery * quantity
    total_net_profit = total_revenue - total_cost - total_fee - total_delivery
    margin_pct = (total_net_profit / total_revenue) * 100.0 if total_revenue > 0 else 0
    roi_pct = (total_net_profit / total_cost) * 100.0 if total_cost > 0 else 0

    return (
        f"📦 <b>ФИНАНСОВЫЙ ПЛАН ПАРТИИ // {title}</b>\n"
        f"Объем: <b>{int(quantity):,} шт.</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"• Бюджет на закуп партии: <b>{int(total_cost):,} ₸</b>\n"
        f"• Валовый оборот (Kaspi): <b>{int(total_revenue):,} ₸</b>\n"
        f"• Комиссия Kaspi суммарно: <b>{int(total_fee):,} ₸</b> ({fee_pct}%)\n"
        f"• Расходы на логистику: <b>{int(total_delivery):,} ₸</b>\n"
        "────────────────────\n"
        f"💵 <b>ЧИСТАЯ ПРИБЫЛЬ С ПАРТИИ: {int(total_net_profit):,} ₸</b>\n"
        f"📊 Маржинальность: <b>{margin_pct:.1f}%</b>\n"
        f"🚀 ROI на вложенный капитал: <b>{roi_pct:.1f}%</b>\n"
        "━━━━━━━━━━━━━━━━━━━━"
    )

def set_product_stock(sku, stock_qty):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("UPDATE products SET stock = ? WHERE sku = ?", (stock_qty, sku))
    affected = cur.rowcount
    conn.commit()
    conn.close()
    if affected and os.path.exists(SCRIPT_MONITOR):
        subprocess.run(["python3", SCRIPT_MONITOR], capture_output=True)
    return affected > 0

def get_warehouse_summary():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT sku, title, cost_price, my_price, kaspi_fee_percent, delivery_cost, COALESCE(stock, 0) FROM products")
    rows = cur.fetchall()
    conn.close()

    if not rows:
        return "В каталоге пока нет позиций."

    total_units = 0
    total_frozen_capital = 0
    total_expected_revenue = 0
    total_expected_profit = 0

    lines = ["🏭 <b>СВОДНЫЙ АУДИТ СКЛАДА И ОСТАТКОВ</b>\n━━━━━━━━━━━━━━━━━━━━"]

    for sku, title, cost, price, fee, delivery, stock in rows:
        fee_val = price * (fee / 100.0)
        unit_profit = price - cost - fee_val - delivery
        frozen = cost * stock
        profit_total = unit_profit * stock

        total_units += stock
        total_frozen_capital += frozen
        total_expected_revenue += (price * stock)
        total_expected_profit += profit_total

        lines.append(f"• <b>{title}</b> (<code>{sku}</code>): <b>{stock} шт.</b>\n  В себесе: {int(frozen):,} ₸ │ Ожид. чистая: <b>{int(profit_total):,} ₸</b>")

    lines.append("────────────────────")
    lines.append(f"📦 Всего товара: <b>{total_units:,} шт.</b>")
    lines.append(f"❄️ <b>Замороженный капитал: {int(total_frozen_capital):,} ₸</b>")
    lines.append(f"💰 Ожидаемый валовый оборот: <b>{int(total_expected_revenue):,} ₸</b>")
    lines.append(f"💵 <b>ПОТЕНЦИАЛЬНАЯ ЧИСТАЯ ПРИБЫЛЬ: {int(total_expected_profit):,} ₸</b>")
    lines.append("━━━━━━━━━━━━━━━━━━━━\n<i>Обновление: <code>склад SKU 50</code></i>")

    return "\n".join(lines)

def add_product(sku, title, price, cost, fee, delivery):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT sku FROM products WHERE sku = ?", (sku,))
    if cur.fetchone():
        cur.execute("UPDATE products SET title=?, cost_price=?, my_price=?, kaspi_fee_percent=?, delivery_cost=?, updated_at=? WHERE sku=?", (title, cost, price, fee, delivery, datetime.now().isoformat(), sku))
    else:
        cur.execute("INSERT INTO products (sku, title, cost_price, my_price, competitor_min_price, kaspi_fee_percent, delivery_cost, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", (sku, title, cost, price, price, fee, delivery, datetime.now().isoformat()))
    conn.commit()
    conn.close()
    if os.path.exists(SCRIPT_MONITOR):
        subprocess.run(["python3", SCRIPT_MONITOR], capture_output=True)

def delete_product(sku):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("DELETE FROM products WHERE sku = ?", (sku,))
    deleted = cur.rowcount
    conn.commit()
    conn.close()
    if deleted and os.path.exists(SCRIPT_MONITOR):
        subprocess.run(["python3", SCRIPT_MONITOR], capture_output=True)
    return deleted > 0

def get_product(sku):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT sku, title, my_price, cost_price, kaspi_fee_percent, delivery_cost FROM products WHERE sku = ?", (sku,))
    row = cur.fetchone()
    conn.close()
    return row

def get_product_list():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT sku, title, my_price, cost_price, kaspi_fee_percent, delivery_cost, COALESCE(stock, 0) FROM products")
    rows = cur.fetchall()
    conn.close()
    
    if not rows:
        return "В базе пока нет товаров."
        
    lines = ["📦 <b>СПИСОК ТОВАРОВ В КАТАЛОГЕ:</b>\n━━━━━━━━━━━━━━━━━━━━"]
    for sku, title, my_p, cost, fee, delivery, stock in rows:
        fee_val = my_p * (fee / 100.0)
        profit = my_p - cost - fee_val - delivery
        margin = (profit / my_p) * 100 if my_p else 0
        lines.append(
            f"• <b>{title}</b> (<code>{sku}</code>) [Остаток: <b>{stock} шт</b>]\n"
            f"  Цена: <b>{int(my_p):,} ₸</b> │ Себес: {int(cost):,} ₸\n"
            f"  Чистая: <b>{int(profit):,} ₸/шт</b> (Маржа: {margin:.1f}%)\n"
        )
    return "\n".join(lines)

RESPONSES = {
    "route_antivavilon": (
        "🧠 <b>КОНТУР: АРХИТЕКТУРА ANTIVAVILON</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "Автономный узел Citadel A18 в Termux:\n\n"
        "• <b>Фоновые сервисы:</b> runit + termux-services\n"
        "• <b>Обработка данных:</b> SQLite3 + Python пайплайны\n"
        "• <b>Среда:</b> автономный сбор и диспетчеризация\n\n"
        "<i>Система функционирует стабильно.</i>"
    ),
    "route_career": (
        "💼 <b>КОНТУР: ФИНТЕХ-АНАЛИТИКА & КАРЬЕРА</b>\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "Практический стек для финтеха KZ (Kaspi, BCC, Halyk):\n\n"
        "• <b>Базы данных:</b> SQL (оконные функции, группировки, оптимизация)\n"
        "• <b>Анализ:</b> Python (pandas), расчет маржинальности и когорт\n"
        "• <b>Парсинг & API:</b> автоматизация выгрузок и сквозной учет."
    )
}

def make_request(method, data=None):
    url = f"{BASE_URL}/{method}"
    headers = {"Content-Type": "application/json"} if data else {}
    req = urllib.request.Request(
        url,
        data=json.dumps(data).encode("utf-8") if data else None,
        headers=headers
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            return json.loads(resp.read().decode())
    except Exception:
        return None

offset = 0

while True:
    try:
        res = make_request("getUpdates", {"offset": offset, "timeout": 20})
        if res and res.get("ok"):
            for update in res.get("result", []):
                offset = update["update_id"] + 1

                if "callback_query" in update:
                    cb = update["callback_query"]
                    cb_id = cb["id"]
                    data = cb.get("data")
                    chat_id = cb["message"]["chat"]["id"]

                    make_request("answerCallbackQuery", {"callback_query_id": cb_id})

                    if data == "route_kaspi":
                        caption = (
                            "📊 <b>Таблица юнит-экономики и склада Kaspi</b>\n\n"
                            "💡 <b>Команды бота:</b>\n"
                            "• <code>склад</code> — аудит остатков и замороженного капитала\n"
                            "• <code>склад SKU-5001 50</code> — задать остаток товара\n"
                            "• <code>партия SKU-5001 50</code> — расчет оптовой закупки\n"
                            "• <code>товары</code> — список базы\n"
                            "• <code>excel</code> — выгрузка таблицы"
                        )
                        send_file(chat_id, EXCEL_FILE, caption)
                    else:
                        text = RESPONSES.get(data, "Раздел в разработке.")
                        make_request("sendMessage", {
                            "chat_id": chat_id,
                            "text": text,
                            "parse_mode": "HTML"
                        })

                elif "message" in update and "text" in update["message"]:
                    msg = update["message"]
                    chat_id = msg["chat"]["id"]
                    raw_text = msg["text"].strip()
                    t_lower = raw_text.lower()

                    # 0. Обработка входящих лидов и оплат с витрины webapp.a18.systems
                    if t_lower.startswith("/start paid_5000"):
                        u_name = msg.get("from", {}).get("username", "без_юзернейма")
                        reply = (
                            "✅ <b>Заявка на активацию принята!</b>\n\n"
                            "Пожалуйста, отправьте сюда в чат <b>скриншот квитанции Kaspi</b> "
                            "или укажите имя/время перевода.\n\n"
                            "⏱ <i>Доступ будет активирован в течение 15 минут после сверки.</i>\n"
                            "Прямой контакт инженера: @Davydov_SP"
                        )
                        make_request("sendMessage", {"chat_id": chat_id, "text": reply, "parse_mode": "HTML"})
                        # Уведомление владельцу узла
                        alert = f"🔥 <b>ЗАЯВЛЕНА ОПЛАТА 5000 KZT!</b>\nКлиент: @{u_name} (ID: <code>{chat_id}</code>)\nОжидает проверки чека."
                        make_request("sendMessage", {"chat_id": 1853566764, "text": alert, "parse_mode": "HTML"})

                    elif t_lower == "/start":
                        reply = (
                            "⚡ <b>Автономный ИИ-сотрудник A18 на связи.</b>\n\n"
                            "Я удерживаю клиентов, отвечаю на вопросы 24/7 и веду учет без задержек.\n\n"
                            "💬 <b>Тестовый режим:</b> напишите сюда любой вопрос, который часто задают ваши клиенты, "
                            "чтобы оценить скорость и точность ответа."
                        )
                        make_request("sendMessage", {"chat_id": chat_id, "text": reply, "parse_mode": "HTML"})

                    # 1. Калькулятор штуки
                    elif t_lower.startswith("расчет") or t_lower.startswith("/calc"):
                        parts = raw_text.replace(",", ".").split()
                        try:
                            price = float(parts[1])
                            cost = float(parts[2])
                            fee = float(parts[3]) if len(parts) > 3 else 12.0
                            delivery = float(parts[4]) if len(parts) > 4 else 950.0
                            reply = calculate_unit(price, cost, fee, delivery)
                            make_request("sendMessage", {"chat_id": chat_id, "text": reply, "parse_mode": "HTML"})
                        except Exception:
                            make_request("sendMessage", {
                                "chat_id": chat_id,
                                "text": "⚠️ Формат: <code>расчет [Цена] [Себес] [Комиссия%] [Доставка]</code>",
                                "parse_mode": "HTML"
                            })

                    # 2. Склад / Остатки
                    elif t_lower in ["склад", "остатки", "/stock"]:
                        make_request("sendMessage", {
                            "chat_id": chat_id,
                            "text": get_warehouse_summary(),
                            "parse_mode": "HTML"
                        })

                    elif t_lower.startswith("склад") or t_lower.startswith("/setstock"):
                        parts = raw_text.split()
                        if len(parts) >= 3:
                            sku = parts[1]
                            try:
                                qty = int(parts[2])
                                if set_product_stock(sku, qty):
                                    reply = f"✅ Остаток для <code>{sku}</code> установлен: <b>{qty} шт.</b>\nExcel обновлен."
                                else:
                                    reply = f"⚠️ Товар <code>{sku}</code> не найден."
                            except ValueError:
                                reply = "⚠️ Количество должно быть целым числом."
                            make_request("sendMessage", {"chat_id": chat_id, "text": reply, "parse_mode": "HTML"})

                    # 3. Партия
                    elif t_lower.startswith("партия") or t_lower.startswith("/batch"):
                        parts = raw_text.replace(",", ".").split()
                        try:
                            if len(parts) >= 3 and not parts[1].replace(".", "").isdigit():
                                sku = parts[1]
                                qty = float(parts[2])
                                prod = get_product(sku)
                                if prod:
                                    _, title, p, c, f, d = prod
                                    reply = calculate_batch(p, c, qty, f, d, title)
                                else:
                                    reply = f"⚠️ Товар с артикулом <code>{sku}</code> не найден."
                            else:
                                price = float(parts[1])
                                cost = float(parts[2])
                                qty = float(parts[3])
                                fee = float(parts[4]) if len(parts) > 4 else 12.0
                                delivery = float(parts[5]) if len(parts) > 5 else 950.0
                                reply = calculate_batch(price, cost, qty, fee, delivery)
                            make_request("sendMessage", {"chat_id": chat_id, "text": reply, "parse_mode": "HTML"})
                        except Exception:
                            make_request("sendMessage", {
                                "chat_id": chat_id,
                                "text": "⚠️ Формат: <code>партия SKU-5001 50</code>",
                                "parse_mode": "HTML"
                            })

                    # 4. Список товаров
                    elif t_lower in ["товары", "/list", "список"]:
                        make_request("sendMessage", {
                            "chat_id": chat_id,
                            "text": get_product_list(),
                            "parse_mode": "HTML"
                        })

                    # 5. Выгрузка Excel
                    elif t_lower in ["excel", "/excel", "таблица"]:
                        send_file(chat_id, EXCEL_FILE, "📊 Таблица юнит-экономики и склада Kaspi.")

                    # 5.5 Добавление товара
                    elif t_lower.startswith("добавить") or t_lower.startswith("/add"):
                        parts = raw_text.replace(",", ".").split()
                        if len(parts) >= 5:
                            try:
                                sku = parts[1]
                                title = parts[2]
                                price = float(parts[3])
                                cost = float(parts[4])
                                fee = float(parts[5]) if len(parts) > 5 else 12.0
                                delivery = float(parts[6]) if len(parts) > 6 else 950.0
                                add_product(sku, title, price, cost, fee, delivery)
                            except ValueError:
                                reply = "⚠️ Ошибка в числах. Проверьте цену и себестоимость."
                        else:
                            reply = "⚠️ Формат: <code>добавить SKU-1 Название 15000 10000 [Комиссия] [Доставка]</code>"
                        
                        make_request("sendMessage", {"chat_id": chat_id, "text": reply, "parse_mode": "HTML"})

                    # 6. Удаление
                    elif t_lower.startswith("удалить") or t_lower.startswith("/del"):
                        parts = raw_text.split()
                        if len(parts) > 1:
                            target_sku = parts[1].strip()
                            if delete_product(target_sku):
                                reply = f"🗑 Товар <code>{target_sku}</code> удален."
                            else:
                                reply = f"⚠️ Товар <code>{target_sku}</code> не найден."
                            
                            make_request("sendMessage", {
                                "chat_id": chat_id, 
                                "text": reply, 
                                "parse_mode": "HTML"
                            })
    except Exception as e:
        print(f"Ошибка в цикле: {e}")
        time.sleep(3)
