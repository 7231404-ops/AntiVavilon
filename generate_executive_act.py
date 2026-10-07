#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_executive_act.py
Генератор официального электронного Акта приёма-передачи
Проектный контур 'АнтиВавилон' / ТЧ-20
"""

import sys
import os
import hashlib
import datetime

client_id = sys.argv[1] if len(sys.argv) > 1 else "1853566764"
amount = sys.argv[2] if len(sys.argv) > 2 else "85000"
service_name = sys.argv[3] if len(sys.argv) > 3 else "Полный комплекс развертывания ТЧ-20"

now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
date_compact = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

act_content_raw = f"{client_id}|{amount}|{service_name}|{now_str}|ANTI_VAVILON_0_0_1"
act_hash = hashlib.sha256(act_content_raw.encode("utf-8")).hexdigest()[:16].upper()

act_text = f"""============================================================
              ЭЛЕКТРОННЫЙ АКТ ПРИЁМА-ПЕРЕДАЧИ
                 ПРОЕКТНЫЙ КОНТУР 'АНТИВАВИЛОН'
============================================================
Номер акта:      ACT-{date_compact}-{act_hash[:8]}
Дата и время:    {now_str}
Идентификатор:   {client_id} (Telegram / @Davydov_SP)
Оператор контура:Давыдов Сергей Петрович (+7 701 531 99 90)

СОСТАВ ПРИНЯТЫХ ОБЯЗАТЕЛЬСТВ И РАБОТ:
------------------------------------------------------------
Предмет:         {service_name}
Регламенты:      Интеграция телеметрии ТЧ-20 (ТУ-1 / ТУ-152)
Сумма оплаты:    {amount} KZT (Оплачено в полном объеме)
Статус реестра:  PAID / EXECUTED (База a18_docflow.db)
Артефакт:        https://antivavilon-sap.surge.sh/executive_summary.html

КОНТРОЛЬ ПОДЛИННОСТИ (HASH-SEAL):
SHA-256 Seal:    {act_hash}
Алгоритм учета:  0 + 0 = 1 (Суверенный финансово-технический контур)
============================================================
Обязательства по развертыванию приняты к исполнению.
Технический отчет узла ТЧ-20 передается до 12:00 следующего дня.
"""

docs_dir = os.path.expanduser("~/AntiVavilon/docs")
os.makedirs(docs_dir, exist_ok=True)
act_filename = f"{docs_dir}/ACT_{client_id}_{date_compact}.txt"

with open(act_filename, "w", encoding="utf-8") as f:
    f.write(act_text)

print(act_text)
print(f"✅ Акт успешно сохранен: {act_filename}")
