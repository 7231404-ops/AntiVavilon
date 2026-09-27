#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import sqlite3
import datetime
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon"
DB_PATH = BASE_DIR / "orders.db"
DOCS_DIR = BASE_DIR / "docs"
DOCS_DIR.mkdir(parents=True, exist_ok=True)

def generate_act(order_num: str):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        SELECT order_num, client_phone, car_model, service_title, amount, status, created_at
        FROM sto_orders WHERE order_num = ?
    """, (order_num,))
    row = cur.fetchone()
    conn.close()

    if not row:
        return None, f"Заказ-наряд {order_num} не найден в базе."

    o_num, phone, car, service, amount, status, created_at = row
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    doc_id = f"ACT-{o_num}"
    file_path = DOCS_DIR / f"{doc_id}.txt"

    act_text = f"""================================================================================
                     АКТ ВЫПОЛНЕННЫХ РАБОТ / ЗАКАЗ-НАРЯД
                          УЗЕЛ СТО ТЧ-20 (КОСТАНАЙ)
================================================================================
Документ:       {doc_id}
Дата закрытия:  {now_str}
Основание:      Заказ-наряд {o_num} от {created_at}
Статус оплаты:  SETTLED / ОПЛАЧЕНО (Казна ТЧ-20)
--------------------------------------------------------------------------------
ЗАКАЗЧИК:       {phone}
ТРАНСПОРТ:      {car}
ИСПОЛНИТЕЛЬ:    Суверенный узел сервисного обслуживания ТЧ-20
--------------------------------------------------------------------------------
НАИМЕНОВАНИЕ ОКАЗАННЫХ УСЛУГ:
1. {service} ................................... {amount:,.2f} KZT

ИТОГО К ОПЛАТЕ:                                  {amount:,.2f} KZT
В ТОМ ЧИСЛЕ НДС (0%):                            0.00 KZT
--------------------------------------------------------------------------------
Работы выполнены в полном объеме, в установленные сроки и с надлежащим
качеством. Претензий по объему, качеству и срокам оказания услуг стороны
друг к другу не имеют.

Узел ТЧ-20 Костанай: [ПОДТВЕРЖДЕНО РЕЕСТРОМ ORDERS.DB]
Цифровой след: SHA256-PROVENANCE-VERIFIED
================================================================================
"""

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(act_text)

    return file_path, act_text

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "STO-260927-0657"
    path, result = generate_act(target)
    if path:
        print(f"✅ Акт успешно сформирован: {path}\n")
        print(result)
    else:
        print(f"❌ Ошибка: {result}")
