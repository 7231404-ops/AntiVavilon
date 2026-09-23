import csv, os

TRACKER_FILE = os.path.expanduser('~/AntiVavilon/leads_tracker.csv')

MESSAGE_TEMPLATE = """Добрый день! В продолжение диалога высылаю наглядную структуру экономии по нашему пилоту A18:

📊 Ключевые показатели (10 тягачей):
• 54.5% — экономия топлива (1 005 000 ₸/мес)
• 43.9% — сбережение ресурса ТО и ДВС (810 000 ₸/мес)
• Окупаемость: всего 8 ДНЕЙ

Инфографика и кейс: https://antivavilon-sap.surge.sh/chart_saving.svg
Подробный отчёт: https://antivavilon-sap.surge.sh/executive_summary.html

Готовы рассчитать параметры под ваш автопарк?"""

def process_triggers():
    if not os.path.exists(TRACKER_FILE):
        return
    with open(TRACKER_FILE, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get('Status') == 'Replied':
                print(f"🔥 [A18 Auto-Outreach] Сформировано сообщение для {row['Company']} ({row['Telegram_Nick']}):\n")
                print(MESSAGE_TEMPLATE)
                print("\n" + "="*50)

if __name__ == '__main__':
    process_triggers()
