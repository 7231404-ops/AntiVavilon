import asyncio
import os
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError, FloodWaitError

API_ID = 39033823
API_HASH = "fc86a93c65224a3f2d2b327ccc8323fa"
PHONE = "+77785604142"

SESSION_DIR = os.path.expanduser('~/AntiVavilon/sessions')
os.makedirs(SESSION_DIR, exist_ok=True)
SESSION_FILE = os.path.join(SESSION_DIR, 'citadel_userbot')

async def main():
    client = TelegramClient(SESSION_FILE, API_ID, API_HASH)
    await client.connect()

    if await client.is_user_authorized():
        me = await client.get_me()
        print(f"\n✓ ВЫ УЖЕ АВТОРИЗОВАНЫ КАК: {me.first_name} (@{me.username})")
        await client.disconnect()
        return

    print(f"\n[A18] Отправка запроса на номер {PHONE}...")
    try:
        sent = await client.send_code_request(PHONE)
        print(f"✓ Запрос принят! Тип доставки: {sent.type.__class__.__name__}")
        print("--> Проверьте чат 'Telegram' (Служебные уведомления) или SMS.")
        
        code = input("\nВведите 5 цифр полученного кода: ").strip()
        try:
            await client.sign_in(PHONE, code)
        except SessionPasswordNeededError:
            pwd = input("Введите пароль двухфакторной аутентификации (облачный пароль 2FA): ").strip()
            await client.sign_in(password=pwd)

        me = await client.get_me()
        print(f"\n==========================================")
        print(f"✓ УСПЕХ! Авторизован аккаунт: {me.first_name}")
        print(f"Ключ сессии навсегда сохранен в {SESSION_FILE}.session")
        print(f"==========================================")
    except FloodWaitError as e:
        print(f"\n[!] Telegram держит лимит: подождите {e.seconds} сек. ({int(e.seconds/60)} мин).")
    except Exception as e:
        print(f"\n[!] Ошибка: {e}")
    finally:
        await client.disconnect()

if __name__ == '__main__':
    asyncio.run(main())
