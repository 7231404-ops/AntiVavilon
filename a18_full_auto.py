import csv, os, datetime

TRACKER_FILE = os.path.expanduser('~/AntiVavilon/leads_tracker.csv')
ARCHIVE_FILE = os.path.expanduser('~/AntiVavilon/closed_deals.csv')

def process_and_archive():
    if not os.path.exists(TRACKER_FILE):
        return

    rows = []
    closed_rows = []

    with open(TRACKER_FILE, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        if 'Onboarding_Sent' not in fieldnames:
            fieldnames.append('Onboarding_Sent')

        for row in reader:
            if row.get('Status') == 'Closed_Won' and row.get('Onboarding_Sent') != 'True':
                # 1. Отметка онбординга
                row['Onboarding_Sent'] = 'True'
                
                # 2. Личный алерт вам в консоль / Telegram
                print(f"🔔 [ЛИЧНЫЙ АЛЕРТ] Сделка закрыта: {row['Company']} ({row['Telegram_Nick']})")
                print(f"📦 Комплект A18 Fleet Gateway передан в сборку. Документы в FastDoc.\n")
                
                # 3. Подготовка к архиву
                archive_entry = dict(row)
                archive_entry['Closed_Date'] = datetime.date.today().strftime('%Y-%m-%d')
                closed_rows.append(archive_entry)
            
            rows.append(row)

    # Сохраняем обновленный основной файл
    with open(TRACKER_FILE, mode='w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    # Записываем в архив closed_deals.csv
    if closed_rows:
        file_exists = os.path.exists(ARCHIVE_FILE)
        archive_fields = fieldnames + ['Closed_Date'] if 'Closed_Date' not in fieldnames else fieldnames
        with open(ARCHIVE_FILE, mode='a', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=archive_fields)
            if not file_exists:
                writer.writeheader()
            writer.writerows(closed_rows)
        print(f"🗂️ Записи архивированы в {ARCHIVE_FILE}")

if __name__ == '__main__':
    process_and_archive()
