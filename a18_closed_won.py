import csv, os

TRACKER_FILE = os.path.expanduser('~/AntiVavilon/leads_tracker.csv')

ONBOARDING_TEMPLATE = """🔥 [Сделка Закрыта] Подтверждение для {company} ({contact}):

Оплата получена. Комплект оборудования A18 готовится к отгрузке.
Документы FastDoc: https://antivavilon-sap.surge.sh/fastdoc.html
Инженер свяжется до 18:00 для монтажа."""

def process_closed_deals():
    if not os.path.exists(TRACKER_FILE):
        return
    with open(TRACKER_FILE, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get('Status') == 'Closed_Won':
                print(ONBOARDING_TEMPLATE.format(company=row['Company'], contact=row['Telegram_Nick']))

if __name__ == '__main__':
    process_closed_deals()
