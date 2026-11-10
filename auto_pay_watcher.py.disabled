#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import subprocess
from datetime import datetime

BUFFER_FILE = "incoming_payments.csv"
ARCHIVE_FILE = "incoming_payments_archive.log"

def check_and_reconcile():
    if not os.path.exists(BUFFER_FILE):
        return

    with open(BUFFER_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()

    if not lines:
        return

    unprocessed = []
    archive_entries = []

    for line in lines:
        clean = line.strip()
        if not clean or clean.startswith("#"):
            continue

        parts = [p.strip() for p in clean.split(",")]
        # Формат: doc_number, amount [, tx_id]
        if len(parts) >= 2:
            inv_num = parts[0]
            amount = parts[1]
            tx_id = parts[2] if len(parts) >= 3 else f"CSV-{datetime.now().strftime('%Y%m%d%H%M%S')}"

            print(f"[*] Авто-детектор: проверка оплаты {inv_num} (номинал: {amount} KZT, TX: {tx_id})")
            res = subprocess.run(["python3", "confirm_pay.py", inv_num, amount, tx_id, "CSV_WATCHER"], capture_output=True, text=True)
            print(res.stdout)
            if res.stderr:
                print(res.stderr, file=sys.stderr)

            # Добавляем в постоянный архив вместе с кодом возврата
            status_tag = "SUCCESS" if res.returncode == 0 else f"FAILED_ERR_{res.returncode}"
            archive_entries.append(f"{datetime.now().isoformat()} | {clean} | {status_tag}\n")
        else:
            unprocessed.append(line)

    # 1. Запись в постоянный несгораемый архив
    if archive_entries:
        with open(ARCHIVE_FILE, "a", encoding="utf-8") as af:
            af.writelines(archive_entries)

    # 2. Очистка буфера от обработанных строк (оставляем только нераспознанный мусор)
    with open(BUFFER_FILE, "w", encoding="utf-8") as f:
        for rem in unprocessed:
            f.write(rem)

if __name__ == "__main__":
    check_and_reconcile()
