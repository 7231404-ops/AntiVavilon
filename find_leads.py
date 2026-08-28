import requests
from bs4 import BeautifulSoup
import json
import time
from pathlib import Path

BASE = Path.home() / "AntiVavilon"
QUERIES = [
    "элеватор Костанай контакты",
    "зерновой терминал Костанай телефон",
    "автовесовая Костанай",
    "транспортная компания Костанай телефон",
    "госзакупки Костанай элеватор"
]
HEADERS = {"User-Agent": "Mozilla/5.0"}

def search_2gis(query):
    url = f"https://2gis.kz/kostanay/search/{query}"
    resp = requests.get(url, headers=HEADERS, timeout=10)
    if resp.status_code != 200:
        print(f"2GIS: HTTP {resp.status_code} для '{query}'")
        return []
    soup = BeautifulSoup(resp.text, "lxml")
    results = []
    for card in soup.select("div._1hfdd1n, article"):
        name_tag = card.select_one("a._1hfdd1n, .title")
        phone_tag = card.select_one("span.phone, .contact__phone, .phoneNumber")
        if name_tag and name_tag.get_text(strip=True):
            results.append({
                "company": name_tag.get_text(strip=True),
                "phone": phone_tag.get_text(strip=True) if phone_tag else "",
                "source": "2GIS"
            })
    return results

def search_yellowpages(query):
    url = f"https://yellowpages.kz/ru/poisk?query={query}"
    resp = requests.get(url, headers=HEADERS, timeout=10)
    if resp.status_code != 200:
        print(f"YellowPages: HTTP {resp.status_code} для '{query}'")
        return []
    soup = BeautifulSoup(resp.text, "lxml")
    results = []
    for item in soup.select("div.company"):
        name_tag = item.select_one("a.company-name")
        phone_tag = item.select_one("span.phone")
        if name_tag:
            results.append({
                "company": name_tag.get_text(strip=True),
                "phone": phone_tag.get_text(strip=True) if phone_tag else "",
                "source": "YellowPages"
            })
    return results

def main():
    all_leads = []
    for q in QUERIES:
        print(f"🔍 Ищем: {q}")
        leads = search_2gis(q) + search_yellowpages(q)
        print(f"   Найдено: {len(leads)}")
        all_leads.extend(leads)
        time.sleep(2)

    seen = set()
    unique = []
    for lead in all_leads:
        if lead["company"] not in seen:
            seen.add(lead["company"])
            unique.append(lead)

    out_file = BASE / "leads_found.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(unique, f, ensure_ascii=False, indent=2)
    print(f"✅ Сохранено {len(unique)} уникальных лидов в {out_file}")

if __name__ == "__main__":
    main()
