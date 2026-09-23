import csv, os, requests

def load_env():
    env_path = os.path.expanduser('~/AntiVavilon/.env')
    config = {}
    if os.path.exists(env_path):
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                if '=' in line and not line.startswith('#'):
                    k, v = line.strip().split('=', 1)
                    config[k] = v.strip('"\'')
    return config

def run_dozhim():
    leads_file = os.path.expanduser('~/AntiVavilon/leads_tracker.csv')
    config = load_env()
    token = config.get("TELEGRAM_TOKEN")
    chat_id = config.get("CHAT_ID")

    if not os.path.exists(leads_file):
        print("❌ Файл leads_tracker.csv не найден")
        return

    active_leads = []
    with open(leads_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            status = row.get('Status', '').strip().lower()
            if status in ['sent_offer', 'sent offer', 'replied', 'offer'] or 'offer' in status:
                active_leads.append(row)

    if not active_leads:
        print("ℹ️ Активных лидов для дожима не обнаружено.")
        return

    report = "🎯 **ГОТОВЫЕ СКРИПТЫ ДОЖИМА:**\n\n"
    for idx, lead in enumerate(active_leads, 1):
        company = lead.get('Company', 'Клиент').strip()
        tg_nick = lead.get('Telegram_Nick', 'N/A').strip()
        notes = lead.get('Notes', 'Проект').strip()
        status = lead.get('Status', 'В работе').strip()
        
        report += f"{idx}. **{company}** ({tg_nick}) | Статус: `{status}`\n"
        report += f"   📌 *Контекст:* {notes}\n"
        report += f"   💬 *Текст:* «Добрый день! Уточняю статус по нашему предложению для {company} ({notes}). Готовы зафиксировать условия и запустить процесс сегодня?»\n\n"

    print(report)

    if token and chat_id:
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        payload = {"chat_id": chat_id, "text": report, "parse_mode": "Markdown"}
        try:
            requests.post(url, json=payload, timeout=10)
            print("🚀 Идеальные карточки дожима отправлены в Telegram!")
        except Exception as e:
            print(f"⚠️ Ошибка отправки: {e}")

if __name__ == '__main__':
    run_dozhim()
