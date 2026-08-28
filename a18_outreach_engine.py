import os
import json
import random
import urllib.parse
from datetime import datetime

BASE_DIR = os.path.expanduser("~/AntiVavilon")
LEADS_FILE = os.path.join(BASE_DIR, "docs/leads/kazakhstan_b2b_leads.json")
LOG_FILE = os.path.join(BASE_DIR, "docs/leads/outreach_log.csv")

CITY_MAP = {
    "Kostanay": "Костанай", "Astana": "Астана", "Almaty": "Алматы",
    "Karaganda": "Караганда", "Atyrau": "Атырау", "Shymkent": "Шымкент"
}

TEMPLATES = {
    "Пром": [
        "Здравствуйте! Направляем коммерческое предложение по автоматизации промзон и дефектовки AntiVavilon OS для {company}.",
        "Добрый день! Разработали суверенный микро-контур контроля оборудования и накладных для {company}. Готовы прислать детали."
    ],
    "Ритейл": [
        "Здравствуйте! Предлагаем решение по интеграции складских ТСД, касс и Active Directory AntiVavilon OS для {company}.",
        "Приветствуем! Готовы показать пилотный шлюз учета логистики и минимаркетов для {company}."
    ],
    "ИТ": [
        "Здравствуйте! Предлагаем локальный On-Premise шлюз и авто-выписку АВР/Счетов AntiVavilon OS для {company}.",
        "Добрый день! Готовое решение по мониторингу серверов и запечатыванию логов в SHA-256 для {company}."
    ]
}

def normalize_and_load_leads():
    if not os.path.exists(LEADS_FILE):
        return []

    with open(LEADS_FILE, "r", encoding="utf-8") as f:
        leads = json.load(f)

    updated = False
    for item in leads:
        raw_city = item.get("city", "Костанай")
        item["city"] = CITY_MAP.get(raw_city, raw_city)

        if "status" not in item:
            item["status"] = "new"
            updated = True

        profile = item.get("profile", "").lower()
        company = item.get("company", "")

        if any(w in profile for w in ["авто", "пром", "депо", "ктж", "конвейер"]):
            category = "Пром"
        elif any(w in profile for w in ["ритейл", "склад", "маркет", "логистика"]):
            category = "Ритейл"
        else:
            category = "ИТ"

        tpl = random.choice(TEMPLATES[category])
        text = tpl.format(company=company)
        phone = str(item.get("phone", "77088167639")).replace("+", "").strip()
        item["wa_link"] = f"https://wa.me/{phone}?text=" + urllib.parse.quote(text)

    if updated:
        with open(LEADS_FILE, "w", encoding="utf-8") as f:
            json.dump(leads, f, ensure_ascii=False, indent=2)

    return leads

def mark_as_sent(company_name):
    leads = normalize_and_load_leads()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    file_exists = os.path.exists(LOG_FILE) and os.stat(LOG_FILE).st_size > 0

    with open(LOG_FILE, "a", encoding="utf-8") as log:
        if not file_exists:
            log.write("datetime,company,city,phone,status\n")

    for lead in leads:
        if lead["company"] == company_name and lead["status"] == "new":
            lead["status"] = "in_progress"
            lead["last_contact"] = now
            with open(LOG_FILE, "a", encoding="utf-8") as log:
                log.write(f'{now},"{lead["company"]}","{lead["city"]}",{lead["phone"]},in_progress\n')

    with open(LEADS_FILE, "w", encoding="utf-8") as f:
        json.dump(leads, f, ensure_ascii=False, indent=2)
    print(f"✅ {company_name} переведен в статус 'in_progress' и записан в лог.")

def get_outreach_payload():
    leads = normalize_and_load_leads()
    new_leads = [l for l in leads if l.get("status") == "new"]

    if not new_leads:
        return "✅ Все B2B-лиды в базе обработаны! Запустите a18_lead_parser.py для сбора новых."

    msg = f"🇰🇿 <b>B2B АУТРИЧ КАЗАХСТАН (Новых лидов: {len(new_leads)} / Всего: {len(leads)})</b>\n"
    msg += "🛡 <i>Включен трекинг статусов и запись в outreach_log.csv</i>\n\n"

    for idx, lead in enumerate(new_leads[:5], 1):
        city = lead.get('city')
        name = lead.get('company')
        link = lead.get('wa_link')
        phone = lead.get('phone')
        msg += f"{idx}. 🏢 <b>{name}</b> [{city}]\n"
        msg += f"   📞 <code>+{phone}</code>\n"
        msg += f"   👉 <a href='{link}'>Отправить КП в WhatsApp</a>\n\n"

    msg += "<i>После отправки переведите статус командой:</i>\n"
    msg += "<code>python3 -c \"import a18_outreach_engine; a18_outreach_engine.mark_as_sent('НАЗВАНИЕ')\"</code>"
    return msg

if __name__ == "__main__":
    print(get_outreach_payload())

def mark_as_answered(company_name, note=""):
    leads = normalize_and_load_leads()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for lead in leads:
        if lead["company"] == company_name:
            lead["status"] = "answered"
            lead["answered_at"] = now
            lead["notes"] = note

    with open(LEADS_FILE, "w", encoding="utf-8") as f:
        json.dump(leads, f, ensure_ascii=False, indent=2)

    with open(LOG_FILE, "a", encoding="utf-8") as log:
        log.write(f'{now},"{company_name}","ANSWERED","{note}",answered\n')

    print(f"🔥 Лид {company_name} успешно переведен в статус 'ANSWERED'!")
