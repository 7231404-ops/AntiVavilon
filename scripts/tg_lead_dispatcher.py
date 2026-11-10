import json, time, csv, sys, html, urllib.request, urllib.parse, urllib.error
from pathlib import Path

BASE_DIR = Path("/data/data/com.termux/files/home/AntiVavilon/data/crm")
QUEUE_FILE = BASE_DIR / "outreach_ready.jsonl"
CRM_FILE = BASE_DIR / "crm_tracker.jsonl"
CSV_FILE = BASE_DIR / "leads.csv"
CONFIG_FILE = Path("/data/data/com.termux/files/home/AntiVavilon/config/telegram.json")

def send_telegram(text):
    if not CONFIG_FILE.exists():
        print("[-] Файл config/telegram.json не найден")
        return False
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        token = cfg.get("bot_token")
        chat_id = cfg.get("chat_id")
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        payload = urllib.parse.urlencode({
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML",
            "disable_web_page_preview": "true"
        }).encode("utf-8")
        req = urllib.request.Request(url, data=payload)
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status == 200
    except urllib.error.HTTPError as e:
        err_body = e.read().decode('utf-8', errors='ignore')
        print(f"[-] Ошибка Telegram API ({e.code}): {err_body}")
        return False
    except Exception as e:
        print(f"[-] Сетевая ошибка Telegram: {e}")
        return False

def update_csv():
    headers = ["Точка (Компания)", "Вакансия / Профиль", "Канал", "ЛПР", "Статус", "След. контакт", "Заметки"]
    rows = []
    if CRM_FILE.exists():
        with open(CRM_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip(): continue
                d = json.loads(line)
                rows.append([
                    d.get("company", ""),
                    d.get("vacancy", ""),
                    d.get("channel", "HH.kz"),
                    d.get("lpr", "ЛПР"),
                    d.get("status", "NEW"),
                    d.get("next_contact", ""),
                    d.get("notes", "")
                ])
    with open(CSV_FILE, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(headers)
        writer.writerows(rows)

def dispatch(batch_size=1):
    if not QUEUE_FILE.exists():
        print("[-] Очередь outreach_ready.jsonl пуста.")
        return

    # Загружаем уже отправленные ID для исключения дублей
    sent_ids = set()
    if CRM_FILE.exists():
        with open(CRM_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip(): continue
                d = json.loads(line)
                lid = d.get("lead_id")
                if lid:
                    sent_ids.add(str(lid))

    with open(QUEUE_FILE, "r", encoding="utf-8") as f:
        leads = [json.loads(line) for line in f if line.strip()]

    # Берем только тех, кого еще нет в CRM
    unprocessed = [l for l in leads if str(l.get("lead_id")) not in sent_ids]

    if not unprocessed:
        print("[-] Нет новых не обработанных лидов в очереди.")
        return

    to_process = unprocessed[:batch_size]
    successfully_sent_ids = set()

    for lead in to_process:
        lid = str(lead.get("lead_id", ""))
        comp = lead.get("company", "")
        vac = lead.get("vacancy", "")
        url = lead.get("url", f"https://hh.kz/vacancy/{lid}")
        blob = (comp + " " + vac).lower()

        # Исключение госсектора и нецелевых учреждений
        stop_words = ["гбпоу", "гапоу", "колледж", "кгу ", "кгп ", "гу ", "школ", "больниц", "ясли", "детский сад", "акимат"]
        if any(sw in blob for sw in stop_words):
            print(f"[-] Пропуск нецелевого/госсектора: {comp} (ID: {lid})")
            successfully_sent_ids.add(lid)
            continue

        is_heavy_b2b = any(w in blob for w in ["спецтехник", "склад", "запчаст", "автозапчаст", "металл", "аренд", "управляющий", "товаровед", "howo", "shacman", "грузов", "снабжен", "логист"])

        if is_heavy_b2b:
            lpr = "Директор / Руководитель направления"
            notes = "Тяжелый B2B/склад. Автономная 1С, накладные, акты, защита от штрафов ОФД."
            offer_text = (
                f"Здравствуйте! Видим, что ищете сотрудника ({vac}). "
                "Мы в Костанае разворачиваем узел Citadel A18: защищаем оформление сделок, кассу и 1С от сбоев интернета и штрафов ОФД. "
                "Если на базе или складе пропала связь — договоры, накладные, чеки и учет в 1С работают локально без простоев, "
                "а при сети всё само синхронизируется с налоговой. "
                "Тест-драйв: https://webapp.a18.systems Тариф 5000₸/точка. Связь: @Davydov_SP / WA https://wa.me/77785604142"
            )
        else:
            lpr = "Владелец точки / Управляющий магазином"
            notes = "Розница/гаджеты. Учет серийников, гарантийные талоны, ОФД/1С."
            offer_text = (
                "Здравствуйте! Видим, что ищете сотрудника в магазин. "
                "Мы в Костанае делаем узел Citadel A18 — защита кассы от сбоев интернета: чеки, серийники и гарантия доступны локально, "
                "при связи само уходит в ОФД и 1С. "
                "Тест-драйв: https://webapp.a18.systems Тариф 5000₸/витрина. Связь: @Davydov_SP / WA https://wa.me/77785604142"
            )

        safe_comp = html.escape(comp)
        safe_vac = html.escape(vac)
        safe_offer = html.escape(offer_text)

        msg = (
            f"🎯 <b>Новый целевой B2B лид:</b> {safe_comp} (Костанай)\n"
            f"💼 <b>Должность:</b> {safe_vac}\n"
            f"🔗 <a href='{url}'>Открыть вакансию на HH.kz</a>\n\n"
            f"📋 <b>Текст оффера для отклика (нажмите, чтобы скопировать):</b>\n"
            f"<code>{safe_offer}</code>\n\n"
            f"<i>ID {lid} зафиксирован в CRM со статусом SENT_PITCH.</i>"
        )

        if send_telegram(msg):
            print(f"[✓] Успешно доставлено в TG: {comp} (ID: {lid})")
            successfully_sent_ids.add(lid)
            next_ts = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time() + 86400))
            entry = {
                "lead_id": lid,
                "company": comp,
                "vacancy": vac,
                "channel": "HH.kz",
                "status": "SENT_PITCH",
                "sent_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                "next_contact": next_ts,
                "lpr": lpr,
                "notes": notes
            }
            with open(CRM_FILE, "a", encoding="utf-8") as f_crm:
                f_crm.write(json.dumps(entry, ensure_ascii=False) + "\n")
        else:
            print(f"[-] Сбой доставки в TG для {comp} (ID: {lid}) — сохранен в очереди!")

    # Удаляем из очереди ТОЛЬКО то, что реально ушло в TG и записалось в CRM
    if successfully_sent_ids:
        remaining_leads = [l for l in leads if str(l.get("lead_id")) not in successfully_sent_ids]
        with open(QUEUE_FILE, "w", encoding="utf-8") as f:
            for r in remaining_leads:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        update_csv()
        print(f"[✓] Очередь обновлена. Осталось лидов: {len(remaining_leads)}")
    else:
        print("[!] Очередь не изменялась, так как отправка не состоялась.")

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    dispatch(n)
