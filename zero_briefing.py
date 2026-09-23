import csv, os, datetime

TRACKER_FILE = os.path.expanduser('~/AntiVavilon/leads_tracker.csv')
ARCHIVE_FILE = os.path.expanduser('~/AntiVavilon/closed_deals.csv')

def generate_briefing():
    active_leads = 0
    replied_leads = 0
    offers_sent = 0
    total_closed = 0
    
    # 1. Анализ активной воронки
    if os.path.exists(TRACKER_FILE):
        with open(TRACKER_FILE, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                status = row.get('Status', '')
                if status == 'Replied':
                    replied_leads += 1
                elif status == 'Sent_Offer':
                    offers_sent += 1
                elif status != 'Closed_Won':
                    active_leads += 1

    # 2. Анализ закрытых сделок
    if os.path.exists(ARCHIVE_FILE):
        with open(ARCHIVE_FILE, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            total_closed = sum(1 for _ in reader)

    # 3. Формирование короткой сводки
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    briefing = f"""
┌────────────────────────────────────────────────────────┐
│  📊 ZERO-GUI CORE: EXECUTIVE BRIEFING                  │
│  Дата: {now}                                    │
├────────────────────────────────────────────────────────┤
│  • Активных лидов в работе: {active_leads:<26} │
│  • Диалогов в процессе (Replied): {replied_leads:<18} │
│  • Выставлено офферов (Sent_Offer): {offers_sent:<16} │
│  • Всего успешных сделок в архиве: {total_closed:<15} │
├────────────────────────────────────────────────────────┤
│  🎯 ФОКУС ДНЯ: Проверить статус по офферам ({offers_sent})     │
└────────────────────────────────────────────────────────┘
"""
    print(briefing)
    return briefing

if __name__ == '__main__':
    generate_briefing()
