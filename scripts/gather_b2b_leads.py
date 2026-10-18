#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Citadel A18: B2B Lead Generator (Open HH API)
Алгоритм выгрузки открытых B2B вакансий Костаная и Астаны
"""

import urllib.request
import urllib.parse
import json
import csv
import os
import time

AREAS = {
    "Костанай": "1943",
    "Астана": "159"
}

KEYWORDS = [
    "логистика",
    "снабжение",
    "маркетолог",
    "продажа спецтехники",
    "оптовые продажи",
    "дистрибуция"
]

OUT_CSV = os.path.expanduser("~/AntiVavilon/data/b2b_leads.csv")
os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)

HEADERS = {
    "User-Agent": "CitadelA18-B2BScout/1.0 (contact@a18.systems)"
}

def search_vacancies(area_id, text):
    params = {
        "area": area_id,
        "text": text,
        "per_page": 10,
        "only_with_salary": "false"
    }
    url = f"https://api.hh.ru/vacancies?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read().decode("utf-8")).get("items", [])
    except Exception as e:
        print(f"[!] Ошибка запроса ({text}): {e}")
        return []

def get_vacancy_detail(vac_id):
    url = f"https://api.hh.ru/vacancies/{vac_id}"
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception:
        return {}

print("🚀 Запуск разведки открытого контура B2B (Костанай + Астана)...")
leads = []
seen_employers = set()

for city, area_id in AREAS.items():
    print(f"\n[+] Сбор по региону: {city}...")
    for kw in KEYWORDS:
        items = search_vacancies(area_id, kw)
        for itm in items:
            emp = itm.get("employer", {})
            emp_name = emp.get("name", "Компания").strip()
            if emp_name in seen_employers:
                continue
            seen_employers.add(emp_name)

            vac_id = itm.get("id")
            vac_title = itm.get("name", "")
            vac_url = itm.get("alternate_url", "")
            
            detail = get_vacancy_detail(vac_id)
            contacts = detail.get("contacts") or {}
            c_name = contacts.get("name", "Руководитель")
            phones = contacts.get("phones", [])
            phone_str = ""
            if phones:
                p = phones[0]
                phone_str = f"+{p.get('country', '7')}{p.get('city', '')}{p.get('number', '')}"

            # Формируем персонализированную открывашку
            pitch = (
                f"Здравствуйте, {c_name}! Увидел компанию {emp_name} на hh. "
                f"Я Сергей Давыдов (A18.SYSTEMS, Костанай). "
                f"Знаю, что поиск людей на ведение контента и маркетинг отнимает много времени. "
                f"Мы берем ваши рабочие аудиосообщения или созвоны и за 48 часов собираем экспертные посты и кейсы для соцсетей компании. "
                f"Без найма в штат. Абонемент — 102 400 KZT/мес (акты, Kaspi Pay). "
                f"Можем бесплатно протестировать 1 ваше аудио на 3 минуты?"
            )

            leads.append({
                "city": city,
                "employer": emp_name,
                "vacancy": vac_title,
                "contact_person": c_name,
                "phone": phone_str,
                "url": vac_url,
                "pitch": pitch
            })
            time.sleep(0.3)

with open(OUT_CSV, "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["city", "employer", "vacancy", "contact_person", "phone", "url", "pitch"])
    writer.writeheader()
    writer.writerows(leads)

print(f"\n[✓] Разведка завершена! Собрано уникальных B2B-контактов: {len(leads)}")
print(f"[✓] База сохранена в: {OUT_CSV}")
