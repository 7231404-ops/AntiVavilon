#!/usr/bin/env python3
import requests
from bs4 import BeautifulSoup
import time
from pathlib import Path

BASE = Path.home() / "AntiVavilon"
SALES = BASE / "sales"
QUERIES = [
    "элеватор Костанай",
    "зерновой терминал Костанай",
    "автовесовая Костанай",
    "транспортная компания Костанай весы"
]
HEADERS = {"User-Agent": "Mozilla/5.0"}

def search_2gis(query):
    url = f"https://2gis.kz/kostanay/search/{query}"
    resp = requests.get(url, headers=HEADERS, timeout=10)
    if resp.status_code != 200:
        print(f"⚠️  Ошибка {resp.status_code} для '{query}'")
        return []
    soup = BeautifulSoup(resp.text, "lxml")
    results = []
    for item in soup.select("div._1hfdd1n, article"):
        name_tag = item.select_one("a._1hfdd1n, a[href*='/firm/'], .title")
        phone_tag = item.select_one("span.phone, .contact__phone, .phoneNumber")
        if name_tag and name_tag.get_text(strip=True):
            name = name_tag.get_text(strip=True)
            phone = phone_tag.get_text(strip=True) if phone_tag else ""
            results.append({"enterprise": name, "phone": phone})
    return results

def main():
    all_contacts = []
    for q in QUERIES:
        print(f"🔍 Ищем: {q}")
        contacts = search_2gis(q)
        print(f"   Найдено: {len(contacts)}")
        all_contacts.extend(contacts)
        time.sleep(2)
    # Сохранение в contacts.md
    out = []
    existing = set()
    contacts_file = SALES / "contacts.md"
    if contacts_file.exists():
        for line in open(contacts_file, encoding="utf-8"):
            if line.strip().startswith("|") and "---" not in line:
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if cells[0]:
                    existing.add(cells[0])
    for c in all_contacts:
        if c["enterprise"] not in existing:
            out.append(f"| {c['enterprise']} | Директор |  | {c['phone']} |  |  |")
    if out:
        with open(contacts_file, "a", encoding="utf-8") as f:
            f.write("\n".join(out) + "\n")
        print(f"✅ Добавлено {len(out)} организаций")
    else:
        print("ℹ️ Новых не найдено")

if __name__ == "__main__":
    main()
