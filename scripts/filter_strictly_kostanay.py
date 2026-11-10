import json, os, glob

base = os.path.expanduser("~/AntiVavilon")
inbox = os.path.join(base, "data", "pipeline", "processed_inbox")
out_file = os.path.join(base, "data", "crm", "outreach_ready.jsonl")

crm_file = os.path.join(base, "data", "crm", "dispatched_leads.jsonl")
sent_ids = set()
if os.path.exists(crm_file):
    with open(crm_file, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                try:
                    sent_ids.add(str(json.loads(line).get("lead_id")))
                except Exception:
                    pass

strict_kostanay = []
seen = set()

for fpath in glob.glob(os.path.join(inbox, "*.json")):
    try:
        with open(fpath, "r", encoding="utf-8") as fp:
            d = json.load(fp)
            lid = str(d.get("lead_id") or d.get("id") or "")
            if not lid or lid in seen or lid in sent_ids:
                continue

            region = str(d.get("region") or "").strip().lower()
            
            # Строгая локализация: ТОЛЬКО Костанай и Рудный
            if "костанай" not in region and "рудный" not in region and "kostanay" not in region:
                continue

            company = str(d.get("company") or "").strip()
            vacancy = str(d.get("vacancy") or "").strip()
            url = str(d.get("url") or "").strip()

            # Исключаем госучреждения и бюджетников
            c_low = company.lower()
            if any(stop in c_low for stop in ["гу ", "гкп", "муниципальн", "бюджетн", "акимат", "отдел образования", "школа", "колледж", "кгу"]):
                continue

            seen.add(lid)
            v_lower = vacancy.lower()

            if any(w in v_lower for w in ["дизайн", "продаж", "менеджер", "консультант", "администратор"]):
                pitch = (
                    f"Здравствуйте! Обратили внимание, что в «{company}» открыта вакансия «{vacancy}». "
                    f"Мы развернули в Костанае автономного ИИ-сотрудника A18 для первичной обработки обращений. "
                    f"Отвечает клиентам за 2 секунды ночью и в выходные, удерживает заказ и фиксирует оплату. "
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

            strict_kostanay.append({
                "lead_id": lid,
                "company": company,
                "vacancy": vacancy,
                "region": "Костанай",
                "vacancy_url": url,
                "pitch_text": pitch
            })
    except Exception:
        pass

with open(out_file, "w", encoding="utf-8") as out:
    for item in strict_kostanay:
        out.write(json.dumps(item, ensure_ascii=False) + "\n")

print(f"[✓] Строго местных коммерческих лидов (Костанай/Рудный): {len(strict_kostanay)}")
