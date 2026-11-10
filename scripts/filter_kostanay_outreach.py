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
                sent_ids.add(str(json.loads(line).get("lead_id")))

kostanay_leads = []
seen = set()

stop_words = ["камчат", "красноярск", "администрация", "фгбоу", "кгпобу", "техникум", "университет", "москва", "питер"]

for fpath in glob.glob(os.path.join(inbox, "*.json")):
    try:
        with open(fpath, "r", encoding="utf-8") as fp:
            d = json.load(fp)
            lid = str(d.get("lead_id") or d.get("id") or "")
            if not lid or lid in seen or lid in sent_ids:
                continue

            company = str(d.get("company") or "").strip()
            vacancy = str(d.get("vacancy") or "").strip()
            region = str(d.get("region") or "").strip()
            url = str(d.get("url") or "").strip()

            combined = f"{company} {vacancy} {region}".lower()
            if any(sw in combined for sw in stop_words):
                continue

            # Фильтр: только Костанай / Казахстанские домены и регионы
            if "костанай" in region.lower() or "kostanay" in region.lower() or "hh.kz" in url:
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

                kostanay_leads.append({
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
    for item in kostanay_leads:
        out.write(json.dumps(item, ensure_ascii=False) + "\n")

print(f"[✓] Очистка завершена. Отобрано чистых костанайских коммерческих лидов: {len(kostanay_leads)}")
