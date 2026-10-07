import asyncio
import os
from telethon import TelegramClient
from telethon.errors import FloodWaitError, SessionPasswordNeededError

API_ID = 39033823
API_HASH = "fc86a93c65224a3f2d2b327ccc8323fa"
PHONE = "+77785604142"

async def main():
    session_file = os.path.expanduser('~/AntiVavilon/sessions/citadel_userbot')
    client = TelegramClient(session_file, API_ID, API_HASH)
    await client.connect()
    
    if await client.is_user_authorized():
        print("✓ ВЫ УЖЕ АВТОРИЗОВАНЫ В СИСТЕМЕ!")
        me = await client.get_me()
        print(f"Аккаунт: {me.first_name} (@{me.username})")
        await client.disconnect()
        return

    print(f"Запрашиваем код для {PHONE}...")
    try:
        sent = await client.send_code_request(PHONE, force_sms=False)
        print(f"Статус: Код отправлен! Метод: {sent.type.__class__.__name__}")
        print("Если в чате Telegram пусто — проверьте входящие SMS на телефоне.")
        
        code = input("\nВведите полученный цифровой код: ").strip()
        try:
            await client.sign_in(PHONE, code)
        except SessionPasswordNeededError:
            pwd = input("Введите пароль двухфакторной аутентификации (2FA): ").strip()
            await client.sign_in(password=pwd)

        me = await client.get_me()
        print(f"\n✓ УСПЕШНО АВТОРИЗОВАНО! Пользователь: {me.first_name}")
    except FloodWaitError as e:
        print(f"\n[ОШИБКА ФЛУДА] Telegram заблокировал запросы на {e.seconds} секунд ({int(e.seconds/60)} мин).")
    except Exception as e:
        print(f"\nОшибка: {e}")
    finally:
        await client.disconnect()

if __name__ == '__main__':
    asyncio.run(main())
