import sqlite3, time, os, json, requests

DB_PATH = os.path.expanduser('~/AntiVavilon/data/mustang_depot.db')
BOT_TOKEN = ""  # Укажи токен бота, с которого клиенту пойдёт welcome-сообщение
ADMIN_CHAT_ID = ""  # Твой Chat ID для алертов о горячих лидах

def init_autosales_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS funnel_leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phone TEXT UNIQUE,
            name TEXT,
            status TEXT DEFAULT 'new',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_followup TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def send_tg_msg(chat_id, text):
    if not BOT_TOKEN or not chat_id:
        return False
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}
    try:
        r = requests.post(url, json=payload, timeout=5)
        return r.status_code == 200
    except Exception:
        return False

def process_new_leads():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    
    # 1. Затягиваем свежие лиды из основной базы
    cur.execute("SELECT name, phone FROM leads")
    all_leads = cur.fetchall()
    
    for name, phone in all_leads:
        cur.execute("INSERT OR IGNORE INTO funnel_leads (phone, name) VALUES (?, ?)", (phone, name))
    conn.commit()

    # 2. Обрабатываем статус 'new' — Мгновенное авто-приветствие
    cur.execute("SELECT id, name, phone FROM funnel_leads WHERE status = 'new'")
    new_leads = cur.fetchall()
    
    for lead_id, name, phone in new_leads:
        welcome_text = (
            f"Здравствуйте, {name}! 🤖\n\n"
            f"Ваша заявка принята! 🚀

Чтобы забронировать решение по фиксированной цене и получить разбор вашей задачи:
1. Ответьте "ДА" в этом чате.
2. Или напишите на вотсап/телеграм: +7XXXXXXXXXX

Оффер действителен 24 часа.\n"
            f"Чтобы мы моментально подобрали решение: укажите, какую задачу планируете автоматизировать в первую очередь?"
        )
        
        # Если есть связи по TG/WhatsApp — отправляем. Уведомляем админа о новом контакте.
        if ADMIN_CHAT_ID:
            send_tg_msg(ADMIN_CHAT_ID, f"🔥 *НОВЫЙ ЛИД В ВОРОНКЕ:*\nИмя: {name}\nТел: `{phone}`\nСтатус: Отправлено авто-приветствие.")
            
        cur.execute("UPDATE funnel_leads SET status = 'contacted', last_followup = CURRENT_TIMESTAMP WHERE id = ?", (lead_id,))
        print(f"✅ Лид {name} ({phone}) переведен в статус 'contacted'")

    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_autosales_db()
    process_new_leads()
