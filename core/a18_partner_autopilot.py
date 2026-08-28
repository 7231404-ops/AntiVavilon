#!/usr/bin/env python3
"""
A18 Partner Autopilot v1.0
Ежедневно проверяет статусы партнёров и предлагает действия.
После подключения Gmail сможет отправлять follow-up автоматически.
"""
import os, json, glob
from datetime import datetime, timedelta

PIPELINE_DIR = "a18_go_to_market/partners"
TODAY = datetime.now().date()

def load_partner(partner_path):
    opp_file = os.path.join(partner_path, "opportunity.json")
    if not os.path.exists(opp_file):
        return None
    with open(opp_file, 'r') as f:
        return json.load(f)

def days_since(date_str):
    if not date_str:
        return None
    try:
        d = datetime.strptime(date_str, "%Y-%m-%d").date()
        return (TODAY - d).days
    except:
        return None

def main():
    print("=== A18 Partner Autopilot ===\n")
    partners = glob.glob(f"{PIPELINE_DIR}/*/")
    actions = []

    for p_dir in sorted(partners):
        data = load_partner(p_dir)
        if not data:
            continue
        company = data.get("company", "?")
        status = data.get("status", "?")
        last_contact = data.get("first_contact_date", "")
        days = days_since(last_contact)

        print(f"Партнёр: {company}")
        print(f"  Статус: {status} | Дней с контакта: {days if days is not None else '?'}")

        if status == "CONTACT_ESTABLISHED" and days is not None:
            if days >= 3 and days < 5:
                action = f"⏰ Напомнить: отправить follow-up для {company} (файл follow_up_day3.txt)"
                actions.append(action)
                print(f"  -> {action}")
            elif days >= 5:
                action = f"⚠️  Критично: {company} молчит {days} дней. Рекомендуется звонок или повторный контакт."
                actions.append(action)
                print(f"  -> {action}")
            else:
                print("  -> Ждём ответа.")
        elif status == "CONTACT_PENDING":
            print("  -> Ожидает первого сообщения.")
        elif status == "NEGOTIATION":
            print("  -> В переговорах.")
        elif status == "PILOT":
            print("  -> Пилот активен.")
        print()

    if actions:
        print("\n=== РЕКОМЕНДУЕМЫЕ ДЕЙСТВИЯ ===")
        for a in actions:
            print(a)
    else:
        print("Все партнёры в порядке. Действий не требуется.")

if __name__ == "__main__":
    main()
