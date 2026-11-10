#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import csv, json
from pathlib import Path

BASE = Path("/data/data/com.termux/files/home/AntiVavilon")
IN_CSV = BASE / "data" / "b2b_leads.csv"
OUT_READY = BASE / "data" / "crm" / "outreach_ready.jsonl"
DISPATCHED = BASE / "data" / "crm" / "dispatched_leads.jsonl"

STOP_VACANCIES = [
    "курьер", "комплектовщик", "экспедитор", "водитель",
    "грузчик", "уборщи", "охранник", "госзакуп", "юрист",
    "инспектор", "прораб", "монтажник", "сварщик", "удаленн",
    "remote", "разработчик", "программист"
]

STOP_COMPANIES = [
    "ргкп", "кгу", "гкп", "пхв", "гу ", "государственн", "казенн",
    "школа", "гимназия", "ясли-сад", "академия", "логистик", "транс",
    "министерство", "ведомство", "департамент", "администрация", "камчат", "росси", "связи",
    "камчатск", "москв", "петербург", "невада", "правительств"
]

TARGET_ROLES = ["продавец", "кассир", "администратор магазина", "управляющий", "товаровед", "продавец-консультант"]

OFFER_TEMPLATE = (
    "Здравствуйте! Видим, что ищете сотрудника в магазин. "
    "Мы в Костанае делаем узел Citadel A18 — защита кассы от сбоев интернета: "
    "чеки, серийники и гарантия доступны локально, при связи само уходит в ОФД и 1С. "
    "Тест-драйв: https://webapp.a18.systems "
    "Тариф 5000₸/витрина. Связь: @Davydov_SP / WA https://wa.me/77785604142"
)

def is_target_lead(company, title):
    c_lower = company.lower()
    t_lower = title.lower()
    
    for sw in STOP_COMPANIES:
        if sw in c_lower:
            return False
            
    for sv in STOP_VACANCIES:
        if sv in t_lower:
            return False
            
    if not any(tr in t_lower for tr in TARGET_ROLES):
        return False
        
    return True

def main():
    dispatched_ids = set()
    if DISPATCHED.exists():
        with open(DISPATCHED, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    try:
                        dispatched_ids.add(str(json.loads(line).get("lead_id")))
                    except Exception:
                        pass

    if not IN_CSV.exists():
        print("[!] b2b_leads.csv не найден.")
        return

    leads = []
    seen = set()
    with open(IN_CSV, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            lid = r.get("id", "").strip()
            comp = r.get("company", "").strip()
            title = r.get("title", "").strip()
            url = r.get("url", "").strip()
            
            if not lid or lid in dispatched_ids or lid in seen:
                continue
            if not is_target_lead(comp, title):
                continue
                
            seen.add(lid)
            leads.append({
                "lead_id": lid,
                "company": comp,
                "region": "Костанай",
                "vacancy": title,
                "vacancy_url": url,
                "pitch_text": OFFER_TEMPLATE
            })

    OUT_READY.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_READY, "w", encoding="utf-8") as f:
        for lead in leads:
            f.write(json.dumps(lead, ensure_ascii=False) + "\n")

    print(f"[✓] Очередь очищена от госорганов и РФ. В очереди: {len(leads)} целевых ритейлеров Костаная.")

if __name__ == "__main__":
    main()
