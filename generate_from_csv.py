#!/usr/bin/env python3
import csv
from pathlib import Path

BASE = Path.home() / "AntiVavilon"
SALES = BASE / "sales"

def load_templates():
    """Читает contact_templates.md и возвращает словарь {роль: текст}."""
    templates = {}
    current_role = None
    current_text = []
    with open(SALES / "contact_templates.md", "r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("## "):
                if current_role and current_text:
                    templates[current_role] = "".join(current_text).strip()
                header = line[3:].strip()
                # Определяем роль
                if "Директор" in header:
                    current_role = "Директор"
                elif "Главный инженер" in header:
                    current_role = "Главный инженер"
                elif "IT" in header:
                    current_role = "IT"
                elif "Начальник весовой" in header:
                    current_role = "Начальник весовой"
                else:
                    current_role = None
                current_text = []
            else:
                if current_role is not None:
                    current_text.append(line)
        if current_role and current_text:
            templates[current_role] = "".join(current_text).strip()
    return templates

def load_contacts():
    """Читает contacts.csv и возвращает список словарей."""
    contacts = []
    with open(SALES / "contacts.csv", "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            enterprise = row.get("enterprise", "").strip()
            if enterprise:  # пропускаем пустые строки
                contacts.append({
                    "enterprise": enterprise,
                    "role": row.get("role", "").strip(),
                    "name": row.get("name", "").strip(),
                    "phone": row.get("phone", "").strip(),
                    "email": row.get("email", "").strip(),
                })
    return contacts

def generate_messages(contacts, templates):
    messages = []
    for c in contacts:
        role = c["role"]
        name = c["name"]
        template = templates.get(role, templates.get("Директор", ""))
        if not template:
            continue
        # Подставляем имя (если есть)
        if name:
            msg = template.replace("[Имя]", name)
        else:
            msg = template.replace("[Имя]", "коллега")
        messages.append(f"=== {c['enterprise']} | {role} | {name or 'без имени'} ===")
        messages.append(msg)
        messages.append("\n" + "-" * 40 + "\n")
    return messages

def main():
    templates = load_templates()
    if not templates:
        print("❌ Шаблоны не найдены. Проверь sales/contact_templates.md")
        return
    contacts = load_contacts()
    if not contacts:
        print("❌ Контакты не найдены. Заполни sales/contacts.csv (минимум 1 предприятие).")
        return
    messages = generate_messages(contacts, templates)
    out_file = SALES / "outreach_messages.txt"
    with open(out_file, "w", encoding="utf-8") as f:
        f.write("\n".join(messages))
    print(f"✅ Сгенерировано {len(contacts)} сообщений -> {out_file}")

if __name__ == "__main__":
    main()
