import asyncio
import os
from telethon import TelegramClient, events

# Ключи MTProto приложения CitadelB2BSystem
API_ID = 39033823
API_HASH = "fc86a93c65224a3f2d2b327ccc8323fa"

# Куда пересылать: 'me' — в ваше Избранное (Saved Messages)
TARGET_CHAT = 'me'

# Список каналов для мониторинга (юзернеймы без @)
SOURCE_CHANNELS = [
    'workITkz',
    'pythonportal'
]

SESSION_PATH = os.path.expanduser('~/AntiVavilon/sessions/citadel_userbot')
client = TelegramClient(SESSION_PATH, API_ID, API_HASH)

@client.on(events.NewMessage(chats=SOURCE_CHANNELS))
async def forward_handler(event):
    try:
        await event.message.forward_to(TARGET_CHAT)
        chat = await event.get_chat()
        chat_title = getattr(chat, 'title', str(event.chat_id))
        print(f"[A18 FORWARD] Переслан пост из '{chat_title}' в {TARGET_CHAT}")
    except Exception as e:
        print(f"[A18 ERR] Ошибка пересылки: {e}")

async def main():
    print("Инициализация клиента CitadelB2BSystem...")
    await client.start()
    me = await client.get_me()
    print(f"✓ Авторизация успешна! Аккаунт: {me.first_name} (@{me.username})")
    print(f"✓ Мониторинг запущен на каналы: {', '.join(SOURCE_CHANNELS)}")
    print("Ожидание новых сообщений... (Нажмите Ctrl+C для остановки)")
    await client.run_until_disconnected()

if __name__ == '__main__':
    asyncio.run(main())
