import requests, sqlite3, datetime, os, random

ADMIN_CHAT_ID = "1853566764"

def create_real_invite():
    token_path = os.path.expanduser('~/AntiVavilon/config/bot_token.txt')
    if not os.path.exists(token_path):
        print("❌ Ошибка: Файл с токеном бота не найден!")
        return

    bot_token = open(token_path).read().strip()
    
    print("\n--- ГЕНЕРАТОР VIP-ССЫЛОК ДОСТУПА A18 ---")
    phone = input("Телефон/username клиента: ").strip()
    amount = input("Сумма оплаты (₸): ").strip()
    
    vip_code = f"VIP_{random.randint(10000000, 99999999)}"
    link = f"https://t.me/A18_SYSTEMS_bot?start={vip_code}"
    exp = (datetime.date.today() + datetime.timedelta(days=30)).strftime('%Y-%m-%d')

    db = os.path.expanduser('~/AntiVavilon/data/mustang_depot.db')
    os.makedirs(os.path.dirname(db), exist_ok=True)
    conn = sqlite3.connect(db)
    cursor = conn.cursor()
    
    # Создаём таблицу, если её нет
    cursor.execute("CREATE TABLE IF NOT EXISTS subs (phone TEXT, amount TEXT, link TEXT, exp TEXT, code TEXT)")
    
    # Миграция: если таблица уже существовала с 4 колонками, добавляем 5-ю (code)
    cursor.execute("PRAGMA table_info(subs)")
    columns = [column[1] for column in cursor.fetchall()]
    if 'code' not in columns:
        cursor.execute("ALTER TABLE subs ADD COLUMN code TEXT")
        conn.commit()

    cursor.execute("INSERT INTO subs (phone, amount, link, exp, code) VALUES (?, ?, ?, ?, ?)", (phone, amount, link, exp, vip_code))
    conn.commit()
    conn.close()

    print(f"\n✅ VIP-АКТИВАЦИЯ УСПЕШНО СФОРМИРОВАНА!")
    print(f"👤 Клиент: {phone}")
    print(f"💰 Оплата: {amount} ₸")
    print(f"🔑 Токен: {vip_code}")
    print(f"🔗 Ссылка для клиента:\n{link}\n")

    msg = (
        f"🔥 *НОВАЯ VIP-ОПЛАТА*\n\n"
        f"👤 Клиент: `{phone}`\n"
        f"💰 Сумма: `{amount} ₸`\n"
        f"🔑 Токен: `{vip_code}`\n"
        f"📅 Доступ до: `{exp}`\n\n"
        f"🔗 *Ссылка:* {link}"
    )
    try:
        requests.post(
            f"https://api.telegram.org/bot{bot_token}/sendMessage",
            data={"chat_id": ADMIN_CHAT_ID, "text": msg, "parse_mode": "Markdown"},
            timeout=5
        )
        print("📲 Уведомление успешно отправлено в твой Telegram!")
    except Exception as e:
        print(f"⚠️ Не удалось отправить в TG: {e}")

if __name__ == '__main__':
    create_real_invite()
