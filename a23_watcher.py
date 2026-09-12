import sqlite3, datetime, time, os, requests

TOKEN_PATH = os.path.expanduser('~/AntiVavilon/config/bot_token.txt')
DB_PATH = os.path.expanduser('~/AntiVavilon/data/mustang_depot.db')
ADMIN_CHAT_ID = "1853566764"
VIP_CHANNEL_ID = "-1002485930129"

def check_and_backup():
    if not os.path.exists(TOKEN_PATH) or not os.path.exists(DB_PATH):
        return

    bot_token = open(TOKEN_PATH).read().strip()
    today = datetime.date.today().strftime('%Y-%m-%d')

    # 1. Проверка истекших подписок и АВТО-КИК
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        
        cur.execute("PRAGMA table_info(subs)")
        cols = [c[1] for c in cur.fetchall()]
        if 'telegram_id' not in cols:
            cur.execute("ALTER TABLE subs ADD COLUMN telegram_id TEXT")
            conn.commit()

        cur.execute("SELECT rowid, phone, exp, code, telegram_id FROM subs WHERE exp <= ? AND exp != 'EXPIRED'", (today,))
        expired_subs = cur.fetchall()

        for sub in expired_subs:
            row_id, phone, exp, code, tg_id = sub
            
            kick_status = "❌ ID пользователя не был зафиксирован"
            if tg_id:
                try:
                    requests.post(
                        f"https://api.telegram.org/bot{bot_token}/banChatMember",
                        data={"chat_id": VIP_CHANNEL_ID, "user_id": tg_id},
                        timeout=5
                    )
                    requests.post(
                        f"https://api.telegram.org/bot{bot_token}/unbanChatMember",
                        data={"chat_id": VIP_CHANNEL_ID, "user_id": tg_id},
                        timeout=5
                    )
                    kick_status = "🚪 Автоматически исключен из VIP-канала"
                except Exception as ke:
                    kick_status = f"⚠️ Ошибка исключения: {ke}"

            cur.execute("UPDATE subs SET exp = 'EXPIRED' WHERE rowid = ?", (row_id,))
            conn.commit()

            msg = (
                f"🔔 *WATCHDOG: ИСТЕК СРОК ПОДПИСКИ*\n\n"
                f"👤 Клиент: `{phone}`\n"
                f"🔑 Токен: `{code}`\n"
                f"📅 Срок: `{exp}`\n"
                f"🛡️ Статус: *{kick_status}*"
            )
            requests.post(
                f"https://api.telegram.org/bot{bot_token}/sendMessage",
                data={"chat_id": ADMIN_CHAT_ID, "text": msg, "parse_mode": "Markdown"},
                timeout=5
            )
        conn.close()
    except Exception as e:
        print(f"Ошибка watchdog: {e}")

    # 2. Ежедневный авто-бэкап базы данных в Telegram
    try:
        with open(DB_PATH, 'rb') as doc:
            requests.post(
                f"https://api.telegram.org/bot{bot_token}/sendDocument",
                data={"chat_id": ADMIN_CHAT_ID, "caption": f"📦 *АВТО-БЭКАП БД AntiVavilon*\n📅 Дата: `{today}`", "parse_mode": "Markdown"},
                files={"document": doc},
                timeout=15
            )
    except Exception as e:
        print(f"Ошибка бэкапа: {e}")

if __name__ == '__main__':
    print("🛡️ Watchdog + Auto-Kick запущен...")
    while True:
        check_and_backup()
        time.sleep(86400)
