import time
import subprocess
import os
import json
from datetime import datetime
import a18_outreach_engine

BASE_DIR = os.path.expanduser("~/AntiVavilon")
LEADS_FILE = os.path.join(BASE_DIR, "docs/leads/kazakhstan_b2b_leads.json")

# Безопасные настройки автопостинга
DAILY_LIMIT = 5
PAUSE_SECONDS = 900  # 15 минут паузы между отправками

def run_auto_outreach():
    print("🚀 [A18 AUTO-POSTER] Запуск автономного цикла B2B-аутрича...")
    
    if not os.path.exists(LEADS_FILE):
        print(" Ошибка: База лидов не найдена.")
        return

    with open(LEADS_FILE, "r", encoding="utf-8") as f:
        leads = json.load(f)

    new_leads = [l for l in leads if l.get("status") == "new"]

    if not new_leads:
        print("✅ Все компании в базе уже обработаны! Отдыхаем.")
        return

    print(f"📋 Найдено новых лидов: {len(new_leads)}. Начинаю пакетную обработку (Лимит: {DAILY_LIMIT})...")

    processed_count = 0
    for lead in new_leads[:DAILY_LIMIT]:
        company = lead["company"]
        wa_link = lead.get("wa_link")
        city = lead.get("city", "РК")

        processed_count += 1
        print(f"\n────────────── [{processed_count}/{DAILY_LIMIT}] ──────────────")
        print(f"🏢 Компания: {company} [{city}]")
        print(f"📞 Телефон: +{lead.get('phone')}")
        print(f"🔗 Ссылка: {wa_link}")

        # Авто-открытие ссылки через системный браузер / WhatsApp
        try:
            cmd = f"termux-open-url '{wa_link}'"
            subprocess.run(cmd, shell=True, check=True)
            print("📲 Ссылка отправлена в WhatsApp!")
        except Exception as e:
            print(f"⚠️ Предупреждение при открытии ссылки: {e}")

        # Фиксируем отправку в базе и CSV-логе
        a18_outreach_engine.mark_as_sent(company)

        if processed_count < DAILY_LIMIT:
            print(f"⏳ Безопасная пауза перед следующим контактом: {PAUSE_SECONDS} сек. (15 минут)...")
            time.sleep(PAUSE_SECONDS)

    print(f"\n🎉 Пакет из {processed_count} компаний успешно обработан и занесен в CRM-лог!")

if __name__ == "__main__":
    run_auto_outreach()
