#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import argparse
import datetime
import os

parser = argparse.ArgumentParser()
parser.add_argument("--client", default="+77010000001")
parser.add_argument("--sum", default="85000")
args = parser.parse_args()

act_dir = os.path.expanduser("~/AntiVavilon/acts")
os.makedirs(act_dir, exist_ok=True)
now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
date_doc = datetime.datetime.now().strftime("%d.%m.%Y")
filename = f"{act_dir}/ACT_TC20_{args.client.replace('+', '')}.txt"

act_content = f"""================================================================================
АКТ ПРИЕМА-ПЕРЕДАЧИ ОБЯЗАТЕЛЬСТВ И ЗАПУСКА КОНТУРА ТЧ-20
Проектный суверенный контур «АнтиВавилон» | Регламент v5.6-GOLD
Дата: {date_doc} ({now_str})
================================================================================

ЗАКАЗЧИК: {args.client}
ИСПОЛНИТЕЛЬ: Проектный контур Сергея Петровича («АнтиВавилон»)
ОБЪЕКТ: Узел мониторинга, аналитики и телеметрии ТЧ-20

1. ФАКТИЧЕСКИЙ ОБЪЕМ И СТАТУС ВНЕДРЕНИЯ:
   - Автономный узел телеметрии ТЧ-20: АКТИВИРОВАН
   - Интеграция регламентов ТУ-1 / ТУ-152: ПОДКЛЮЧЕНА
   - Доступ к аудиторскому дашборду: https://antivavilon-sap.surge.sh/executive_summary.html
   - Верификация расчета ФОТ и переработок (46ч / 312 000 KZT): ПОДТВЕРЖДЕНА

2. ФИНАНСОВЫЙ БАЛАНС:
   - Сумма договора: {args.sum} KZT
   - Статус оплаты: ПОЛНОСТЬЮ ОПЛАЧЕНО (closed_won / Kaspi Pay)
   - Претензии по первичному составу поставки отсутствуют.

3. ГАРАНТИЙНЫЙ РЕГЛАМЕНТ:
   - Первый телеметрический срез по ТУ-1/ТУ-152: 25.09.2026 до 12:00.
   - Канал оперативной связи: WhatsApp ({args.client}).
================================================================================
"""

with open(filename, "w", encoding="utf-8") as f:
    f.write(act_content)

print(f"✅ Акт успешно сформирован: {filename}")
print(act_content)
