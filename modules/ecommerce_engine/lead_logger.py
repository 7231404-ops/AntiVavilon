#!/usr/bin/env python3
import os
from collections import Counter

BASE_DIR = os.path.expanduser("~/AntiVavilon")
DATA_DIR = os.path.join(BASE_DIR, "data")
LEADS_FILE = os.path.join(DATA_DIR, "b2c_leads.csv")
os.makedirs(DATA_DIR, exist_ok=True)

ITEMS = {
    "1": ("Отпариватель Smart Steam", 6700),
    "2": ("Автокомпрессор A18-Pump", 9100),
    "3": ("Flame Diffuser (Увлажнитель)", 6500),
}

TARGET_POOL = 102400


def _read_leads():
    """Возвращает список (item, contact, margin_int)."""
    if not os.path.exists(LEADS_FILE):
        return []
    rows = []
    with open(LEADS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split(";")
            if len(parts) >= 3 and parts[2].isdigit():
                rows.append((parts[0], parts[1], int(parts[2])))
    return rows


def get_total_profit():
    return sum(m for _, _, m in _read_leads())


def is_duplicate(item_name, contact):
    for it, ct, _ in _read_leads():
        if it == item_name and ct == contact:
            return True
    return False


def print_summary():
    rows = _read_leads()
    by_item = Counter()
    total = 0
    for it, _, m in rows:
        by_item[it] += m
        total += m
    print("=== СВОДКА ПО ЛИДАМ ===")
    for name, s in by_item.items():
        print(f"  {name}: {s:>8} KZT")
    print(f"  Всего лидов: {len(rows)}")
    print(f"  ИТОГО:       {total:>8} KZT / {TARGET_POOL} KZT")


def main():
    print("=== ФИКСАЦИЯ ТЕСТОВОГО СПРОСА (0+0=1) ===")
    for k, (name, margin) in ITEMS.items():
        print(f"{k}. {name} (+{margin} KZT)")
    print("0. Отмена / Назад")

    while True:
        choice = input("Выберите товар [1-3, 0 для отмены]: ").strip()
        if choice == "0":
            print("Отмена.")
            return
        if choice in ITEMS:
            break
        print("[!] Введите 1-3 или 0.")

    item_name, margin = ITEMS[choice]
    contact = input("Контакт клиента (телефон/имя): ").strip() or "Не указан"
    contact = contact.replace(";", ",")

    if is_duplicate(item_name, contact):
        print(f"\n[!] Дубль: {item_name} | {contact} уже зафиксирован. Пропуск.")
        print_summary()
        return

    with open(LEADS_FILE, "a", encoding="utf-8") as f:
        f.write(f"{item_name};{contact};{margin}\n")

    print(f"\n[+] Заявка зафиксирована: {item_name} | {contact}")
    print_summary()


if __name__ == "__main__":
    main()
