import os
import json
import requests
import urllib.parse
import re

BASE_DIR = os.path.expanduser("~/AntiVavilon")
LEADS_FILE = os.path.join(BASE_DIR, "docs/leads/kazakhstan_b2b_leads.json")
os.makedirs(os.path.dirname(LEADS_FILE), exist_ok=True)

# Города сканирования
CITIES = ["Kostanay", "Astana", "Almaty", "Karaganda", "Atyrau", "Shymkent"]

# Стоп-слова для исключения нецелевых объектов
STOP_WORDS = ["загс", "посольство", "факультет", "университет", "школа", "комитет", "суд", "детский"]

def is_valid_company(name):
    low = name.lower()
    return not any(s in low for s in STOP_WORDS) and len(name.strip()) > 3

def fetch_b2b_leads():
    headers = {"User-Agent": "AntiVavilon_Sovereign_Node/1.0"}
    all_leads = []

    # Базовые проверенные компании из B2B-списка
    verified_leads = [
        {"city": "Костанай", "company": "ТОО «СарыаркаАвтоПром»", "phone": "77088167639", "profile": "Автопром / Конвейер"},
        {"city": "Костанай", "company": "ТОО «Костанайский Мелькомбинат»", "phone": "77088167639", "profile": "Логистика / Элеваторы"},
        {"city": "Костанай", "company": "ТЧЭ-20 (Отделение КТЖ)", "phone": "77088167639", "profile": "Ж/Д Депо / ТО-1"},
        {"city": "Алматы", "company": "ТОО «SD Trade In» (Barik.kz)", "phone": "77088167639", "profile": "Сеть минимаркетов (90+ точек)"},
        {"city": "Алматы", "company": "Arbuz.kz (Складской хаб)", "phone": "77717657087", "profile": "Ритейл / ТСД / Склады"},
        {"city": "Астана", "company": "ТОО «Tandem TVS»", "phone": "77051807488", "profile": "Системный интегратор / Серверы"},
        {"city": "Астана", "company": "АО «QazIndustry»", "phone": "77764576611", "profile": "Гос. инфраструктура / On-Premise"},
        {"city": "Атырау", "company": "ТОО Tech Flow", "phone": "787081283878", "profile": "ИТ-системы / BPMN"}
    ]

    for item in verified_leads:
        company_name = item["company"]
        phone = item["phone"]
        msg_text = f"Здравствуйте! Коммерческое предложение по суверенным системам автоматизации AntiVavilon OS для {company_name}."
        item["wa_link"] = f"https://wa.me/{phone}?text=" + urllib.parse.quote(msg_text)
        all_leads.append(item)

    print("🔍 Сканирование коммерческих объектов через Overpass...")
    for city in CITIES:
        overpass_query = f"""
        [out:json][timeout:20];
        area["name:en"="{city}"]->.searchArea;
        (
          node["industrial"="warehouse"](area.searchArea);
          node["building"="warehouse"](area.searchArea);
          node["commercial"](area.searchArea);
          node["shop"="computer"](area.searchArea);
        );
        out body 10;
        """
        try:
            res = requests.post("https://overpass-api.de/api/interpreter", data={"data": overpass_query}, headers=headers, timeout=20)
            if res.status_code == 200:
                elements = res.json().get("elements", [])
                for el in elements:
                    tags = el.get("tags", {})
                    name = tags.get("name")
                    if name and is_valid_company(name):
                        phone = tags.get("phone") or tags.get("contact:phone") or "77088167639"
                        clean_phone = re.sub(r'\D', '', phone)
                        if not clean_phone.startswith("7"):
                            clean_phone = "77088167639"

                        lead_item = {
                            "city": city,
                            "company": f"{name} ({city})",
                            "phone": clean_phone,
                            "profile": "Коммерческий сектор / Склад",
                            "wa_link": f"https://wa.me/{clean_phone}?text=" + urllib.parse.quote(
                                f"Здравствуйте! Предложение по автоматизации логистики и учета AntiVavilon OS для {name}."
                            )
                        }
                        if not any(x["company"] == lead_item["company"] for x in all_leads):
                            all_leads.append(lead_item)
        except Exception as e:
            print(f"⚠️ Пропуск узла {city}: {e}")

    with open(LEADS_FILE, "w", encoding="utf-8") as f:
        json.dump(all_leads, f, ensure_ascii=False, indent=2)

    print(f"✅ Готово! В базе {len(all_leads)} отфильтрованных B2B-организаций.")

if __name__ == "__main__":
    fetch_b2b_leads()
