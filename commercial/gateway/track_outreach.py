#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A18 Systems — B2B Outreach Tracker
Обновляет статус взаимодействия с контрагентом в data/b2b_leads.csv
"""
import csv
import os
import sys
from datetime import datetime

LEADS_FILE = os.path.expanduser("~/AntiVavilon/data/b2b_leads.csv")

def update_status(target_company, new_status, channel="HH_MESSAGE"):
    if not os.path.exists(LEADS_FILE):
        print(f"[-] Файл {LEADS_FILE} не найден.")
        return

    rows = []
    found = False
    with open(LEADS_FILE, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        rows.append(header)
        for row in reader:
            if not row:
                continue
            if target_company.lower() in row[1].lower():
                row[0] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                row[5] = f"{new_status}[{channel}]"
                found = True
                print(f"[+] Обновлен статус для {row[1]} -> {row[5]}")
            rows.append(row)

    if found:
        with open(LEADS_FILE, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerows(rows)
    else:
        print(f"[-] Контрагент '{target_company}' не найден в базе.")

if __name__ == "__main__":
    if len(sys.argv) >= 3:
        channel = sys.argv[3] if len(sys.argv) > 3 else "HH"
        update_status(sys.argv[1], sys.argv[2], channel)
    else:
        print("Использование: track_outreach.py <Имя_Компании> <СТАТУС> [КАНАЛ]")
        print("Пример: track_outreach.py METS_OIL SENT_PITCH TG")
