import os
import json

BASE_DIR = os.path.expanduser("~/AntiVavilon")
LEADS_FILE = os.path.join(BASE_DIR, "docs/leads/kazakhstan_b2b_leads.json")

def show_dashboard():
    if not os.path.exists(LEADS_FILE):
        print("База лидов не найдена.")
        return

    with open(LEADS_FILE, "r", encoding="utf-8") as f:
        leads = json.load(f)

    total = len(leads)
    new_c = sum(1 for l in leads if l.get("status") == "new")
    prog_c = sum(1 for l in leads if l.get("status") == "in_progress")
    ans_c = sum(1 for l in leads if l.get("status") == "answered")

    print("\n" + "="*45)
    print(" 📊 A18 SOVEREIGN CRM DASHBOARD")
    print("="*45)
    print(f" Всего лидов в базе:   {total}")
    print(f" ⏳ Новые (в очереди): {new_c}")
    print(f" 📲 В работе (отправлено): {prog_c}")
    print(f" 🔥 Ответили (горячие):   {ans_c}")
    print("="*45)

    if prog_c > 0:
        print("\n[ТЕКУЩИЕ В РАБОТЕ]:")
        for l in leads:
            if l.get("status") == "in_progress":
                print(f" • {l['company']} [{l.get('city')}] -> +{l.get('phone')}")

    print("\n" + "="*45)

if __name__ == "__main__":
    show_dashboard()
