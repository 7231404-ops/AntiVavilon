#!/usr/bin/env python3
import json
import csv
from pathlib import Path

base_dir = Path("/data/data/com.termux/files/home/AntiVavilon")
crm_file = base_dir / "data/crm/outreach_ready.jsonl"
out_csv = base_dir / "reports/leads.csv"

if not crm_file.exists():
    print("[-] Файл CRM не найден")
    exit(1)

rows = []
with open(crm_file, "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line:
            rows.append(json.loads(line))

fieldnames = ["lead_id", "company", "region", "score", "url"]
with open(out_csv, "w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)

print(f"[✓] Успешно: {len(rows)} лидов экспортировано в {out_csv}")
