import time
import subprocess
import os
import json
import a18_outreach_engine

BASE_DIR = os.path.expanduser("~/AntiVavilon")
LEADS_FILE = os.path.join(BASE_DIR, "docs/leads/kazakhstan_b2b_leads.json")
TARGET_COUNT = 4
DELAY_MINUTES = 12

def run_warmup():
    print("🚀 [A18 WARMUP] Запуск пакетного аутрича (4 цели)...")
    leads = a18_outreach_engine.normalize_and_load_leads()
    new_leads = [l for l in leads if l.get("status") == "new"]

    if not new_leads:
        print("✅ Все компании уже находятся в работе.")
        return

    for idx, lead in enumerate(new_leads[:TARGET_COUNT], 1):
        company = lead["company"]
        phone = lead.get("phone")
        link = lead.get("wa_link")
        
        print(f"\n[{idx}/{TARGET_COUNT}] 🎯 Цель: {company} (+{phone})")
        
        # Открытие чата WhatsApp
        subprocess.run(f"termux-open-url '{link}'", shell=True)
        
        # Фиксация статуса в логе
        a18_outreach_engine.mark_as_sent(company)
        print(f"✅ Статус обновлен на in_progress")

        if idx < TARGET_COUNT:
            print(f"⏳ Ожидание {DELAY_MINUTES} мин перед следующей отправкой...")
            time.sleep(DELAY_MINUTES * 60)

    print("\n🎉 Пакетная отправка завершена. Ждем входящие ответы.")

if __name__ == "__main__":
    run_warmup()
