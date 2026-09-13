import os
import sqlite3
import asyncio
from pathlib import Path
from pyrogram import Client

DB_PATH = Path.home() / "AntiVavilon/antivavilon.db"
BACKUP_PATH = Path.home() / "AntiVavilon/backup.db"

API_ID = int(os.getenv("TG_API_ID", "1234567"))
API_HASH = os.getenv("TG_API_HASH", "YOUR_API_HASH")
BOT_TOKEN = os.getenv("SALES_BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
SHERIFF_CHAT_ID = int(os.getenv("SHERIFF_CHAT_ID", "123456789"))

app = Client("a18_db_backup", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

async def run_backup():
    while True:
        try:
            if not DB_PATH.exists():
                print("⚠️ База данных antivavilon.db не найдена.")
            else:
                if BACKUP_PATH.exists():
                    BACKUP_PATH.unlink()
                
                with sqlite3.connect(DB_PATH) as conn:
                    conn.execute(f"VACUUM INTO '{BACKUP_PATH}'")
                
                await app.send_document(
                    chat_id=SHERIFF_CHAT_ID,
                    document=str(BACKUP_PATH),
                    caption="💾 Ежесуточный бэкап antivavilon.db (AntiVavilon OS)"
                )
                print("✅ Бэкап отправлен Шерифу")
        except Exception as e:
            print(f"⚠️ Ошибка бэкапа: {e}")
        
        await asyncio.sleep(86400)

async def main():
    async with app:
        await run_backup()

if __name__ == "__main__":
    asyncio.run(main())
