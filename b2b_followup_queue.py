import os
import sqlite3
import time
import subprocess

DB_PATH = os.path.expanduser('~/AntiVavilon/data/mustang_depot.db')
ALERT_SCRIPT = os.path.expanduser('~/AntiVavilon/send_tg_alert.sh')

# Шаблоны офферов
TEMPLATES = {
    "logistics": (
        "Добрый день! На связи Сергей Петрович. Ранее направляли информацию по сотрудничеству.\n\n"
        "Мы сейчас запускаем для логистических и производственных площадок автономный диспетчерский контур:\n"
        "1. Прием и фиксация заявок на отгрузку/вагоны в WhatsApp 24/7 без сбоев.\n"
        "2. Исключение человеческого фактора: заявки не теряются в переписках.\n\n"
        "С кем в вашей логистической или коммерческой службе можно предметно согласовать тестовый запуск?"
    ),
    "trade": (
        "Добрый день! Напоминаю по нашему предыдущему вопросу.\n\n"
        "Для оптовых направлений внедрили систему умного авто-дожима коммерческих предложений через WhatsApp. "
        "Скрипт возвращает контрагентов в диалог при отсутствии ответа более 24 часов и поднимает конверсию сделок без расширения штата.\n\n"
        "Вопрос закрытия зависших сделок сейчас актуален? Готовы продемонстрировать контур в работе."
    )
}

TARGETS = [
    {"name": "ТОО «Костанайский Мелькомбинат»", "type": "logistics", "phone": "+77000000001"},
    {"name": "ТОО «КТЖ ТЧЭ-20»", "type": "logistics", "phone": "+77000000002"},
    {"name": "ТОО «SD Trade In»", "type": "trade", "phone": "+77000000003"}
]

def init_db(conn):
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS b2b_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name TEXT UNIQUE,
            company_type TEXT,
            phone TEXT,
            message TEXT,
            status TEXT DEFAULT 'pending',
            created_at INTEGER,
            sent_at INTEGER
        )
    ''')
    conn.commit()

def queue_messages():
    conn = sqlite3.connect(DB_PATH)
    init_db(conn)
    cur = conn.cursor()
    
    queued = 0
    now = int(time.time())
    
    for t in TARGETS:
        msg = TEMPLATES.get(t["type"], TEMPLATES["trade"])
        cur.execute('''
            INSERT INTO b2b_queue (company_name, company_type, phone, message, status, created_at)
            VALUES (?, ?, ?, ?, 'ready_to_send', ?)
            ON CONFLICT(company_name) DO UPDATE SET
                message = excluded.message,
                status = 'ready_to_send',
                created_at = excluded.created_at
            WHERE status != 'sent'
        ''', (t["name"], t["type"], t["phone"], msg, now))
        if cur.rowcount > 0:
            queued += 1
            
    conn.commit()
    conn.close()
    return queued

if __name__ == '__main__':
    count = queue_messages()
    report = (
        f"🎯 <b>A18 B2B DISPATCHER // ОЧЕРЕДЬ СФОРМИРОВАНА</b>\n\n"
        f"Заряжено фоллоу-апов: <b>{count}</b>\n"
        f"  ├ 🏭 ТОО «Костанайский Мелькомбинат» (Диспетчеризация 24/7)\n"
        f"  ├ 🚂 ТОО «КТЖ ТЧЭ-20» (Логистический контур)\n"
        f"  └ 📈 ТОО «SD Trade In» (Авто-дожим оптовых КП)\n\n"
        f"Статус: <i>Готово к боевой отправке в WhatsApp шлюз.</i>"
    )
    if os.path.exists(ALERT_SCRIPT):
        subprocess.run(["bash", ALERT_SCRIPT, report])
    print(f"Готово. Добавлено в очередь: {count}")
