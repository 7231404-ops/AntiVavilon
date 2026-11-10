#!/usr/bin/env python3
import json
import os
import glob

BASE = os.path.expanduser("~/AntiVavilon")
INBOX_DIR = os.path.join(BASE, "data", "pipeline", "processed_inbox")
OUT_FILE = os.path.join(BASE, "data", "crm", "outreach_ready.jsonl")
os.makedirs(os.path.dirname(OUT_FILE), exist_ok=True)

seen = set()
leads = []

if os.path.exists(INBOX_DIR):
    for fpath in glob.glob(os.path.join(INBOX_DIR, "*.json")):
        try:
            with open(fpath, "r", encoding="utf-8") as f:
                d = json.load(f)
                lid = str(d.get("lead_id") or d.get("id") or "")
                if lid and lid not in seen:
                    seen.add(lid)
                    leads.append(d)
        except Exception:
            pass

print(f"[*] Загружено уникальных лидов с точными ключами: {len(leads)}")

count = 0
with open(OUT_FILE, "w", encoding="utf-8") as out:
    for lead in leads:
        company = (lead.get("company") or "Руководству компании").strip()
        vacancy = (lead.get("vacancy") or "Специалист").strip()
        region = (lead.get("region") or "Костанай").strip()
        lid = lead.get("lead_id") or "0"
        url = lead.get("url") or ""

        v_lower = vacancy.lower()

        if any(w in v_lower for w in ["дизайн", "продаж", "менеджер", "консультант", "администратор"]):
            pitch = (
                f"Здравствуйте! Обратили внимание, что в «{company}» открыта вакансия «{vacancy}». "
                f"Мы развернули в г. {region} автономного ИИ-сотрудника A18 для первичной обработки обращений. "
                f"Он отвечает клиентам за 2 секунды ночью и в выходные, удерживает заказ и фиксирует оплату. "
                f"Бесплатный тест-драйв: https://t.me/A18SalesBot\n"
                f"Тариф: 5 000 ₸/мес. Витрина: https://webapp.a18.systems"
            )
        elif any(w in v_lower for w in ["склад", "кладовщик", "логист", "снабжен", "грузчик"]):
            pitch = (
                f"Здравствуйте! В «{company}» открыта вакансия «{vacancy}». "
                f"Предлагаем микро-сервис автономного учета заказов и статусов A18. "
                f"Снижает рутину ручных сверок, отправляет мгновенные отчеты руководству прямо в Telegram. "
                f"Проверить работу: https://t.me/A18SalesBot\n"
                f"Тариф: 5 000 ₸/мес. Инженер: @Davydov_SP"
            )
        else:
            pitch = (
                f"Здравствуйте! Обратили внимание на вакансию «{vacancy}» в компании «{company}». "
                f"Автономный ИИ-сотрудник A18 берет на себя рутинную переписку с клиентами и фиксацию оплат 24/7. "
                f"Оцените скорость ответов в тестовом режиме: https://t.me/A18SalesBot\n"
                f"Стоимость: 5 000 ₸/мес. Связь с инженером: @Davydov_SP"
            )

        entry = {
            "lead_id": lid,
            "company": company,
            "vacancy": vacancy,
            "region": region,
            "vacancy_url": url,
            "pitch_text": pitch,
            "bot_url": "https://t.me/A18SalesBot"
        }
        out.write(json.dumps(entry, ensure_ascii=False) + "\n")
        count += 1

print(f"[✓] Успешно сформировано {count} персонализированных КП в {OUT_FILE}")
