import asyncio
import os
from telethon import TelegramClient
from telethon.errors import FloodWaitError, PhoneNumberInvalidError

API_ID = 39033823
API_HASH = "fc86a93c65224a3f2d2b327ccc8323fa"
PHONE = "+77785604142"

async def check():
    session_file = os.path.expanduser('~/AntiVavilon/sessions/citadel_userbot')
    client = TelegramClient(session_file, API_ID, API_HASH)
    await client.connect()
    
    if await client.is_user_authorized():
        print("✓ ВЫ УЖЕ АВТОРИЗОВАНЫ!")
        await client.disconnect()
        return
        
    try:
        sent = await client.send_code_request(PHONE)
        print(f"\n[OK] Запрос кода отправлен!")
        print(f"Тип доставки кода: {sent.type.__class__.__name__}")
        print("Внимание: проверьте чат Telegram или входящие SMS на телефоне.")
    except FloodWaitError as e:
        print(f"\n[ВНИМАНИЕ] Telegram временно ограничил запросы на {e.seconds} секунд.")
        print(f"Нужно подождать {int(e.seconds / 60)} мин. перед следующим запросом.")
    except Exception as e:
        print(f"\n[ОШИБКА]: {e}")
    finally:
        await client.disconnect()

asyncio.run(check())
