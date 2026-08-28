import json
import os
import re
import requests
import urllib.parse

BASE_DIR = os.path.expanduser("~/AntiVavilon")
LEADS_FILE = os.path.join(BASE_DIR, "docs/leads/kazakhstan_b2b_leads.json")

def enrich_contacts():
    if not os.path.exists(LEADS_FILE):
        print(" Ошибка: Файл базы не найден.")
        return

    with open(LEADS_FILE, "r", encoding="utf-8") as f:
        leads = json.load(f)

    print("🚀 [A18 ENRICHER] Начинаю поиск реальных телефонов организаций...")

    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    updated_count = 0

    for lead in leads:
        # Поиск только для тех, у кого стоит дефолтный номер
        if lead.get("phone") == "77088167639" or not lead.get("phone"):
            query = f"{lead['company']} {lead.get('city', '')} телефон контакты"
            url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
            try:
                res = requests.get(url, headers=headers, timeout=10)
                if res.status_code == 200:
                    # Поиск городских и мобильных номеров РК (+77... / 87...)
                    phones = re.findall(r'(?:\+?7|8)[\s\-\(]*\(?\d{3,4}\)?[\s\-]*\d{3}[\s\-]*\d{2}[\s\-]*\d{2}', res.text)
                    if phones:
                        clean = re.sub(r'\D', '', phones[0])
                        if clean.startswith("8"):
                            clean = "7" + clean[1:]
                        if len(clean) == 11:
                            lead["phone"] = clean
                            updated_count += 1
                            print(f"✅ Найдено для {lead['company']}: +{clean}")
            except Exception as e:
                pass

    with open(LEADS_FILE, "w", encoding="utf-8") as f:
        json.dump(leads, f, ensure_ascii=False, indent=2)

    print(f"🎉 Обогащение завершено! Обновлено реальных номеров: {updated_count}")

if __name__ == "__main__":
    enrich_contacts()
