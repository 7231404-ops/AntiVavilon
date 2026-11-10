#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Citadel A18: B2B Lead Scoring & Dispatcher Bridge
Пакетный скоринг и импорт лидов из b2b_leads.csv в raw_inbox
"""

import os
import csv
import json
import time
from pathlib import Path

BASE = Path("/data/data/com.termux/files/home/AntiVavilon")
CSV_PATH = BASE / "data" / "b2b_leads.csv"
INBOX_DIR = BASE / "data" / "pipeline" / "raw_inbox"
INBOX_DIR.mkdir(parents=True, exist_ok=True)

def calculate_score(row):
    score = 50
    # Региональный приоритет
    if row.get("region") == "Костанай":
        score += 30
    elif row.get("region") == "Астана":
        score += 20
        
    # Ключевой сегмент
    kw = row.get("keyword", "").lower()
    if kw in ["продажа спецтехники", "дистрибуция", "оптовые продажи"]:
        score += 15
    elif kw in ["снабжение", "логистика"]:
        score += 10
        
    # Бюджет / Зарплата
    salary = row.get("salary", "")
    if any(curr in salary for curr in ["RUR", "KZT", "USD"]) and salary != "Договорная":
        score += 10
        
    return min(score, 100)

def main():
    if not CSV_PATH.exists():
        print("[!] b2b_leads.csv не найден")
        return

    with open(CSV_PATH, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    print(f"[{time.strftime('%H:%M:%S')}] Обработка {len(rows)} лидов...")
    
    queued = 0
    for r in rows:
        lead_id = r.get("id") or str(hash(r.get("url", "")))
        out_file = INBOX_DIR / f"lead_{lead_id}.json"
        
        # Если карточка уже существует или обработана — пропускаем
        if out_file.exists():
            continue
            
        score = calculate_score(r)
        lead_payload = {
            "lead_id": lead_id,
            "company": r.get("company", "Не указано"),
            "vacancy": r.get("title", ""),
            "region": r.get("region", ""),
            "keyword": r.get("keyword", ""),
            "salary": r.get("salary", ""),
            "url": r.get("url", ""),
            "score": score,
            "task": f"B2B интеграция: автоматизация учета и поставок ({r.get('keyword')})",
            "source": "hh.kz",
            "imported_at": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
        with open(out_file, "w", encoding="utf-8") as out:
            json.dump(lead_payload, out, ensure_ascii=False, indent=2)
        queued += 1

    print(f"[✓] В очередь raw_inbox загружено: {queued} карточек")

if __name__ == "__main__":
    main()
