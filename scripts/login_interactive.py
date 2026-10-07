import asyncio
import os
from telethon import TelegramClient

API_ID = 39033823
API_HASH = "fc86a93c65224a3f2d2b327ccc8323fa"
PHONE = "+77785604142"

async def login():
    session_file = os.path.expanduser('~/AntiVavilon/sessions/citadel_userbot')
    client = TelegramClient(session_file, API_ID, API_HASH)
    await client.connect()
    
    if not await client.is_user_authorized():
        print(f"Отправка запроса на номер {PHONE}...")
        sent = await client.send_code_request(PHONE)
        print("✓ Код отправлен в приложение Telegram.")
        code = input("Введите полученный 5-значный код: ").strip()
        try:
            await client.sign_in(PHONE, code)
        except Exception as e:
            if "password" in str(e).lower() or "SessionPasswordNeededError" in str(e):
                pwd = input("Введите пароль двухфакторной аутентификации (2FA): ").strip()
                await client.sign_in(password=pwd)
            else:
                raise e
                
    me = await client.get_me()
    print(f"\n✓ УСПЕШНО АВТОРИЗОВАН: {me.first_name} (@{me.username})")
    await client.disconnect()

if __name__ == '__main__':
    asyncio.run(login())
